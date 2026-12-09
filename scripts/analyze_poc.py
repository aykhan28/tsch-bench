#!/usr/bin/env python3
"""PoC analysis: white-box normalization, grey-box calibration and UQ.

Implements docs/mathematical_models.md on experiments/pilot_12n/runs/.
Outputs:
  experiments/pilot_12n/analysis/per_run.csv     one row per (sim, regime, seed)
  experiments/pilot_12n/analysis/summary.json    all aggregate numbers
  experiments/pilot_12n/analysis/tables.md       markdown tables used in docs/POC_RESULTS.md
  docs/figures/fig1_raw_vs_calibrated.png, fig2_structural_gap_breakdown.png (300 DPI)
"""
import csv
import glob
import json
import math
import os
import re
from collections import defaultdict

import numpy as np
from scipy import stats

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXP = os.path.join(WS, "experiments", "pilot_12n")
RUNS = os.path.join(EXP, "runs")
OUT = os.path.join(EXP, "analysis")
FIG = os.path.join(WS, "docs", "figures")

# ---- protocol / window constants (docs/mathematical_models.md §1) ----------
T_SLOT = 0.010
L_SF = 101
SF_S = T_SLOT * L_SF                 # 1.01 s, one minimal-cell opportunity
T_RUN = 3600.0
T_WARM = 1200.0                      # 20 min warm-up (user decision)
T_DRAIN = 30.0
WIN = (T_WARM, T_RUN - T_DRAIN)      # generation-time window for PDR/latency
REGIMES = ["low_load", "high_load"]
RHO = {"low_load": 0.354, "high_load": 0.707}   # N*lambda*h*L_sf*T_slot (topology h=1.909)
N_NODES = 12
K_MIN = 2
MIN_DC_S = 300.0                     # node needs >= 5 min of post-join data for DC

# τ_c mapping (µs) from Contiki-NG 10 ms timeslot template, tsch-timeslot-timing.c:81-94 [VERIFIED]
RX_WAIT, ACK_WAIT = 2200.0, 400.0
US_PER_BYTE = 32.0                   # 250 kbps
PHY_OVERHEAD_B = 6 + 2               # PHY SHR+PHR, MAC FCS (frame len in TSCH log excludes them) [PROPOSED]
L_ACK_B = 17                         # enhanced ACK incl. PHY [PROPOSED]

COLORS = {"cooja": "#257de0", "raw": "#f47230", "cal": "#00b894"}   # validated (dataviz validator)
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e6e6e6"


# =========================== parsing ========================================
def parse_6tisch(run_dir):
    dats = glob.glob(os.path.join(run_dir, "simData", "*", "exec_numMotes_12.dat"))
    if not dats:
        return None
    tx, rx = {}, {}
    first_tx = {}
    ctrl = defaultdict(int)                     # all nodes, window
    ctrl_type = {"tsch.eb.tx": "eb", "rpl.dio.tx": "dio", "rpl.dao.tx": "dao", "rpl.dis.tx": "dis"}
    radio = defaultdict(list)                   # mote -> [(asn, counts)]
    sync_ev = defaultdict(list)                 # mote -> [(t_s, +1 synced / -1 desynced)]
    hops = []
    seed = None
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
            sync_ev[j["_mote_id"]].append((ts, 1 if t == "tsch.synced" else -1))
        elif t == "simulator.random_seed":
            seed = j.get("value")
    return dict(tx=tx, rx=rx, first_tx=first_tx, ctrl=ctrl, radio=radio, hops=hops, seed=seed,
                sync_ev=sync_ev)


RE_LINE = re.compile(r"^(\d+) ID:(\d+) (.*)$")


def parse_cooja(run_dir):
    f = os.path.join(run_dir, "COOJA.testlog")
    if not os.path.exists(f):
        return None
    tx, rx, first_tx = {}, {}, {}
    ctrl = defaultdict(int)
    hops, frame_len = [], []
    energ = defaultdict(list)                   # node -> [(t_end, total, tx, rx)]
    cur = {}
    ok = False
    for line in open(f, errors="replace"):
        if line.startswith("TEST OK"):
            ok = True
        m = RE_LINE.match(line)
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
    return dict(tx=tx, rx=rx, first_tx=first_tx, ctrl=ctrl, energ=energ, hops=hops,
                frame_len=frame_len, ok=ok)


