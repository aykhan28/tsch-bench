#!/usr/bin/env python3
"""Score FIT IoT-LAB testbed runs with the benchmark's KPI code and compare them with the Cooja twin.  [PROPOSED]

  python3 benchmark/testbed/iotlab/score_testbed.py LOGS [LOGS ...] [--plan benchmark/testbed/iotlab/runs_all.txt]
          [--out DIR] [--with-pilots] [--twin SCENARIO ...] [--no-figure]

LOGS is a logs/ directory as run_campaign.sh writes it on the frontend (logs/<scenario>/<submission>/<profile>/
rep_<n>/{serial.log,meta.json}, plus logs/not_run_<exp_id>.txt), or a directory that holds such logs/ directories
(e.g. one per pilot). Several days can be given at once; every run is identified by (experiment, scenario,
submission, profile, repetition), so the pilots' rep_0 runs do not overwrite each other and a run copied twice is
counted once.

Every run gets one status:
  scored        converted (to_cooja_log.py) and scored with harness/kpi.py exactly as a Cooja run
                (same parser, same v2 collapse rule)
  failed        meta.json "ok": 0 (flash or reset failed on the frontend); not scored
  interrupted   a run directory without meta.json: cut short by the end of the experiment, or still running when
                the logs were copied; not scored
  left out      could not be converted or scored (silent node, missing boot line, duplicated firmware id, serial
                output that stops early, no KPIs); the reason is listed
  not run       in a not_run_<exp_id>.txt list and never run in a later experiment (did not fit in the time left)
  missing       in --plan, but neither a run directory nor a not_run entry exists (e.g. logs not copied yet)

The node set of each run is read from its meta.json and matched with the twin's node files: "142" = the pilot set
(root m3-135, with m3-142), "143" = the campaign set from 2026-12-29 (m3-143 in place of m3-142). Each set is
compared with its own twin: grenoble16_dgrm for 142, grenoble16_143_dgrm for 143, each with the published Orchestra
hash and, for Orchestra RB/SB/link-based, with the testbed's address-byte hash (case_studies/twin_hash). Runs of any
other node set (pilot 1) are scored but not compared. Pilot runs (rep_0) are compared only with --with-pilots.
The firmware node id of every board is checked against the uid in the twin's node file.

Outputs (default benchmark/results/testbed/):
  iotlab_runs.jsonl     one record per scored run (KPIs, experiment, node set, firmware-vs-uid check)
  iotlab_status.md      every run and its status, and per cell planned / scored / not scored
  iotlab_vs_twin.md     the comparison table: not healthy k/n with Jeffreys 95 % intervals, Fisher's exact p of
                        testbed against the twin, medians over all runs (PDR against the offered load, latency, duty
                        cycle) and over healthy runs; tree16_v3 Cooja as the regular-topology reference
  iotlab_vs_twin.json   the same numbers, machine-readable
  fig_testbed_vs_twin.png   not-healthy fraction per cell and per-run PDR against the offered load
"""
import argparse
import glob
import json
import math
import os
import statistics
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, "..", ".."))
TWIN_DIR = os.path.join(BENCH, "testbed", "twin")
sys.path.insert(0, BENCH)
sys.path.insert(0, HERE)
from to_cooja_log import convert, node_order, read_meta   # noqa: E402

OUT = os.path.join(BENCH, "results", "testbed")
MET = [("pdr_offered", "%.3f"), ("lat_s", "%.2f"), ("dc", "%.4f")]
NODE_SETS = {"142": ("grenoble16_nodes.json", "grenoble16_dgrm", "_twin_tbhash"),
             "143": ("grenoble16_nodes_143.json", "grenoble16_143_dgrm", "_twin143_tbhash")}
TBHASH = {"orchestra": "rb", "orchestra_sender": "sb", "orchestra_link": "link"}
STATUS_ORDER = ["scored", "left out", "failed", "interrupted", "not run", "missing"]


