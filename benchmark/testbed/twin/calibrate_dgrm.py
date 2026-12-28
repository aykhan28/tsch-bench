#!/usr/bin/env python3
"""Fit the per-link reception ratios of the DGRM twin to a testbed run.  [PROPOSED]

  python3 benchmark/testbed/twin/calibrate_dgrm.py <testbed_run_dir> --iters 6 --seeds 8 -P 4

<testbed_run_dir> is a testbed run already converted to the Cooja log format (to_cooja_log.py), here pilot 2
(experiment 467263, Minimal, R1_light). Target statistic: for every ordered node pair (s, d) the share of the
frames s sent in broadcast cells (EB, DIO, DIS) that d logged as received, B(s, d) (link_stats.py). This is not the
bare link PRR: it also contains collisions in the shared cell, half-duplex and the time d was not synchronised.
The twin is therefore run with the same firmware, scheduler (Minimal) and load (R1) as the pilot, and the link ratio
p(s, d) is adjusted until the twin's own B(s, d), measured the same way, matches the testbed's:

  p <- clip(p * ((B_tb + e) / (B_sim + e)) ** 0.7, 0, 1),  e = 0.01, B_sim pooled over the seeds of one iteration

B is taken while d was associated (link_stats.py bc_sync), so that the sync state of d, which the twin has to produce
by itself, is not folded into the link. Pairs with fewer than MIN_N such frames are not fitted. Start:
p = min(1, 1.6 * B_tb). Pairs with p < gen_twin.EDGE_MIN get no edge (they neither deliver nor interfere: a crude
stand-in for the capture effect, which Cooja does not model). Unicast ACK success per link, hop counts and the KPIs are NOT fitted: they are the validation
(validate_twin.py). Writes links_dgrm.json (final p, B_tb, B_sim per pair, fit error per iteration).
"""
import argparse
import json
import math
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(WS, "benchmark"))
sys.path.insert(0, HERE)
from adapters import ADAPTERS, RunSpec      # noqa: E402
from adapters import cooja                  # noqa: E402,F401
import gen_twin                             # noqa: E402
import link_stats                           # noqa: E402

E = 0.01


KEY = "bc_sync"   # fit target: reception share while the receiver is associated (link_stats.py)
MIN_N = 20        # pairs with fewer frames sent while the receiver was associated are not fitted (kept as they are)


def ratios(st):
    return {k: (x / n if n else 0.0) for k, (x, n) in st[KEY].items()}


def counts(st):
    return {k: n for k, (x, n) in st[KEY].items()}


def pooled(stats):
    acc = {}
    for st in stats:
        for k, (x, n) in st[KEY].items():
            a = acc.setdefault(k, [0, 0])
            a[0] += x
            a[1] += n
    return {k: (x / n if n else 0.0) for k, (x, n) in acc.items()}


def load_race(spec):
    """Cooja adds motes on its simulation thread (Simulation.addMote), so DirectedGraphMedium.setConfigXML can run
    before the motes exist ("Can not find mote with id"). The run never started; loading it again is safe."""
    out = os.path.join(spec.outdir, "run.stdout")
    if not os.path.exists(out):
        return False
    txt = open(out, errors="replace").read()
    return (("Exception when loading simulation" in txt and "DirectedGraphMedium.setConfigXML" in txt)
            or '"this.scriptThread" is null' in txt)   # known Cooja shutdown NPE: repeat the run


def run_retry(spec, tries=5):
    for _ in range(tries):
        meta = ADAPTERS["cooja"].run(spec)
        if meta["exit_code"] == 0 or not load_race(spec):
            return meta
    return meta


