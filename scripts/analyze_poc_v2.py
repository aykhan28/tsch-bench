#!/usr/bin/env python3
"""PoC v2 analysis: 3 simulators (6TiSCH Simulator, TSCH-Sim -> Cooja high-fidelity reference simulator).

  python3 scripts/analyze_poc_v2.py --smoke   join state at t = 600 s on experiments/pilot_v2_3sim/smoke_test
  python3 scripts/analyze_poc_v2.py           full analysis on experiments/pilot_v2_3sim/runs

Layer 1 (white-box normalization), Layer 2 (grey-box calibration, now over-identified: 3 regimes, 2 params)
and Layer 3 (UQ) follow docs/mathematical_models.md (§1-§3, §5 for the v2 amendments).
Outputs: experiments/pilot_v2_3sim/analysis/{per_run.csv, summary.json, tables.md, smoke_join.json}
         docs/figures/fig3_3sim_raw_vs_calibrated.png, fig4_error_reduction_3sim.png (300 DPI)
"""
import csv
import glob
import json
import math
import os
import re
import sys
from collections import defaultdict

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_poc import (ci_t, welch, boot_diff, logit, expit, tau_table, desync_time,  # noqa: E402
                         style_axes, RX_WAIT)

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXP = os.path.join(WS, "experiments", "pilot_v2_3sim")
SC = json.load(open(os.path.join(EXP, "scenario_v2.json")))
OUT = os.path.join(EXP, "analysis")
FIG = os.path.join(WS, "docs", "figures")

T_SLOT = SC["slot_s"]
L_SF = SC["slotframe"]
SF_S = T_SLOT * L_SF
T_WARM = float(SC["warmup_s"])
T_DRAIN = 30.0
REGIMES = list(SC["regimes"])
RHO = {rg: SC["regimes"][rg]["rho"] for rg in REGIMES}
T_APP = {rg: SC["regimes"][rg]["T_s"] for rg in REGIMES}
N_NODES = 12
MIN_DC_S = 300.0
SIMS = ["6tisch", "tschsim", "cooja"]
SOURCES = ["6tisch", "tschsim"]
ROOT_ID = {"6tisch": 0, "tschsim": 1, "cooja": 1}
LABEL = {"6tisch": "6TiSCH", "tschsim": "TSCH-Sim", "cooja": "Cooja (reference)",
         "baseline": "Simülatörsüz taban (yalnız ρ)"}
# dataviz validator (light): blue / orange / violet -> ALL PASS (contrast WARN on orange: legend + tables)
COL = {"cooja": "#257de0", "6tisch": "#f47230", "tschsim": "#6a4ce2", "baseline": "#9a9a9a"}
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e6e6e6"

T_RUN = float(SC["duration_s"])
WIN = (T_WARM, T_RUN - T_DRAIN)


def set_run_length(t_run):
    global T_RUN, WIN
    T_RUN = float(t_run)
    WIN = (T_WARM, T_RUN - T_DRAIN)


# =========================== parsing ========================================
# join events per node: list of (t, kind, value): kind "sync" (+1/-1) or "parent" (True/False)
def parse_6tisch(run_dir):
    dats = glob.glob(os.path.join(run_dir, "simData", "*", "exec_numMotes_12.dat"))
    if not dats:
        return None
    tx, rx, first_tx = {}, {}, {}
    ctrl = defaultdict(int)
    ctrl_type = {"tsch.eb.tx": "eb", "rpl.dio.tx": "dio", "rpl.dao.tx": "dao", "rpl.dis.tx": "dis"}
    radio, sync_ev, jev = defaultdict(list), defaultdict(list), defaultdict(list)
    hops = []
    for line in open(dats[0]):
        j = json.loads(line)
        t = j.get("_type")
        asn = j.get("_asn") or 0
        ts = asn * T_SLOT
        if t == "app.tx":
            p = j["packet"]
            key = (p["net"]["srcIp"], p["app"]["appcounter"])
            tx[key] = ts
            first_tx.setdefault(j["_mote_id"], ts)
        elif t == "app.rx":
            p = j["packet"]
            key = (p["net"]["srcIp"], p["app"]["appcounter"])
            rx[key] = ts
            hl = p["net"].get("hop_limit")
            if hl is not None and WIN[0] <= p["app"]["timestamp"] * T_SLOT <= WIN[1]:
                hops.append(64 - hl + 1)
        elif t in ctrl_type and WIN[0] <= ts <= T_RUN:
            ctrl[ctrl_type[t]] += 1
        elif t == "radio.stats":
            radio[j["_mote_id"]].append((asn, {k: j[k] for k in
                                               ("idle_listen", "tx_data_rx_ack", "tx_data",
                                                "rx_data_tx_ack", "rx_data", "sleep")}))
        elif t in ("tsch.synced", "tsch.desynced"):
            e = 1 if t == "tsch.synced" else -1
            sync_ev[j["_mote_id"]].append((ts, e))
            jev[j["_mote_id"]].append((ts, "sync", e))
            if e == -1:                                   # desync -> rpl.stop() (no churn logged)
                jev[j["_mote_id"]].append((ts, "parent", False))
        elif t == "rpl.churn":
            jev[j["_mote_id"]].append((ts, "parent", j.get("preferredParent") is not None))
    return dict(tx=tx, rx=rx, first_tx=first_tx, ctrl=ctrl, radio=radio, hops=hops, sync_ev=sync_ev,
                jev=jev, first_rx_by_src=_first_rx(rx, {k: k[0] for k in rx}))


def _first_rx(rx, src_of):
    out = {}
    for k, t in rx.items():
        s = src_of[k]
        out[s] = min(out.get(s, 1e18), t)
    return out


RE_COOJA = re.compile(r"^(\d+) ID:(\d+) (.*)$")


