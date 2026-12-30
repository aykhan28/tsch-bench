#!/usr/bin/env python3
"""Per-sender delivery over time in the converted testbed runs: who stops being delivered, and when.  [PROPOSED]

  python3 benchmark/testbed/iotlab/late_stops.py [benchmark/results/runs] [--out benchmark/results/testbed/late_stops.md]

Reads the COOJA.testlog files that score_testbed.py wrote (results/runs/<scenario>/<submission>/iotlab/<profile>/
exp<id>_rep<n>/) and lists, per run, the packets sent and not received at the root and every sender whose last
packet reached the root more than STOP_S seconds before the end of the run (Cooja ids; root = 1). This is the
pattern of pilot 2b (four senders of Orchestra RB stopped after 18-29 min). It shows that a sender stopped being
delivered, not why. Pilot runs (rep_0) are left out unless --with-pilots.
"""
import argparse
import collections
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.abspath(os.path.join(HERE, "..", "..", "results", "runs"))
RE = re.compile(r"^(\d+) ID:(\d+) .*\] (TX|RX) (\d+) ")
STOP_S, RUN_S = 300, 1800


def run_stops(path, run_s=RUN_S, stop_s=STOP_S):
    tx, rx, last = collections.Counter(), collections.Counter(), collections.defaultdict(float)
    for line in open(path):
        m = RE.match(line)
        if not m:
            continue
        t, src = int(m.group(1)) / 1e6, int(m.group(4))
        if m.group(3) == "TX":
            tx[src] += 1
        else:
            rx[src] += 1
            last[src] = max(last[src], t)
    stops = sorted((s, last[s]) for s in tx if last[s] < run_s - stop_s)
    return sum(tx.values()) - sum(rx.values()), stops


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="?", default=RUNS)
    ap.add_argument("--with-pilots", action="store_true", help="also list the pilot runs (rep_0)")
    ap.add_argument("--out", default=os.path.join(RUNS, "..", "testbed", "late_stops.md"))
    a = ap.parse_args()
    L = ["# Testbed: senders that stop being delivered", "",
         "Per run: packets not received at the root, and senders (Cooja id, root = 1) whose last delivered packet",
         "came more than %d s before the end of the %d s run, with the minute of that packet." % (STOP_S, RUN_S), "",
         "| Scheduler | Profile | run | lost | senders stopping (id @ min) |", "|---|---|---|---|---|"]
    per = collections.defaultdict(lambda: [0, 0])
    for p in sorted(glob.glob(os.path.join(a.runs, "*", "*", "iotlab", "*", "exp*", "COOJA.testlog"))):
        parts = p.split(os.sep)
        sub, pr, run = parts[-5], parts[-3], parts[-2]
        if run.endswith("_rep0") and not a.with_pilots:
            continue
        lost, stops = run_stops(p)
        per[(sub, pr)][0] += 1
        per[(sub, pr)][1] += bool(stops)
        L.append("| %s | %s | %s | %d | %s |" % (sub, pr, run, lost, ", ".join("%d @ %.1f" % (s, t / 60) for s, t in stops) or "—"))
    L += ["", "| Scheduler | Profile | runs with a stopping sender |", "|---|---|---|"]
    L += ["| %s | %s | %d/%d |" % (s, p, v[1], v[0]) for (s, p), v in sorted(per.items())]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