# =========================== Layer 1: normalization =========================
def common_metrics(d, sim, root_key):
    """PDR, latency, join; identical definitions for both simulators."""
    win_tx = {k: v for k, v in d["tx"].items() if WIN[0] <= v <= WIN[1]}
    got = [k for k in win_tx if k in d["rx"]]
    lat = np.array([d["rx"][k] - win_tx[k] for k in got])
    n_tx, n_rx = len(win_tx), len(got)
    senders = [n for n in d["first_tx"] if n != root_key]
    joined_by_warm = sum(1 for n in senders if d["first_tx"][n] <= T_WARM)
    win_min = (T_RUN - WIN[0]) / 60.0
    ctrl_tot = sum(d["ctrl"].values())
    return {
        "n_tx": n_tx, "n_rx": n_rx,
        "pdr": n_rx / n_tx if n_tx else float("nan"),
        "lat_s": float(lat.mean()) if n_rx else float("nan"),
        "lat_sf": float(lat.mean() / SF_S) if n_rx else float("nan"),
        "lat_p95_s": float(np.percentile(lat, 95)) if n_rx else float("nan"),
        "lat_med_s": float(np.median(lat)) if n_rx else float("nan"),
        "hops_mean": float(np.mean(d["hops"])) if d["hops"] else float("nan"),
        "join_frac_20min": joined_by_warm / (N_NODES - 1),
        "join_mean_s": float(np.mean([d["first_tx"][n] for n in senders])) if senders else float("nan"),
        "eb_rate": d["ctrl"]["eb"] / N_NODES / win_min,
        "dio_rate": d["ctrl"]["dio"] / N_NODES / win_min,
        "dao_rate": d["ctrl"]["dao"] / N_NODES / win_min,
        "dis_rate": d["ctrl"]["dis"] / N_NODES / win_min,
        "ctrl_rate": ctrl_tot / N_NODES / win_min,           # ctrl frames per node per minute
        "ctrl_ratio": ctrl_tot / (ctrl_tot + n_tx) if (ctrl_tot + n_tx) else float("nan"),
    }


def tau_table(l_data_b):
    l = l_data_b + PHY_OVERHEAD_B
    tx_f, tx_a = US_PER_BYTE * l, US_PER_BYTE * L_ACK_B
    return {  # (tau_tx, tau_rx) µs per slot category
        "idle_listen": (0.0, RX_WAIT),
        "tx_data": (tx_f, 0.0),
        "tx_data_rx_ack": (tx_f, ACK_WAIT + tx_a),
        "rx_data": (0.0, RX_WAIT / 2 + tx_f),
        "rx_data_tx_ack": (tx_a, RX_WAIT / 2 + tx_f),
        "sleep": (0.0, 0.0),
    }


def dc_6tisch(radio, l_data_b, first_tx, sync_ev):
    """Duty cycle of non-root nodes in [max(T_WARM, t_join_i), T_RUN] (docs §1.4): raw (active-slot fraction) and
    normalized (Energest-equivalent radio-on time via tau_c)."""
    tau = tau_table(l_data_b)
    raw, norm = [], []
    a1 = int(T_RUN / T_SLOT)
    for mote, recs in radio.items():
        if mote == 0 or mote not in first_tx:
            continue
        t0 = max(T_WARM, first_tx[mote])
        if t0 > T_RUN - MIN_DC_S:
            continue
        recs = sorted(recs)
        a0 = int(t0 / T_SLOT)
        # first cumulative record at/after the node's start (radio.stats every 60 s)
        start = [c for a, c in recs if a >= a0][:1]
        end = [c for a, c in recs if a <= a1]
        if not start or not end:
            continue
        d = {k: end[-1][k] - start[-1][k] for k in tau}
        n = sum(d.values())
        if n <= 0:
            continue
        raw.append(1.0 - d["sleep"] / n)
        # slots spent desynchronized (scanning, radio fully on) inside the counted interval
        ts0 = [a for a, c in recs if a >= a0][0] * T_SLOT
        ts1 = [a for a, c in recs if a <= a1][-1] * T_SLOT
        n_scan = desync_time(sync_ev.get(mote, []), ts0, ts1) / T_SLOT
        n_scan = min(n_scan, d["idle_listen"])
        on = sum(d[k] * (tau[k][0] + tau[k][1]) for k in tau)
        on += n_scan * (T_SLOT * 1e6 - RX_WAIT)       # scanning slot = full slot, not RxWait
        norm.append(on / (n * T_SLOT * 1e6))
    return float(np.mean(raw)), float(np.mean(norm))


