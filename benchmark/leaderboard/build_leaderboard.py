#!/usr/bin/env python3
"""Compile benchmark/results/<scenario>/<submission>/scores.json into
   benchmark/leaderboard/leaderboard.json, LEADERBOARD.md and index.html (static, data embedded, works from file://).
   With --pages, also writes an identical docs/index.html (+ docs/.nojekyll) for GitHub Pages; see docs/GITHUB_PAGES.md.
   Case studies and the Paper Metric Translator are embedded from benchmark/case_studies/results/ when present.

Ranking rule [PROPOSED], per (scenario, traffic profile), all on the high-fidelity reference simulator (Cooja):
  1. lower P_collapse (v2 rule, harness/kpi_outcome.py)   2. higher healthy-mode PDR against the offered load (median)
  3. lower healthy-mode latency (median)
Submissions marked "reference": true (the static collision-free control schedule) are shown but not ranked.
The overall rank averages the per-profile ranks. CSCS is shown next to the rank but does not enter it: it says how
far the cheaper simulators can be trusted for that scheduler, not how good the scheduler is.
"""
import datetime
import glob
import json
import os
import sys

BENCH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LB = os.path.join(BENCH, "leaderboard")
SIMS = ["6tisch", "tschsim", "cooja"]
SIM_LABEL = {"6tisch": "6TiSCH Sim.", "tschsim": "TSCH-Sim", "cooja": "Cooja (ref.)"}


HM = ("pdr_offered", "pdr_net", "pdr", "lat_s", "dc", "ctrl_rate", "participation")


def _g(d, *path):
    for k in path:
        if d is None:
            return None
        d = d.get(k) if isinstance(d, dict) else None
    return d


def rows_from(scores):
    rows = []
    for S in scores:
        for p in S["profiles"]:
            ref = S["cells"][p]["cooja"]
            row = {"scenario": S["scenario"], "submission": S["submission"], "name": S["name"],
                   "category": S["category"], "version": S["version"], "fidelity": S["fidelity"], "reference": bool(S.get("reference")),
                   "deviations": S["deviations"], "cooja_routing": S.get("cooja_routing", "rpl-lite"), "profile": p, "seeds": S["seeds"], "sims": {}, "cscs": {}}
            for sim in SIMS:
                c = S["cells"][p][sim]
                row["sims"][sim] = {
                    "n": c.get("n", 0), "fidelity": c.get("fidelity"),
                    "k": _g(c, "c1_collapse", "k"), "p": _g(c, "c1_collapse", "p"),
                    "k_nf": _g(c, "c1_collapse", "k_not_formed"), "k_v1": _g(c, "c1_collapse", "k_v1"),
                    "participation": _g(c, "participation", "median"),
                    "ci": _g(c, "c1_collapse", "ci95_jeffreys"),
                    "healthy": {m: _g(c, "c2_healthy", m) for m in HM},
                    "collapse": {m: _g(c, "c3_collapse", m) for m in HM},
                }
            for sim in ("6tisch", "tschsim"):
                c = S["consistency"][p].get(sim)
                row["cscs"][sim] = None if not c else {k: c[k] for k in ("cscs", "ci90_boot", "c1_agreement", "a_healthy", "a_collapse")}
            v = [row["cscs"][s]["cscs"] for s in ("6tisch", "tschsim") if row["cscs"][s]]
            row["cscs_mean"] = sum(v) / len(v) if v else None
            r = row["sims"]["cooja"]
            row["key"] = (r["p"] if r["p"] is not None else 9,
                          -(_g(r, "healthy", "pdr_offered", "median") or 0),
                          _g(r, "healthy", "lat_s", "median") or 1e9)
            rows.append(row)
    by = {}
    for r in rows:
        by.setdefault((r["scenario"], r["profile"]), []).append(r)
    for grp in by.values():
        ranked = sorted([r for r in grp if not r["reference"]], key=lambda r: r["key"])
        for r in ranked:
            # ties on the full key share a rank
            r["rank"] = 1 + next(j for j, q in enumerate(ranked) if q["key"] == r["key"])
        for r in grp:
            if r["reference"]:
                r["rank"] = None
    for r in rows:
        del r["key"]
    return rows