def parse_cooja(run_dir):
    f = os.path.join(run_dir, "COOJA.testlog")
    if not os.path.exists(f):
        return None
    tx, rx, first_tx = {}, {}, {}
    ctrl = defaultdict(int)
    hops, frame_len = [], []
    energ, cur, jev = defaultdict(list), {}, defaultdict(list)
    ok = False
    for line in open(f, errors="replace"):
        if line.startswith("TEST OK"):
            ok = True
        m = RE_COOJA.match(line)
        if not m:
            continue
        t_us, nid, msg = int(m.group(1)), int(m.group(2)), m.group(3)
        ts = t_us * 1e-6
        if "] TX " in msg:
            src, seq = msg.split("] TX ")[1].split()[:2]
            tx[(int(src), int(seq))] = ts
            first_tx.setdefault(int(src), ts)
        elif "] RX " in msg:
            src, seq, h = msg.split("] RX ")[1].split()[:3]
            rx[(int(src), int(seq))] = ts
            if (int(src), int(seq)) in tx and WIN[0] <= tx[(int(src), int(seq))] <= WIN[1]:
                hops.append(int(h))
        elif "TSCH-LOG" in msg:
            in_win = WIN[0] <= ts <= T_RUN
            if "bc-0-" in msg and " tx " in msg:
                if in_win:
                    ctrl["eb"] += 1
            elif in_win and (" tx " in msg) and ("uc-1-" in msg or "bc-1-" in msg):
                mm = re.search(r"len\s+(\d+)", msg)
                if mm:
                    frame_len.append(int(mm.group(1)))
        elif "[INFO: TSCH" in msg and "association done" in msg:
            jev[nid].append((ts, "sync", 1))
        elif "[WARN: TSCH" in msg and "leaving the network" in msg:
            jev[nid].append((ts, "sync", -1))
            jev[nid].append((ts, "parent", False))
        elif "RPL" in msg and "parent switch:" in msg:
            jev[nid].append((ts, "parent", "(NULL IP addr)" not in msg.split("->")[1]))
        elif "[WARN: RPL" in msg and "found parent" in msg:
            jev[nid].append((ts, "parent", True))
        elif "[WARN: RPL" in msg and "no parent," in msg:
            jev[nid].append((ts, "parent", False))
        elif "[INFO: RPL" in msg and "sending a " in msg and WIN[0] <= ts <= T_RUN:
            if "-DIO" in msg:
                ctrl["dio"] += 1
            elif "DAO seqno" in msg:
                ctrl["dao"] += 1
            elif "sending a DIS" in msg:
                ctrl["dis"] += 1
        elif "Energest" in msg:
            if "Total time" in msg:
                cur[nid] = {"t": ts, "total": int(msg.split(":")[-1].split()[0])}
            elif "Radio Tx" in msg and nid in cur:
                cur[nid]["tx"] = int(msg.split(":")[-1].split("/")[0])
            elif "Radio Rx" in msg and nid in cur:
                c = cur.pop(nid)
                energ[nid].append((c["t"], c["total"], c["tx"], int(msg.split(":")[-1].split("/")[0])))
    return dict(tx=tx, rx=rx, first_tx=first_tx, ctrl=ctrl, energ=energ, hops=hops, frame_len=frame_len,
                ok=ok, jev=jev, first_rx_by_src=_first_rx(rx, {k: k[0] for k in rx}))


RE_TS = re.compile(r"^asn=(\d+)\s+id=(-?\d+)\s+(\S+)\s+(.*)$")
RE_GEN = re.compile(r"generate a packet, seqnum=(\d+) for=")
RE_RXA = re.compile(r"rx app packet seqnum=(\d+) from=(\d+)")


def parse_tschsim(run_dir):
    f = os.path.join(run_dir, "log.txt")
    if not os.path.exists(f) or not os.path.exists(os.path.join(run_dir, "stats.json")):
        return None
    tx, rx, first_tx = {}, {}, {}
    ctrl = defaultdict(int)
    radio, jev = defaultdict(list), defaultdict(list)
    for line in open(f, errors="replace"):
        m = RE_TS.match(line)
        if not m:
            continue
        asn, nid, topic, msg = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
        ts = asn * T_SLOT
        in_win = WIN[0] <= ts <= T_RUN
        if topic == "App":
            g = RE_GEN.search(msg)
            if g:
                tx[(nid, int(g.group(1)))] = ts
                first_tx.setdefault(nid, ts)
                continue
            g = RE_RXA.search(msg)
            if g:
                rx[(int(g.group(2)), int(g.group(1)))] = ts
        elif topic == "TSCH":
            if msg.startswith("stats: "):
                radio[nid].append((ts, json.loads(msg[7:])))
            elif "will tx an EB packet" in msg:
                if in_win:
                    ctrl["eb"] += 1
            elif msg.startswith("joined/associated at"):
                jev[nid].append((ts, "sync", 1))
        elif topic == "Node" and "leaving network" in msg:
            jev[nid].append((ts, "sync", -1))
            jev[nid].append((ts, "parent", False))
        elif topic == "RPL":
            if msg.startswith("parent switch:"):
                jev[nid].append((ts, "parent", msg.split("->")[1].strip() != "null"))
            elif in_win:
                if msg.startswith("DIO output"):
                    ctrl["dio"] += 1
                elif msg.startswith("DIS output"):
                    ctrl["dis"] += 1
                elif msg.startswith("DAO output"):
                    ctrl["dao"] += 1
    return dict(tx=tx, rx=rx, first_tx=first_tx, ctrl=ctrl, radio=radio, hops=[], jev=jev,
                first_rx_by_src=_first_rx(rx, {k: k[0] for k in rx}))