def desync_time(events, t0, t1):
    """Time in [t0, t1] during which the node is not synchronized (6TiSCH tsch.synced/desynced)."""
    state, last, tot = -1, t0, 0.0
    for t, e in sorted(events):
        if t <= t0:
            state = e
            continue
        if t >= t1:
            break
        if state == -1:
            tot += t - last
        state, last = e, t
    if state == -1:
        tot += t1 - last
    return tot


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


# =========================== statistics =====================================
def ci_t(x, level=0.95):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n < 2:
        return float("nan"), float("nan"), float("nan"), float("nan"), n
    m, s = x.mean(), x.std(ddof=1)
    h = stats.t.ppf(0.5 + level / 2, n - 1) * s / math.sqrt(n)
    return m, s, m - h, m + h, n


def welch(a, b, level=0.95):
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = math.sqrt(va + vb)
    nu = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)) if se > 0 else float("inf")
    d = a.mean() - b.mean()
    h = stats.t.ppf(0.5 + level / 2, nu) * se if se > 0 else 0.0
    return d, d - h, d + h, nu


def boot_diff(a, b, B=10000, seed=0):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    da = rng.choice(a, (B, len(a))).mean(1)
    db = rng.choice(b, (B, len(b))).mean(1)
    d = da - db
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


# transforms for calibration (docs §1.2, §2.1)
def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def expit(z):
    return 1 / (1 + np.exp(-z))


TRANSFORM = {
    "pdr": (logit, expit),
    "lat_s": (np.log, np.exp),
    "dc": (logit, expit),
    "ctrl_rate": (np.log, np.exp),
}


def pdr_haldane(r):
    return (r["n_rx"] + 0.5) / (r["n_tx"] + 1.0)


