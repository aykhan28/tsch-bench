#!/usr/bin/env python3
"""Materialize the three generalization topologies for all three simulators.  [PROPOSED]

  python3 benchmark/scenarios/generalization/gen_topologies.py

For each layout in layouts.py this writes, with the PoC v3 builders (scripts/gen_pilot_v3_3sim.py: same radio,
MAC, RPL, traffic and firmware settings as tree16_v3; only the coordinates differ):
  experiments/gen_<id>/{scenario_v3.json, topology_<N>n.json, seeds.json}
  experiments/gen_<id>/6tisch/{topology_<N>n.k7.gz, config_<profile>.json}       (K7 link matrix, 6TiSCH ids 0..N-1)
  experiments/gen_<id>/tschsim/config_<profile>.json                              (POSITIONS + LINKS, ids 1..N)
  experiments/gen_<id>/cooja/pilot_<profile>.csc                                  (UDGM 50/100 m, ids 1..N)
  experiments/gen_<id>/contiki/                                                    (same firmware as tree16_v3)
  benchmark/scenarios/generalization/<id>.json                                    (benchmark scenario)
and then the dedicated_static schedule (benchmark/submissions/dedicated_static/schedule_<id>.{json,h}).
All three simulators read the same node coordinates and the same link list, so node i is the same
physical node everywhere (6TiSCH id = i, Cooja/TSCH-Sim id = i + 1).
"""
import copy
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WS, "scripts"))
import gen_pilot_v3_3sim as v3   # noqa: E402
from layouts import LAYOUTS      # noqa: E402

PROFILES = {"R1_light": 60, "R3_heavy": 30}         # same periods as tree16_v3
SEEDS = [4001, 4002, 4003, 4004, 4005]               # new seed block, independent of tree16_v3 (3001-3010)
TITLES = {"t_small_10n": "T_small_10n: 10 nodes, 3-hop sparse tree (3 branches)",
          "t_dense_24n": "T_dense_24n: 24 nodes, 4-hop tree, dense 8-node ring around the root",
          "t_deep_20n": "T_deep_20n: 20 nodes, 6-hop two-chain tree (deep multi-hop)"}