# ---------------------------------------------------------------- statistics (scipy if present, else pure Python)
def _betainc(a, b, x):
    """Regularized incomplete beta I_x(a, b) (Lentz continued fraction)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    if x > (a + 1) / (a + b + 2):
        return 1.0 - _betainc(b, a, 1 - x)
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    tiny = 1e-300
    c, d = 1.0, 1.0 - (a + b) * x / (a + 1)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    f = d
    for m in range(1, 300):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                    -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 + num * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + num / c
            c = c if abs(c) > tiny else tiny
            f *= c * d
        if abs(c * d - 1.0) < 1e-12:
            break
    return math.exp(lbt) * f / a


def beta_ppf(q, a, b):
    try:
        from scipy.stats import beta
        return float(beta.ppf(q, a, b))
    except ImportError:
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _betainc(a, b, mid) < q else (lo, mid)
        return (lo + hi) / 2


def jeffreys(k, n):
    if n == 0:
        return None, None
    return (0.0 if k == 0 else beta_ppf(0.025, k + .5, n - k + .5),
            1.0 if k == n else beta_ppf(0.975, k + .5, n - k + .5))


def fisher_p(k1, n1, k2, n2):
    """Two-sided Fisher's exact test on [[k1, n1-k1], [k2, n2-k2]] (sum over tables no more likely than the observed)."""
    if not n1 or not n2:
        return None
    K, N = k1 + k2, n1 + n2

    def pmf(x):
        return math.comb(n1, x) * math.comb(n2, K - x) / math.comb(N, K)
    obs = pmf(k1)
    return min(1.0, sum(pmf(x) for x in range(max(0, K - n2), min(K, n1) + 1) if pmf(x) <= obs * (1 + 1e-7)))


def med(vals):
    v = [x for x in vals if x is not None]
    return statistics.median(v) if v else None


def summary(kpis):
    n = len(kpis)
    k = sum(int(x["collapse"]) for x in kpis)
    lo, hi = jeffreys(k, n)
    s = {"n": n, "not_healthy": k, "not_formed": sum(x.get("state") == "not_formed" for x in kpis),
         "jeffreys95": [lo, hi], "median_all": {}, "median_healthy": {},
         "pdr_offered_runs": [x.get("pdr_offered") for x in kpis]}
    for m, _ in MET:
        s["median_all"][m] = med([x.get(m) for x in kpis])
        s["median_healthy"][m] = med([x.get(m) for x in kpis if not x["collapse"]])
    return s


# ---------------------------------------------------------------- inputs
def node_sets():
    out = {}
    for key, (f, _, _) in NODE_SETS.items():
        d = json.load(open(os.path.join(TWIN_DIR, f)))
        out[key] = {n["node"]: int(n["uid"], 16) for n in d["nodes"]}
    return out


def which_set(order, sets):
    for key, uids in sets.items():
        if set(order) == set(uids) and order[0] == "m3-135":
            return key
    return "other"


def log_roots(paths):
    """Each path is a logs/ directory itself, or holds logs/ directories (up to 3 levels down)."""
    roots = []
    for p in paths:
        p = os.path.abspath(p)
        if glob.glob(os.path.join(p, "*", "*", "*", "rep_*")) or glob.glob(os.path.join(p, "not_run_*.txt")):
            roots.append(p)
        else:
            for depth in range(1, 4):
                roots += [x for x in glob.glob(os.path.join(p, *(["*"] * (depth - 1)), "logs")) if os.path.isdir(x)]
    return sorted(set(roots))


def read_plan(path):
    plan = []
    for line in open(path):
        f = line.split("#", 1)[0].split()
        if len(f) == 4:
            plan.append((f[0], f[1], f[2], int(f[3])))
    return list(dict.fromkeys(plan))   # runs_all.txt repeats a few lines; a run is planned once


def read_not_run(root):
    out = []
    for f in sorted(glob.glob(os.path.join(root, "not_run_*.txt"))):
        exp = os.path.basename(f)[len("not_run_"):-len(".txt")]
        for line in open(f):
            x = line.split()
            if len(x) == 4:
                out.append({"key": (x[0], x[1], x[2], int(x[3])), "exp_id": exp})
    return out


def _reason(e):
    return str(e).split(": ", 1)[-1]


