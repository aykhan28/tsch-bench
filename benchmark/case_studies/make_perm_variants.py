#!/usr/bin/env python3
"""Make Orchestra variants whose Cooja address hash is a random permutation of the node ids.

  python3 benchmark/case_studies/make_perm_variants.py [--n 10] [--base-seed 20261229]

For each k in 0..n-1 a permutation P_k of the ids 1..16 of tree16_v3 is drawn with random.Random(base_seed + k)
(drawn once, before any run; nothing is tuned on results). ORCHESTRA_CONF_LINKADDR_HASH(addr) becomes P_k(last byte)
and HASH2(a1, a2) becomes P_k(a1) + 264 * P_k(a2) (the default form with the ids replaced). Ids outside 1..16 map to
themselves. Writes benchmark/case_studies/{rb,sb,link}_hash_perm<k>/submission.json, starting from the *_hash_scrambled
variants (same rule sets and periods).
"""
import argparse
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {"rb": "receiver-based", "sb": "sender-based", "link": "link-based"}


def table(perm):
    t = list(range(32))
    for i, p in enumerate(perm, start=1):
        t[i] = p
    return "{" + ",".join(str(x) for x in t) + "}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--base-seed", type=int, default=20261229)
    a = ap.parse_args()
    perms = {}
    for k in range(a.n):
        perm = list(range(1, 17))
        random.Random(a.base_seed + k).shuffle(perm)
        perms[k] = perm
        tab = table(perm)
        p = "((const uint8_t[32])%s)" % tab
        lines = [
            "#define ORCHESTRA_CONF_LINKADDR_HASH(addr) ((addr) != NULL ? %s[(addr)->u8[LINKADDR_SIZE - 1] & 31] : -1)" % p,
            "#define ORCHESTRA_CONF_LINKADDR_HASH2(addr1, addr2) (%s[(addr1)->u8[LINKADDR_SIZE - 1] & 31] + 264 * %s[(addr2)->u8[LINKADDR_SIZE - 1] & 31])" % (p, p),
        ]
        for s in NAMES:
            d = json.load(open(os.path.join(HERE, "%s_hash_scrambled" % s, "submission.json")))
            d["id"] = "%s_hash_perm%d" % (s, k)
            d["name"] = d["name"].replace("scrambled", "random permutation %d" % k)
            c = d["adapters"]["cooja"]
            c["deviations"] = ["ORCHESTRA_CONF_LINKADDR_HASH = P(last address byte), P = random permutation %d of ids 1..16: %s" % (k, perm)]
            c["conf_lines"] = lines
            out = os.path.join(HERE, d["id"])
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, "submission.json"), "w") as f:
                json.dump(d, f, indent=1)
    with open(os.path.join(HERE, "results", "perms.json"), "w") as f:
        json.dump({"base_seed": a.base_seed, "perms": perms}, f, indent=1)
    print("wrote %d x 3 variants" % a.n)


if __name__ == "__main__":
    main()