def parse(sim, d):
    return {"6tisch": parse_6tisch, "tschsim": parse_tschsim, "cooja": parse_cooja}[sim](d)


# =========================== join state =====================================
def joined_at(jev, t):
    sync, parent = False, False
    for ts, kind, v in sorted(jev, key=lambda e: e[0]):
        if ts > t:
            break
        if kind == "sync":
            sync = v > 0
        else:
            parent = bool(v)
    return sync and parent


def join_stats(sim, p, t=600.0):
    root = ROOT_ID[sim]
    if sim == "6tisch":
        # app.rx is keyed by srcIp; mote -> srcIp map is built by sixtisch_mote_firsttx()
        senders = [m for m in range(N_NODES) if m != root]
        mote_ip = p.get("_ipmap", {})
        e2e = sum(1 for m in senders if p["first_rx_by_src"].get(mote_ip.get(m), 1e18) <= t)
    else:
        senders = [n for n in range(1, N_NODES + 1) if n != root]
        e2e = sum(1 for n in senders if p["first_rx_by_src"].get(n, 1e18) <= t)
    proto = sum(1 for n in senders if joined_at(p["jev"].get(n, []), t))
    first_join = [min([ts for ts, k, v in p["jev"].get(n, []) if k == "parent" and v] or [float("nan")])
                  for n in senders]
    return {"protocol_joined": proto, "e2e_delivered_by_t": e2e, "n": len(senders),
            "protocol_frac": proto / len(senders), "e2e_frac": e2e / len(senders),
            "first_parent_mean_s": float(np.nanmean(first_join)) if not all(np.isnan(first_join)) else None}


# =========================== Layer 1 ========================================
def common_metrics(d):
    win_tx = {k: v for k, v in d["tx"].items() if WIN[0] <= v <= WIN[1]}
    got = [k for k in win_tx if k in d["rx"]]
    lat = np.array([d["rx"][k] - win_tx[k] for k in got])
    n_tx, n_rx = len(win_tx), len(got)
    win_min = (T_RUN - WIN[0]) / 60.0
    ctrl_tot = sum(d["ctrl"].values())
    return {
        "n_tx": n_tx, "n_rx": n_rx,
        "pdr": n_rx / n_tx if n_tx else float("nan"),
        "lat_s": float(lat.mean()) if n_rx else float("nan"),
        "lat_sf": float(lat.mean() / SF_S) if n_rx else float("nan"),
        "lat_p95_s": float(np.percentile(lat, 95)) if n_rx else float("nan"),
        "hops_mean": float(np.mean(d["hops"])) if d["hops"] else float("nan"),
        "eb_rate": d["ctrl"]["eb"] / N_NODES / win_min,
        "dio_rate": d["ctrl"]["dio"] / N_NODES / win_min,
        "dao_rate": d["ctrl"]["dao"] / N_NODES / win_min,
        "dis_rate": d["ctrl"]["dis"] / N_NODES / win_min,
        "ctrl_rate": ctrl_tot / N_NODES / win_min,
        "ctrl_ratio": ctrl_tot / (ctrl_tot + n_tx) if (ctrl_tot + n_tx) else float("nan"),
    }


def dc_6tisch(radio, l_data_b, first_tx_by_mote, sync_ev):
    tau = tau_table(l_data_b)
    raw, norm = [], []
    a1 = int(T_RUN / T_SLOT)
    for mote, recs in radio.items():
        if mote == 0 or mote not in first_tx_by_mote:
            continue
        t0 = max(T_WARM, first_tx_by_mote[mote])
        if t0 > T_RUN - MIN_DC_S:
            continue
        recs = sorted(recs, key=lambda r: r[0])
        a0 = int(t0 / T_SLOT)
        start = [(a, c) for a, c in recs if a >= a0][:1]
        end = [(a, c) for a, c in recs if a <= a1]
        if not start or not end or end[-1][0] <= start[0][0]:
            continue
        d = {k: end[-1][1][k] - start[0][1][k] for k in tau}
        n = sum(d.values())
        if n <= 0:
            continue
        raw.append(1.0 - d["sleep"] / n)
        n_scan = min(desync_time(sync_ev.get(mote, []), start[0][0] * T_SLOT, end[-1][0] * T_SLOT) / T_SLOT,
                     d["idle_listen"])
        on = sum(d[k] * (tau[k][0] + tau[k][1]) for k in tau) + n_scan * (T_SLOT * 1e6 - RX_WAIT)
        norm.append(on / (n * T_SLOT * 1e6))
    return (float(np.mean(raw)), float(np.mean(norm))) if norm else (float("nan"), float("nan"))


def dc_tschsim(radio, l_data_b, first_tx):
    """TSCH-Sim cumulative per-node slot counters (node.mjs:1819-1835, every 60 s). channel_scan slots are
    counted explicitly (radio on for the full slot); all other categories use the same tau_c as 6TiSCH."""
    tau = tau_table(l_data_b)
    raw, norm = [], []
    for nid, recs in radio.items():
        if nid == ROOT_ID["tschsim"] or nid not in first_tx:
            continue
        t0 = max(T_WARM, first_tx[nid])
        if t0 > T_RUN - MIN_DC_S:
            continue
        recs = sorted(recs, key=lambda r: r[0])
        start = [r for r in recs if r[0] >= t0 - 1e-6][:1]
        end = [r for r in recs if r[0] <= T_RUN + 1e-6]
        if not start or not end or end[-1][0] <= start[0][0]:
            continue
        d = {k: end[-1][1][k] - start[0][1][k] for k in end[-1][1]}
        n = (end[-1][0] - start[0][0]) / T_SLOT                 # all slots in the interval
        act = sum(d[k] for k in tau if k != "sleep") + d.get("channel_scan", 0)
        raw.append(act / n)
        on = sum(d[k] * (tau[k][0] + tau[k][1]) for k in tau if k != "sleep")
        on += d.get("channel_scan", 0) * T_SLOT * 1e6
        norm.append(on / (n * T_SLOT * 1e6))
    return (float(np.mean(raw)), float(np.mean(norm))) if norm else (float("nan"), float("nan"))


