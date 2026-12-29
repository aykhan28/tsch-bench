#!/usr/bin/env python3
"""Does the node-numbering effect hold in the 6TiSCH Simulator and on the generalization topologies?
(docs/NODE_NUMBERING_DISTRIBUTION.md, section "Other simulator and topologies")

Reads results/numbering_6tisch/tree16_v3/<variant>/runs.jsonl (make_numbering_more.py, run_variant.py --sim 6tisch)
and results/numbering_gen/<topology>/<variant>/runs.jsonl (--sim cooja), and for each cell reports the published
numbering ("permid") against the distribution over the 20 random numberings, the lead rule fixed before these runs
(a scheduler leads another if it is faster in >= 17 of 20 numberings), and the parameter-free wait model.

  python3 benchmark/case_studies/numbering_more_analysis.py   # -> results/numbering_more.{json,md}
"""
import itertools
import json
import math
import os

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(HERE, "results")
PROFILES = ["R1_light", "R2_mod", "R3_heavy"]
LEAD = 17
TOPO = {"tree16_v3": ("experiments/pilot_v3_3sim/topology_16n.json", 16),
        "t_small_10n": ("experiments/gen_t_small_10n/topology_10n.json", 10),
        "t_dense_24n": ("experiments/gen_t_dense_24n/topology_24n.json", 24),
        "t_deep_20n": ("experiments/gen_t_deep_20n/topology_20n.json", 20)}


def recs(path, pr):
    if not os.path.exists(path):
        return []
    return [r for r in map(json.loads, open(path)) if r.get("kpi") and r["profile"] == pr]


def cell(L):
    h = [r["kpi"] for r in L if r["kpi"]["state"] == "healthy"]
    return {"n": len(L), "healthy": len(h),
            "lat": float(np.median([k["lat_s"] for k in h])) if h else None,
            "dc": float(np.median([k["dc"] for k in h])) if h else None,
            "pdr": float(np.median([k["pdr_offered"] for k in h])) if h else None}


# ---- wait model (as numbering_wait_model.py; candidate parents from the topology's comm links) -------------------
def parents(topo):
    d = json.load(open(os.path.join(REPO, TOPO[topo][0])))
    n = {x["cooja_id"]: x for x in d["nodes"]}
    six2c = {x["sixtisch_id"]: x["cooja_id"] for x in d["nodes"]}
    comm = {(six2c[l["src"]], six2c[l["dst"]]) for l in d.get("links", []) if l.get("kind") == "comm"}
    par = {}
    for i, x in n.items():
        if x["min_hops"] == 0:
            continue
        par[i] = [j for j, y in n.items() if y["min_hops"] == x["min_hops"] - 1 and
                  ((i, j) in comm if comm else math.hypot(x["x"] - y["x"], x["y"] - y["y"]) <= 50.0 + 1e-9)]
    return par


def wait(par, h, L=17):
    w = lambda a, b: (a - b) % L or L

    def paths(i):
        if i not in par:
            return [([i], 1.0)]
        return [([i] + p, pr / len(par[i])) for j in par[i] for p, pr in paths(j)]
    rb, sb = [], []
    for src in par:
        for path, pr in paths(src):
            for k in range(1, len(path) - 1):
                rb.append((pr, w(h(path[k + 1]), h(path[k]))))
                sb.append((pr, w(h(path[k]), h(path[k - 1]))))
    avg = lambda v: sum(p * x for p, x in v) / sum(p for p, _ in v) if v else float("nan")
    return {"rb": avg(rb), "sb": avg(sb)}


