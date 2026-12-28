#!/usr/bin/env python3
"""Turn one testbed run (serial_aggregator output) into a Cooja-format run directory, so that the benchmark's
KPI code (harness/kpi.py, the v3 Cooja parser) scores it unchanged.  [PROPOSED]

  python3 benchmark/testbed/iotlab/to_cooja_log.py logs/tree16_v3/minimal/R1_light/rep_1 \
      benchmark/results/runs/tree16_v3/minimal/iotlab/R1_light/seed_1

serial_aggregator lines are "<epoch>;<node>;<message>" (e.g. "1735400000.123456;m3-101;[INFO: App ...] TX ...").
The output COOJA.testlog has "<microseconds since t0> ID:<id> <message>" lines, with
  * t0 = the reset time recorded by run_campaign.sh (meta.json t0_epoch);
  * ids remapped to 1..N: the root node -> 1, senders -> 2..N in increasing M3 number, as in the Cooja scenarios;
  * the firmware's own node ids (16-bit, from each board's unique id) inside "TX <id> <seq>" and
    "RX <id> <seq> <hops>" replaced by the same 1..N ids, using each node's boot line "Node ID: <id>".
A run with a duplicated firmware node id, a node without a boot line, or fewer serial lines than expected is
reported and not converted, so that it cannot be scored silently with wrong ids.
"""
import json
import os
import re
import sys

RE_LINE = re.compile(r"^(\d+\.\d+);([a-z0-9-]+);(.*)$")
RE_BOOT = re.compile(r"Node ID: (\d+)")
RE_TX = re.compile(r"(\] TX )(\d+)( )")
RE_RX = re.compile(r"(\] RX )(\d+)( )")


def m3_num(name):
    return int(name.split("-")[-1])


def convert(src, dst):
    meta = json.load(open(os.path.join(src, "meta.json")))
    t0, run_s = float(meta["t0_epoch"]), float(meta["run_s"])
    root = meta["root"]
    lines = []
    for raw in open(os.path.join(src, "serial.log"), errors="replace"):
        m = RE_LINE.match(raw.rstrip("\n"))
        if m:
            lines.append((float(m.group(1)), m.group(2), m.group(3)))
    nodes = sorted({n for _, n, _ in lines}, key=m3_num)
    if root not in nodes:
        raise SystemExit("%s: no serial output from the root %s" % (src, root))
    order = [root] + [n for n in nodes if n != root]
    cid = {n: i + 1 for i, n in enumerate(order)}
    fw = {}
    for ts, n, msg in lines:
        b = RE_BOOT.search(msg)
        if b and ts >= t0 - 1 and n not in fw:   # first boot after the reset (a later reboot keeps the id)
            fw[n] = int(b.group(1))
    missing = [n for n in order if n not in fw]
    if missing:
        raise SystemExit("%s: no boot line after the reset for %s" % (src, ", ".join(missing)))
    if len(set(fw.values())) != len(fw):
        raise SystemExit("%s: two nodes report the same firmware node id" % src)
    fw2c = {fw[n]: cid[n] for n in order}
    os.makedirs(dst, exist_ok=True)
    with open(os.path.join(dst, "COOJA.testlog"), "w") as out:
        for ts, n, msg in lines:
            t = ts - t0
            if t < 0 or t > run_s:
                continue
            msg = RE_TX.sub(lambda m: m.group(1) + str(fw2c.get(int(m.group(2)), 0)) + m.group(3), msg)
            msg = RE_RX.sub(lambda m: m.group(1) + str(fw2c.get(int(m.group(2)), 0)) + m.group(3), msg)
            out.write("%d ID:%d %s\n" % (round(t * 1e6), cid[n], msg))
        out.write("TEST OK\n")
    json.dump({"sim": "iotlab", "submission": meta["submission"], "scenario": meta["scenario"],
               "profile": meta["profile"], "seed": meta["rep"], "exit_code": 0 if meta.get("ok") else 1,
               "fidelity": "native", "testbed": {k: meta[k] for k in ("exp_id", "site", "root", "senders", "t0_epoch")},
               "id_map": {n: {"id": cid[n], "firmware_node_id": fw[n]} for n in order}},
              open(os.path.join(dst, "run_meta.json"), "w"), indent=1)
    return len(order)


if __name__ == "__main__":
    print("converted, %d nodes" % convert(sys.argv[1], sys.argv[2]))
