#!/usr/bin/env python3
"""Pick 16 M3 nodes along one corridor for the testbed runs (1 root + 15 senders).  [PROPOSED]

  iotlab-status --nodes --site grenoble --archi m3:at86rf231 --state Alive > nodes.json
  python3 pick_nodes.py nodes.json --first 95 --last 178 --step 5

Reads the node list (items with network_address and x, y, z), keeps the alive M3 nodes whose number lies in
[first, last] (one corridor, e.g. Grenoble F2 = m3-95..178), sorts them by their position along the corridor's
main axis and takes every <step>-th node until 16 are chosen. The first one is the root. Prints the node-list
arguments for run_campaign.sh and the spacing actually obtained, so the choice can be checked against the hop
counts of the pilot run (target: up to 4 hops, mean about 2.4, as in tree16_v3).
"""
import argparse
import json
import math


def num(addr):
    return int(addr.split(".")[0].split("-")[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nodes_json")
    ap.add_argument("--first", type=int, required=True)
    ap.add_argument("--last", type=int, required=True)
    ap.add_argument("--step", type=int, default=5)
    ap.add_argument("-n", type=int, default=16)
    ap.add_argument("--root-last", action="store_true", help="put the root at the other end of the corridor")
    ap.add_argument("--window", type=float, metavar="LENGTH_M",
                    help="instead of every step-th node: the n consecutive alive nodes whose span is closest to "
                         "LENGTH_M metres with no spacing above twice the median (pilot 2 set: 10.8 m)")
    a = ap.parse_args()
    items = json.load(open(a.nodes_json))
    items = items.get("items", items)
    ok = [it for it in items if it["network_address"].startswith("m3-") and a.first <= num(it["network_address"]) <= a.last
          and str(it.get("x", "")) not in ("", "None")]
    xs, ys = [float(it["x"]) for it in ok], [float(it["y"]) for it in ok]
    axis = "x" if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else "y"
    ok.sort(key=lambda it: float(it[axis]), reverse=a.root_last)
    if a.window:
        best = None
        for i in range(len(ok) - a.n + 1):
            w = ok[i:i + a.n]
            g = [math.dist((float(p["x"]), float(p["y"])), (float(q["x"]), float(q["y"]))) for p, q in zip(w, w[1:])]
            span = math.dist((float(w[0]["x"]), float(w[0]["y"])), (float(w[-1]["x"]), float(w[-1]["y"])))
            if max(g) > 2 * max(sorted(g)[len(g) // 2], 0.3):
                continue
            if best is None or abs(span - a.window) < best[0]:
                best = (abs(span - a.window), w)
        if best is None:
            raise SystemExit("no window of %d alive nodes without a large gap in this range" % a.n)
        pick = best[1]
    else:
        pick = ok[::a.step][:a.n]
    if len(pick) < a.n:
        raise SystemExit("only %d nodes with step %d; lower --step or widen the range" % (len(pick), a.step))
    ids = [num(it["network_address"]) for it in pick]
    gaps = [math.dist((float(p["x"]), float(p["y"])), (float(q["x"]), float(q["y"]))) for p, q in zip(pick, pick[1:])]
    print("root:    %d" % ids[0])
    print("senders: %s" % "+".join(map(str, ids[1:])))
    print("corridor length used: %.1f m, mean spacing %.2f m (min %.2f, max %.2f)" % (
        math.dist((float(pick[0]["x"]), float(pick[0]["y"])), (float(pick[-1]["x"]), float(pick[-1]["y"]))),
        sum(gaps) / len(gaps), min(gaps), max(gaps)))
    med = sorted(gaps)[len(gaps) // 2]
    big = [(ids[i], ids[i + 1], g) for i, g in enumerate(gaps) if g > 2 * med]
    for u, v, g in big:
        print("WARNING: gap of %.1f m between m3-%d and m3-%d (median spacing %.1f m); nodes beyond it may not join"
              % (g, u, v, med))
    if big:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
