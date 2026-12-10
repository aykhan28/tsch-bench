#!/usr/bin/env python3
"""Generate the stressed 3-simulator pilot (PoC v3): 16 nodes, 4-hop tree with a 2-node bottleneck
around the root, 6TiSCH Minimal with a 29-slot slotframe, harmonized as in v2 (docs/mathematical_models.md §5).

  python3 scripts/gen_pilot_v3_3sim.py                 # writes the 4 study regimes R1..R4
  python3 scripts/gen_pilot_v3_3sim.py --sweep 60 30   # additionally writes sweep regimes T60, T30, ...

Writes into experiments/pilot_v3_3sim/: scenario_v3.json, topology_16n.json, seeds.json,
  6tisch/{topology_16n.k7.gz, config_<regime>.json}, tschsim/config_<regime>.json,
  cooja/pilot_<regime>.csc, contiki/{project-conf.h, Makefile, node-root.c, node-sender.c}
"""
import gzip
import json
import math
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_pilot_12n as v1          # noqa: E402  (Cooja templates, UDGM constants)
import gen_pilot_v2_3sim as v2      # noqa: E402  (harmonized parameter set, TSCH-Sim/6TiSCH config builders)

ROOT = v1.ROOT
EXP = os.path.join(ROOT, "experiments", os.environ.get("V3_EXP", "pilot_v3_3sim"))
SLOTFRAME = int(os.environ.get("V3_SF", 29))
LAYOUT = os.environ.get("V3_LAYOUT", "lines45")
SLOT_S = 0.010
DURATION_MIN = 30
# study regimes: app period T [s]; fixed after the 1-seed sweep (see docs/POC_V3_RESULTS.md §2)
REGIMES = {"R1_light": 60, "R2_mod": 40, "R3_heavy": 30, "R4_stress": 25}   # rule-based choice from sweep A
SEEDS = list(range(3001, 3011))
SWEEP_SEED = 3001

# Root (0,0); only 2 one-hop neighbours (bottleneck); 6 two-hop, 6 three-hop, 1 four-hop.
LAYOUTS = {
    # 40 m grid (first sweep; collapsed in Cooja at every load, docs/POC_V3_RESULTS.md §2)
    "grid40": [(0, 0), (40, 0), (-40, 0),
               (80, 0), (40, 40), (40, -40), (-80, 0), (-40, 40), (-40, -40),
               (120, 0), (80, 40), (80, -40), (-120, 0), (-80, 40), (-80, -40), (160, 0)],
    # 45 m line branches, no diagonal comm neighbours (sparser interference)
    "lines45": [(0, 0), (45, 0), (-45, 0),
                (90, 0), (45, 45), (45, -45), (-90, 0), (-45, 45), (-45, -45),
                (135, 0), (45, 90), (45, -90), (-135, 0), (-45, 90), (-45, -90), (180, 0)],
}
COORDS = LAYOUTS[LAYOUT]
N = len(COORDS)
N_SEND = N - 1


def dist(a, b):
    return math.hypot(COORDS[a][0] - COORDS[b][0], COORDS[a][1] - COORDS[b][1])


def links():
    out = []
    for s in range(N):
        for t in range(N):
            if s == t:
                continue
            d = dist(s, t)
            if d <= v1.TX_RANGE:
                out.append(dict(src=s, dst=t, dist_m=round(d, 2), pdr=1.0, rssi=round(v1.udgm_rssi(d), 2),
                                kind="comm"))
            elif d <= v1.INTF_RANGE:
                out.append(dict(src=s, dst=t, dist_m=round(d, 2), pdr=0.0, rssi=v1.SS_WEAK, kind="interference"))
    return out


def hop_depths(lk):
    adj = {i: [l["dst"] for l in lk if l["src"] == i and l["kind"] == "comm"] for i in range(N)}
    depth, frontier = {0: 0}, [0]
    while frontier:
        nxt = []
        for u in frontier:
            for v in adj[u]:
                if v not in depth:
                    depth[v] = depth[u] + 1
                    nxt.append(v)
        frontier = nxt
    return depth


def write_k7(lk, path):
    hdr = {"start_date": "2026-01-01T00:00:00.0", "stop_date": "2026-01-01T02:00:00.0",
           "node_count": N, "channels": list(range(11, 27))}
    with gzip.open(path, "wt") as f:
        f.write(json.dumps(hdr) + "\n")
        f.write("datetime,src,dst,channel,mean_rssi,pdr\n")
        for l in lk:
            f.write("%s,%d,%d,,%s,%s\n" % (hdr["start_date"], l["src"], l["dst"], l["rssi"], l["pdr"]))


def rho(T, h):
    return N_SEND * (1.0 / T) * h * SLOTFRAME * SLOT_S


def csc(regime, period, timeout_ms):
    def motes(ids):
        return "\n".join(v1.MOTE_TMPL.format(x=COORDS[i][0], y=COORDS[i][1], id=i + 1) for i in ids)
    root = v1.MOTETYPE_TMPL.format(desc="root", src="node-root",
                                   commands="$(MAKE) TARGET=cooja clean\n$(MAKE) -j$(CPUS) node-root.cooja TARGET=cooja",
                                   motes=motes([0]))
    snd = v1.MOTETYPE_TMPL.format(desc="sender T=%ds" % period, src="node-sender",
                                  commands="$(MAKE) -j$(CPUS) node-sender.cooja TARGET=cooja SEND_INTERVAL_S=%d" % period,
                                  motes=motes(range(1, N)))
    return v1.CSC_TMPL.format(regime=regime, seed=1, tx=v1.TX_RANGE, intf=v1.INTF_RANGE,
                              motetypes=root + "\n" + snd, timeout_ms=timeout_ms).replace("pilot_12n_", "pilot_v3_")