# =========================== Layer 2 + 3 ====================================
def calibrate(rows, metric):
    """Returns per-regime predictions/PIs and error metrics for three evaluations:
       raw   : 6TiSCH mean used as predictor of each Cooja run (no calibration)
       loso  : in-regime calibration, leave-one-Cooja-seed-out (model exactly identified on regimes)
       loro  : transfer calibration, constant offset learnt on the OTHER regime (extrapolation test)
    Prediction intervals at 95% are computed in transformed space (docs §3.3)."""
    g, ginv = TRANSFORM[metric]
    val = (lambda r: pdr_haldane(r)) if metric == "pdr" else (lambda r: r[metric])
    Z = {(s, rg): np.array([g(val(r)) for r in rows if r["sim"] == s and r["regime"] == rg
                            and not np.isnan(r[metric])])
         for s in ("6tisch", "cooja") for rg in REGIMES}
    Y = {k: ginv(v) for k, v in Z.items()}
    res = {"per_regime": {}, "errors": {}}
    err = {e: [] for e in ("raw", "loso", "loro")}
    cover = {e: [] for e in ("loso", "loro")}
    for rg in REGIMES:
        other = [x for x in REGIMES if x != rg][0]
        z6, zc = Z[("6tisch", rg)], Z[("cooja", rg)]
        K6, Kc = len(z6), len(zc)
        if K6 < K_MIN or Kc < K_MIN + 1:
            continue
        y6_mean = float(np.mean(Y[("6tisch", rg)]))
        pr = {"y6_mean": y6_mean, "yc_mean": float(np.mean(Y[("cooja", rg)])), "loso": [], "loro": None}
        # raw
        for yc in Y[("cooja", rg)]:
            err["raw"].append(y6_mean - yc)
        # LOSO in-regime
        for k in range(Kc):
            rest = np.delete(zc, k)
            delta = rest.mean() - z6.mean()
            zhat = z6.mean() + delta
            var = rest.var(ddof=1) * (1 + 1 / len(rest))
            h = stats.t.ppf(0.975, len(rest) - 1) * math.sqrt(var)
            lo, hi = ginv(zhat - h), ginv(zhat + h)
            y = ginv(zc[k])
            err["loso"].append(float(ginv(zhat) - y))
            cover["loso"].append(lo <= y <= hi)
            pr["loso"].append((float(ginv(zhat)), float(lo), float(hi)))
        # LORO transfer (constant offset from other regime)
        zo6, zoc = Z[("6tisch", other)], Z[("cooja", other)]
        delta = zoc.mean() - zo6.mean()
        zhat = z6.mean() + delta
        var = zoc.var(ddof=1) * (1 + 1 / len(zoc)) + zo6.var(ddof=1) / len(zo6) + z6.var(ddof=1) / K6
        h = stats.t.ppf(0.975, len(zoc) - 1) * math.sqrt(var)
        lo, hi = ginv(zhat - h), ginv(zhat + h)
        for zk in zc:
            y = ginv(zk)
            err["loro"].append(float(ginv(zhat) - y))
            cover["loro"].append(lo <= y <= hi)
        pr["loro"] = (float(ginv(zhat)), float(lo), float(hi))
        pr["loso_mean"] = (float(np.mean([p[0] for p in pr["loso"]])),
                           float(np.mean([p[1] for p in pr["loso"]])),
                           float(np.mean([p[2] for p in pr["loso"]])))
        res["per_regime"][rg] = pr
    for e, v in err.items():
        v = np.array(v)
        res["errors"][e] = {"MAE": float(np.mean(np.abs(v))) if len(v) else float("nan"),
                            "RMSE": float(np.sqrt(np.mean(v ** 2))) if len(v) else float("nan"),
                            "n": int(len(v))}
    for e, v in cover.items():
        res["errors"][e]["coverage95"] = float(np.mean(v)) if v else float("nan")
    # load-dependence of the gap: beta1 = (delta_high - delta_low) / (rho_high - rho_low), bootstrap CI
    if all(len(Z[(s, rg)]) >= K_MIN for s in ("6tisch", "cooja") for rg in REGIMES):
        def d(rg, rng=None):
            a, b = Z[("cooja", rg)], Z[("6tisch", rg)]
            if rng is not None:
                a, b = rng.choice(a, len(a)), rng.choice(b, len(b))
            return a.mean() - b.mean()
        dr = RHO["high_load"] - RHO["low_load"]
        b1 = (d("high_load") - d("low_load")) / dr
        rng = np.random.default_rng(1)
        bs = [(d("high_load", rng) - d("low_load", rng)) / dr for _ in range(10000)]
        res["beta1_transformed"] = {"est": float(b1), "ci95": [float(np.percentile(bs, 2.5)),
                                                                float(np.percentile(bs, 97.5))]}
        res["beta0_transformed"] = float(d("low_load") - b1 * RHO["low_load"])
    return res