def block(cells, variants, perms, model=None):
    """cells[v][k] for k in perms + ['id']; returns summary dict."""
    out = {"variants": {}, "pairs": {}, "lead": {}}
    # a numbering counts once every variant has its 3 runs; a variant with no healthy run in a numbering is
    # counted as slower than any variant that has one (it has no latency) and reported separately
    done = [k for k in perms if all(cells[v].get(k, {}).get("n", 0) >= 3 for v in variants)]
    out["n_perms"] = len(done)
    INF = float("inf")
    lt = lambda v, k: cells[v][k]["lat"] if cells[v][k]["lat"] is not None else INF
    for v in variants:
        pub = cells[v].get("id")
        mine = [k for k in perms if cells[v].get(k, {}).get("n", 0) >= 3]   # this variant's complete numberings
        ok = [k for k in mine if cells[v][k]["lat"] is not None]
        lat = [cells[v][k]["lat"] for k in ok]
        dc = [cells[v][k]["dc"] for k in ok]
        if not mine or not pub or not pub.get("n"):
            continue
        if not lat:
            lat = [float("nan")]
            dc = [float("nan")]
        out["variants"][v] = {"published": pub["lat"] if pub["lat"] is not None else float("nan"),
                              "published_healthy": "%d/%d" % (pub["healthy"], pub["n"]), "published_dc": pub["dc"], "median": float(np.median(lat)),
                              "p10": float(np.percentile(lat, 10)), "p90": float(np.percentile(lat, 90)),
                              "faster_than_published": int(sum(x < pub["lat"] for x in lat)) if pub["lat"] is not None else None,
                              "no_healthy_run": [k for k in mine if cells[v][k]["lat"] is None],
                              "n_perms": len(mine),
                              "dc_range": [min(dc), max(dc)],
                              "unhealthy": int(sum(cells[v][k]["n"] - cells[v][k]["healthy"] for k in mine)),
                              "runs": int(sum(cells[v][k]["n"] for k in mine))}
        if model and v in model and pub["lat"] is not None and len(ok) >= 3:
            x = [model[v][k] for k in ok] + [model[v]["id"]]
            y = lat + [pub["lat"]]
            out["variants"][v]["model_spearman"] = float(stats.spearmanr(x, y).correlation)
            out["variants"][v]["model_published_rank"] = int(sum(m > model[v]["id"] for m in x[:-1])) + 1
    for a, b in itertools.combinations(variants, 2):
        na = int(sum(lt(a, k) < lt(b, k) for k in done))
        out["pairs"]["%s<%s" % (a, b)] = na
        out["lead"]["%s vs %s" % (a, b)] = a if na >= LEAD else b if len(done) - na >= LEAD else "tie"
    return out


