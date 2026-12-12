#!/usr/bin/env python3
"""Generate the harmonized 3-simulator pilot (PoC v2): 6TiSCH Simulator, TSCH-Sim, Cooja/Contiki-NG.

Topology and link matrix are imported unchanged from gen_pilot_12n.py (12 nodes, 40 m spacing, UDGM
50/100 m rule). Every protocol parameter is harmonized as far as each simulator allows WITHOUT code
changes; the remaining structural differences are listed in experiments/pilot_v2_3sim/README.md and
docs/mathematical_models.md §5.

Writes into experiments/pilot_v2_3sim/:
  scenario_v2.json                        single source of truth (parameters, regimes, rho, seeds)
  topology_12n.json, seeds.json
  6tisch/topology_12n.k7.gz, 6tisch/config_<regime>.json
  tschsim/config_<regime>.json
  cooja/pilot_<regime>.csc, contiki/{project-conf.h,Makefile,node-root.c,node-sender.c}
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_pilot_12n as v1  # noqa: E402

ROOT = v1.ROOT
EXP = os.path.join(ROOT, "experiments", "pilot_v2_3sim")
SIM6 = v1.SIM6

SLOTFRAME = 11
SLOT_S = 0.010
DURATION_MIN = 30                  # 10 min warm-up + 20 min steady-state window
REGIMES = {"low_load": 20, "med_load": 10, "high_load": 6}   # r2; r1 (12/6/4) failed smoke: Cooja collapse at T=4   # app period T [s] per non-root node
SEEDS = list(range(2001, 2011))
SMOKE_SEED = 2001
N_SEND = 11
APP_LEN_B = 10
MAX_RETRIES = 7
MIN_BE, MAX_BE = 1, 5
QUEUE = 10
DIS_S = 30
DESYNC_S = 120
CAPTURE_OFF_DB = -1000             # TSCH-Sim PHY_CO_CHANNEL_REJECTION_DB: capture never succeeds


def rho(T, mean_hops):
    # rho = N * lambda * h * L_sf * T_slot  (docs/mathematical_models.md §2.1)
    return N_SEND * (1.0 / T) * mean_hops * SLOTFRAME * SLOT_S


def sixtisch_config(T, k7path):
    base = json.load(open(os.path.join(SIM6, "bin", "config.json")))
    reg = base["settings"]["regular"]
    over = {
        "exec_numSlotframesPerRun": None,
        "exec_minutesPerRun": DURATION_MIN,
        "exec_randomSeed": "__SEED__",
        "secjoin_enabled": False,
        "app": "AppPeriodic",
        "app_pkPeriod": T,
        "app_pkPeriodVar": round(1.0 / T, 4),    # relative: T*(1+U(-1/T,1/T)) = T +/- 1 s (app.py)
        "app_pkLength": APP_LEN_B,
        "rpl_of": "OF0",
        "sf_class": "SFNone",
        "tsch_slotDuration": SLOT_S,
        "tsch_slotframeLength": SLOTFRAME,
        "tsch_max_tx_retries": MAX_RETRIES,
        "tsch_tx_queue_size": QUEUE,
        "conn_class": "K7",
        "conn_trace": "{ws}/" + os.path.relpath(k7path, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),   # resolved at run time
        "conn_simulate_ack_drop": False,
        "radio_stats_log_period_s": 60,
        "phy_numChans": 4,                       # TSCH_HOPPING_SEQUENCE[:4] (tsch.py:84-87)
    }
    for k in over:
        assert k in reg, k
    reg.update(over)
    base["settings"]["combination"] = {"exec_numMotes": [12]}
    base["execution"] = {"numCPUs": 1, "numRuns": 1}
    base["post"] = []
    base["log_directory_name"] = "startTime"
    return base


def tschsim_config(T, lk):
    return {
        "SIMULATION_DURATION_SEC": DURATION_MIN * 60,
        "SIMULATION_SEED": "__SEED__",
        "SIMULATION_NUM_RUNS": 1,
        "RESULTS_DIR": "__OUTDIR__",
        "POSITIONING_NUM_NODES": 12,
        "POSITIONS": [{"ID": i + 1, "X": c[0], "Y": c[1]} for i, c in enumerate(v1.COORDS)],
        # identical directed link matrix as the K7 trace / Cooja UDGM rule (Fixed links)
        "CONNECTIONS": [{"FROM_ID": l["src"] + 1, "TO_ID": l["dst"] + 1, "LINK_MODEL": "Fixed",
                         "LINK_QUALITY": l["pdr"], "RSSI": l["rssi"]} for l in lk],
        "SIMULATION_WITH_PACKET_COLLISIONS": True,
        "PHY_CO_CHANNEL_REJECTION_DB": CAPTURE_OFF_DB,   # capture off -> any overlap corrupts (= UDGM)
        "SCHEDULING_ALGORITHM": "6tischMin",
        "TSCH_SCHEDULE_CONF_DEFAULT_LENGTH": SLOTFRAME,
        "MAC_SLOT_DURATION_US": int(SLOT_S * 1e6),
        "MAC_HOPPING_SEQUENCE": "TSCH_HOPPING_SEQUENCE_4_4",
        "MAC_MAX_RETRIES": MAX_RETRIES,
        "MAC_MIN_BE": MIN_BE,
        "MAC_MAX_BE": MAX_BE,
        "MAC_QUEUE_SIZE": QUEUE,
        "MAC_KEEPALIVE_TIMEOUT_SEC": 60,
        "MAC_DESYNC_THRESHOLD_SEC": DESYNC_S,
        "MAC_EB_PERIOD_SEC": 16,
        "MAC_MAX_EB_PERIOD_SEC": 16,
        "RPL_OBJECTIVE_FUNCTION": "OF0",
        "RPL_DIS_INTERVAL_SEC": DIS_S,
        "EMULATE_CONTIKI": True,          # OF0 parent selection without hysteresis (routing_rpl.mjs:1121)
        "NET_MAX_NEIGHBORS": 0,           # unlimited (Cooja NBR_TABLE 300); else EMULATE_CONTIKI -> 8
        "ROUTING_MAX_ROUTES": 0,          # unlimited; else EMULATE_CONTIKI -> 16
        "APP_PACKET_PERIOD_SEC": T,
        "APP_PACKET_SIZE": APP_LEN_B,     # top level (packet_source.mjs APP_PACKETS size bug)
        "APP_WARMUP_PERIOD_SEC": 0,
        "LOG_LEVELS": {"TSCH": 4},        # EB tx/rx are DEBUG-only (node.mjs:1186, :1038)
        "SAVE_RESULTS": True,
    }


PROJECT_CONF = """/* PoC v2 (3 simulators): harmonized protocol parameters. Single source: scripts/gen_pilot_v2_3sim.py */
#ifndef PROJECT_CONF_H_
#define PROJECT_CONF_H_

