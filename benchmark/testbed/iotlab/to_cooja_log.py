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
The node list is the experiment's (meta.json "root" and "senders", iotlab node-list syntax such as 138+139+143 or
101-115), not the set of nodes that happened to print something, so that a silent board cannot shift the ids of the
others. Lines from nodes outside that list are dropped.
A run with a duplicated firmware node id, a listed node with no serial output or without a boot line after the
reset, or an incomplete meta.json is reported (SystemExit with the reason) and not converted, so that it cannot be
scored silently with wrong ids.
"""
import json
import os
import re
import sys

MIN_COVER = 0.95   # a run whose serial output ends before this fraction of run_s is not scored
RE_LINE = re.compile(r"^(\d+\.\d+);([a-z0-9-]+);(.*)$")
RE_BOOT = re.compile(r"Node ID: (\d+)")
RE_TX = re.compile(r"(\] TX )(\d+)( )")
RE_RX = re.compile(r"(\] RX )(\d+)( )")


def m3_num(name):
    return int(name.split("-")[-1])


def expand_nodes(spec):
    """iotlab node-list syntax -> sorted M3 numbers: "138+139+143" or "101-103+105" -> [101, 102, 103, 105]."""
    out = set()
    for part in str(spec).replace(" ", "").split("+"):
        if not part:
            continue
        part = part.split("-", 1)[1] if part.startswith("m3-") else part
        if "-" in part:
            a, b = part.split("-", 1)
            out.update(range(int(a), int(b) + 1))
        else:
            out.add(int(part))
    return sorted(out)


def node_order(meta):
    """["m3-<root>", "m3-<sender>", ...]: root first, then the senders by M3 number (the Cooja id order)."""
    root = meta["root"] if str(meta["root"]).startswith("m3-") else "m3-%s" % meta["root"]
    senders = ["m3-%d" % n for n in expand_nodes(meta["senders"]) if "m3-%d" % n != root]
    return [root] + senders


def read_meta(src):
    path = os.path.join(src, "meta.json")
    if not os.path.exists(path):
        raise SystemExit("%s: no meta.json (run cut short, e.g. by the end of the experiment, or still running)" % src)
    try:
        meta = json.load(open(path))
    except ValueError as e:
        raise SystemExit("%s: meta.json unreadable (%s)" % (src, e))
    miss = [k for k in ("t0_epoch", "run_s", "root", "senders", "scenario", "submission", "profile", "rep")
            if k not in meta]
    if miss:
        raise SystemExit("%s: meta.json lacks %s" % (src, ", ".join(miss)))
    return meta


def convert(src, dst, meta=None):
    meta = meta or read_meta(src)
    t0, run_s = float(meta["t0_epoch"]), float(meta["run_s"])
    order = node_order(meta)
    root = order[0]
    if not os.path.exists(os.path.join(src, "serial.log")):
        raise SystemExit("%s: no serial.log" % src)
    listed = set(order)
    lines = []
    for raw in open(os.path.join(src, "serial.log"), errors="replace"):
        m = RE_LINE.match(raw.rstrip("\n"))
        if m and m.group(2) in listed:
            lines.append((float(m.group(1)), m.group(2), m.group(3)))
    heard = {n for _, n, _ in lines}
    if root not in heard:
        raise SystemExit("%s: no serial output from the root %s" % (src, root))
    silent = [n for n in order if n not in heard]
    if silent:
        raise SystemExit("%s: no serial output from %s" % (src, ", ".join(silent)))
    last = max(ts for ts, _, _ in lines) - t0
    if last < MIN_COVER * run_s:
        raise SystemExit("%s: serial output stops %.0f s into a %.0f s run (aggregator or experiment stopped)"
                         % (src, last, run_s))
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
    return len(order), {n: fw[n] for n in order}


if __name__ == "__main__":
    print("converted, %d nodes" % convert(sys.argv[1], sys.argv[2])[0])
