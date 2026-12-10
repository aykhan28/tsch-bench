#!/usr/bin/env python3
"""PoC v3 analysis: node-level multivariate grey-box transfer (6TiSCH / TSCH-Sim -> Cooja high-fidelity
reference simulator), simulator-free baseline, heteroskedastic UQ.

  python3 scripts/analyze_poc_v3.py --sweep     1-seed load sweep (PDR spread + join at 600 s)
  python3 scripts/analyze_poc_v3.py             full analysis on experiments/pilot_v3_3sim/runs

Design (fixed BEFORE looking at the full-matrix results; docs/mathematical_models.md §6):
  unit of learning   : (regime r, node i) -- nodes have identical coordinates in all simulators
  target             : g(y_cooja[r, i, seed])   g = logit (PDR, DC) / log (latency, control)
  baseline features  : rho_r, d_i (topological depth), rho_r*d_i                     (a priori only)
  grey-box features  : baseline + source node metric g(ybar_src[r,i]), across-seed sd of it,
                       source observed hop h_src[r,i], source unicast retx ratio retx_src[r,i],
                       source cell occupancy rho_eff_src[r]
  model              : Ridge (standardized features), lambda by inner grouped CV (no outer leakage)
  network prediction : mean over nodes of g^-1(node predictions)  vs  Cooja node-averaged metric per run
  LOSO / LORO        : one Cooja run out (40 folds) / one regime out (4 folds; source runs of that regime used)
  UQ                 : residuals of an INNER cross-validation (inner LOSO resp. inner LORO) at network level
                       homoskedastic  y_hat +/- t * s
                       heteroskedastic y_hat +/- t * s * exp(a + b*c(x)) / norm, c = congestion indicator
                       (grey-box: source rho_eff; baseline: rho), fitted on log|inner residual|
  significance       : paired per-run |error| differences, Wilcoxon signed-rank + stratified bootstrap CI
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
from analyze_poc import tau_table, desync_time, style_axes, RX_WAIT, logit, expit  # noqa: E402

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXP = os.path.join(WS, "experiments", os.environ.get("V3_EXP", "pilot_v3_3sim"))
SC = json.load(open(os.path.join(EXP, "scenario_v3.json")))
OUT = os.path.join(EXP, "analysis")
FIG = os.path.join(WS, "docs", "figures")
T_SLOT, L_SF = SC["slot_s"], SC["slotframe"]
N = SC["nodes"]
NODES = list(range(2, N + 1))                     # common ids (Cooja / TSCH-Sim); 6TiSCH mote = id - 1
DEPTH = {int(k): v for k, v in SC["node_depth"].items()}
T_WARM = float(SC["warmup_s"])
T_RUN = float(SC["duration_s"])
WIN = (T_WARM, T_RUN - 30.0)
MIN_DC_S = 300.0
SIMS = ["6tisch", "tschsim", "cooja"]
SOURCES = ["6tisch", "tschsim"]
LABEL = {"6tisch": "6TiSCH", "tschsim": "TSCH-Sim", "cooja": "Cooja (reference)",
         "baseline": "Simülatörsüz taban"}
COL = {"cooja": "#257de0", "6tisch": "#f47230", "tschsim": "#6a4ce2", "baseline": "#9a9a9a"}
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e6e6e6"
METRICS = ["pdr", "lat_s", "dc", "ctrl_rate"]
TRANSFORM = {"pdr": (logit, expit), "dc": (logit, expit), "lat_s": (np.log, np.exp), "ctrl_rate": (np.log, np.exp)}
L_DATA_B = 55.7     # mean Cooja data-plane MAC length (v2 analysis); refined from v3 Cooja logs at runtime


def set_run(t_run):
    global T_RUN, WIN
    T_RUN = float(t_run)
    WIN = (T_WARM, T_RUN - 30.0)


# =========================== parsing (node level) ===========================
def _blank():
    return dict(tx={}, rx={}, hops=defaultdict(list), ctrl=defaultdict(lambda: defaultdict(int)),
                uc_tx=defaultdict(int), uc_ack=defaultdict(int), radio=defaultdict(list), jev=defaultdict(list),
                sync_ev=defaultdict(list), drops=defaultdict(int), frame_len=[], parent_ev=defaultdict(list))


def parse_6tisch(d):
    dats = glob.glob(os.path.join(d, "simData", "*", "exec_numMotes_%d.dat" % N))
    if not dats:
        return None
    p = _blank()
    ctype = {"tsch.eb.tx": "eb", "rpl.dio.tx": "dio", "rpl.dao.tx": "dao", "rpl.dis.tx": "dis"}
    ip2id = {}
    pending_rx = []
    for line in open(dats[0]):
        j = json.loads(line)
        t = j["_type"]
        ts = (j.get("_asn") or 0) * T_SLOT
        m = j.get("_mote_id")
        nid = None if m is None else m + 1
        if t == "app.tx":
            pk = j["packet"]
            ip2id[pk["net"]["srcIp"]] = nid
            p["tx"][(nid, pk["app"]["appcounter"])] = ts
        elif t == "app.rx":
            pk = j["packet"]
            pending_rx.append((pk["net"]["srcIp"], pk["app"]["appcounter"], ts, pk["net"].get("hop_limit"),
                               pk["app"]["timestamp"] * T_SLOT))
        elif t in ctype:
            if WIN[0] <= ts <= T_RUN:
                p["ctrl"][nid][ctype[t]] += 1
        elif t == "tsch.txdone":
            if j["packet"]["mac"]["dstMac"] != "FF-FF" and WIN[0] <= ts <= T_RUN:
                p["uc_tx"][nid] += 1
                p["uc_ack"][nid] += bool(j.get("isACKed"))
        elif t == "radio.stats":
            p["radio"][nid].append((ts, {k: j[k] for k in ("idle_listen", "tx_data_rx_ack", "tx_data",
                                                           "rx_data_tx_ack", "rx_data", "sleep")}))
        elif t in ("tsch.synced", "tsch.desynced"):
            e = 1 if t == "tsch.synced" else -1
            p["sync_ev"][nid].append((ts, e))
            p["jev"][nid].append((ts, "sync", e))
            if e < 0:
                p["jev"][nid].append((ts, "parent", False))
        elif t == "rpl.churn":
            p["jev"][nid].append((ts, "parent", j.get("preferredParent") is not None))
        elif t == "packet_dropped" and WIN[0] <= ts <= T_RUN:
            p["drops"][j.get("reason", "?")] += 1
    for ip, seq, ts, hl, tgen in pending_rx:
        nid = ip2id.get(ip)
        if nid is None:
            continue
        p["rx"][(nid, seq)] = ts
        if hl is not None and WIN[0] <= tgen <= WIN[1]:
            p["hops"][nid].append(64 - hl + 1)
    return p


RE_COOJA = re.compile(r"^(\d+) ID:(\d+) (.*)$")


def parse_cooja(d):
    f = os.path.join(d, "COOJA.testlog")
    if not os.path.exists(f):
        return None
    p = _blank()
    p["energ"], cur, ok = defaultdict(list), {}, False
    for line in open(f, errors="replace"):
        if line.startswith("TEST OK"):
            ok = True
        m = RE_COOJA.match(line)
        if not m:
            continue
        ts, nid, msg = int(m.group(1)) * 1e-6, int(m.group(2)), m.group(3)
        in_win = WIN[0] <= ts <= T_RUN
        if "] TX " in msg:
            s, q = msg.split("] TX ")[1].split()[:2]
            p["tx"][(int(s), int(q))] = ts
        elif "] RX " in msg:
            s, q, h = msg.split("] RX ")[1].split()[:3]
            k = (int(s), int(q))
            p["rx"][k] = ts
            if k in p["tx"] and WIN[0] <= p["tx"][k] <= WIN[1]:
                p["hops"][int(s)].append(int(h))
        elif "TSCH-LOG" in msg:
            if "bc-0-" in msg and " tx " in msg:
                if in_win:
                    p["ctrl"][nid]["eb"] += 1
            elif in_win and " tx " in msg and ("uc-1-" in msg or "bc-1-" in msg):
                mm = re.search(r"len\s+(\d+)", msg)
                if mm:
                    p["frame_len"].append(int(mm.group(1)))
        elif "[INFO: TSCH" in msg and "association done" in msg:
            p["jev"][nid].append((ts, "sync", 1))
        elif "[WARN: TSCH" in msg and "leaving the network" in msg:
            p["jev"][nid] += [(ts, "sync", -1), (ts, "parent", False)]
        elif "RPL" in msg and "parent switch:" in msg:
            p["jev"][nid].append((ts, "parent", "(NULL IP addr)" not in msg.split("->")[1]))
        elif "[WARN: RPL" in msg and "found parent" in msg:
            p["jev"][nid].append((ts, "parent", True))
        elif "[WARN: RPL" in msg and "no parent," in msg:
            p["jev"][nid].append((ts, "parent", False))
        elif "[INFO: RPL" in msg and "sending a " in msg and in_win:
            if "-DIO" in msg:
                p["ctrl"][nid]["dio"] += 1
            elif "DAO seqno" in msg:
                p["ctrl"][nid]["dao"] += 1
            elif "sending a DIS" in msg:
                p["ctrl"][nid]["dis"] += 1
        elif "Energest" in msg:
            if "Total time" in msg:
                cur[nid] = {"t": ts, "total": int(msg.split(":")[-1].split()[0])}
            elif "Radio Tx" in msg and nid in cur:
                cur[nid]["tx"] = int(msg.split(":")[-1].split("/")[0])
            elif "Radio Rx" in msg and nid in cur:
                c = cur.pop(nid)
                p["energ"][nid].append((c["t"], c["total"], c["tx"], int(msg.split(":")[-1].split("/")[0])))
    p["ok"] = ok
    return p


RE_TS = re.compile(r"^asn=(\d+)\s+id=(-?\d+)\s+(\S+)\s+(.*)$")
RE_GEN = re.compile(r"generate a packet, seqnum=(\d+) for=")
RE_RXA = re.compile(r"rx app packet seqnum=(\d+) from=(\d+)")
RE_TXD = re.compile(r"tx done to=(\d+) numtx=\d+ acked=(true|false)")


def parse_tschsim(d):
    f = os.path.join(d, "log.txt")
    if not os.path.exists(f) or not os.path.exists(os.path.join(d, "stats.json")):
        return None
    p = _blank()
    for line in open(f, errors="replace"):
        m = RE_TS.match(line)
        if not m:
            continue
        ts, nid, topic, msg = int(m.group(1)) * T_SLOT, int(m.group(2)), m.group(3), m.group(4)
        in_win = WIN[0] <= ts <= T_RUN
        if topic == "App":
            g = RE_GEN.search(msg)
            if g:
                p["tx"][(nid, int(g.group(1)))] = ts
                continue
            g = RE_RXA.search(msg)
            if g:
                p["rx"][(int(g.group(2)), int(g.group(1)))] = ts
        elif topic == "TSCH":
            if msg.startswith("stats: "):
                p["radio"][nid].append((ts, json.loads(msg[7:])))
            elif "will tx an EB packet" in msg:
                if in_win:
                    p["ctrl"][nid]["eb"] += 1
            elif msg.startswith("joined/associated at"):
                p["jev"][nid].append((ts, "sync", 1))
        elif topic == "Node":
            if "leaving network" in msg:
                p["jev"][nid] += [(ts, "sync", -1), (ts, "parent", False)]
                p["parent_ev"][nid].append((ts, None))
            elif in_win and msg.startswith("tx done to="):
                g = RE_TXD.search(msg)
                if g and int(g.group(1)) > 0:
                    p["uc_tx"][nid] += 1
                    p["uc_ack"][nid] += g.group(2) == "true"
            elif in_win and "flushing packet" in msg:
                p["drops"]["flush"] += 1
        elif topic == "RPL":
            if msg.startswith("parent switch:"):
                tgt = msg.split("->")[1].strip()
                p["jev"][nid].append((ts, "parent", tgt != "null"))
                p["parent_ev"][nid].append((ts, None if tgt == "null" else int(re.sub(r"\D", "", tgt) or -1)))
            elif in_win:
                for key, pre in (("dio", "DIO output"), ("dis", "DIS output"), ("dao", "DAO output")):
                    if msg.startswith(pre):
                        p["ctrl"][nid][key] += 1
    # hop depth from the RPL parent chain, sampled every 60 s inside the window (TSCH-Sim does not log hops)
    for t in np.arange(WIN[0], WIN[1], 60.0):
        par = {}
        for n, ev in p["parent_ev"].items():
            last = [v for ts, v in ev if ts <= t]
            par[n] = last[-1] if last else None
        for n in NODES:
            h, cur, seen = 0, n, set()
            while cur not in (None, 1) and cur not in seen and h < 16:
                seen.add(cur)
                cur = par.get(cur)
                h += 1
            if cur == 1:
                p["hops"][n].append(h)
    return p


def parse(sim, d):
    return {"6tisch": parse_6tisch, "tschsim": parse_tschsim, "cooja": parse_cooja}[sim](d)


# =========================== node metrics ===================================
def joined_at(jev, t):
    sync = parent = False
    for ts, kind, v in sorted(jev, key=lambda e: e[0]):
        if ts > t:
            break
        if kind == "sync":
            sync = v > 0
        else:
            parent = bool(v)
    return sync and parent


def first_tx_by_node(p):
    ft = {}
    for (n, _), t in p["tx"].items():
        ft[n] = min(ft.get(n, 1e18), t)
    return ft


def node_dc(sim, p, l_data):
    tau = tau_table(l_data)
    ft = first_tx_by_node(p)
    out = {}
    for n in NODES:
        if n not in ft:
            continue
        t0 = max(T_WARM, ft[n])
        if t0 > T_RUN - MIN_DC_S:
            continue
        if sim == "cooja":
            sel = [r for r in p["energ"].get(n, []) if r[0] - 60.0 >= t0 - 1e-6 and r[0] <= T_RUN + 1]
            tot = sum(r[1] for r in sel)
            if tot:
                out[n] = sum(r[2] + r[3] for r in sel) / tot
            continue
        recs = sorted(p["radio"].get(n, []), key=lambda r: r[0])
        st = [r for r in recs if r[0] >= t0 - 1e-6][:1]
        en = [r for r in recs if r[0] <= T_RUN + 1e-6]
        if not st or not en or en[-1][0] <= st[0][0]:
            continue
        dd = {k: en[-1][1][k] - st[0][1][k] for k in en[-1][1]}
        if sim == "6tisch":
            nslot = sum(dd[k] for k in tau)
            n_scan = min(desync_time(p["sync_ev"].get(n, []), st[0][0], en[-1][0]) / T_SLOT, dd["idle_listen"])
            on = sum(dd[k] * sum(tau[k]) for k in tau) + n_scan * (T_SLOT * 1e6 - RX_WAIT)
        else:
            nslot = (en[-1][0] - st[0][0]) / T_SLOT
            on = sum(dd[k] * sum(tau[k]) for k in tau if k != "sleep") + dd.get("channel_scan", 0) * T_SLOT * 1e6
        if nslot > 0:
            out[n] = on / (nslot * T_SLOT * 1e6)
    return out


def tx_slots(sim, p):
    """Data/ctrl transmission slots in [WIN0, T_RUN] summed over all nodes (source sims; radio counters)."""
    tot = 0
    for n, recs in p["radio"].items():
        recs = sorted(recs, key=lambda r: r[0])
        st = [r for r in recs if r[0] >= WIN[0] - 1e-6][:1]
        en = [r for r in recs if r[0] <= T_RUN + 1e-6]
        if st and en and en[-1][0] > st[0][0]:
            tot += sum(en[-1][1][k] - st[0][1][k] for k in ("tx_data", "tx_data_rx_ack"))
    return tot


def run_record(sim, p, l_data):
    win_min = (T_RUN - WIN[0]) / 60.0
    dc = node_dc(sim, p, l_data)
    nodes = {}
    for n in NODES:
        txk = [k for k, t in p["tx"].items() if k[0] == n and WIN[0] <= t <= WIN[1]]
        rxk = [k for k in txk if k in p["rx"]]
        lat = [p["rx"][k] - p["tx"][k] for k in rxk]
        c = p["ctrl"].get(n, {})
        nodes[n] = {"n_tx": len(txk), "n_rx": len(rxk),
                    # undefined for a node that generated nothing in the window (e.g. never reachable in Cooja):
                    # NaN, excluded from node means (post-hoc fix: Haldane gave such nodes 50%, see POC_V3_RESULTS §6)
                    "pdr": (len(rxk) + 0.5) / (len(txk) + 1.0) if txk else float("nan"),
                    "lat_s": float(np.mean(lat)) if lat else float("nan"),
                    "dc": dc.get(n, float("nan")),
                    "ctrl_rate": max(sum(c.values()), 0.5) / win_min,      # +0.5 continuity for log
                    "hop": float(np.mean(p["hops"][n])) if p["hops"].get(n) else float("nan"),
                    "retx": 1.0 - p["uc_ack"][n] / p["uc_tx"][n] if p["uc_tx"].get(n) else float("nan")}
    n_sf = (T_RUN - WIN[0]) / (L_SF * T_SLOT)
    net = {"rho_eff": tx_slots(sim, p) / n_sf if sim != "cooja" else float("nan"),
           "join_600": float(np.mean([joined_at(p["jev"].get(n, []), 600.0) for n in NODES])),
           "pdr_net": sum(v["n_rx"] for v in nodes.values()) / max(sum(v["n_tx"] for v in nodes.values()), 1),
           "drops": dict(p["drops"])}
    for m in METRICS:
        net[m] = float(np.nanmean([v[m] for v in nodes.values()]))
    return {"nodes": nodes, "net": net}


# =========================== sweep ==========================================
def sweep():
    base = os.path.join(EXP, "sweep")
    res = {}
    for sim in SIMS:
        for rg in sorted(SC["sweep_regimes"], key=lambda r: -SC["sweep_regimes"][r]["T_s"]):
            p = parse(sim, os.path.join(base, sim, rg))
            if p is None:
                continue
            r = run_record(sim, p, L_DATA_B)
            res.setdefault(rg, {})[sim] = r["net"]
    os.makedirs(OUT, exist_ok=True)
    json.dump({"seed": SC["sweep_seed"], "regimes": SC["sweep_regimes"], "results": res},
              open(os.path.join(OUT, "sweep.json"), "w"), indent=1, default=float)
    print("| T [s] | ρ | " + " | ".join("%s PDR (ağ) · katılım@600" % LABEL[s] for s in SIMS) + " |")
    print("|---|---|" + "---|" * len(SIMS))
    for rg, v in res.items():
        print("| %d | %.2f | %s |" % (SC["sweep_regimes"][rg]["T_s"], SC["sweep_regimes"][rg]["rho"], " | ".join(
            "%.1f%% · %.0f%%" % (100 * v[s]["pdr_net"], 100 * v[s]["join_600"]) if s in v else "—" for s in SIMS)))


# =========================== grey-box model =================================
REGIMES = list(SC["regimes"])
RHO = {rg: SC["regimes"][rg]["rho"] for rg in REGIMES}
LAMBDAS = [10.0 ** k for k in range(-3, 4)]


def ridge_fit(X, y, lam):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Xs = (X - mu) / sd
    ym = y.mean()
    A = Xs.T @ Xs + lam * np.eye(X.shape[1])
    w = np.linalg.solve(A, Xs.T @ (y - ym))
    return (mu, sd, w, ym)


def ridge_pred(model, X):
    mu, sd, w, ym = model
    return ym + ((X - mu) / sd) @ w


def build_design(R, metric, src):
    """Rows: Cooja node observations. Returns X (features), y (target), groups (regime, seed), node ids."""
    g, _ = TRANSFORM[metric]
    feats = {}
    if src != "baseline":
        for rg in REGIMES:
            runs = R[(src, rg)]
            rho_eff = float(np.nanmean([r["net"]["rho_eff"] for r in runs]))
            for n in NODES:
                vals = np.array([g(np.clip(r["nodes"][n][metric], 1e-6, None)) for r in runs], float)
                vals = vals[~np.isnan(vals)]
                hop = np.nanmean([r["nodes"][n]["hop"] for r in runs])
                retx = np.nanmean([r["nodes"][n]["retx"] for r in runs])
                feats[(rg, n)] = [vals.mean() if len(vals) else np.nan, vals.std(ddof=1) if len(vals) > 1 else 0.0,
                                  hop, retx, rho_eff]
    X, y, grp, nid = [], [], [], []
    for rg in REGIMES:
        for k, r in enumerate(R[("cooja", rg)]):
            for n in NODES:
                v = r["nodes"][n][metric]
                if v is None or np.isnan(v):
                    continue
                base = [RHO[rg], DEPTH[n], RHO[rg] * DEPTH[n]]
                X.append(base + (feats[(rg, n)] if src != "baseline" else []))
                y.append(g(np.clip(v, 1e-6, None)))
                grp.append((rg, k))
                nid.append(n)
    X = np.array(X, float)
    # impute NaN features (e.g. node without delivered packets in the source) with the column median
    for j in range(X.shape[1]):
        col = X[:, j]
        if np.isnan(col).any():
            col[np.isnan(col)] = np.nanmedian(col)
    return X, np.array(y, float), grp, np.array(nid)


def choose_lambda(X, y, grp, inner_groups):
    best, best_err = LAMBDAS[0], 1e18
    for lam in LAMBDAS:
        err = 0.0
        for G in inner_groups:
            te = np.array([g in G for g in grp])
            if te.all() or not te.any():
                continue
            mdl = ridge_fit(X[~te], y[~te], lam)
            err += float(((ridge_pred(mdl, X[te]) - y[te]) ** 2).sum())
        if err < best_err:
            best, best_err = lam, err
    return best


def run_level(pred_z, metric, grp, idx):
    """network-level (node-averaged, original units) prediction per Cooja run group."""
    _, ginv = TRANSFORM[metric]
    out = defaultdict(list)
    for z, i in zip(pred_z, idx):
        out[grp[i]].append(float(ginv(z)))
    return {k: float(np.mean(v)) for k, v in out.items()}


def evaluate(R, metric, src):
    X, y, grp, nid = build_design(R, metric, src)
    _, ginv = TRANSFORM[metric]
    runs = sorted(set(grp), key=lambda g: (REGIMES.index(g[0]), g[1]))
    y_run = {}
    for g_ in runs:
        y_run[g_] = float(np.mean(ginv(y[[i for i, gg in enumerate(grp) if gg == g_]])))
    res = {}
    for mode in ("loso", "loro"):
        outer = [[g_] for g_ in runs] if mode == "loso" else [[g_ for g_ in runs if g_[0] == rg] for rg in REGIMES]
        preds, inner_res, cind = {}, {}, {}
        lam_used = []
        for G in outer:
            te = np.array([g_ in G for g_ in grp])
            tr_grp = [grp[i] for i in np.where(~te)[0]]
            tr_runs = sorted(set(tr_grp), key=lambda g: (REGIMES.index(g[0]), g[1]))
            if mode == "loso":
                inner = [[g_] for g_ in tr_runs]
            else:
                inner = [[g_ for g_ in tr_runs if g_[0] == rg] for rg in REGIMES if any(g_[0] == rg for g_ in tr_runs)]
            Xtr, ytr = X[~te], y[~te]
            lam = choose_lambda(Xtr, ytr, tr_grp, inner)
            lam_used.append(lam)
            mdl = ridge_fit(Xtr, ytr, lam)
            idx = np.where(te)[0]
            preds.update(run_level(ridge_pred(mdl, X[te]), metric, grp, idx))
            # inner cross-validated network-level residuals (same lambda) -> UQ for this outer fold
            r_in, c_in = [], []
            for Gi in inner:
                tei = np.array([g_ in Gi for g_ in tr_grp])
                mi = ridge_fit(Xtr[~tei], ytr[~tei], lam)
                ii = np.where(tei)[0]
                pr = run_level(ridge_pred(mi, Xtr[tei]), metric, tr_grp, ii)
                for g_, v in pr.items():
                    r_in.append(y_run[g_] - v)
                    c_in.append(cong(R, src, g_[0]))
            for g_ in G:
                inner_res[g_] = (np.array(r_in), np.array(c_in))
                cind[g_] = cong(R, src, g_[0])
        e = {g_: preds[g_] - y_run[g_] for g_ in runs}
        cov_h, cov_x, w_h, w_x = [], [], [], []
        pis = {}
        for g_ in runs:
            r_in, c_in = inner_res[g_]
            dof = max(len(r_in) - 1, 1)
            tq = stats.t.ppf(0.975, dof)
            s = math.sqrt(float(np.mean(r_in ** 2)))
            lo, hi = preds[g_] - tq * s, preds[g_] + tq * s
            cov_h.append(lo <= y_run[g_] <= hi); w_h.append(hi - lo)
            # heteroskedastic: log|r| = a + b c  -> sigma(c) ∝ exp(a + b c), scaled so mean(r^2/sigma^2) = 1
            la = np.log(np.abs(r_in) + 1e-12)
            if np.ptp(c_in) > 0:
                b, a = np.polyfit(c_in, la, 1)
            else:
                b, a = 0.0, float(la.mean())
            sig_tr = np.exp(a + b * c_in)
            k = math.sqrt(float(np.mean(r_in ** 2 / sig_tr ** 2)))
            sig = k * math.exp(a + b * cind[g_])
            lo2, hi2 = preds[g_] - tq * sig, preds[g_] + tq * sig
            cov_x.append(lo2 <= y_run[g_] <= hi2); w_x.append(hi2 - lo2)
            pis[g_] = (preds[g_], lo, hi, lo2, hi2, y_run[g_])
        ev = np.array([e[g_] for g_ in runs])
        res[mode] = {"MAE": float(np.mean(np.abs(ev))), "RMSE": float(np.sqrt(np.mean(ev ** 2))),
                     "abs_err": {"%s|%d" % g_: abs(e[g_]) for g_ in runs},
                     "MAE_by_regime": {rg: float(np.mean([abs(e[g_]) for g_ in runs if g_[0] == rg])) for rg in REGIMES},
                     "cov_homo": float(np.mean(cov_h)), "width_homo": float(np.mean(w_h)),
                     "cov_hetero": float(np.mean(cov_x)), "width_hetero": float(np.mean(w_x)),
                     "cov_hetero_by_regime": {rg: float(np.mean([c for c, g_ in zip(cov_x, runs) if g_[0] == rg]))
                                              for rg in REGIMES},
                     "lambda_median": float(np.median(lam_used)),
                     "pi": {"%s|%d" % g_: v for g_, v in pis.items()}}
    if src != "baseline":
        raw = []
        for g_ in runs:
            src_mean = float(np.mean([r["net"][metric] for r in R[(src, g_[0])]]))
            raw.append(src_mean - y_run[g_])
        raw = np.array(raw)
        res["raw"] = {"MAE": float(np.mean(np.abs(raw))), "RMSE": float(np.sqrt(np.mean(raw ** 2))),
                      "MAE_by_regime": {rg: float(np.mean([abs(x) for x, g_ in zip(raw, runs) if g_[0] == rg]))
                                        for rg in REGIMES}}
    res["n_features"] = int(X.shape[1])
    return res


def cong(R, src, rg):
    if src == "baseline":
        return RHO[rg]
    return float(np.nanmean([r["net"]["rho_eff"] for r in R[(src, rg)]]))


def paired_test(a, b, seed=0):
    """a, b: dict run -> |error|. Returns MAE diff (a - b), stratified bootstrap 95% CI, Wilcoxon p."""
    keys = sorted(a)
    d = np.array([a[k] - b[k] for k in keys])
    strata = defaultdict(list)
    for i, k in enumerate(keys):
        strata[k.split("|")[0]].append(i)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(10000):
        idx = np.concatenate([rng.choice(v, len(v)) for v in strata.values()])
        bs.append(d[idx].mean())
    try:
        p = float(stats.wilcoxon(d).pvalue)
    except ValueError:
        p = float("nan")
    return {"diff": float(d.mean()), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
            "wilcoxon_p": p, "rel": float(d.mean() / np.mean([b[k] for k in keys]))}


# =========================== figures ========================================
PANELS = [("pdr", "PDR [%] (düğüm ort.)", 100.0), ("lat_s", "Gecikme [s] (düğüm ort.)", 1.0),
          ("dc", "Görev döngüsü [%] (normalize)", 100.0), ("ctrl_rate", "Kontrol [çerçeve/düğüm/dk]", 1.0)]


def fig5(R, E, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(2, 4, figsize=(16, 7.4), gridspec_kw={"hspace": 0.62, "wspace": 0.28})
    x = np.array([RHO[rg] for rg in REGIMES])
    for k, (m, title, sc) in enumerate(PANELS):
        ax = axes[0, k]
        style_axes(ax)
        for s in SOURCES:
            raw = [np.mean([r["net"][m] for r in R[(s, rg)]]) * sc for rg in REGIMES]
            ax.plot(x, raw, ls=":", lw=1.6, marker="o", mfc="white", mec=COL[s], color=COL[s], ms=6)
            pr = E[m][s]["loro"]["pi"]
            p = [np.mean([v[0] for kk, v in pr.items() if kk.startswith(rg + "|")]) * sc for rg in REGIMES]
            lo = [np.mean([v[3] for kk, v in pr.items() if kk.startswith(rg + "|")]) * sc for rg in REGIMES]
            hi = [np.mean([v[4] for kk, v in pr.items() if kk.startswith(rg + "|")]) * sc for rg in REGIMES]
            phys = (0.0, 100.0) if m in ("pdr", "dc") else (0.0, None)
            lo = np.clip(lo, phys[0], phys[1]); hi = np.clip(hi, phys[0], phys[1])
            ax.fill_between(x, lo, hi, color=COL[s], alpha=0.10, lw=0)
            ax.plot(x, p, lw=2, marker="D", color=COL[s], ms=6, mec="white")
        pb = E[m]["baseline"]["loro"]["pi"]
        ax.plot(x, [np.mean([v[0] for kk, v in pb.items() if kk.startswith(rg + "|")]) * sc for rg in REGIMES],
                lw=1.6, ls="--", color=COL["baseline"], marker="s", ms=5)
        for i, rg in enumerate(REGIMES):
            yc = [r["net"][m] * sc for r in R[("cooja", rg)]]
            ax.scatter(np.full(len(yc), x[i]) + np.linspace(-0.012, 0.012, len(yc)), yc, s=11,
                       color=COL["cooja"], alpha=0.6, lw=0, zorder=4)
        allc = [r["net"][m] * sc for rg in REGIMES for r in R[("cooja", rg)]]
        allp = [np.mean([r["net"][m] for r in R[(s, rg)]]) * sc for s in SOURCES for rg in REGIMES]
        lo_, hi_ = min(allc + allp), max(allc + allp)
        pad = 0.25 * (hi_ - lo_)
        ax.set_ylim(max(0.0, lo_ - pad), (min(100.0, hi_ + pad) if m in ("pdr", "dc") else hi_ + pad))
        ax.set_xticks(x)
        ax.set_xticklabels(["%s\nρ=%.2f" % (rg.split("_")[0], RHO[rg]) for rg in REGIMES], fontsize=7.5, color=INK)
        ax.set_title("%s\nLORO transfer tahmini" % title, fontsize=9, color=INK, loc="left")
        ax = axes[1, k]
        style_axes(ax)
        bars = SOURCES + ["baseline"]
        w = 0.26
        xx = np.arange(len(REGIMES))
        for j, s in enumerate(bars):
            v = [E[m][s]["loro"]["MAE_by_regime"][rg] * sc for rg in REGIMES]
            ax.bar(xx + (j - 1) * (w + 0.02), v, w, color=COL[s], edgecolor="white", linewidth=1.2)
        ax.set_xticks(xx)
        ax.set_xticklabels([rg.split("_")[0] for rg in REGIMES], fontsize=8, color=INK)
        ax.set_title("LORO MAE, dışarıda bırakılan rejime göre", fontsize=9, color=INK, loc="left")
    h = [Line2D([], [], color=COL["6tisch"], marker="o", mfc="white", ls=":", label="Ham 6TiSCH"),
         Line2D([], [], color=COL["6tisch"], marker="D", lw=2, label="Grey-box 6TiSCH→Cooja (LORO, bant: hetero %95 PI)"),
         Line2D([], [], color=COL["tschsim"], marker="o", mfc="white", ls=":", label="Ham TSCH-Sim"),
         Line2D([], [], color=COL["tschsim"], marker="D", lw=2, label="Grey-box TSCH-Sim→Cooja (LORO, bant: hetero %95 PI)"),
         Line2D([], [], color=COL["baseline"], marker="s", ls="--", label="Simülatörsüz taban (LORO)"),
         Line2D([], [], color=COL["cooja"], marker="o", ls="none", label="Cooja — high-fidelity reference (seed'ler)")]
    fig.legend(handles=h, loc="upper center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 1.02))
    fig.text(0.01, 0.0, "16 düğüm · slotframe 29 · K = 10 seed/simülatör/rejim · pencere 10–30 dk · "
             "Ridge, düğüm düzeyi; ağ değeri = düğüm ortalaması · PI bantları fiziksel aralığa kırpıldı ve eksen dışına taşabilir "
             "(genişlikler: fig6) · docs/mathematical_models.md §6",
             fontsize=7, color=INK2)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig6(E, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(2, 4, figsize=(16, 7.0), gridspec_kw={"wspace": 0.3, "hspace": 0.45})
    bars = SOURCES + ["baseline"]
    w = 0.26
    xx = np.arange(2)
    for k, (m, title, sc) in enumerate(PANELS):
        ax = axes[0, k]
        style_axes(ax)
        ax.axhspan(85, 95, color="#cfe3d6", alpha=0.5, lw=0)
        for j, s in enumerate(bars):
            ev = E[m][s]["loro"]
            v = [100 * ev["cov_homo"], 100 * ev["cov_hetero"]]
            xs = xx + (j - 1) * (w + 0.02)
            ax.bar(xs, v, w, color=COL[s], edgecolor="white", linewidth=1.2)
            for x_, v_ in zip(xs, v):
                ax.text(x_, v_ + 1.5, "%d" % round(v_), ha="center", va="bottom", fontsize=6.8, color=INK)
        ax.set_xticks(xx)
        ax.set_xticklabels(["Homoskedastik", "Heteroskedastik"], fontsize=8, color=INK)
        ax.set_ylim(0, 112)
        ax.set_ylabel("LORO %95 PI kapsaması [%]" if k == 0 else "", fontsize=8, color=INK2)
        ax.set_title(title, fontsize=9, color=INK, loc="left")
        ax = axes[1, k]
        style_axes(ax)
        for j, s in enumerate(bars):
            ev = E[m][s]["loro"]
            v = [ev["width_homo"] * sc, ev["width_hetero"] * sc]
            xs = xx + (j - 1) * (w + 0.02)
            ax.bar(xs, v, w, color=COL[s], edgecolor="white", linewidth=1.2)
            for x_, v_ in zip(xs, v):
                ax.text(x_, v_, "%.3g" % v_, ha="center", va="bottom", fontsize=6.3, color=INK)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
        if m in ("pdr", "dc"):
            ax.axhline(100, color=INK2, lw=0.8, ls="--")
            ax.text(-0.45, 100, "fiziksel aralık = 100", fontsize=6.5, color=INK2, va="bottom", ha="left")
        ax.set_xticks(xx)
        ax.set_xticklabels(["Homoskedastik", "Heteroskedastik"], fontsize=8, color=INK)
        ax.set_title("Ortalama PI genişliği", fontsize=9, color=INK, loc="left")
    fig.legend(handles=[Line2D([], [], color=COL[s], lw=6, label=(LABEL[s] + " → Cooja") if s != "baseline"
                               else LABEL[s]) for s in bars] +
               [Line2D([], [], color="#cfe3d6", lw=6, label="hedef kapsama bandı %85–95")],
               loc="upper center", ncol=4, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.01, 0.01, "PI'lar iç LORO artıklarından (ağ düzeyi). Heteroskedastik ölçek: log|r| = a + b·c, "
             "c = kaynak ρ_eff (taban: ρ). Birimler panel başlığındaki gibi.", fontsize=7, color=INK2)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =========================== full ===========================================
def full():
    runs = os.path.join(EXP, "runs")
    R, problems, lens = defaultdict(list), [], []
    parsed = []
    for sim in SIMS:
        for rg in REGIMES:
            for d in sorted(glob.glob(os.path.join(runs, sim, rg, "seed_*"))):
                p = parse(sim, d)
                if p is None or (sim == "cooja" and not p.get("ok")):
                    problems.append((sim, rg, d))
                    continue
                if sim == "cooja":
                    lens += p["frame_len"]
                parsed.append((sim, rg, d, p))
    l_data = float(np.mean(lens)) if lens else L_DATA_B
    rows = []
    for sim, rg, d, p in parsed:
        r = run_record(sim, p, l_data)
        r["seed"] = int(d.rsplit("_", 1)[1])
        R[(sim, rg)].append(r)
        rows.append(dict(sim=sim, regime=rg, seed=r["seed"], **{k: v for k, v in r["net"].items() if k != "drops"},
                         drops=json.dumps(r["net"]["drops"])))
    for k in R:
        R[k].sort(key=lambda r: r["seed"])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "per_run.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(OUT, "per_node.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sim", "regime", "seed", "node", "depth", "n_tx", "n_rx", "pdr", "lat_s", "dc", "ctrl_rate", "hop", "retx"])
        for (sim, rg), rr in R.items():
            for r in rr:
                for n, v in r["nodes"].items():
                    w.writerow([sim, rg, r["seed"], n, DEPTH[n], v["n_tx"], v["n_rx"], v["pdr"], v["lat_s"], v["dc"],
                                v["ctrl_rate"], v["hop"], v["retx"]])
    E = {m: {s: evaluate(R, m, s) for s in SOURCES + ["baseline"]} for m in METRICS}
    oracle = {}
    for m in METRICS:
        errs = []
        for rg in REGIMES:
            v = np.array([r["net"][m] for r in R[("cooja", rg)]], float)
            for k in range(len(v)):
                errs.append(abs(np.delete(v, k).mean() - v[k]))
        oracle[m] = float(np.mean(errs))
    tests = {m: {s: {mode: paired_test(E[m][s][mode]["abs_err"], E[m]["baseline"][mode]["abs_err"])
                     for mode in ("loso", "loro")} for s in SOURCES} for m in METRICS}
    dist = {}
    for rg in REGIMES:
        for sim in SIMS:
            for k in ["pdr_net"] + METRICS + ["rho_eff", "join_600"]:
                v = np.array([r["net"][k] for r in R[(sim, rg)]], float)
                dist.setdefault(rg, {}).setdefault(sim, {})[k] = (float(np.nanmean(v)), float(np.nanstd(v, ddof=1)))
    summary = {"l_data_mac_B": l_data, "problems": problems, "dist": dist, "tests": tests, "oracle_mae": oracle,
               "eval": {m: {s: {k: v for k, v in E[m][s].items()} for s in E[m]} for m in METRICS}}
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=float)
    write_tables(summary)
    fig5(R, E, os.path.join(FIG, "fig5_v3_multivariate_transfer.png"))
    fig6(E, os.path.join(FIG, "fig6_v3_uq_calibration.png"))
    print("parsed:", {k: len(v) for k, v in R.items()}, "problems:", len(problems), "l_data=%.1f" % l_data)


NAMES = {"pdr": "PDR", "lat_s": "Gecikme [s]", "dc": "Görev döngüsü", "ctrl_rate": "Kontrol [/düğüm/dk]",
         "pdr_net": "PDR (ağ, Σrx/Σtx)", "rho_eff": "ρ_eff (tx slot / paylaşımlı hücre)", "join_600": "Katılım @600 s"}
PCT = {"pdr", "dc", "pdr_net", "join_600"}


def fmt(v, m):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    return "%.2f%%" % (100 * v) if m in PCT else "%.3f" % v


def fpp(v, m):
    """error / width in display units (percentage points for PCT metrics)."""
    return ("%.2f pp" % (100 * v)) if m in PCT else ("%.3f" % v)


def write_tables(S):
    L = ["### Tablo A — Rejim × simülatör dağılımları (10 seed, ortalama ± sd)\n",
         "| Metrik | Rejim | 6TiSCH | TSCH-Sim | Cooja (reference) |", "|---|---|---|---|---|"]
    for k in ["pdr_net", "pdr", "lat_s", "dc", "ctrl_rate", "rho_eff", "join_600"]:
        for rg in REGIMES:
            L.append("| %s | %s | %s |" % (NAMES[k], rg, " | ".join(
                "%s ± %s" % (fmt(S["dist"][rg][s][k][0], k), fmt(S["dist"][rg][s][k][1], k)) for s in SIMS)))
    L += ["\n### Tablo B — V3 ana karşılaştırma: Simülatörsüz taban vs 6TiSCH → Cooja vs TSCH-Sim → Cooja (ağ düzeyi, 40 Cooja koşusu)\n",
          "| Metrik | Yöntem | Ham MAE | LOSO MAE | LORO MAE | LORO Δ vs taban [%95 bootstrap GA] (Wilcoxon p) | LORO PI kapsama homo / hetero | LORO PI genişliği homo / hetero |",
          "|---|---|---|---|---|---|---|---|"]
    for m in METRICS:
        L.append("| %s | *Kâhin alt sınırı (Cooja rejim ort., LOO)* | — | %s | — | — | — | — |" % (NAMES[m], fpp(S["oracle_mae"][m], m)))
        for s in ["baseline"] + SOURCES:
            e = S["eval"][m][s]
            if s == "baseline":
                t = "— (referans)"
            else:
                tt = S["tests"][m][s]["loro"]
                t = "%s [%s, %s] (%.2g)" % (fpp(tt["diff"], m), fpp(tt["ci95"][0], m), fpp(tt["ci95"][1], m), tt["wilcoxon_p"])
            L.append("| %s | %s | %s | %s | %s | %s | %.0f%% / %.0f%% | %s / %s |" % (
                NAMES[m], LABEL[s] if s == "baseline" else "Grey-box " + LABEL[s] + " → Cooja",
                fpp(e["raw"]["MAE"], m) if "raw" in e else "—", fpp(e["loso"]["MAE"], m), fpp(e["loro"]["MAE"], m), t,
                100 * e["loro"]["cov_homo"], 100 * e["loro"]["cov_hetero"],
                fpp(e["loro"]["width_homo"], m), fpp(e["loro"]["width_hetero"], m)))
    L += ["\n### Tablo C — LOSO: taban çizgisine göre fark ve kapsama\n",
          "| Metrik | Yöntem | LOSO MAE | Δ vs taban [%95 GA] (Wilcoxon p) | LOSO kapsama homo / hetero |", "|---|---|---|---|---|"]
    for m in METRICS:
        for s in ["baseline"] + SOURCES:
            e = S["eval"][m][s]["loso"]
            t = "—" if s == "baseline" else "%s [%s, %s] (%.2g)" % (
                fpp(S["tests"][m][s]["loso"]["diff"], m), fpp(S["tests"][m][s]["loso"]["ci95"][0], m),
                fpp(S["tests"][m][s]["loso"]["ci95"][1], m), S["tests"][m][s]["loso"]["wilcoxon_p"])
            L.append("| %s | %s | %s | %s | %.0f%% / %.0f%% |" % (NAMES[m], LABEL[s], fpp(e["MAE"], m), t,
                                                                 100 * e["cov_homo"], 100 * e["cov_hetero"]))
    L += ["\n### Tablo D — LORO MAE ve heteroskedastik kapsama, dışarıda bırakılan rejime göre\n",
          "| Metrik | Yöntem | " + " | ".join("%s MAE · kap." % rg for rg in REGIMES) + " |", "|---|---|" + "---|" * len(REGIMES)]
    for m in METRICS:
        for s in ["baseline"] + SOURCES:
            e = S["eval"][m][s]["loro"]
            L.append("| %s | %s | %s |" % (NAMES[m], LABEL[s], " | ".join(
                "%s · %.0f%%" % (fpp(e["MAE_by_regime"][rg], m), 100 * e["cov_hetero_by_regime"][rg]) for rg in REGIMES)))
    open(os.path.join(OUT, "tables.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    if "--sweep" in sys.argv:
        sweep()
    else:
        full()
