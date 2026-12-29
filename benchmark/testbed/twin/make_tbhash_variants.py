#!/usr/bin/env python3
"""Orchestra variants for the Cooja twin that use the testbed's address hash.  [PROPOSED]

  python3 benchmark/testbed/twin/make_tbhash_variants.py [--nodes grenoble16_nodes_143.json --tag 143]

Contiki-NG's Orchestra puts unicast cells at ORCHESTRA_LINKADDR_HASH(addr) % 17, with the last byte of the link-layer
address as the hash. In Cooja that byte is the node id (1..16 in the twin, all different), on the testbed it is the
last byte of the board's uid (grenoble16_nodes*.json "uid"), and several boards share it (e.g. 0x69 for m3-138, 144
and 152). The variants written here redefine the hash in the twin so that the node with cooja id i uses the testbed
byte of the board mapped to i. Writes benchmark/case_studies/twin_hash/{rb,sb,link}_twin<tag>_tbhash/submission.json.
"""
import argparse
import json
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", default=os.path.join(HERE, "grenoble16_nodes.json"))
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    nodes = json.load(open(a.nodes))["nodes"]
    t = list(range(32))
    byte = {}
    for n in nodes:
        byte[n["node"]] = int(n["uid"], 16) & 0xff
        t[n["cooja_id"]] = byte[n["node"]]
    tab = "((const uint8_t[32]){%s})" % ",".join(map(str, t))
    lines = ["#define ORCHESTRA_CONF_LINKADDR_HASH(addr) ((addr) != NULL ? %s[(addr)->u8[LINKADDR_SIZE - 1] & 31] : -1)" % tab,
             "#define ORCHESTRA_CONF_LINKADDR_HASH2(addr1, addr2) (%s[(addr1)->u8[LINKADDR_SIZE - 1] & 31] + 264 * %s[(addr2)->u8[LINKADDR_SIZE - 1] & 31])" % (tab, tab)]
    out = os.path.join(WS, "benchmark", "case_studies", "twin_hash")
    for short, base in (("rb", "orchestra"), ("sb", "orchestra_sender"), ("link", "orchestra_link")):
        d = json.load(open(os.path.join(WS, "benchmark", "submissions", base, "submission.json")))
        d["id"] = "%s_twin%s_tbhash" % (short, a.tag)
        d["name"] += " - twin with the testbed address hash (experiment)"
        for sim in ("6tisch", "tschsim"):
            d["adapters"][sim] = {"fidelity": "unavailable"}
        c = d["adapters"]["cooja"]
        c["deviations"] = list(c.get("deviations", [])) + [
            "ORCHESTRA_CONF_LINKADDR_HASH = last byte of the testbed board uid of the node mapped to each cooja id "
            "(%s): %s" % (os.path.basename(a.nodes), {k: hex(v) for k, v in sorted(byte.items())})]
        c["conf_lines"] = list(c.get("conf_lines", [])) + lines
        os.makedirs(os.path.join(out, d["id"]), exist_ok=True)
        json.dump(d, open(os.path.join(out, d["id"], "submission.json"), "w"), indent=1)
    cells = defaultdict(list)
    for n in nodes:
        b = byte[n["node"]]
        cells[(b % 17, b % 2 + 2)].append(n["node"])
    shared = {"slot %d ch %d" % k: v for k, v in sorted(cells.items()) if len(v) > 1}
    json.dump({"nodes": os.path.basename(a.nodes), "last_byte": {k: hex(v) for k, v in sorted(byte.items())},
               "rb_cells_shared": shared, "distinct_rb_cells": len(cells)},
              open(os.path.join(out, "testbed_hash%s.json" % a.tag), "w"), indent=1)
    print("distinct RB cells %d of %d; shared: %s" % (len(cells), len(nodes), shared))


if __name__ == "__main__":
    main()
