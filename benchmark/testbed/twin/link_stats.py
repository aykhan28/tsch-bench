#!/usr/bin/env python3
"""Per-link statistics from one run in the Cooja log format (a Cooja run, or a testbed run converted with
benchmark/testbed/iotlab/to_cooja_log.py), so that the testbed and its Cooja twin are measured the same way.  [PROPOSED]

  python3 benchmark/testbed/twin/link_stats.py <run_dir> [--t0 S] [--t1 S] [--json out.json]

Reads <run_dir>/COOJA.testlog ("<us> ID:<id> <message>"). Link-layer addresses (LL-xxxx in the TSCH per-slot log)
are mapped to node ids with each node's boot line "Link-layer address: ...". Output:
  bc[(s, d)] = [frames node d received from s in broadcast cells, broadcast frames s sent]
               (EBs, DIOs, DIS; ratio = reception ratio of s -> d *including* collisions, half-duplex and the time
               d was not synchronised: the same quantity in both logs, not the bare link PRR)
  uc[(s, d)] = [unicast attempts s -> d that got an ACK (st 0), all attempts s -> d]
  bc_sync[(s, d)] = the same, counting only the frames s sent while d was associated (TSCH "association done"
               until "leaving the network"): removes the time d was not synchronised, leaves collisions and half-duplex
  synced[n]  = share of the run node n was associated
  hops[n]    = hop counts of node n's packets that reached the root (root "RX <id> <seq> <hops>" lines)
  parent[n]  = parent switches of node n: {parent id: count}
"""
import argparse
import collections
import json
import os
import re

RE = re.compile(r"^(\d+) ID:(\d+) (.*)$")
RE_LL = re.compile(r"Link-layer address: [0-9a-f.]*?([0-9a-f]{4})$")
RE_SLOT = re.compile(r"\} (bc|uc)-\d+-\d+ (tx|rx) LL-([0-9a-f]{4})->LL-([0-9a-fNUL]{4})(?:.*?, st (\d+)\s+(\d+))?")
RE_RX = re.compile(r"App\s+\] RX (\d+) \d+ (\d+)")
RE_ASSOC = re.compile(r"TSCH\s*\] association done")
RE_LEAVE = re.compile(r"leaving the network")
RE_PS = re.compile(r"parent switch: .* -> fe80::([0-9a-f:]+)$")


def parse(run_dir, t0=0.0, t1=1e12):
    ll, lines = {}, []
    with open(os.path.join(run_dir, "COOJA.testlog"), errors="replace") as f:
        for raw in f:
            m = RE.match(raw.rstrip("\n"))
            if not m:
                continue
            t, n, msg = int(m.group(1)) / 1e6, int(m.group(2)), m.group(3)
            b = RE_LL.search(msg)
            if b:
                ll.setdefault(b.group(1), n)
            lines.append((t, n, msg))
    # fe80::<iid>: Cooja iid ends with the last 16 bits of the link-layer address, testbed iid is those 16 bits
    bc = collections.defaultdict(lambda: [0, 0])
    bc_tx = collections.Counter()
    uc = collections.defaultdict(lambda: [0, 0])
    hops = collections.defaultdict(list)
    parent = collections.defaultdict(collections.Counter)
    for t, n, msg in lines:
        if t < t0 or t > t1:
            continue
        s = RE_SLOT.search(msg)
        if s:
            kind, dirn, src, dst, st = s.group(1), s.group(2), s.group(3), s.group(4), s.group(5)
            sid = ll.get(src)
            if sid is None:
                continue
            if kind == "bc":
                if dirn == "tx":
                    bc_tx[sid] += 1
                elif sid != n:
                    bc[(sid, n)][0] += 1
            elif dirn == "tx" and dst in ll:
                d = ll[dst]
                uc[(sid, d)][1] += 1
                uc[(sid, d)][0] += int(st == "0")
            continue
        r = RE_RX.search(msg)
        if r:
            hops[int(r.group(1))].append(int(r.group(2)))
            continue
        p = RE_PS.search(msg)
        if p:
            par = ll.get(p.group(1).split(":")[-1].zfill(4))
            parent[n][par] += 1
    # association intervals (the root is associated from its start as coordinator)
    iv = collections.defaultdict(list)
    cur = {}
    t_end = lines[-1][0] if lines else 0.0
    for t, n, msg in lines:
        if "TSCH" not in msg:
            continue
        if RE_ASSOC.search(msg) or "starting as coordinator" in msg:
            cur.setdefault(n, t)
        elif RE_LEAVE.search(msg) and n in cur:
            iv[n].append((cur.pop(n), t))
    for n, t in cur.items():
        iv[n].append((t, t_end))

    def synced(n, t):
        return any(a <= t <= b for a, b in iv.get(n, ()))
    bc_sync = collections.defaultdict(lambda: [0, 0])
    txt = collections.defaultdict(list)
    for t, n, msg in lines:
        if t < t0 or t > t1 or "bc-" not in msg:
            continue
        s = RE_SLOT.search(msg)
        if not s or s.group(1) != "bc" or s.group(3) not in ll:
            continue
        sid = ll[s.group(3)]
        if s.group(2) == "tx":
            txt[sid].append(t)
        elif sid != n:
            bc_sync[(sid, n)][0] += 1
    nodes = sorted(set(ll.values()))
    for s in nodes:
        for d in nodes:
            if s != d:
                bc_sync[(s, d)][1] = sum(1 for t in txt[s] if synced(d, t))
    span = max(min(t1, t_end) - t0, 1e-9)
    sync_share = {n: sum(max(0.0, min(b, t1) - max(a, t0)) for a, b in iv.get(n, ())) / span for n in set(ll.values())}
    for s in nodes:
        for d in nodes:
            if s != d and (s, d) in bc or bc_tx[s]:
                if s != d:
                    bc[(s, d)][1] = bc_tx[s]
    return {"nodes": nodes,
            "bc": {"%d>%d" % k: v for k, v in bc.items() if k[0] != k[1]},
            "bc_sync": {"%d>%d" % k: v for k, v in bc_sync.items()},
            "synced": {str(k): round(v, 4) for k, v in sync_share.items()},
            "uc": {"%d>%d" % k: v for k, v in uc.items()},
            "hops": {str(k): v for k, v in hops.items()},
            "parent": {str(k): {str(a): b for a, b in v.items()} for k, v in parent.items()}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float, default=1e12)
    ap.add_argument("--json")
    a = ap.parse_args()
    r = parse(a.run_dir, a.t0, a.t1)
    if a.json:
        json.dump(r, open(a.json, "w"), indent=0)
    for k, (x, n) in sorted(r["bc"].items(), key=lambda kv: tuple(map(int, kv[0].split(">")))):
        if n:
            print("bc %s %d/%d %.3f" % (k, x, n, x / n))
