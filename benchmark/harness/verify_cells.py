#!/usr/bin/env python3
"""Cell-usage check: did the scheduler's own cells actually carry the unicast traffic?

  python3 benchmark/harness/verify_cells.py --scenario tree16_v3 --submission orchestra_sender --profile R1_light --seed 3001

For every unicast frame transmitted after the warm-up, the per-simulator log gives sender, receiver and
the slot it used:
  Cooja     TSCH-LOG '{asn .. link <handle> <size> <burst> <timeslot> <choff> ch ..} uc-.. tx LL-src->LL-dst'
            (os/net/mac/tsch/tsch-log.c:86-90)
  TSCH-Sim  'asn=<asn> id=<src> TSCH tx a packet to=<dst>'  -> slot = asn mod L
  6TiSCH    tsch.txdone with srcMac/dstMac and slot_offset
The frame is counted as "in the rule's cell" if its slot equals the slot the submission's rule assigns
to (src, dst). The rule is given per submission id below; the share is reported per simulator.
"""
import argparse
import glob
import json
import os
import re

BENCH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WARM_S, SLOT_S = 600.0, 0.010


def rule(sub, scenario):
    if sub == "orchestra_sender":
        return 17, lambda s, d: s % 17
    if sub == "orchestra_link":
        return 17, lambda s, d: (s + 264 * d) % 17
    if sub == "dedicated_static":
        sch = json.load(open(os.path.join(BENCH, "submissions", "dedicated_static", "schedule_%s.json" % scenario)))
        cells = {}
        for c in sch["cells"]:
            cells.setdefault((c["tx"], c["rx"]), set()).add(c["slot"])
        return sch["slotframe"], lambda s, d: cells.get((s, d), set())
    raise SystemExit("no rule for %s" % sub)


def ok(expect, slot):
    return slot in expect if isinstance(expect, set) else slot == expect


def cooja(d, L, f):
    n = hit = 0
    rx = re.compile(r"^(\d+) ID:\d+ \[INFO: TSCH-LOG\s*\] \{asn \S+ link\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+) ch\s+\d+\} uc-\S+ tx LL-([0-9a-f]+)->LL-([0-9a-f]+)")
    for line in open(os.path.join(d, "COOJA.testlog"), errors="replace"):
        m = rx.match(line)
        if not m or int(m.group(1)) * 1e-6 < WARM_S:
            continue
        size, ts, s, dd = int(m.group(3)), int(m.group(5)), int(m.group(7), 16), int(m.group(8), 16)
        n += 1
        hit += size == L and ok(f(s, dd), ts)
    return n, hit


def tschsim(d, L, f):
    n = hit = 0
    rx = re.compile(r"^asn=(\d+)\s+id=(\d+)\s+TSCH\s+tx a packet to=(\d+)")
    for line in open(os.path.join(d, "log.txt"), errors="replace"):
        m = rx.match(line)
        if not m or int(m.group(1)) * SLOT_S < WARM_S:
            continue
        n += 1
        hit += ok(f(int(m.group(2)), int(m.group(3))), int(m.group(1)) % L)
    return n, hit


def cid(mac):
    """6TiSCH EUI-64 = 02-00-..-00 + id, root (id 0) + 0x10000 (Mote.py:203-215) -> common id = id + 1."""
    v = int(mac.replace("-", ""), 16) - 0x0200000000000000
    return 1 if v == 0x10000 else v + 1


def sixtisch(d, L, f):
    n = hit = 0
    for fn in glob.glob(os.path.join(d, "simData", "*", "*.dat")):
        for line in open(fn):
            if '"tsch.txdone"' not in line or "FF-FF" in line:
                continue
            e = json.loads(line)
            if e["_asn"] * SLOT_S < WARM_S:
                continue
            mac = e["packet"]["mac"]
            s, dd = cid(mac["srcMac"]), cid(mac["dstMac"])
            n += 1
            hit += ok(f(s, dd), e["slot_offset"])
    return n, hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="tree16_v3")
    ap.add_argument("--submission", required=True)
    ap.add_argument("--profile", default="R1_light")
    ap.add_argument("--seed", type=int, default=3001)
    a = ap.parse_args()
    L, f = rule(a.submission, a.scenario)
    base = os.path.join(BENCH, "results", "runs", a.scenario, a.submission)
    out = {}
    for sim, fn in (("6tisch", sixtisch), ("tschsim", tschsim), ("cooja", cooja)):
        d = os.path.join(base, sim, a.profile, "seed_%d" % a.seed)
        n, hit = fn(d, L, f)
        out[sim] = {"unicast_tx": n, "in_rule_cell": hit, "share": round(hit / n, 4) if n else None}
    print(json.dumps({"submission": a.submission, "profile": a.profile, "seed": a.seed, "after_s": WARM_S, **out}))


if __name__ == "__main__":
    main()
