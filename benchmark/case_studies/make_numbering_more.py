#!/usr/bin/env python3
"""Variants for the numbering check beyond Cooja/tree16 (docs/NODE_NUMBERING_DISTRIBUTION.md, "Other simulator and topologies").

  python3 benchmark/case_studies/make_numbering_more.py

1. 6TiSCH Simulator, tree16: numbering_6tisch/{rbc,rbs,sb,link}_6t_perm<k>/submission.json (k = 0..19 and "id"),
   plugin numbering_6tisch/sixtisch_perm_ports.py, the same permutations P_k as the Cooja runs (results/perms.json).
   rbc = RB port with Contiki-NG's hash, rbs = the published RB port (SAX hash), sb, link = the published ports.
2. Cooja, generalization topologies with N = 10, 20, 24 nodes: {rb,sb,link}_hash_n<N>_perm<k>/submission.json,
   permutation of the ids 1..N drawn with random.Random(20261229 + 1000 * N + k) (drawn once, before any run),
   written to results/perms_n<N>.json. Same hash form as make_perm_variants.py.
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
PLUGIN = "benchmark/case_studies/numbering_6tisch/sixtisch_perm_ports.py"
SIX = {"rbc": ("orchestra", "NumRbContiki", "RB port, Contiki-NG hash"),
       "rbs": ("orchestra", "NumRbStock", "RB port, published SAX hash"),
       "sb": ("orchestra_sender", "NumSb", "SB port"),
       "link": ("orchestra_link", "NumLink", "link-based port")}


def six():
    perms = json.load(open(os.path.join(HERE, "results", "perms.json")))["perms"]
    for k in list(perms) + ["id"]:
        for short, (base, cls, what) in SIX.items():
            d = json.load(open(os.path.join(BENCH, "submissions", base, "submission.json")))
            d["id"] = "%s_6t_perm%s" % (short, k)
            d["name"] = "%s, 6TiSCH Simulator, node numbering %s (experiment)" % (what, k)
            for sim in ("cooja", "tschsim"):
                d["adapters"][sim] = {"fidelity": "unavailable"}
            a = d["adapters"]["6tisch"]
            a["sf_class"] = "%sPerm%s" % (cls, k)
            a["plugin"] = "%s:SchedulingFunction%sPerm%s" % (PLUGIN, cls, k)
            a["deviations"] = list(a.get("deviations", [])) + [
                "Hash of the node with common id c taken as that of P(c), permutation %s of results/perms.json." % k]
            out = os.path.join(HERE, "numbering_6tisch", d["id"])
            os.makedirs(out, exist_ok=True)
            json.dump(d, open(os.path.join(out, "submission.json"), "w"), indent=1)


def table(perm):
    t = list(range(32))
    for i, p in enumerate(perm, start=1):
        t[i] = p
    return "{" + ",".join(map(str, t)) + "}"


def gen():
    for n in (10, 20, 24):
        perms = {}
        for k in range(20):
            perm = list(range(1, n + 1))
            random.Random(20261229 + 1000 * n + k).shuffle(perm)
            perms[k] = perm
            p = "((const uint8_t[32])%s)" % table(perm)
            lines = ["#define ORCHESTRA_CONF_LINKADDR_HASH(addr) ((addr) != NULL ? %s[(addr)->u8[LINKADDR_SIZE - 1] & 31] : -1)" % p,
                     "#define ORCHESTRA_CONF_LINKADDR_HASH2(addr1, addr2) (%s[(addr1)->u8[LINKADDR_SIZE - 1] & 31] + 264 * %s[(addr2)->u8[LINKADDR_SIZE - 1] & 31])" % (p, p)]
            for s in ("rb", "sb", "link"):
                d = json.load(open(os.path.join(HERE, "%s_hash_scrambled" % s, "submission.json")))
                d["id"] = "%s_hash_n%d_perm%d" % (s, n, k)
                d["name"] = d["name"].replace("scrambled", "random permutation %d of %d ids" % (k, n))
                c = d["adapters"]["cooja"]
                c["deviations"] = ["ORCHESTRA_CONF_LINKADDR_HASH = P(last address byte), P = permutation %d of ids 1..%d: %s" % (k, n, perm)]
                c["conf_lines"] = lines
                out = os.path.join(HERE, "numbering_gen", d["id"])
                os.makedirs(out, exist_ok=True)
                json.dump(d, open(os.path.join(out, "submission.json"), "w"), indent=1)
        for s, base in (("rb", "orchestra"), ("sb", "orchestra_sender"), ("link", "orchestra_link")):
            d = json.load(open(os.path.join(BENCH, "submissions", base, "submission.json")))   # published numbering
            d["id"] = "%s_hash_n%d_permid" % (s, n)
            d["name"] += " (published numbering, case-study copy)"
            for sim in ("6tisch", "tschsim"):
                d["adapters"][sim] = {"fidelity": "unavailable"}
            out = os.path.join(HERE, "numbering_gen", d["id"])
            os.makedirs(out, exist_ok=True)
            json.dump(d, open(os.path.join(out, "submission.json"), "w"), indent=1)
        json.dump({"seed": "20261229 + 1000 * N + k", "perms": perms},
                  open(os.path.join(HERE, "results", "perms_n%d.json" % n), "w"), indent=1)


if __name__ == "__main__":
    six()
    gen()
    print("ok")