def score_dir(d, sets, runs_root):
    """-> (status, record)."""
    sc, sub, pr, rep = d.split(os.sep)[-4:]
    rep = int(rep.split("_")[1])
    base = {"scenario": sc, "submission": sub, "profile": pr, "rep": rep, "dir": d}
    try:
        meta = read_meta(d)
    except SystemExit as e:
        st = "interrupted" if not os.path.exists(os.path.join(d, "meta.json")) else "left out"
        return st, dict(base, reason=_reason(e))
    base.update(exp_id=meta.get("exp_id"), t0_epoch=meta.get("t0_epoch"))
    if (meta["scenario"], meta["submission"], meta["profile"], int(meta["rep"])) != (sc, sub, pr, rep):
        return "left out", dict(base, reason="meta.json names another run (%s %s %s rep %s)"
                                % (meta["scenario"], meta["submission"], meta["profile"], meta["rep"]))
    base["node_set"] = which_set(node_order(meta), sets)
    if not meta.get("ok"):
        return "failed", dict(base, reason="flash or reset failed (meta.json ok = 0)")
    dst = os.path.join(runs_root, sc, sub, "iotlab", pr, "exp%s_rep%d" % (meta.get("exp_id"), rep))
    try:
        _, fw = convert(d, dst, meta)
    except SystemExit as e:
        return "left out", dict(base, reason=_reason(e))
    except Exception as e:   # a malformed log must not stop the other runs
        return "left out", dict(base, reason="conversion error: %r" % e)
    if base["node_set"] in sets:
        uids = sets[base["node_set"]]
        base["uid_mismatch"] = sorted(n for n in fw if uids.get(n) != fw[n])
    scenario_file = os.path.join(BENCH, "scenarios", sc + ".json")
    if not os.path.exists(scenario_file):
        return "left out", dict(base, reason="unknown scenario %s" % sc)
    from harness.kpi import run_kpis
    try:
        k = run_kpis(json.load(open(scenario_file)), "cooja", dst, pr)
    except Exception as e:
        return "left out", dict(base, reason="KPI error: %r" % e)
    if k is None:
        return "left out", dict(base, reason="no KPIs (log incomplete)")
    return "scored", dict(base, sim="iotlab", kpi=k)


def collect(paths, plan_file=None, runs_root=None):
    sets = node_sets()
    runs_root = runs_root or os.path.join(BENCH, "results", "runs")
    roots = log_roots(paths)
    entries, seen = [], set()
    for root in roots:
        for d in sorted(glob.glob(os.path.join(root, "*", "*", "*", "rep_*"))):
            st, r = score_dir(d, sets, runs_root)
            r["status"] = st
            if r.get("exp_id") is not None:
                ident = (r["scenario"], r["submission"], r["profile"], r["rep"], str(r["exp_id"]), r.get("t0_epoch"))
                if ident in seen:   # the same run copied twice
                    continue
                seen.add(ident)
            entries.append(r)
    have = {(r["scenario"], r["submission"], r["profile"], r["rep"]) for r in entries}
    nr = defaultdict(list)
    for root in roots:
        for x in read_not_run(root):
            nr[x["key"]].append(x["exp_id"])
    for key, exps in sorted(nr.items()):
        if key not in have:
            entries.append({"scenario": key[0], "submission": key[1], "profile": key[2], "rep": key[3],
                            "status": "not run", "reason": "did not fit in experiment %s" % "+".join(sorted(set(exps)))})
            have.add(key)
    plan = read_plan(plan_file) if plan_file else []
    for key in plan:
        if key not in have:
            entries.append({"scenario": key[0], "submission": key[1], "profile": key[2], "rep": key[3],
                            "status": "missing", "reason": "planned, no run directory and no not_run entry"})
    return roots, entries, plan


def sim_runs(path, sim=None):
    if not os.path.exists(path):
        return []
    rs = [json.loads(x) for x in open(path) if x.strip()]
    return [r for r in rs if r.get("kpi") and (sim is None or r.get("sim") == sim)]


def references(scenario, sub, pr, node_set, extra_twins=()):
    """{label: [kpi, ...]}: the twin of this node set (published and testbed hash), extra twins, Cooja on the scenario."""
    ref = {}
    if node_set in NODE_SETS:
        _, tw, suffix = NODE_SETS[node_set]
        ref["twin"] = [r["kpi"] for r in sim_runs(os.path.join(BENCH, "results", tw, sub, "runs.jsonl"))
                       if r["profile"] == pr]
        ref["twin_tbhash"] = [r["kpi"] for r in sim_runs(os.path.join(
            BENCH, "case_studies", "results", "twin_hash", tw, TBHASH[sub] + suffix, "runs.jsonl"))
            if r["profile"] == pr] if sub in TBHASH else []
    for tw in extra_twins:
        ref[tw] = [r["kpi"] for r in sim_runs(os.path.join(BENCH, "results", tw, sub, "runs.jsonl")) if r["profile"] == pr]
    ref["cooja_" + scenario] = [r["kpi"] for r in sim_runs(os.path.join(BENCH, "results", scenario, sub, "runs.jsonl"),
                                                           "cooja") if r["profile"] == pr]
    return ref