# =========================== figures ========================================
def style_axes(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
        ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig1(rows, cal, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    panels = [("pdr", "PDR (uçtan uca)", 1.0, "{:.3f}"),
              ("lat_s", "Uçtan uca gecikme [s]", 1.0, "{:.2f}"),
              ("dc", "Radyo görev döngüsü [%] (normalize)", 100.0, "{:.2f}"),
              ("ctrl_rate", "Kontrol yükü [çerçeve/düğüm/dk]", 1.0, "{:.2f}")]
    fig, axes = plt.subplots(1, 4, figsize=(13.5, 3.9))
    xpos = {rg: i for i, rg in enumerate(REGIMES)}
    off = {"raw": -0.24, "cal": -0.08, "loro": 0.08, "cooja": 0.24}
    for ax, (m, title, sc, fmt) in zip(axes, panels):
        style_axes(ax)
        for rg in REGIMES:
            x0 = xpos[rg]
            y6 = [r[m] * sc for r in rows if r["sim"] == "6tisch" and r["regime"] == rg]
            yc = [r[m] * sc for r in rows if r["sim"] == "cooja" and r["regime"] == rg]
            if len(y6) >= 2:
                mu, _, lo, hi, _ = ci_t(y6)
                ax.errorbar(x0 + off["raw"], mu, yerr=[[mu - lo], [hi - mu]], fmt="o", ms=7,
                            color=COLORS["raw"], mec="white", mew=1.2, elinewidth=2, capsize=0)
            pr = cal[m]["per_regime"].get(rg)
            if pr:
                p, lo, hi = [v * sc for v in pr["loso_mean"]]
                ax.add_patch(plt.Rectangle((x0 + off["cal"] - 0.05, lo), 0.10, hi - lo,
                                           color=COLORS["cal"], alpha=0.22, lw=0))
                ax.plot([x0 + off["cal"]], [p], "D", ms=7, color=COLORS["cal"], mec="white", mew=1.2)
                p, lo, hi = [v * sc for v in pr["loro"]]
                ax.errorbar(x0 + off["loro"], p, yerr=[[p - lo], [hi - p]], fmt="D", ms=7,
                            mfc="white", mec=COLORS["cal"], mew=1.6, color=COLORS["cal"],
                            elinewidth=1.4, capsize=0, ls="none")
            if yc:
                jit = np.linspace(-0.035, 0.035, len(yc))
                ax.scatter(x0 + off["cooja"] + jit, yc, s=12, color=COLORS["cooja"], alpha=0.55,
                           lw=0, zorder=3)
                ax.plot([x0 + off["cooja"] - 0.06, x0 + off["cooja"] + 0.06], [np.mean(yc)] * 2,
                        color=COLORS["cooja"], lw=2.4, solid_capstyle="round", zorder=4)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["low_load\n(T=60 s, ρ=0.35)", "high_load\n(T=30 s, ρ=0.71)"],
                           fontsize=8, color=INK)
        ax.set_xlim(-0.55, 1.55)
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    handles = [Line2D([], [], marker="o", ls="none", color=COLORS["raw"], ms=7, mec="white",
                      label="Ham 6TiSCH (ort. ± %95 GA)"),
               Line2D([], [], marker="D", ls="none", color=COLORS["cal"], ms=7, mec="white",
                      label="Kalibre 6TiSCH — rejim içi (LOSO), bant = %95 PI"),
               Line2D([], [], marker="D", ls="-", color=COLORS["cal"], mfc="white", ms=7,
                      label="Kalibre 6TiSCH — rejimler arası transfer (LORO), %95 PI"),
               Line2D([], [], marker="o", ls="-", color=COLORS["cooja"], ms=4, lw=2.4,
                      label="Cooja referans (seed'ler + ortalama)")]
    fig.legend(handles=handles, loc="upper center", ncol=4, fontsize=8, frameon=False,
               bbox_to_anchor=(0.5, 1.02), labelcolor=INK)
    fig.text(0.01, -0.02, "Pencere: 20–60 dk kararlı durum · K = 10 seed/simülatör/rejim · "
             "Cooja = high-fidelity reference simulator · PI: docs/mathematical_models.md §3.3",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig2(rows, gaps, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    fig = plt.figure(figsize=(15.5, 4.4))
    gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 0.42, 1.3], wspace=0.22)
    comps = [("eb_rate", "EB"), ("dio_rate", "DIO"), ("dao_rate", "DAO"), ("dis_rate", "DIS")]
    ymax = 0
    axs = []
    for i, rg in enumerate(REGIMES):
        ax = fig.add_subplot(gs[0, i])
        style_axes(ax)
        axs.append(ax)
        x = np.arange(len(comps))
        w = 0.36
        for j, (sim, col) in enumerate([("6tisch", COLORS["raw"]), ("cooja", COLORS["cooja"])]):
            mus, los, his = [], [], []
            for key, _ in comps:
                mu, _, lo, hi, _ = ci_t([r[key] for r in rows if r["sim"] == sim and r["regime"] == rg])
                mus.append(mu); los.append(mu - lo); his.append(hi - mu)
            xs = x + (j - 0.5) * (w + 0.02)
            ax.bar(xs, mus, w, color=col, edgecolor="white", linewidth=2)
            ax.errorbar(xs, mus, yerr=[los, his], fmt="none", ecolor=INK, elinewidth=1, capsize=0)
            ymax = max(ymax, max(np.array(mus) + np.array(his)))
        ax.set_xticks(x)
        ax.set_xticklabels([c[1] for c in comps], fontsize=8.5, color=INK)
        ax.set_title("Kontrol çerçeveleri — %s\n[çerçeve/düğüm/dk, ort. ± %%95 GA]" % rg,
                     fontsize=9, color=INK, loc="left")
    for ax in axs:
        ax.set_ylim(0, ymax * 1.12)
    axs[0].legend(handles=[Patch(color=COLORS["raw"], label="6TiSCH"),
                           Patch(color=COLORS["cooja"], label="Cooja (reference)")],
                  fontsize=8, frameon=False, loc="upper right")
    ax = fig.add_subplot(gs[0, 3])
    style_axes(ax)
    ax.yaxis.grid(False)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    labels = [("pdr", "PDR"), ("lat_s", "Gecikme"), ("dc_raw", "Görev döngüsü (ham)"),
              ("dc", "Görev döngüsü (normalize)"), ("ctrl_rate", "Kontrol yükü"),
              ("join_mean_s", "Katılım süresi")]
    ys = np.arange(len(labels))[::-1]
    for y, (m, lab) in zip(ys, labels):
        for rg, mk, dy in [("low_load", "o", 0.14), ("high_load", "^", -0.14)]:
            g = gaps.get(m, {}).get(rg)
            if not g:
                continue
            ax.errorbar(g["rel"], y + dy, xerr=[[g["rel"] - g["rel_lo"]], [g["rel_hi"] - g["rel"]]],
                        fmt=mk, ms=7, color=INK, mfc=INK if rg == "low_load" else "white",
                        mec=INK, elinewidth=1.3, capsize=0)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(ys)
    ax.set_yticklabels([l[1] for l in labels], fontsize=8.5, color=INK)
    ax.set_xlabel("Göreli sapma (6TiSCH − Cooja) / Cooja [%]\n(symlog ölçek, %95 bootstrap GA)", fontsize=8, color=INK2)
    ax.set_xscale("symlog", linthresh=10)
    ax.set_title("Yapısal sapma (ham, kalibrasyonsuz)", fontsize=9, color=INK, loc="left")
    ax.legend(handles=[Line2D([], [], marker="o", ls="none", color=INK, label="low_load"),
                       Line2D([], [], marker="^", ls="none", color=INK, mfc="white", label="high_load")],
              fontsize=8, frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.17))
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# =========================== main ===========================================
def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(FIG, exist_ok=True)
    # data-frame length for the tau mapping: mean MAC length of Cooja data-plane frames [PROPOSED]
    cooja_parsed, rows, problems = {}, [], []
    lens = []
    for rg in REGIMES:
        for d in sorted(glob.glob(os.path.join(RUNS, "cooja", rg, "seed_*"))):
            p = parse_cooja(d)
            if p is None or not p["ok"]:
                problems.append(("cooja", rg, d, "missing log or no TEST OK"))
                continue
            cooja_parsed[(rg, d)] = p
            lens += p["frame_len"]
    l_data = float(np.mean(lens)) if lens else 40.0
    for (rg, d), p in cooja_parsed.items():
        r = {"sim": "cooja", "regime": rg, "seed": int(d.rsplit("_", 1)[1])}
        r.update(common_metrics(p, "cooja", root_key=1))
        dc = dc_cooja(p["energ"], p["first_tx"])
        r.update({"dc": dc, "dc_raw": dc})        # Energest already is radio-on time
        rows.append(r)
    for rg in REGIMES:
        for d in sorted(glob.glob(os.path.join(RUNS, "6tisch", rg, "seed_*"))):
            p = parse_6tisch(d)
            if p is None:
                problems.append(("6tisch", rg, d, "missing .dat"))
                continue
            r = {"sim": "6tisch", "regime": rg, "seed": int(d.rsplit("_", 1)[1])}
            r.update(common_metrics(p, "6tisch", root_key=0))
            raw, norm = dc_6tisch(p["radio"], l_data, p["first_tx"], p["sync_ev"])
            n_desync = sum(1 for m, ev in p["sync_ev"].items() if m != 0
                           for t, e in ev if e == -1 and WIN[0] <= t <= T_RUN)
            r["desync_per_node_h"] = n_desync / (N_NODES - 1) / ((T_RUN - WIN[0]) / 3600.0)
            r.update({"dc_raw": raw, "dc": norm, "seed_logged": p["seed"]})
            rows.append(r)
    rows.sort(key=lambda r: (r["sim"], r["regime"], r["seed"]))
    keys = ["sim", "regime", "seed", "n_tx", "n_rx", "pdr", "lat_s", "lat_sf", "lat_med_s", "lat_p95_s", "hops_mean",
            "join_frac_20min", "join_mean_s", "dc_raw", "dc", "eb_rate", "dio_rate", "dao_rate",
            "dis_rate", "ctrl_rate", "ctrl_ratio", "desync_per_node_h"]
    with open(os.path.join(OUT, "per_run.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

    metrics = ["pdr", "lat_s", "lat_sf", "lat_med_s", "lat_p95_s", "hops_mean", "join_frac_20min", "join_mean_s",
               "dc_raw", "dc", "eb_rate", "dio_rate", "dao_rate", "dis_rate", "ctrl_rate", "ctrl_ratio"]
    summary = {"constants": {"window_s": WIN, "warmup_s": T_WARM, "rho": RHO, "l_data_mac_B": l_data,
                             "tau_us": tau_table(l_data)},
               "problems": problems, "dist": {}, "gaps": {}, "calibration": {}}
    for m in metrics:
        for rg in REGIMES:
            for s in ("6tisch", "cooja"):
                mu, sd, lo, hi, n = ci_t([r[m] for r in rows if r["sim"] == s and r["regime"] == rg])
                summary["dist"].setdefault(m, {}).setdefault(rg, {})[s] = dict(mean=mu, sd=sd, lo=lo, hi=hi, n=n)
            a = np.array([r[m] for r in rows if r["sim"] == "6tisch" and r["regime"] == rg], float)
            b = np.array([r[m] for r in rows if r["sim"] == "cooja" and r["regime"] == rg], float)
            a, b = a[~np.isnan(a)], b[~np.isnan(b)]
            if len(a) >= 2 and len(b) >= 2:
                dlt, lo, hi, nu = welch(a, b)
                blo, bhi = boot_diff(a, b)
                bm = b.mean()
                summary["gaps"].setdefault(m, {})[rg] = dict(
                    delta=dlt, welch_lo=lo, welch_hi=hi, nu=nu, boot_lo=blo, boot_hi=bhi,
                    rel=100 * dlt / bm if bm else float("nan"),
                    rel_lo=100 * blo / bm if bm else float("nan"),
                    rel_hi=100 * bhi / bm if bm else float("nan"),
                    p_welch=float(stats.ttest_ind(a, b, equal_var=False).pvalue))
    for m in ("pdr", "lat_s", "dc", "ctrl_rate"):
        summary["calibration"][m] = calibrate(rows, m)
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=float)

    # ---- tables -------------------------------------------------------------
    names = {"pdr": "PDR", "lat_s": "Gecikme [s]", "lat_sf": "Gecikme [slotframe]",
             "lat_p95_s": "Gecikme p95 [s]", "lat_med_s": "Gecikme medyan [s]", "hops_mean": "Ort. hop (alınan)",
             "join_frac_20min": "20 dk'da katılmış oran", "join_mean_s": "Ort. katılım (ilk TX) [s]",
             "dc_raw": "Görev döngüsü — ham", "dc": "Görev döngüsü — normalize",
             "eb_rate": "EB [/düğüm/dk]", "dio_rate": "DIO [/düğüm/dk]", "dao_rate": "DAO [/düğüm/dk]",
             "dis_rate": "DIS [/düğüm/dk]", "ctrl_rate": "Kontrol toplam [/düğüm/dk]",
             "ctrl_ratio": "Kontrol oranı O"}
    pct = {"pdr", "dc_raw", "dc", "join_frac_20min", "ctrl_ratio"}

    def f(v, m):
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return "—"
        return ("%.2f%%" % (100 * v)) if m in pct else ("%.3f" % v)

    L = []
    L.append("### Tablo A — 10-seed dağılımları (ortalama ± sd [%95 GA]) ve fark testleri\n")
    L.append("| Metrik | Rejim | 6TiSCH | Cooja (reference) | Δ = 6TiSCH − Cooja [Welch %95 GA] | Göreli Δ [bootstrap %95 GA] | p (Welch) |")
    L.append("|---|---|---|---|---|---|---|")
    for m in metrics:
        for rg in REGIMES:
            a = summary["dist"][m][rg]["6tisch"]; b = summary["dist"][m][rg]["cooja"]
            g = summary["gaps"].get(m, {}).get(rg)
            L.append("| %s | %s | %s ± %s [%s, %s] | %s ± %s [%s, %s] | %s | %s | %s |" % (
                names[m], rg, f(a["mean"], m), f(a["sd"], m), f(a["lo"], m), f(a["hi"], m),
                f(b["mean"], m), f(b["sd"], m), f(b["lo"], m), f(b["hi"], m),
                ("%s [%s, %s]" % (f(g["delta"], m), f(g["welch_lo"], m), f(g["welch_hi"], m))) if g else "—",
                ("%+.1f%% [%+.1f, %+.1f]" % (g["rel"], g["rel_lo"], g["rel_hi"])) if g else "—",
                ("%.2g" % g["p_welch"]) if g else "—"))
    L.append("\n### Tablo B — Kalibrasyon öncesi/sonrası hata ve %95 PI kapsamı (Cooja koşuları hedef)\n")
    L.append("| Metrik | Ham 6TiSCH MAE / RMSE | Kalibre (LOSO, rejim içi) MAE / RMSE | PI kapsama (LOSO) | Kalibre (LORO, transfer) MAE / RMSE | PI kapsama (LORO) | β₁ (yük eğimi, dönüştürülmüş) [%95 bootstrap] |")
    L.append("|---|---|---|---|---|---|---|")
    for m in ("pdr", "lat_s", "dc", "ctrl_rate"):
        c = summary["calibration"][m]; e = c["errors"]
        mm = m if m != "dc" else "dc"
        def ff(v):
            return f(v, mm)
        b1 = c.get("beta1_transformed")
        L.append("| %s | %s / %s | %s / %s | %s (n=%d) | %s / %s | %s (n=%d) | %s |" % (
            names[m], ff(e["raw"]["MAE"]), ff(e["raw"]["RMSE"]), ff(e["loso"]["MAE"]), ff(e["loso"]["RMSE"]),
            "%.0f%%" % (100 * e["loso"]["coverage95"]), e["loso"]["n"],
            ff(e["loro"]["MAE"]), ff(e["loro"]["RMSE"]), "%.0f%%" % (100 * e["loro"]["coverage95"]),
            e["loro"]["n"],
            ("%.3f [%.3f, %.3f]" % (b1["est"], b1["ci95"][0], b1["ci95"][1])) if b1 else "—"))
    L.append("\n### Tablo C — Kalibre tahmin ve %95 PI (rejim başına)\n")
    L.append("| Metrik | Rejim | Ham 6TiSCH ort. | Kalibre LOSO ort. [ort. %95 PI] | Kalibre LORO [%95 PI] | Cooja ort. |")
    L.append("|---|---|---|---|---|---|")
    for m in ("pdr", "lat_s", "dc", "ctrl_rate"):
        for rg, pr in summary["calibration"][m]["per_regime"].items():
            L.append("| %s | %s | %s | %s [%s, %s] | %s [%s, %s] | %s |" % (
                names[m], rg, f(pr["y6_mean"], m), f(pr["loso_mean"][0], m), f(pr["loso_mean"][1], m),
                f(pr["loso_mean"][2], m), f(pr["loro"][0], m), f(pr["loro"][1], m), f(pr["loro"][2], m),
                f(pr["yc_mean"], m)))
    open(os.path.join(OUT, "tables.md"), "w").write("\n".join(L) + "\n")

    fig1(rows, summary["calibration"], os.path.join(FIG, "fig1_raw_vs_calibrated.png"))
    fig2(rows, summary["gaps"], os.path.join(FIG, "fig2_structural_gap_breakdown.png"))
    n = defaultdict(int)
    for r in rows:
        n[(r["sim"], r["regime"])] += 1
    print("runs parsed:", dict(n), "problems:", len(problems), "l_data_mac_B=%.1f" % l_data)


if __name__ == "__main__":
    main()
