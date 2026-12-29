#!/usr/bin/env python3
"""Cooja twin of the FIT IoT-LAB Grenoble testbed network (16 M3 nodes, -17 dBm).  [PROPOSED]

  python3 benchmark/testbed/twin/gen_twin.py dgrm --links benchmark/testbed/twin/links_dgrm.json
  python3 benchmark/testbed/twin/gen_twin.py udgm --tx 4.0 --intf 8.0 --rx 0.3

Same firmware, MAC, routing, traffic profiles, measurement window, KPI parser and collapse rule as tree16_v3
(experiments/pilot_v3_3sim); only the node coordinates (grenoble16_nodes.json, the real testbed positions) and the
radio medium differ:
  dgrm  Cooja DirectedGraphMedium, one edge per ordered node pair with its own reception ratio (asymmetric links),
        fitted to the testbed pilot by calibrate_dgrm.py. A pair with ratio >= EDGE_MIN has an edge and can also
        collide; a weaker pair has none (Cooja has no capture effect, so a weak frame would otherwise destroy a
        strong one).
  udgm  Cooja UDGM disk: reception ratio falls from 1 at 0 m to <rx> at <tx> m (Cooja's quadratic rule), no
        reception beyond <tx>, interference up to <intf> m. A geometry-only sensitivity check.
Writes experiments/twin_grenoble16_<variant>/{cooja/pilot_<profile>.csc, contiki/, topology_16n.json} and the
benchmark scenario benchmark/scenarios/testbed_twin/grenoble16_<variant>.json (Cooja only, ids as in
benchmark/testbed/iotlab/to_cooja_log.py: root m3-135 -> 1, senders -> 2..16 by M3 number).
"""
import argparse
import copy
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BASE_EXP = os.path.join(WS, "experiments", "pilot_v3_3sim")
PROFILES = {"R1_light": 60, "R3_heavy": 30}          # the two profiles of the testbed campaign
SEEDS = list(range(6001, 6031))                      # new seed block (tree16_v3: 3001-3010, generalization: 4001-)
DGRM = "org.contikios.cooja.radiomediums.DirectedGraphMedium"
DEST = "org.contikios.cooja.radiomediums.DGRMDestinationRadio"
EDGE_MIN = 0.02     # DGRM: no edge (no reception, no interference) below this ratio


NODES_FILE = os.path.join(HERE, "grenoble16_nodes.json")


def nodes():
    return json.load(open(NODES_FILE))["nodes"]


def dgrm_xml(links, signal=-80.0, edge_min=None):
    edge_min = EDGE_MIN if edge_min is None else edge_min
    out = ["    <radiomedium>", "      " + DGRM]
    for k in sorted(links, key=lambda k: tuple(map(int, k.split(">")))):
        if links[k] < edge_min:
            continue
        s, d = k.split(">")
        out.append("      <edge><source>%s</source><dest>%s<radio>%s</radio><ratio>%.4f</ratio><signal>%.1f</signal>"
                   "<lqi>105</lqi><delay>0</delay><channel>-1</channel></dest></edge>" % (s, DEST, d, links[k], signal))
    out.append("    </radiomedium>")
    return "\n".join(out)


def udgm_xml(tx, intf, rx):
    return ("    <radiomedium>\n      org.contikios.cooja.radiomediums.UDGM\n"
            "      <transmitting_range>%.2f</transmitting_range>\n      <interference_range>%.2f</interference_range>\n"
            "      <success_ratio_tx>1.0</success_ratio_tx>\n      <success_ratio_rx>%.3f</success_ratio_rx>\n"
            "    </radiomedium>" % (tx, intf, rx))


def csc(profile, medium, title):
    text = open(os.path.join(BASE_EXP, "cooja", "pilot_%s.csc" % profile)).read()
    text = re.sub(r"    <radiomedium>.*?</radiomedium>", lambda m: medium, text, count=1, flags=re.S)
    text = re.sub(r"<title>.*?</title>", "<title>%s_%s</title>" % (title, profile), text, count=1)
    pos = {n["cooja_id"]: n for n in nodes()}

    def put(m):
        n = pos[int(m.group(2))]
        return '<pos x="%.2f" y="%.2f" />%s<id>%s</id>' % (n["x"], n["y"], m.group(1), m.group(2))
    text, k = re.subn(r'<pos x="[^"]*" y="[^"]*" />(\s*</interface_config>\s*<interface_config>\s*'
                      r'org\.contikios\.cooja\.contikimote\.interfaces\.ContikiMoteID\s*)<id>(\d+)</id>', put, text)
    assert k == 16, k
    return text