def compare(entries, with_pilots=False, extra_twins=()):
    cells = defaultdict(list)
    for r in entries:
        if r["status"] == "scored" and r.get("node_set") in NODE_SETS and (with_pilots or r["rep"] > 0):
            cells[(r["scenario"], r["submission"], r["profile"], r["node_set"])].append(r)
    out = []
    for (sc, sub, pr, ns), rs in sorted(cells.items(), key=lambda kv: (kv[0][0], kv[0][3], kv[0][1], kv[0][2])):
        rs.sort(key=lambda r: (r["rep"], str(r.get("exp_id"))))
        tb = summary([r["kpi"] for r in rs])
        row = {"scenario": sc, "submission": sub, "profile": pr, "node_set": ns, "twin": NODE_SETS[ns][1],
               "testbed": tb, "ref": {},
               "testbed_runs": [dict({"exp_id": r.get("exp_id"), "rep": r["rep"], "state": r["kpi"]["state"]},
                                     **{m: r["kpi"].get(m) for m, _ in MET}) for r in rs]}
        for lab, ks in references(sc, sub, pr, ns, extra_twins).items():
            s = summary(ks)
            s["fisher_p_vs_testbed"] = fisher_p(tb["not_healthy"], tb["n"], s["not_healthy"], s["n"]) if s["n"] else None
            row["ref"][lab] = s
        out.append(row)
    return out


# ---------------------------------------------------------------- outputs
def fmt_kn(s):
    if not s or not s["n"]:
        return "—"
    lo, hi = s["jeffreys95"]
    return "%d/%d%s [%.2f, %.2f]" % (s["not_healthy"], s["n"], " (%d nf)" % s["not_formed"] if s["not_formed"] else "", lo, hi)


def fmt_med(s, which):
    if not s or not s["n"]:
        return "—"
    return " · ".join(f % s[which][m] if s[which][m] is not None else "—" for m, f in MET)


def fmt_p(p):
    return "—" if p is None else ("%.2f" % p if p >= 0.01 else "%.3f" % p)