/* 6TiSCH Minimal: single shared cell (ts 0, ch 0), {sf}-slot slotframe, 10 ms timeslots, 4-channel hopping */
#define TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL 1
#define TSCH_SCHEDULE_CONF_DEFAULT_LENGTH      {sf}
#define TSCH_CONF_DEFAULT_TIMESLOT_TIMING      tsch_timeslot_timing_us_10000
#define TSCH_CONF_DEFAULT_HOPPING_SEQUENCE     TSCH_HOPPING_SEQUENCE_4_4

/* MAC (= Contiki-NG defaults, tsch-conf.h:382-406; set explicitly for traceability) */
#define TSCH_CONF_MAC_MAX_FRAME_RETRIES        {ret}
#define TSCH_CONF_MAC_MIN_BE                   {minbe}
#define TSCH_CONF_MAC_MAX_BE                   {maxbe}
#undef  QUEUEBUF_CONF_NUM
#define QUEUEBUF_CONF_NUM                      {q}
/* keep-alive 12..60 s, desync threshold 2 x 60 s = {desync} s (defaults, tsch-conf.h:51-72) */

/* RPL-Lite with OF0 (both macros required); DIS interval {dis} s (default, rpl-conf.h:321-326) */
#define RPL_CONF_OF_OCP                        RPL_OCP_OF0
#define RPL_CONF_SUPPORTED_OFS                 {{&rpl_of0}}
#define RPL_CONF_DIS_INTERVAL                  ({dis} * CLOCK_SECOND)