def materialize(variant, medium, radio, outdir=None, scen_dir=None):
    exp_name = "twin_grenoble16_" + variant
    exp = outdir or os.path.join(WS, "experiments", exp_name)
    for sub in ("cooja", "contiki"):
        os.makedirs(os.path.join(exp, sub), exist_ok=True)
    for f in ("node-root.c", "node-sender.c", "Makefile", "project-conf.h"):   # byte-identical firmware
        open(os.path.join(exp, "contiki", f), "w").write(open(os.path.join(BASE_EXP, "contiki", f)).read())
    for pr in PROFILES:
        open(os.path.join(exp, "cooja", "pilot_%s.csc" % pr), "w").write(csc(pr, medium, exp_name))
    ns = nodes()
    json.dump({"description": "Grenoble testbed twin, real node coordinates", "units": "meters",
               "nodes": ns, "radio": radio}, open(os.path.join(exp, "topology_16n.json"), "w"), indent=1)
    rel = os.path.relpath(exp, WS)
    sc = copy.deepcopy(json.load(open(os.path.join(WS, "benchmark", "scenarios", "tree16_v3.json"))))
    sc.update({"id": "grenoble16_" + variant,
               "title": "Grenoble testbed twin (%s): the 16 IoT-LAB M3 nodes of the night campaign, real positions" % variant,
               "description": "Cooja twin of the FIT IoT-LAB testbed runs (benchmark/testbed/iotlab). Same firmware, MAC, "
                              "routing, traffic, window and collapse rule as tree16_v3; node coordinates are the testbed's; "
                              "radio: %s. docs/COOJA_TWIN_GRENOBLE.md." % radio["model"],
               "provenance": "benchmark/testbed/twin/gen_twin.py -> %s" % rel,
               "simulators": ["cooja"], "seeds": {"list": SEEDS, "rule": "Cooja only; compared with the testbed repetitions distributionally"}})
    sc["topology"] = {"kind": "explicit", "nodes": 16, "root_id": 1,
                      "id_mapping": "cooja_id 1 = m3-135 (root), 2..16 = senders by M3 number (as to_cooja_log.py)",
                      "positions_file": rel + "/topology_16n.json"}
    sc["radio"] = radio
    sc["traffic"]["profiles"] = {k: v for k, v in sc["traffic"]["profiles"].items() if k in PROFILES}
    for v in sc["traffic"]["profiles"].values():
        v.pop("rho_minimal", None)
    sc["materialization"] = {"generator": "benchmark/testbed/twin/gen_twin.py",
                             "cooja": {"csc": rel + "/cooja/pilot_{profile}.csc", "firmware_dir": rel + "/contiki"},
                             "kpi_exp": "experiments/pilot_v3_3sim",   # same parser instance as score_testbed.py (tree16_v3)
                             "kpi_parser": "scripts/analyze_poc_v3.py"}
    scen_dir = scen_dir or os.path.join(WS, "benchmark", "scenarios", "testbed_twin")
    os.makedirs(scen_dir, exist_ok=True)
    json.dump(sc, open(os.path.join(scen_dir, sc["id"] + ".json"), "w"), indent=1)
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("variant", choices=["dgrm", "udgm"])
    ap.add_argument("--nodes", help="node file (default grenoble16_nodes.json)")
    ap.add_argument("--name", help="variant name in the scenario id grenoble16_<name> (default: the variant)")
    ap.add_argument("--links", default=os.path.join(HERE, "links_dgrm.json"))
    ap.add_argument("--edge-min", type=float, help="default: the value stored in the link file")
    ap.add_argument("--tx", type=float, default=4.0)
    ap.add_argument("--intf", type=float, default=8.0)
    ap.add_argument("--rx", type=float, default=0.3)
    a = ap.parse_args()
    global NODES_FILE
    if a.nodes:
        NODES_FILE = os.path.abspath(a.nodes)
    if a.variant == "dgrm":
        doc = json.load(open(a.links))
        em = a.edge_min if a.edge_min is not None else doc.get("edge_min_ratio", EDGE_MIN)
        medium = dgrm_xml(doc["ratio"], edge_min=em)
        radio = {"model": "DGRM_measured", "link_file": os.path.relpath(os.path.abspath(a.links), WS),
                 "link_pdr": em, "collisions": True}   # link_pdr here = edge threshold (no edge below it)
    else:
        medium = udgm_xml(a.tx, a.intf, a.rx)
        radio = {"model": "UDGM", "tx_range_m": a.tx, "interference_range_m": a.intf, "link_pdr": a.rx, "collisions": True}
    sc = materialize(a.name or a.variant, medium, radio)
    print("wrote scenario %s" % sc["id"])


if __name__ == "__main__":
    main()