def materialize(sid, coords):
    exp_name = "gen_" + sid
    exp = os.path.join(WS, "experiments", exp_name)
    v3.EXP, v3.COORDS, v3.N, v3.N_SEND = exp, coords, len(coords), len(coords) - 1
    N = v3.N
    for sub in ("6tisch", "tschsim", "cooja", "contiki"):
        os.makedirs(os.path.join(exp, sub), exist_ok=True)
    lk = v3.links()
    depth = v3.hop_depths(lk)
    assert len(depth) == N, "%s: topology not connected" % sid
    h = sum(depth[i] for i in range(1, N)) / (N - 1)
    k7 = os.path.join(exp, "6tisch", "topology_%dn.k7.gz" % N)
    v3.write_k7(lk, k7)
    topo_rel = "experiments/%s/topology_%dn.json" % (exp_name, N)
    json.dump({"description": TITLES[sid], "units": "meters",
               "id_mapping": "6tisch_id = i (root 0) <-> cooja_id = tschsim_id = i+1 (root 1)",
               "radio_rule": "UDGM 50/100 m, comm pdr 1, interference pdr 0 rssi -95 (as tree16_v3)",
               "nodes": [{"sixtisch_id": i, "cooja_id": i + 1, "x": c[0], "y": c[1], "min_hops": depth[i]}
                         for i, c in enumerate(coords)],
               "mean_min_hops_non_root": round(h, 4), "max_hops": max(depth.values()), "links": lk},
              open(os.path.join(WS, topo_rel), "w"), indent=1)
    reg = {rg: {"T_s": T, "rho": round(v3.rho(T, h), 4)} for rg, T in PROFILES.items()}
    sc3 = {"version": exp_name, "layout": sid, "nodes": N, "senders": N - 1, "mean_hops": round(h, 4),
           "duration_s": v3.DURATION_MIN * 60, "warmup_s": 600, "window_s": [600, v3.DURATION_MIN * 60 - 30],
           "slotframe": v3.SLOTFRAME, "slot_s": v3.SLOT_S, "channels": 4, "max_retries": v3.v2.MAX_RETRIES,
           "be": [v3.v2.MIN_BE, v3.v2.MAX_BE], "queue": v3.v2.QUEUE, "of": "OF0", "dis_s": v3.v2.DIS_S,
           "desync_s": v3.v2.DESYNC_S, "app_len_B": v3.v2.APP_LEN_B, "regimes": reg, "sweep_regimes": {},
           "seeds": SEEDS, "sweep_seed": SEEDS[0], "node_depth": {str(i + 1): depth[i] for i in range(N)}}
    json.dump(sc3, open(os.path.join(exp, "scenario_v3.json"), "w"), indent=1)
    json.dump({"rule": "same seed list in all three simulators; streams differ, comparison is distributional",
               "seeds": SEEDS}, open(os.path.join(exp, "seeds.json"), "w"), indent=1)
    for rg, T in PROFILES.items():
        json.dump(v3.sixtisch_config(T, k7), open(os.path.join(exp, "6tisch", "config_%s.json" % rg), "w"), indent=2)
        json.dump(v3.tschsim_config(T, lk), open(os.path.join(exp, "tschsim", "config_%s.json" % rg), "w"), indent=1)
        open(os.path.join(exp, "cooja", "pilot_%s.csc" % rg), "w").write(v3.csc(rg, T, v3.DURATION_MIN * 60 * 1000))
    # firmware: byte-identical to tree16_v3 (no topology-specific code)
    src = os.path.join(WS, "experiments", "pilot_v3_3sim", "contiki")
    for f in ("node-root.c", "node-sender.c", "Makefile", "project-conf.h"):
        open(os.path.join(exp, "contiki", f), "w").write(open(os.path.join(src, f)).read())

    base = json.load(open(os.path.join(WS, "benchmark", "scenarios", "tree16_v3.json")))
    sc = copy.deepcopy(base)
    sc.update({"id": sid, "title": TITLES[sid],
               "description": "Generalization topology (v1.2). Same radio, MAC, routing, traffic periods, firmware and "
                              "measurement window as tree16_v3; only node count and geometry differ.",
               "provenance": "benchmark/scenarios/generalization/gen_topologies.py (layouts.py) -> experiments/%s/" % exp_name})
    sc["topology"] = {"kind": "explicit", "nodes": N, "root_id": 1, "id_mapping": base["topology"]["id_mapping"],
                      "positions_file": topo_rel, "max_hops": max(depth.values()), "mean_hops": round(h, 4)}
    sc["traffic"]["profiles"] = {rg: {"period_s": T, "rho_minimal": reg[rg]["rho"],
                                      "label": base["traffic"]["profiles"][rg]["label"]} for rg, T in PROFILES.items()}
    sc["seeds"] = {"list": SEEDS, "rule": base["seeds"]["rule"]}
    sc["materialization"] = {"generator": "benchmark/scenarios/generalization/gen_topologies.py",
                             "6tisch": {"config": "experiments/%s/6tisch/config_{profile}.json" % exp_name},
                             "tschsim": {"config": "experiments/%s/tschsim/config_{profile}.json" % exp_name},
                             "cooja": {"csc": "experiments/%s/cooja/pilot_{profile}.csc" % exp_name,
                                       "firmware_dir": "experiments/%s/contiki" % exp_name},
                             "kpi_parser": "scripts/analyze_poc_v3.py"}
    json.dump(sc, open(os.path.join(HERE, sid + ".json"), "w"), indent=2)
    hist = {d: sum(1 for v in depth.values() if v == d) for d in sorted(set(depth.values()))}
    print("%s: N=%d links=%d (comm %d) max_hops=%d mean_hops=%.3f depth=%s rho=%s" % (
        sid, N, len(lk), sum(l["kind"] == "comm" for l in lk), max(depth.values()), h, hist,
        {k: v["rho"] for k, v in reg.items()}))


def main():
    for sid, coords in LAYOUTS.items():
        materialize(sid, coords)
        subprocess.check_call([sys.executable, os.path.join(WS, "benchmark", "submissions", "dedicated_static",
                                                            "gen_schedule.py"), "--scenario", sid])


if __name__ == "__main__":
    main()