def main():
    perms = [str(k) for k in range(20)]
    res = {"lead_rule": "faster in >= %d of 20 numberings" % LEAD}
    # 6TiSCH, tree16
    six = {}
    p16 = json.load(open(os.path.join(RES, "perms.json")))["perms"]
    par16 = parents("tree16_v3")
    m16 = {"rb": {k: wait(par16, lambda c, p=p16[k]: p[c - 1])["rb"] for k in perms},
           "sb": {k: wait(par16, lambda c, p=p16[k]: p[c - 1])["sb"] for k in perms}}
    m16["rb"]["id"] = wait(par16, lambda c: c)["rb"]
    m16["sb"]["id"] = wait(par16, lambda c: c)["sb"]
    for pr in PROFILES:
        cells = {v: {k: cell(recs(os.path.join(RES, "numbering_6tisch", "tree16_v3", "%s_6t_perm%s" % (v, k), "runs.jsonl"), pr))
                     for k in perms + ["id"]} for v in ("rbc", "rbs", "sb", "link")}
        b = block(cells, ["rbc", "rbs", "sb", "link"], perms, {"rbc": m16["rb"], "sb": m16["sb"]})
        # cross-simulator: per-numbering latency, Cooja (rb/sb/link_hash_perm<k>) vs 6TiSCH (rbc/sb/link)
        cross = {}
        for v6, vc in (("rbc", "rb"), ("sb", "sb"), ("link", "link")):
            xs, ys = [], []
            for k in perms:
                c = cell([r for r in recs(os.path.join(RES, "%s_hash_perm%s" % (vc, k), "runs.jsonl"), pr) if r["sim"] == "cooja"])
                if c["lat"] is not None and cells[v6][k]["lat"] is not None:
                    xs.append(c["lat"]); ys.append(cells[v6][k]["lat"])
            if len(xs) >= 5:
                cross[v6] = {"n": len(xs), "spearman": float(stats.spearmanr(xs, ys).correlation)}
        b["cooja_vs_6tisch"] = cross
        if b["variants"]:
            six[pr] = b
    res["6tisch_tree16"] = six
    # Cooja, generalization topologies
    gen = {}
    for topo, (f, n) in TOPO.items():
        if topo == "tree16_v3":
            continue
        pn = json.load(open(os.path.join(RES, "perms_n%d.json" % n)))["perms"]
        par = parents(topo)
        model = {"rb": {k: wait(par, lambda c, p=pn[k]: p[c - 1])["rb"] for k in perms},
                 "sb": {k: wait(par, lambda c, p=pn[k]: p[c - 1])["sb"] for k in perms}}
        model["rb"]["id"] = wait(par, lambda c: c)["rb"]
        model["sb"]["id"] = wait(par, lambda c: c)["sb"]
        for pr in PROFILES:
            cells = {v: {k: cell(recs(os.path.join(RES, "numbering_gen", topo, "%s_hash_n%d_perm%s" % (v, n, k), "runs.jsonl"), pr))
                         for k in perms + ["id"]} for v in ("rb", "sb", "link")}
            b = block(cells, ["rb", "sb", "link"], perms, model)
            if b["variants"]:
                b["model_published"] = {"rb": model["rb"]["id"], "sb": model["sb"]["id"],
                                        "rb_median": float(np.median([model["rb"][k] for k in perms])),
                                        "sb_median": float(np.median([model["sb"][k] for k in perms]))}
                gen["%s/%s" % (topo, pr)] = b
    res["cooja_generalization"] = gen
    json.dump(res, open(os.path.join(RES, "numbering_more.json"), "w"), indent=1)
    L = ["# Numbering check beyond Cooja/tree16", "", "Lead rule (fixed before these runs): %s." % res["lead_rule"], ""]
    NAME = {"rbc": "RB (Contiki hash)", "rbs": "RB (published SAX hash)", "sb": "SB", "link": "link-based", "rb": "RB"}

    def table(b):
        T = ["| Variant | published (healthy runs) | median [p10, p90] over numberings | faster than published | model Spearman | DC range | unhealthy |",
             "|---|---|---|---|---|---|---|"]
        for v, d in b["variants"].items():
            T.append("| %s | %.3f s (%s) | %.3f [%.3f, %.3f] s | %s of %d | %s | %.2f–%.2f%% | %d of %d |" % (
                NAME[v], d["published"], d["published_healthy"], d["median"], d["p10"], d["p90"],
                d["faster_than_published"] if d["faster_than_published"] is not None else "–", d["n_perms"],
                "%.2f" % d["model_spearman"] if "model_spearman" in d else "–", 100 * d["dc_range"][0],
                100 * d["dc_range"][1], d["unhealthy"], d["runs"]) +
                (" no healthy run in numbering(s) %s |" % ", ".join(d["no_healthy_run"]) if d["no_healthy_run"] else ""))
        T += ["", "Pairs (faster in how many): " + ", ".join("%s %d" % kv for kv in b["pairs"].items()),
              "Lead: " + ", ".join("%s → %s" % kv for kv in b["lead"].items()), ""]
        return T
    for pr, b in six.items():
        L += ["## 6TiSCH Simulator, tree16_v3, %s (pairs over %d complete numberings)" % (pr, b["n_perms"]), ""] + table(b)
        if b["cooja_vs_6tisch"]:
            L += ["Same numbering, Cooja vs 6TiSCH latency, Spearman: " +
                  ", ".join("%s %.2f (n=%d)" % (NAME[v], c["spearman"], c["n"]) for v, c in b["cooja_vs_6tisch"].items()), ""]
    for key, b in gen.items():
        mp = b["model_published"]
        L += ["## Cooja, %s (pairs over %d complete numberings)" % (key, b["n_perms"]), "",
              "Model wait per relay hop, published vs median over numberings: RB %.1f vs %.1f, SB %.1f vs %.1f slots." % (
                  mp["rb"], mp["rb_median"], mp["sb"], mp["sb_median"]), ""] + table(b)
    open(os.path.join(RES, "numbering_more.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