def write_status(entries, plan, roots, out):
    cnt = defaultdict(int)
    for r in entries:
        cnt[r["status"]] += 1
    L = ["# Testbed runs: status", "", "Logs read: " + (", ".join("`%s`" % os.path.relpath(r) for r in roots) or "none"), "",
         "Runs: " + (", ".join("%s %d" % (s, cnt[s]) for s in STATUS_ORDER if cnt[s]) or "none"), ""]
    if plan:
        L += ["## Per cell of the run list", "",
              "| Scenario | Scheduler | Profile | planned | scored | not healthy | not scored |", "|---|---|---|---|---|---|---|"]
        for c in sorted({k[:3] for k in plan}):
            reps = sorted(k[3] for k in plan if k[:3] == c)
            es = [r for r in entries if (r["scenario"], r["submission"], r["profile"]) == c and r["rep"] in reps]
            sc = [r for r in es if r["status"] == "scored"]
            other = defaultdict(int)
            for r in es:
                if r["status"] != "scored":
                    other[r["status"]] += 1
            L.append("| %s | %s | %s | %d | %d | %d | %s |" % (c + (len(reps), len({r["rep"] for r in sc}),
                     sum(r["kpi"]["collapse"] for r in sc), ", ".join("%s %d" % (s, other[s]) for s in STATUS_ORDER if other[s]) or "—")))
        L.append("")
    L += ["## Every run", "", "| Scenario | Scheduler | Profile | rep | experiment | node set | status | state / reason |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sorted(entries, key=lambda r: (r["scenario"], r["submission"], r["profile"], r["rep"], str(r.get("exp_id")))):
        if r["status"] == "scored":
            k = r["kpi"]
            why = "%s (PDR vs offered %.3f, latency %s s)" % (k["state"], k["pdr_offered"],
                                                               "%.2f" % k["lat_s"] if k.get("lat_s") is not None else "—")
        else:
            why = r.get("reason", "")
        if r.get("uid_mismatch"):
            why += "; firmware node id differs from the uid in the node list for " + ", ".join(r["uid_mismatch"])
        L.append("| %s | %s | %s | %d | %s | %s | %s | %s |" % (r["scenario"], r["submission"], r["profile"], r["rep"],
                 r.get("exp_id", "—"), r.get("node_set", "—"), r["status"], why))
    open(os.path.join(out, "iotlab_status.md"), "w").write("\n".join(L) + "\n")


def write_compare(rows, out, extra_twins=()):
    labs = ["twin", "twin_tbhash"] + list(extra_twins)
    ex_head = "".join(" %s | p |" % t for t in extra_twins)
    L = ["# Testbed (FIT IoT-LAB M3, Grenoble) vs Cooja twin", "",
         "Not healthy k/n [Jeffreys 95 %] under the v2 rule (nf = not formed); p = Fisher's exact test of the testbed",
         "against that column. Twin = Cooja twin of the same 16 nodes (`docs/COOJA_TWIN_GRENOBLE.md`): grenoble16_dgrm",
         "for the pilot set (nodes 142), grenoble16_143_dgrm for the campaign set (nodes 143, m3-143 in place of m3-142).",
         "Testbed hash = Orchestra cells from the boards' address bytes, as on the testbed. tree16_v3 Cooja = the",
         "benchmark's regular 16-node tree.", "", "## Outcome", "",
         "| Scheduler | Profile | Nodes | Testbed | Twin | p | Twin, testbed hash | p |%s tree16_v3 Cooja |" % ex_head,
         "|---|---|---|---|---|---|---|---|" + "---|---|" * len(extra_twins) + "---|"]
    for r in rows:
        cells = []
        for lab in labs:
            s = r["ref"].get(lab)
            cells += [fmt_kn(s), fmt_p(s.get("fisher_p_vs_testbed")) if s and s["n"] else "—"]
        L.append("| %s | %s | %s | %s | %s | %s |" % (r["submission"], r["profile"], r["node_set"], fmt_kn(r["testbed"]),
                 " | ".join(cells), fmt_kn(r["ref"].get("cooja_" + r["scenario"]))))
    for which, title in (("median_all", "Medians over all runs"), ("median_healthy", "Medians over healthy runs")):
        L += ["", "## %s: PDR against the offered load · latency [s] · duty cycle" % title, "",
              "| Scheduler | Profile | Nodes | Testbed | Twin | Twin, testbed hash |%s tree16_v3 Cooja |"
              % "".join(" %s |" % t for t in extra_twins),
              "|---|---|---|---|---|---|" + "---|" * len(extra_twins) + "---|"]
        for r in rows:
            L.append("| %s | %s | %s | %s | %s | %s |" % (r["submission"], r["profile"], r["node_set"], fmt_med(r["testbed"], which),
                     " | ".join(fmt_med(r["ref"].get(lab), which) for lab in labs), fmt_med(r["ref"].get("cooja_" + r["scenario"]), which)))
    L += ["", "## Testbed runs", "", "| Scheduler | Profile | Nodes | experiment | rep | state | PDR vs offered | latency [s] | duty cycle |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        for t in r["testbed_runs"]:
            L.append("| %s | %s | %s | %s | %d | %s | %s |" % (r["submission"], r["profile"], r["node_set"], t["exp_id"], t["rep"],
                     t["state"], " | ".join(f % t[m] if t[m] is not None else "—" for m, f in MET)))
    if not rows:
        L += ["", "No scored campaign run with a known node set (pilots need --with-pilots)."]
    open(os.path.join(out, "iotlab_vs_twin.md"), "w").write("\n".join(L) + "\n")
    json.dump(rows, open(os.path.join(out, "iotlab_vs_twin.json"), "w"), indent=1)
    return L


def figure(rows, out):
    if not rows:
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    series = [("testbed", "Testbed (IoT-LAB)", "#257de0", "o"), ("twin", "Twin", "#f47230", "s"),
              ("twin_tbhash", "Twin, testbed hash", "#00b894", "D"), ("cooja", "tree16_v3 Cooja", "#8c8c8c", "^")]
    short = {"minimal": "Minimal", "orchestra": "Orch. RB", "orchestra_sender": "Orch. SB",
             "orchestra_link": "Orch. link", "orchestra_fix3355": "RB #3355"}
    labels = ["%s\n%s%s" % (short.get(r["submission"], r["submission"]), r["profile"].split("_")[0],
                            "" if r["node_set"] == "143" else " (142)") for r in rows]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(max(6.5, 0.95 * len(rows) + 2), 6.0), sharex=True)
    w, named = 0.2, set()
    for j, (key, name, col, mk) in enumerate(series):
        for i, r in enumerate(rows):
            s = r["testbed"] if key == "testbed" else r["ref"].get("cooja_" + r["scenario"] if key == "cooja" else key)
            if not s or not s["n"]:
                continue
            x = i + (j - 1.5) * w
            f = s["not_healthy"] / s["n"]
            lo, hi = s["jeffreys95"]
            a1.errorbar(x, f, yerr=[[f - lo], [hi - f]], fmt=mk, color=col, ms=5.5, lw=1.5, capsize=0,
                        label=None if key in named else name)
            named.add(key)
            a1.annotate("n=%d" % s["n"], (x, hi), textcoords="offset points", xytext=(0, 3), ha="center",
                        fontsize=5.5, color="#666666")
            vals = [v for v in s["pdr_offered_runs"] if v is not None]
            a2.scatter([x] * len(vals), vals, s=16 if key == "testbed" else 9, color=col, marker=mk,
                       alpha=1.0 if key == "testbed" else 0.45, edgecolors="white", linewidths=0.4,
                       zorder=3 if key == "testbed" else 2)
    a1.set_ylabel("not healthy (fraction of runs)", fontsize=8)
    a1.legend(fontsize=7, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.02), frameon=False)
    a2.axhline(0.90, color="#666666", lw=0.8, ls="--")
    a2.text(len(rows) - 0.55, 0.91, "0.90 (v2 rule)", ha="right", va="bottom", fontsize=6, color="#666666")
    a2.set_ylabel("PDR against offered load (per run)", fontsize=8)
    a2.set_xticks(range(len(rows)))
    a2.set_xticklabels(labels, fontsize=7)
    for a in (a1, a2):
        a.set_ylim(-0.04, 1.12)
        a.spines[["top", "right"]].set_visible(False)
        a.grid(axis="y", color="#e5e5e5", lw=0.6)
        a.set_axisbelow(True)
        a.tick_params(labelsize=7)
        for i in range(1, len(rows)):
            a.axvline(i - 0.5, color="#eeeeee", lw=0.6, zorder=0)
    fig.tight_layout()
    path = os.path.join(out, "fig_testbed_vs_twin.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score FIT IoT-LAB testbed runs and compare them with the Cooja twin.")
    ap.add_argument("logs", nargs="+", help="logs/ directories, or directories that hold them")
    ap.add_argument("--plan", help="run list (e.g. benchmark/testbed/iotlab/runs_all.txt), to report missing runs")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--runs-dir", help="where converted Cooja-format run directories go (default results/runs)")
    ap.add_argument("--with-pilots", action="store_true", help="also compare the pilot runs (rep_0)")
    ap.add_argument("--twin", nargs="*", default=[], help="extra twin scenarios under benchmark/results to show")
    ap.add_argument("--no-figure", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    roots, entries, plan = collect(a.logs, a.plan, a.runs_dir)
    with open(os.path.join(a.out, "iotlab_runs.jsonl"), "w") as f:
        for r in entries:
            if r["status"] == "scored":
                f.write(json.dumps({k: v for k, v in r.items() if k != "dir"}) + "\n")
    write_status(entries, plan, roots, a.out)
    rows = compare(entries, a.with_pilots, a.twin)
    L = write_compare(rows, a.out, a.twin)
    fig = None if a.no_figure else figure(rows, a.out)
    cnt = defaultdict(int)
    for r in entries:
        cnt[r["status"]] += 1
    print("\n".join(L))
    print("\nruns: " + (", ".join("%s %d" % (s, cnt[s]) for s in STATUS_ORDER if cnt[s]) or "none"))
    print("written to %s: iotlab_runs.jsonl, iotlab_status.md, iotlab_vs_twin.md, iotlab_vs_twin.json%s"
          % (a.out, ", " + os.path.basename(fig) if fig else ""))
    return entries, rows


if __name__ == "__main__":
    main()