def dc_cooja(energ, first_tx):
    vals = []
    for nid, recs in energ.items():
        if nid == 1 or nid not in first_tx:
            continue
        t0 = max(T_WARM, first_tx[nid])
        if t0 > T_RUN - MIN_DC_S:
            continue
        sel = [r for r in recs if r[0] - 60.0 >= t0 - 1e-6 and r[0] <= T_RUN + 1]
        tot = sum(r[1] for r in sel)
        if tot:
            vals.append(sum(r[2] + r[3] for r in sel) / tot)
    return float(np.mean(vals)) if vals else float("nan")


def sixtisch_mote_firsttx(p, run_dir):
    """6TiSCH app.tx is keyed by srcIp; recover mote ids from the .dat (app.tx carries _mote_id)."""
    ip_of, ft = {}, {}
    dat = glob.glob(os.path.join(run_dir, "simData", "*", "exec_numMotes_12.dat"))[0]
    for line in open(dat):
        if '"app.tx"' not in line:
            continue
        j = json.loads(line)
        ip_of.setdefault(j["_mote_id"], j["packet"]["net"]["srcIp"])
    p["_ipmap"] = ip_of
    for m, ip in ip_of.items():
        ft[m] = min([t for (s, _), t in p["tx"].items() if s == ip] or [float("nan")])
    return ft


# =========================== Layer 2 + 3 ====================================
TRANSFORM = {"pdr": (logit, expit), "lat_s": (np.log, np.exp), "dc": (logit, expit),
             "ctrl_rate": (np.log, np.exp)}


def val(r, m):
    return (r["n_rx"] + 0.5) / (r["n_tx"] + 1.0) if m == "pdr" else r[m]


def ols(x, y):
    X = np.column_stack([np.ones_like(x), x])
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    res = y - X @ beta
    dof = len(y) - 2
    s2 = float(res @ res / dof)
    return beta, XtX_inv, s2, dof


def calibrate(rows, metric, src):
    """Model (transformed space g): z_c,j = zbar_src(rho_j) + beta0 + beta1*rho_j + eps_j  (OLS on per-run
    Cooja points, 3 regimes -> 1 lack-of-fit dof). Evaluations:
      raw  : zbar_src(rho) used directly as predictor of each Cooja run
      loso : leave-one-Cooja-run-out (in-regime, interpolation in rho)
      loro : leave-one-regime-out (all 10 runs of a regime held out: transfer; mid = interp., ends = extrap.)
    95% PI: t_dof * sqrt(s2 (1 + x0'(X'X)^-1 x0) + s_src^2/K_src)."""
    g, ginv = TRANSFORM[metric]
    sims = ("cooja",) if src == "baseline" else (src, "cooja")
    Z = {(s, rg): np.array([g(val(r, metric)) for r in rows if r["sim"] == s and r["regime"] == rg
                            and not np.isnan(r[metric])]) for s in sims for rg in REGIMES}
    if any(len(Z[(s, rg)]) < 3 for s in sims for rg in REGIMES):
        return None
    if src == "baseline":
        # simulator-free reference: z_c = beta0 + beta1*rho (Cooja-only regression on the load indicator)
        Z.update({("baseline", rg): np.zeros(10) for rg in REGIMES})
    zs = {rg: Z[(src, rg)].mean() for rg in REGIMES}
    vs = {rg: Z[(src, rg)].var(ddof=1) / len(Z[(src, rg)]) for rg in REGIMES}
    pts = [(rg, RHO[rg], zc) for rg in REGIMES for zc in Z[("cooja", rg)]]

    def fit(train):
        x = np.array([p[1] for p in train]); y = np.array([p[2] - zs[p[0]] for p in train])
        return ols(x, y)

    def predict(model, rg):
        beta, XtX_inv, s2, dof = model
        x0 = np.array([1.0, RHO[rg]])
        z = zs[rg] + beta @ x0
        h = stats.t.ppf(0.975, dof) * math.sqrt(s2 * (1 + x0 @ XtX_inv @ x0) + vs[rg])
        return z, z - h, z + h

    out = {"per_regime": {rg: {"src_mean": float(np.mean(ginv(Z[(src, rg)]))),
                               "cooja_mean": float(np.mean(ginv(Z[("cooja", rg)]))), "loso": []}
                          for rg in REGIMES}, "errors": {}}
    err = {e: [] for e in ("raw", "loso", "loro")}
    cov = {e: [] for e in ("loso", "loro")}
    width = {e: [] for e in ("loso", "loro")}
    err_rg = {e: defaultdict(list) for e in ("raw", "loso", "loro")}
    for i, (rg, _, zc) in enumerate(pts):
        y = float(ginv(zc))
        e = float(ginv(zs[rg])) - y if src != "baseline" else float("nan")
        err["raw"].append(e); err_rg["raw"][rg].append(e)
        z, lo, hi = predict(fit(pts[:i] + pts[i + 1:]), rg)
        e = float(ginv(z)) - y
        err["loso"].append(e); err_rg["loso"][rg].append(e)
        cov["loso"].append(ginv(lo) <= y <= ginv(hi)); width["loso"].append(float(ginv(hi) - ginv(lo)))
        out["per_regime"][rg]["loso"].append((float(ginv(z)), float(ginv(lo)), float(ginv(hi))))
    for rg in REGIMES:
        z, lo, hi = predict(fit([p for p in pts if p[0] != rg]), rg)
        out["per_regime"][rg]["loro"] = (float(ginv(z)), float(ginv(lo)), float(ginv(hi)))
        for zc in Z[("cooja", rg)]:
            y = float(ginv(zc))
            e = float(ginv(z)) - y
            err["loro"].append(e); err_rg["loro"][rg].append(e)
            cov["loro"].append(ginv(lo) <= y <= ginv(hi)); width["loro"].append(float(ginv(hi) - ginv(lo)))
        L = out["per_regime"][rg]["loso"]
        out["per_regime"][rg]["loso_mean"] = tuple(float(np.mean([p[k] for p in L])) for k in range(3))
    for e, v in err.items():
        v = np.array(v)
        out["errors"][e] = {"MAE": float(np.mean(np.abs(v))), "RMSE": float(np.sqrt(np.mean(v ** 2))),
                            "n": int(len(v)),
                            "MAE_by_regime": {rg: float(np.mean(np.abs(err_rg[e][rg]))) for rg in REGIMES}}
    for e in cov:
        out["errors"][e]["coverage95"] = float(np.mean(cov[e]))
        out["errors"][e]["pi_width_mean"] = float(np.mean(width[e]))
    # full-data fit, parameter CIs and lack-of-fit F test (3 regimes, linear in rho)
    beta, XtX_inv, s2, dof = fit(pts)
    tq = stats.t.ppf(0.975, dof)
    se = np.sqrt(np.diag(XtX_inv) * s2)
    resid_pure = sum(((Z[("cooja", rg)] - Z[("cooja", rg)].mean()) ** 2).sum() for rg in REGIMES)
    n, c = len(pts), len(REGIMES)
    sse = s2 * dof
    ss_lof = max(sse - resid_pure, 0.0)
    F = (ss_lof / (c - 2)) / (resid_pure / (n - c)) if resid_pure > 0 else float("inf")
    out["fit"] = {"beta0": float(beta[0]), "beta0_ci": [float(beta[0] - tq * se[0]), float(beta[0] + tq * se[0])],
                  "beta1": float(beta[1]), "beta1_ci": [float(beta[1] - tq * se[1]), float(beta[1] + tq * se[1])],
                  "s_resid": math.sqrt(s2), "dof": dof,
                  "lof_F": float(F), "lof_p": float(stats.f.sf(F, c - 2, n - c))}
    return out