/* Energest summary every 60 s */
#define SIMPLE_ENERGEST_CONF_PERIOD            (CLOCK_SECOND * 60)

/* Instrumentation: RPL INFO (DIO/DAO/DIS tx, parent switch, found parent), MAC INFO (association done,
 * leaving the network), TSCH per-slot log (EB = bc-0- frames, frame lengths) */
#define LOG_CONF_LEVEL_RPL                     LOG_LEVEL_INFO
#define LOG_CONF_LEVEL_MAC                     LOG_LEVEL_INFO
#define TSCH_LOG_CONF_PER_SLOT                 1
#define TSCH_LOG_CONF_QUEUE_LEN                128

#endif /* PROJECT_CONF_H_ */
"""


def main():
    for sub in ("6tisch", "tschsim", "cooja", "contiki"):
        os.makedirs(os.path.join(EXP, sub), exist_ok=True)
    lk = v1.links()
    depth = v1.hop_depths(lk)
    h = sum(depth[i] for i in range(1, 12)) / 11.0
    k7 = os.path.join(EXP, "6tisch", "topology_12n.k7.gz")
    v1.write_k7(lk, k7)
    shutil.copy(os.path.join(v1.EXP, "topology_12n.json"), os.path.join(EXP, "topology_12n.json"))
    regimes = {rg: {"T_s": T, "rho": round(rho(T, h), 4)} for rg, T in REGIMES.items()}
    scenario = {
        "version": "pilot_v2_3sim",
        "duration_s": DURATION_MIN * 60, "warmup_s": 600, "window_s": [600, DURATION_MIN * 60 - 30],
        "slotframe": SLOTFRAME, "slot_s": SLOT_S, "channels": 4, "max_retries": MAX_RETRIES,
        "be": [MIN_BE, MAX_BE], "queue": QUEUE, "of": "OF0", "dis_s": DIS_S, "desync_s": DESYNC_S,
        "app_len_B": APP_LEN_B, "senders": N_SEND, "mean_hops": round(h, 4),
        "regimes": regimes, "seeds": SEEDS, "smoke_seed": SMOKE_SEED,
        "link_model": "UDGM-equivalent fixed matrix (comm d<=50 m pdr=1; interference 50<d<=100 m pdr=0, "
                      "rssi=-95); capture disabled where configurable",
    }
    json.dump(scenario, open(os.path.join(EXP, "scenario_v2.json"), "w"), indent=1)
    json.dump({"rule": "Seed i is used for run i in all THREE simulators (6TiSCH exec_randomSeed, "
                       "TSCH-Sim SIMULATION_SEED, Cooja --random-seed). Streams differ; comparison is "
                       "distributional.", "seeds": SEEDS, "smoke_seed": SMOKE_SEED},
              open(os.path.join(EXP, "seeds.json"), "w"), indent=1)
    for rg, T in REGIMES.items():
        json.dump(sixtisch_config(T, k7), open(os.path.join(EXP, "6tisch", "config_%s.json" % rg), "w"), indent=2)
        json.dump(tschsim_config(T, lk), open(os.path.join(EXP, "tschsim", "config_%s.json" % rg), "w"), indent=1)
        csc = v1.csc(rg, T, DURATION_MIN * 60 * 1000).replace("pilot_12n_", "pilot_v2_")
        open(os.path.join(EXP, "cooja", "pilot_%s.csc" % rg), "w").write(csc)
    src = os.path.join(v1.EXP, "contiki")
    for f in ("node-root.c", "node-sender.c", "Makefile"):
        shutil.copy(os.path.join(src, f), os.path.join(EXP, "contiki", f))
    open(os.path.join(EXP, "contiki", "project-conf.h"), "w").write(PROJECT_CONF.format(
        sf=SLOTFRAME, ret=MAX_RETRIES, minbe=MIN_BE, maxbe=MAX_BE, q=QUEUE, desync=DESYNC_S, dis=DIS_S))
    print("regimes:", regimes, "mean_hops=%.3f links=%d" % (h, len(lk)))


if __name__ == "__main__":
    main()