def overall(rows):
    out = {}
    for r in rows:
        if r["reference"]:
            continue
        o = out.setdefault((r["scenario"], r["submission"]), {"scenario": r["scenario"], "submission": r["submission"],
                                                              "name": r["name"], "ranks": [], "p": [], "cscs": []})
        o["ranks"].append(r["rank"])
        if r["sims"]["cooja"]["p"] is not None:
            o["p"].append(r["sims"]["cooja"]["p"])
        if r["cscs_mean"] is not None:
            o["cscs"].append(r["cscs_mean"])
    res = []
    for o in out.values():
        res.append({"scenario": o["scenario"], "submission": o["submission"], "name": o["name"],
                    "mean_rank": sum(o["ranks"]) / len(o["ranks"]),
                    "ref_p_collapse": sum(o["p"]) / len(o["p"]) if o["p"] else None,
                    "cscs": sum(o["cscs"]) / len(o["cscs"]) if o["cscs"] else None, "profiles": len(o["ranks"])})
    return sorted(res, key=lambda x: (x["scenario"], x["mean_rank"]))


def RK(r):
    return (r["rank"] is None, r["rank"] or 0)


def f(v, fmt="%.3f", na="N/A"):
    return na if v is None else fmt % v


def markdown(doc):
    L = ["# TSCH Benchmark Leaderboard", "",
         "_Generated %s by `benchmark/leaderboard/build_leaderboard.py`. Do not edit by hand._" % doc["generated"], "",
         "Cooja/Contiki-NG is the **high-fidelity reference simulator**; ranks use only Cooja results. "
         "6TiSCH Simulator and TSCH-Sim columns show how each scheduler behaves there and how well they agree with Cooja (CSCS).", "",
         "- Components 1–3 (collapse probability, healthy mode, collapse mode): three-component structure `[VERIFIED]` in `docs/POC_V4_RESULTS.md` §1.",
         "- **Collapse rule (v2, since v1.5) `[PROPOSED]`:** a run is *not formed* when fewer than 80 % of the senders were synchronised "
         "with an RPL parent before the end of the warm-up; otherwise it *collapses* when PDR against the offered load is below 0.90 or "
         "the mean latency is above 10 s. P_collapse counts both. The v1 rule (PDR_net < 0.95 or latency > 10 s) left silent nodes "
         "out of PDR_net; see `docs/METRIC_REVISION_V1_5.md`. The threshold matters: see the sweep there.",
         "- TSCH-Sim results use upstream TSCH-Sim `2fe2cea` (timer heap fix for edi-riga/tsch-sim#37 in PR #38; no link penalty for local drops in PR #39, `docs/TSCHSIM_PR39.md`).",
         "- *Static collision-free schedule* is a control reference (offline, topology-aware, dedicated cells): shown, not ranked.",
         "- Ranking rule and CSCS: `[PROPOSED]`.",
         "- n = %s seeds per cell. Jeffreys 95%% intervals are wide at this n (0/10 → [0, 0.22]; 0/5 → [0, 0.38])." % doc["n_seeds"], "",
         "## Overall", "",
         "| Scenario | # | Scheduler | Mean rank | Cooja P_collapse (mean over profiles) | CSCS (mean) | Profiles |",
         "|---|---|---|---|---|---|---|"]
    last = None
    for o in doc["overall"]:
        i = 1 if o["scenario"] != last else i + 1
        last = o["scenario"]
        L.append("| %s | %d | %s | %.2f | %s | %s | %d |" % (o["scenario"], i, o["name"], o["mean_rank"],
                                                          f(o["ref_p_collapse"], "%.2f"), f(o["cscs"], "%.2f"), o["profiles"]))
    for (sc, pr) in sorted({(r["scenario"], r["profile"]) for r in doc["rows"]}):
        grp = sorted([r for r in doc["rows"] if r["scenario"] == sc and r["profile"] == pr], key=RK)
        L += ["", "## %s / %s" % (sc, pr), "",
              "| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] "
              "| Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in grp:
            s = r["sims"]
            pc = lambda sim: "N/A" if s[sim]["n"] == 0 else "%d/%d%s" % (s[sim]["k"], s[sim]["n"],
                                                                         " (%d nf)" % s[sim]["k_nf"] if s[sim]["k_nf"] else "")
            ci = s["cooja"]["ci"]
            cs = lambda sim: "N/A" if not r["cscs"][sim] else "%.2f [%.2f, %.2f]" % (
                r["cscs"][sim]["cscs"], *r["cscs"][sim]["ci90_boot"])
            h = s["cooja"]["healthy"]
            L.append("| %s | %s | %s | %s | %s | **%s** [%.2f, %.2f] | %s | %s | %s | %s | %s | %s |" % (
                "ref" if r["rank"] is None else r["rank"], r["name"], " / ".join(r["fidelity"][x] for x in SIMS), pc("6tisch"), pc("tschsim"), pc("cooja"),
                ci[0], ci[1], f(_g(h, "pdr_offered", "median"), "%.3f", "—"), f(_g(h, "lat_s", "median"), "%.2f", "—"),
                f(_g(h, "dc", "median") and 100 * h["dc"]["median"], "%.2f", "—"),
                f(_g(s["cooja"]["collapse"], "pdr_offered", "median"), "%.3f", "—"), cs("6tisch"), cs("tschsim")))
    def dist(x, d, k=1.0, rng=False):
        if not x:
            return "—"
        lo, hi = (x["min"], x["max"]) if rng else (x["q25"], x["q75"])
        return "%s [%s–%s]" % (("%%.%df" % d) % (x["median"] * k), ("%%.%df" % d) % (lo * k), ("%%.%df" % d) % (hi * k))

    L += ["", "## Component details (all simulators)", "",
          "Healthy mode: median [IQR]. Collapse mode: median [min–max]. DC in %; latency in s; control in packets/node/min. "
          "PDR is against the offered load; nf = not formed.", ""]
    for (sc, pr) in sorted({(r["scenario"], r["profile"]) for r in doc["rows"]}):
        grp = sorted([r for r in doc["rows"] if r["scenario"] == sc and r["profile"] == pr], key=RK)
        L += ["### %s / %s" % (sc, pr), "",
              "| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in grp:
            for sim in SIMS:
                c = r["sims"][sim]
                if not c["n"]:
                    L.append("| %s | %s | %s | 0 | N/A | | | | | | |" % (r["name"], SIM_LABEL[sim], c["fidelity"]))
                    continue
                h, k = c["healthy"], c["collapse"]
                L.append("| %s | %s | %s | %d | %d/%d = %.2f [%.2f, %.2f]%s | %s | %s | %s | %s | %s | %s |" % (
                    r["name"], SIM_LABEL[sim], c["fidelity"], c["n"], c["k"], c["n"], c["p"], c["ci"][0], c["ci"][1],
                    " (%d nf)" % c["k_nf"] if c["k_nf"] else "",
                    dist(h["pdr_offered"], 3), dist(h["lat_s"], 2), dist(h["dc"], 2, 100), dist(h["ctrl_rate"], 1),
                    dist(k["pdr_offered"], 3, rng=True), dist(k["lat_s"], 1, rng=True)))
        L.append("")
    devs = {(r["name"], sim): r["deviations"][sim] for r in doc["rows"] for sim in SIMS if r["deviations"][sim]}
    if devs:
        L += ["", "## Declared adapter deviations", ""]
        for (name, sim), d in sorted(devs.items()):
            L.append("- **%s — %s:** %s" % (name, SIM_LABEL[sim], " ".join(d)))
    L += ["", "## Reproduce", "", "```bash",
          "python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 \\",
          "    --submissions minimal orchestra orchestra_sender orchestra_link dedicated_static \\",
          "    --profiles R1_light R2_mod R3_heavy --seeds 10 -P 8 --max-cooja 4",
          "# TSCH-Sim at upstream commit 2fe2cea (see README, Setup)",
          "python3 benchmark/leaderboard/build_leaderboard.py", "```", ""]
    return "\n".join(L)


def case_studies():
    """Compact case-study results and the translator model (benchmark/case_studies/analyze_case_studies.py), if present."""
    d = os.path.join(BENCH, "case_studies", "results")
    if not os.path.exists(os.path.join(d, "case_studies.json")):
        return None, None
    cs = json.load(open(os.path.join(d, "case_studies.json")))
    keep = {}
    for key, c in cs["cells"].items():
        keep[key] = {k: c[k] for k in ("features", "c", "extrapolation", "p_collapse", "src_median", "n_src") if k in c}
        keep[key]["cooja"] = c.get("cooja")
        for meth in ("m1", "m2", "naive"):
            keep[key][meth] = {m: {k: v for k, v in x.items() if k in ("mix_q", "healthy_q", "x_extrap", "score")}
                               for m, x in c[meth].items()}
    tm = json.load(open(os.path.join(d, "translator_model.json")))
    return {"cells": keep, "agg": cs["agg"], "cal_full": cs["cal_full"], "c_train": cs["c_train"]}, tm


def is_testbed_twin(scenario):
    """Cooja twins of a testbed node set (benchmark/scenarios/testbed_twin/) are validation material for the testbed
    comparison (docs/COOJA_TWIN_GRENOBLE.md), not benchmark scenarios, so they are kept off the leaderboard."""
    return os.path.exists(os.path.join(BENCH, "scenarios", "testbed_twin", scenario + ".json"))


def main():
    scores = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(BENCH, "results", "*", "*", "scores.json")))
              if not is_testbed_twin(p.split(os.sep)[-3])]
    rows = rows_from(scores)
    seeds = sorted({len(r["seeds"]) for r in rows})
    doc = {"generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "n_seeds": "/".join(map(str, seeds)),
           "sims": SIMS, "sim_label": SIM_LABEL, "rows": rows, "overall": overall(rows)}
    doc["case_studies"], doc["translator"] = case_studies()
    gp = os.path.join(BENCH, "results", "generalization", "generalization.json")
    if os.path.exists(gp):   # v1.2 topology generalization (benchmark/scenarios/generalization/analyze_generalization.py)
        g = json.load(open(gp))
        doc["generalization"] = {k: g[k] for k in ("ranking", "rank_consistency", "cscs", "cscs_summary", "m2_agg")}
    json.dump(doc, open(os.path.join(LB, "leaderboard.json"), "w"), indent=1)
    open(os.path.join(LB, "LEADERBOARD.md"), "w").write(markdown(doc))
    tpl = open(os.path.join(LB, "template.html")).read()
    page = tpl.replace("/*__DATA__*/null", json.dumps(doc))
    open(os.path.join(LB, "index.html"), "w").write(page)
    if "--pages" in sys.argv:   # GitHub Pages from /docs (docs/GITHUB_PAGES.md): identical copy + no Jekyll processing
        docs = os.path.join(os.path.dirname(BENCH), "docs")
        open(os.path.join(docs, "index.html"), "w").write(page)
        open(os.path.join(docs, ".nojekyll"), "w").close()
        print("pages copy -> docs/index.html (+ docs/.nojekyll)")
    print("leaderboard: %d rows, %d submissions -> LEADERBOARD.md, index.html, leaderboard.json"
          % (len(rows), len({r["submission"] for r in rows})))


if __name__ == "__main__":
    main()