# =========================== figures ========================================
PANELS = [("pdr", "PDR [%] (uçtan uca)", 100.0), ("lat_s", "Uçtan uca gecikme [s]", 1.0),
          ("dc", "Radyo görev döngüsü [%] (normalize)", 100.0), ("ctrl_rate", "Kontrol yükü [çerçeve/düğüm/dk]", 1.0)]


def fig3(rows, cal, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(1, 4, figsize=(15.5, 4.3))
    off = {"6tisch_raw": -0.30, "6tisch_cal": -0.16, "tschsim_raw": -0.02, "tschsim_cal": 0.12, "cooja": 0.28}
    for ax, (m, title, sc) in zip(axes, PANELS):
        style_axes(ax)
        for i, rg in enumerate(REGIMES):
            for s in SOURCES:
                y = [r[m] * sc for r in rows if r["sim"] == s and r["regime"] == rg and not np.isnan(r[m])]
                if len(y) >= 2:
                    mu, _, lo, hi, _ = ci_t(y)
                    ax.errorbar(i + off[s + "_raw"], mu, yerr=[[mu - lo], [hi - mu]], fmt="o", ms=7,
                                mfc="white", mec=COL[s], mew=1.8, color=COL[s], elinewidth=1.6, capsize=0)
                c = cal[m].get(s)
                if c:
                    p, lo, hi = [v * sc for v in c["per_regime"][rg]["loso_mean"]]
                    x = i + off[s + "_cal"]
                    ax.add_patch(plt.Rectangle((x - 0.045, lo), 0.09, hi - lo, color=COL[s], alpha=0.20, lw=0))
                    ax.plot([x], [p], "D", ms=7, color=COL[s], mec="white", mew=1.2, zorder=4)
            yc = [r[m] * sc for r in rows if r["sim"] == "cooja" and r["regime"] == rg and not np.isnan(r[m])]
            if yc:
                jit = np.linspace(-0.03, 0.03, len(yc))
                ax.scatter(i + off["cooja"] + jit, yc, s=12, color=COL["cooja"], alpha=0.55, lw=0, zorder=3)
                ax.plot([i + off["cooja"] - 0.06, i + off["cooja"] + 0.06], [np.mean(yc)] * 2,
                        color=COL["cooja"], lw=2.4, solid_capstyle="round", zorder=4)
        ax.set_xticks(range(len(REGIMES)))
        ax.set_xticklabels(["%s\nT=%g s, ρ=%.2f" % (rg, T_APP[rg], RHO[rg]) for rg in REGIMES], fontsize=7.5,
                           color=INK)
        ax.set_xlim(-0.55, len(REGIMES) - 0.45)
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    handles = [Line2D([], [], marker="o", ls="none", mfc="white", mec=COL["6tisch"], mew=1.8, ms=7,
                      label="Ham 6TiSCH (ort. ± %95 GA)"),
               Line2D([], [], marker="D", ls="none", color=COL["6tisch"], mec="white", ms=7,
                      label="Kalibre 6TiSCH→Cooja (LOSO), bant = %95 PI"),
               Line2D([], [], marker="o", ls="none", mfc="white", mec=COL["tschsim"], mew=1.8, ms=7,
                      label="Ham TSCH-Sim (ort. ± %95 GA)"),
               Line2D([], [], marker="D", ls="none", color=COL["tschsim"], mec="white", ms=7,
                      label="Kalibre TSCH-Sim→Cooja (LOSO), bant = %95 PI"),
               Line2D([], [], marker="o", ls="-", color=COL["cooja"], ms=4, lw=2.4,
                      label="Cooja — high-fidelity reference (seed'ler + ort.)")]
    fig.legend(handles=handles, loc="upper center", ncol=3, fontsize=8, frameon=False,
               bbox_to_anchor=(0.5, 1.06), labelcolor=INK)
    fig.text(0.01, -0.03, "Pencere: 10–30 dk kararlı durum · K = 10 seed/simülatör/rejim · slotframe 11 · 4 kanal · "
             "Kalibrasyon: z_c = z̄_src(ρ) + β₀ + β₁ρ (OLS, logit/log uzayı) · docs/mathematical_models.md §5",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.90))
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig4(cal, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    fig, axes = plt.subplots(2, 4, figsize=(15.5, 6.6), gridspec_kw={"hspace": 0.55, "wspace": 0.28})
    stages = [("raw", "Ham"), ("loso", "Kalibre\nLOSO"), ("loro", "Kalibre\nLORO")]
    w = 0.26
    BARS = SOURCES + ["baseline"]
    for k, (m, title, sc) in enumerate(PANELS):
        ax = axes[0, k]
        style_axes(ax)
        x = np.arange(len(stages))
        for j, s in enumerate(BARS):
            c = cal[m].get(s)
            if not c:
                continue
            v = [c["errors"][e]["MAE"] * sc for e, _ in stages]
            xs = x + (j - 1) * (w + 0.02)
            ax.bar(xs, v, w, color=COL[s], edgecolor="white", linewidth=1.5)
            for xx, vv in zip(xs, v):
                if not np.isnan(vv):
                    ax.text(xx, vv, ("%.2g" % vv), ha="center", va="bottom", fontsize=6.2, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels([s[1] for s in stages], fontsize=8, color=INK)
        ax.set_title("%s\nMAE (Cooja koşularına karşı)" % title, fontsize=9, color=INK, loc="left")
        ax = axes[1, k]
        style_axes(ax)
        x = np.arange(2)
        for j, s in enumerate(BARS):
            c = cal[m].get(s)
            if not c:
                continue
            v = [c["errors"][e]["pi_width_mean"] * sc for e in ("loso", "loro")]
            cv = [c["errors"][e]["coverage95"] for e in ("loso", "loro")]
            xs = x + (j - 1) * (w + 0.02)
            ax.bar(xs, v, w, color=COL[s], edgecolor="white", linewidth=1.5)
            for xx, vv, cc in zip(xs, v, cv):
                ax.text(xx, vv, "%.2g\n%d%%" % (vv, round(100 * cc)), ha="center", va="bottom",
                        fontsize=6.0, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels(["LOSO", "LORO"], fontsize=8, color=INK)
        ax.set_title("%95 PI ort. genişliği (etiket: kapsama)", fontsize=9, color=INK, loc="left")
        if m == "ctrl_rate":                      # raw 6TiSCH error is ~100x the others
            axes[0, k].set_yscale("log")
            axes[0, k].set_ylim(0.1, axes[0, k].get_ylim()[1] * 3)
            axes[0, k].set_title("%s\nMAE (log ölçek)" % title, fontsize=9, color=INK, loc="left")
        else:
            axes[0, k].set_ylim(0, axes[0, k].get_ylim()[1] * 1.22)
        axes[1, k].set_ylim(0, axes[1, k].get_ylim()[1] * 1.22)
    fig.legend(handles=[Patch(color=COL["6tisch"], label="6TiSCH → Cooja"),
                        Patch(color=COL["tschsim"], label="TSCH-Sim → Cooja"),
                        Patch(color=COL["baseline"], label="Simülatörsüz taban (Cooja ~ ρ; ham yok)")],
               loc="upper center", ncol=3, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.01, 0.0, "Birimler: PDR yüzde puanı, gecikme s, görev döngüsü %, kontrol çerçeve/düğüm/dk. "
             "LOSO: bir Cooja koşusu dışarıda; LORO: bir rejimin 10 koşusu dışarıda (transfer). "
             "Cooja = high-fidelity reference simulator.", fontsize=7, color=INK2)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =========================== drivers ========================================
def smoke():
    set_run_length(900.0)
    base = os.path.join(EXP, "smoke_test")
    res = {}
    for sim in SIMS:
        for rg in REGIMES:
            d = os.path.join(base, sim, rg)
            p = parse(sim, d)
            if p is None:
                res["%s/%s" % (sim, rg)] = None
                continue
            if sim == "6tisch":
                sixtisch_mote_firsttx(p, d)
            js = join_stats(sim, p, 600.0)
            cm = common_metrics(p)
            js.update({"pdr_10_15min": cm["pdr"], "lat_s_10_15min": cm["lat_s"], "n_tx": cm["n_tx"]})
            res["%s/%s" % (sim, rg)] = js
    os.makedirs(OUT, exist_ok=True)
    json.dump({"t_check_s": 600, "seed": SC["smoke_seed"], "run_s": 900,
               "definition": {"protocol": "TSCH synchronized AND RPL preferred parent != null at t",
                              "e2e": "root received >= 1 app packet from the node by t"},
               "results": res}, open(os.path.join(OUT, "smoke_join.json"), "w"), indent=1)
    print("| Simülatör | Rejim | Protokol katılımı @600 s | Uçtan uca (≥1 paket kökte) @600 s | Ort. ilk ebeveyn [s] | PDR 10–15 dk |")
    print("|---|---|---|---|---|---|")
    for k, v in res.items():
        if v is None:
            print("| %s | — | — | — | — | — |" % k)
            continue
        s, rg = k.split("/")
        print("| %s | %s | %d/%d (%.0f%%) | %d/%d (%.0f%%) | %s | %.3f |" % (
            LABEL[s], rg, v["protocol_joined"], v["n"], 100 * v["protocol_frac"], v["e2e_delivered_by_t"],
            v["n"], 100 * v["e2e_frac"], ("%.1f" % v["first_parent_mean_s"]) if v["first_parent_mean_s"] else "—",
            v["pdr_10_15min"]))


def full():
    set_run_length(SC["duration_s"])
    runs = os.path.join(EXP, "runs")
    os.makedirs(OUT, exist_ok=True)
    parsed, problems = {}, []
    for sim in SIMS:
        for rg in REGIMES:
            for d in sorted(glob.glob(os.path.join(runs, sim, rg, "seed_*"))):
                p = parse(sim, d)
                if p is None or (sim == "cooja" and not p["ok"]):
                    problems.append((sim, rg, d))
                    continue
                parsed[(sim, rg, d)] = p
    lens = [x for (s, _, _), p in parsed.items() if s == "cooja" for x in p["frame_len"]]
    l_data = float(np.mean(lens)) if lens else 40.0
    rows = []
    for (sim, rg, d), p in parsed.items():
        r = {"sim": sim, "regime": rg, "seed": int(d.rsplit("_", 1)[1])}
        r.update(common_metrics(p))
        if sim == "6tisch":
            ft = sixtisch_mote_firsttx(p, d)
            r["dc_raw"], r["dc"] = dc_6tisch(p["radio"], l_data, ft, p["sync_ev"])
            n_des = sum(1 for m, ev in p["sync_ev"].items() if m != 0 for t, e in ev if e == -1 and WIN[0] <= t <= T_RUN)
        elif sim == "tschsim":
            r["dc_raw"], r["dc"] = dc_tschsim(p["radio"], l_data, p["first_tx"])
            n_des = sum(1 for n, ev in p["jev"].items() for t, k, v in ev if k == "sync" and v < 0 and WIN[0] <= t <= T_RUN)
        else:
            r["dc"] = r["dc_raw"] = dc_cooja(p["energ"], p["first_tx"])
            n_des = sum(1 for n, ev in p["jev"].items() for t, k, v in ev if k == "sync" and v < 0 and WIN[0] <= t <= T_RUN)
        r["desync_per_node_h"] = n_des / (N_NODES - 1) / ((T_RUN - WIN[0]) / 3600.0)
        js = join_stats(sim, p, T_WARM)
        r["join_frac_10min"] = js["protocol_frac"]
        rows.append(r)
    rows.sort(key=lambda r: (SIMS.index(r["sim"]), REGIMES.index(r["regime"]), r["seed"]))
    keys = ["sim", "regime", "seed", "n_tx", "n_rx", "pdr", "lat_s", "lat_sf", "lat_p95_s", "hops_mean",
            "join_frac_10min", "dc_raw", "dc", "eb_rate", "dio_rate", "dao_rate", "dis_rate", "ctrl_rate",
            "ctrl_ratio", "desync_per_node_h"]
    with open(os.path.join(OUT, "per_run.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    metrics = keys[5:]
    summary = {"constants": {"window_s": WIN, "warmup_s": T_WARM, "rho": RHO, "T_app_s": T_APP,
                             "l_data_mac_B": l_data, "tau_us": tau_table(l_data)},
               "problems": problems, "dist": {}, "gaps": {}, "calibration": {}}
    for m in metrics:
        for rg in REGIMES:
            b = np.array([r[m] for r in rows if r["sim"] == "cooja" and r["regime"] == rg], float)
            b = b[~np.isnan(b)]
            for s in SIMS:
                mu, sd, lo, hi, n = ci_t([r[m] for r in rows if r["sim"] == s and r["regime"] == rg])
                summary["dist"].setdefault(m, {}).setdefault(rg, {})[s] = dict(mean=mu, sd=sd, lo=lo, hi=hi, n=n)
                if s == "cooja":
                    continue
                a = np.array([r[m] for r in rows if r["sim"] == s and r["regime"] == rg], float)
                a = a[~np.isnan(a)]
                if len(a) >= 2 and len(b) >= 2 and (a.std() > 0 or b.std() > 0):
                    dl, lo, hi, nu = welch(a, b)
                    blo, bhi = boot_diff(a, b)
                    bm = b.mean()
                    summary["gaps"].setdefault(m, {}).setdefault(rg, {})[s] = dict(
                        delta=dl, welch_lo=lo, welch_hi=hi, boot_lo=blo, boot_hi=bhi,
                        rel=100 * dl / bm if bm else float("nan"),
                        p_welch=float(stats.ttest_ind(a, b, equal_var=False).pvalue))
    for m in TRANSFORM:
        summary["calibration"][m] = {s: calibrate(rows, m, s) for s in SOURCES + ["baseline"]}
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=float)
    write_tables(summary, rows)
    fig3(rows, summary["calibration"], os.path.join(FIG, "fig3_3sim_raw_vs_calibrated.png"))
    fig4(summary["calibration"], os.path.join(FIG, "fig4_error_reduction_3sim.png"))
    n = defaultdict(int)
    for r in rows:
        n[(r["sim"], r["regime"])] += 1
    print("runs parsed:", dict(n), "problems:", problems, "l_data_mac_B=%.1f" % l_data)


NAMES = {"pdr": "PDR", "lat_s": "Gecikme [s]", "lat_sf": "Gecikme [slotframe]", "lat_p95_s": "Gecikme p95 [s]",
         "hops_mean": "Ort. hop (alınan)", "join_frac_10min": "10. dk katılım oranı",
         "dc_raw": "Görev döngüsü — ham", "dc": "Görev döngüsü — normalize", "eb_rate": "EB [/düğüm/dk]",
         "dio_rate": "DIO [/düğüm/dk]", "dao_rate": "DAO [/düğüm/dk]", "dis_rate": "DIS [/düğüm/dk]",
         "ctrl_rate": "Kontrol toplam [/düğüm/dk]", "ctrl_ratio": "Kontrol oranı O",
         "desync_per_node_h": "Desync [/düğüm/saat]"}
PCT = {"pdr", "dc_raw", "dc", "join_frac_10min", "ctrl_ratio"}


def fmt(v, m):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    return ("%.2f%%" % (100 * v)) if m in PCT else ("%.3f" % v)


def write_tables(S, rows):
    L = ["### Tablo A — 10-seed dağılımları (ortalama ± sd) ve Cooja'ya göre fark (Welch %95 GA)\n",
         "| Metrik | Rejim | 6TiSCH | TSCH-Sim | Cooja (reference) | Δ 6TiSCH−Cooja [%95 GA] | Δ TSCH-Sim−Cooja [%95 GA] |",
         "|---|---|---|---|---|---|---|"]
    for m in S["dist"]:
        for rg in REGIMES:
            dd = S["dist"][m][rg]
            cells = ["%s ± %s" % (fmt(dd[s]["mean"], m), fmt(dd[s]["sd"], m)) for s in SIMS]
            gaps = []
            for s in SOURCES:
                g = S["gaps"].get(m, {}).get(rg, {}).get(s)
                gaps.append("%s [%s, %s]" % (fmt(g["delta"], m), fmt(g["welch_lo"], m), fmt(g["welch_hi"], m))
                            if g else "—")
            L.append("| %s | %s | %s | %s |" % (NAMES[m], rg, " | ".join(cells), " | ".join(gaps)))
    L += ["\n### Tablo B — Ana dönüşüm tablosu: ham vs kalibre hata, %95 PI genişliği ve kapsaması (hedef: 30 Cooja koşusu)\n",
          "| Metrik | Kaynak → Cooja | Ham MAE / RMSE | LOSO MAE / RMSE | LOSO PI genişliği · kapsama | LORO MAE / RMSE | LORO PI genişliği · kapsama |",
          "|---|---|---|---|---|---|---|"]
    for m in TRANSFORM:
        for s in SOURCES + ["baseline"]:
            c = S["calibration"][m][s]
            if not c:
                continue
            e = c["errors"]
            L.append("| %s | %s | %s / %s | %s / %s | %s · %.0f%% | %s / %s | %s · %.0f%% |" % (
                NAMES[m], LABEL[s], fmt(e["raw"]["MAE"], m), fmt(e["raw"]["RMSE"], m),
                fmt(e["loso"]["MAE"], m), fmt(e["loso"]["RMSE"], m), fmt(e["loso"]["pi_width_mean"], m),
                100 * e["loso"]["coverage95"], fmt(e["loro"]["MAE"], m), fmt(e["loro"]["RMSE"], m),
                fmt(e["loro"]["pi_width_mean"], m), 100 * e["loro"]["coverage95"]))
    L += ["\n### Tablo C — Rejimler arası transfer (LORO) MAE, rejime göre (orta = interpolasyon, uçlar = ekstrapolasyon)\n",
          "| Metrik | Kaynak | " + " | ".join("LORO MAE %s" % rg for rg in REGIMES) + " | " +
          " | ".join("Ham MAE %s" % rg for rg in REGIMES) + " |",
          "|---|---|" + "---|" * (2 * len(REGIMES))]
    for m in TRANSFORM:
        for s in SOURCES + ["baseline"]:
            c = S["calibration"][m][s]
            if c:
                L.append("| %s | %s | %s | %s |" % (
                    NAMES[m], LABEL[s], " | ".join(fmt(c["errors"]["loro"]["MAE_by_regime"][rg], m) for rg in REGIMES),
                    " | ".join(fmt(c["errors"]["raw"]["MAE_by_regime"][rg], m) for rg in REGIMES)))
    L += ["\n### Tablo D — Kalibrasyon modeli (tüm veri, dönüştürülmüş uzay): β₀, β₁ [%95 GA] ve uyum eksikliği testi\n",
          "| Metrik | Kaynak | β₀ [%95 GA] | β₁ [%95 GA] | s_resid | Lack-of-fit F (p) |", "|---|---|---|---|---|---|"]
    for m in TRANSFORM:
        for s in SOURCES:
            c = S["calibration"][m][s]
            if c:
                f = c["fit"]
                L.append("| %s | %s | %.3f [%.3f, %.3f] | %.3f [%.3f, %.3f] | %.3f | %.2f (%.2g) |" % (
                    NAMES[m], LABEL[s], f["beta0"], *f["beta0_ci"], f["beta1"], *f["beta1_ci"], f["s_resid"],
                    f["lof_F"], f["lof_p"]))
    L += ["\n### Tablo E — Kalibre tahmin (LOSO ort.) ve %95 PI, rejim başına\n",
          "| Metrik | Rejim | Ham 6TiSCH | Kalibre 6TiSCH [PI] | Ham TSCH-Sim | Kalibre TSCH-Sim [PI] | Cooja ort. |",
          "|---|---|---|---|---|---|---|"]
    for m in TRANSFORM:
        for rg in REGIMES:
            cells = []
            for s in SOURCES:
                c = S["calibration"][m][s]
                if c:
                    pr = c["per_regime"][rg]
                    cells += [fmt(pr["src_mean"], m), "%s [%s, %s]" % tuple(fmt(v, m) for v in pr["loso_mean"])]
                else:
                    cells += ["—", "—"]
            yc = S["dist"][m][rg]["cooja"]["mean"]
            L.append("| %s | %s | %s | %s |" % (NAMES[m], rg, " | ".join(cells), fmt(yc, m)))
    open(os.path.join(OUT, "tables.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    smoke() if "--smoke" in sys.argv else full()