def run_twin(links, it, seeds, workdir, P, edge_min, profile="R1_light", medium=None, submission="minimal"):
    exp = os.path.join(workdir, "it%d" % it if isinstance(it, int) else it)
    medium = medium or gen_twin.dgrm_xml(links, edge_min=edge_min)
    sc = gen_twin.materialize("dgrm_cal", medium, {"model": "DGRM_measured"},
                              outdir=os.path.join(exp, "exp"), scen_dir=os.path.join(exp, "scen"))
    sub = json.load(open(os.path.join(WS, "benchmark", "submissions", submission, "submission.json")))
    specs = [RunSpec(sc, profile, s, sub, os.path.join(exp, "runs", "seed_%d" % s)) for s in seeds]
    with ThreadPoolExecutor(P) as ex:
        metas = list(ex.map(run_retry, specs))
    bad = [m for m in metas if m["exit_code"] != 0]
    if bad:
        raise SystemExit("cooja failed: %s" % bad[0])
    return [link_stats.parse(s.outdir) for s in specs]


def err(tb, sim, ks=None):
    ks = sorted(ks or tb)
    d = [sim.get(k, 0.0) - tb[k] for k in ks]
    return {"mae": sum(abs(x) for x in d) / len(d), "rmse": math.sqrt(sum(x * x for x in d) / len(d)),
            "bias": sum(d) / len(d)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("testbed_run", nargs="+", help="converted testbed run dirs, each as dir[:submission[:profile]] "
                    "(default minimal:R1_light); the twin is run with the same submission and profile for each")
    ap.add_argument("--unicast", action="store_true", help="also fit unicast ACK success per link (split between the "
                    "two directions of the link)")
    ap.add_argument("--iters", type=int, default=6)
    ap.add_argument("--seeds", type=int, default=8)
    ap.add_argument("-P", type=int, default=4)
    ap.add_argument("--workdir", default="/tmp/twin_cal")
    ap.add_argument("--out", default=os.path.join(HERE, "links_dgrm.json"))
    ap.add_argument("--edge-min", type=float, default=gen_twin.EDGE_MIN, help="no DGRM edge below this ratio")
    ap.add_argument("--udgm", help="comma-separated UDGM ranges (m) to grid instead of fitting DGRM links")
    ap.add_argument("--udgm-rx", type=float, default=0.3, help="UDGM success ratio at the range")
    ap.add_argument("--start", help="link file to start from (warm start) instead of 1.6 * B_tb")
    a = ap.parse_args()
    pilots = []
    for arg in a.testbed_run:
        d, sub, pr = (arg.split(":") + ["minimal", "R1_light"])[:3] if ":" in arg else (arg, "minimal", "R1_light")
        st_ = link_stats.parse(d)
        pilots.append({"dir": d, "submission": sub, "profile": pr, "b": ratios(st_), "n": counts(st_),
                       "uc": {k: ok / n for k, (ok, n) in st_["uc"].items() if n >= 30}})
    nodes = link_stats.parse(pilots[0]["dir"])["nodes"]
    pairs = ["%d>%d" % (s, d) for s in nodes for d in nodes if s != d]
    for pl in pilots:
        for k in pairs:
            pl["b"].setdefault(k, 0.0)
        pl["fit"] = {k for k in pairs if pl["n"].get(k, 0) >= MIN_N}
    tb, tb_n = pilots[0]["b"], pilots[0]["n"]
    fit = sorted(set().union(*[pl["fit"] for pl in pilots]))
    p = {k: min(1.0, 1.6 * max(pl["b"][k] for pl in pilots)) for k in pairs}
    if a.start:
        p.update(json.load(open(a.start))["ratio"])
    seeds = list(range(9001, 9001 + a.seeds))           # calibration seeds, disjoint from the campaign seeds
    hist = []
    shutil.rmtree(a.workdir, ignore_errors=True)
    if a.udgm:   # geometry-only disk twin: grid over the range, same fit target
        res = []
        for r in [float(x) for x in a.udgm.split(",")]:
            sim = pooled(run_twin(None, "udgm_%g" % r, seeds, a.workdir, a.P, None,
                                  medium=gen_twin.udgm_xml(r, 2 * r, a.udgm_rx)))
            e = dict(err(tb, sim, fit), tx_range_m=r, interference_range_m=2 * r, rx_ratio_at_range=a.udgm_rx)
            res.append(e)
            print("UDGM tx %.1f m  MAE %.3f  RMSE %.3f  bias %+.3f" % (r, e["mae"], e["rmse"], e["bias"]), flush=True)
        json.dump({"description": "UDGM range grid against the testbed pilot (calibrate_dgrm.py --udgm)", "target": KEY,
                   "calibration_seeds": seeds, "grid": res}, open(a.out, "w"), indent=1)
        return
    sims = {}
    for it in range(a.iters + 1):
        logf = {k: [] for k in pairs}
        row = {"iter": it}
        for i, pl in enumerate(pilots):
            runs = run_twin(p, "it%d_%d" % (it, i), seeds, a.workdir, a.P, a.edge_min, pl["profile"], submission=pl["submission"])
            sim = pooled(runs)
            sims[i] = sim
            e = err(pl["b"], sim, sorted(pl["fit"]))
            uc_sim = {}
            for r in runs:
                for k, (ok, n) in r["uc"].items():
                    u = uc_sim.setdefault(k, [0, 0])
                    u[0] += ok
                    u[1] += n
            uc_sim = {k: ok / n for k, (ok, n) in uc_sim.items() if n >= 30}
            ucd = [uc_sim[k] - v for k, v in pl["uc"].items() if k in uc_sim]
            row["%s_%s" % (pl["submission"], pl["profile"])] = dict(e, uc_mae=sum(map(abs, ucd)) / len(ucd) if ucd else None,
                                                                    uc_bias=sum(ucd) / len(ucd) if ucd else None)
            print("iter %d %-9s bc MAE %.3f bias %+.3f | uc MAE %s bias %s" % (it, pl["submission"], e["mae"], e["bias"],
                  "%.3f" % row["%s_%s" % (pl["submission"], pl["profile"])]["uc_mae"] if ucd else "-",
                  "%+.3f" % row["%s_%s" % (pl["submission"], pl["profile"])]["uc_bias"] if ucd else "-"), flush=True)
            for k in pl["fit"]:
                logf[k].append(math.log((pl["b"][k] + E) / (sim.get(k, 0.0) + E)))
            if a.unicast:
                for k, v in pl["uc"].items():
                    if k in uc_sim and k in logf:
                        f = 0.5 * math.log((v + E) / (uc_sim[k] + E))
                        s_, d_ = k.split(">")
                        logf[k].append(f)
                        logf["%s>%s" % (d_, s_)].append(f)
        hist.append(row)
        if it == a.iters:
            break
        p = {k: (min(1.0, max(0.0, p[k] * math.exp(0.7 * sum(v) / len(v)))) if v else p[k]) for k, v in logf.items()}
    sim = sims[0]
    json.dump({"description": "DGRM link reception ratios of the Grenoble twin, fitted to the testbed pilots in testbed_runs "
                              "by calibrate_dgrm.py. ratio = Cooja edge ratio; b_testbed / b_twin = broadcast-cell reception share "
                              "(fit target) in the testbed and in the twin's last iteration.",
               "testbed_runs": [{"dir": os.path.basename(pl["dir"].rstrip("/")), "submission": pl["submission"],
                                 "profile": pl["profile"]} for pl in pilots], "unicast_fitted": a.unicast,
               "calibration_seeds": seeds,
               "target": KEY, "fitted_pairs": len(fit), "min_frames": MIN_N, "edge_min_ratio": a.edge_min,
               "iterations": hist, "ratio": {k: round(p[k], 4) for k in pairs},
               "b_testbed": {k: round(tb[k], 4) for k in pairs}, "b_twin": {k: round(sim.get(k, 0.0), 4) for k in pairs}},
              open(a.out, "w"), indent=0)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