def sixtisch_config(T, k7):
    c = v2.sixtisch_config(T, k7)
    r = c["settings"]["regular"]
    r["tsch_slotframeLength"] = SLOTFRAME
    r["exec_minutesPerRun"] = DURATION_MIN
    c["settings"]["combination"] = {"exec_numMotes": [N]}
    return c


def tschsim_config(T, lk):
    c = v2.tschsim_config(T, lk)
    c.update({"TSCH_SCHEDULE_CONF_DEFAULT_LENGTH": SLOTFRAME, "POSITIONING_NUM_NODES": N,
              "POSITIONS": [{"ID": i + 1, "X": x, "Y": y} for i, (x, y) in enumerate(COORDS)],
              "SIMULATION_DURATION_SEC": DURATION_MIN * 60})
    return c


def main():
    regimes = dict(REGIMES)
    if "--sweep" in sys.argv:
        for t in sys.argv[sys.argv.index("--sweep") + 1:]:
            regimes["T%s" % t] = int(t)
    for sub in ("6tisch", "tschsim", "cooja", "contiki"):
        os.makedirs(os.path.join(EXP, sub), exist_ok=True)
    lk = links()
    depth = hop_depths(lk)
    assert len(depth) == N, "topology not connected"
    h = sum(depth[i] for i in range(1, N)) / N_SEND
    k7 = os.path.join(EXP, "6tisch", "topology_16n.k7.gz")
    write_k7(lk, k7)
    json.dump({"description": "16-node 4-hop tree, 2-node bottleneck at the root, 40 m grid", "units": "meters",
               "id_mapping": "6tisch_id = i (root 0) <-> cooja_id = tschsim_id = i+1 (root 1)",
               "radio_rule": "UDGM 50/100 m, comm pdr 1, interference pdr 0 rssi -95 (as v1/v2)",
               "nodes": [{"sixtisch_id": i, "cooja_id": i + 1, "x": c[0], "y": c[1], "min_hops": depth[i]}
                         for i, c in enumerate(COORDS)],
               "mean_min_hops_non_root": round(h, 4), "max_hops": max(depth.values()), "links": lk},
              open(os.path.join(EXP, "topology_16n.json"), "w"), indent=1)
    reg = {rg: {"T_s": T, "rho": round(rho(T, h), 4)} for rg, T in regimes.items()}
    sc = {"version": "pilot_v3_3sim", "layout": LAYOUT, "nodes": N, "senders": N_SEND, "mean_hops": round(h, 4),
          "duration_s": DURATION_MIN * 60, "warmup_s": 600, "window_s": [600, DURATION_MIN * 60 - 30],
          "slotframe": SLOTFRAME, "slot_s": SLOT_S, "channels": 4, "max_retries": v2.MAX_RETRIES,
          "be": [v2.MIN_BE, v2.MAX_BE], "queue": v2.QUEUE, "of": "OF0", "dis_s": v2.DIS_S, "desync_s": v2.DESYNC_S,
          "app_len_B": v2.APP_LEN_B, "regimes": {k: reg[k] for k in REGIMES}, "sweep_regimes":
          {k: reg[k] for k in regimes if k not in REGIMES}, "seeds": SEEDS, "sweep_seed": SWEEP_SEED,
          "node_depth": {str(i + 1): depth[i] for i in range(N)}}
    json.dump(sc, open(os.path.join(EXP, "scenario_v3.json"), "w"), indent=1)
    json.dump({"rule": "same seed list in all three simulators; streams differ, comparison is distributional",
               "seeds": SEEDS, "sweep_seed": SWEEP_SEED}, open(os.path.join(EXP, "seeds.json"), "w"), indent=1)
    for rg, T in regimes.items():
        json.dump(sixtisch_config(T, k7), open(os.path.join(EXP, "6tisch", "config_%s.json" % rg), "w"), indent=2)
        json.dump(tschsim_config(T, lk), open(os.path.join(EXP, "tschsim", "config_%s.json" % rg), "w"), indent=1)
        open(os.path.join(EXP, "cooja", "pilot_%s.csc" % rg), "w").write(csc(rg, T, DURATION_MIN * 60 * 1000))
    src = os.path.join(v2.EXP, "contiki")
    for f in ("node-root.c", "node-sender.c", "Makefile"):
        shutil.copy(os.path.join(src, f), os.path.join(EXP, "contiki", f))
    open(os.path.join(EXP, "contiki", "project-conf.h"), "w").write(v2.PROJECT_CONF.format(
        sf=SLOTFRAME, ret=v2.MAX_RETRIES, minbe=v2.MIN_BE, maxbe=v2.MAX_BE, q=v2.QUEUE, desync=v2.DESYNC_S,
        dis=v2.DIS_S).replace("PoC v2 (3 simulators)", "PoC v3 (3 simulators, stressed)"))
    print("nodes=%d links=%d (comm %d) max_hops=%d mean_hops=%.3f depth_hist=%s" % (
        N, len(lk), sum(l["kind"] == "comm" for l in lk), max(depth.values()), h,
        {d: sum(1 for v in depth.values() if v == d) for d in sorted(set(depth.values()))}))
    print(json.dumps(reg))


if __name__ == "__main__":
    main()
