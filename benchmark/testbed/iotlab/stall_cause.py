#!/usr/bin/env python3
"""Why do senders stop being delivered on the testbed? Per run, per node: queue stalls and what came before.  [PROPOSED]

  python3 benchmark/testbed/iotlab/stall_cause.py LOGS [--out benchmark/results/testbed/stall_cause.md]

Reads the raw serial logs (logs/<scenario>/<submission>/<profile>/rep_<n>/serial.log + meta.json) and, for every
node, follows from the firmware's own INFO/ERR lines:
  * its unicast Tx links in Orchestra's unicast slotframe (TSCH Sched add_link/remove_link sf=1 with Tx), by timeslot;
  * its TSCH time source ("TSCH Queue] update time source: A -> B") and RPL parent ("parent switch");
  * "can't send packet to X ..., queue q/Q g/G": the packet could not be queued because the global queue is full
    (g = G); q = packets already queued for X.
A node *stalls* when its global queue is full. The neighbor that holds the most queued packets at that moment is
the *blocking neighbor*; the stall is of the #3354 kind when that neighbor is a former time source of the node and
the node has no Tx link at that neighbor's unicast timeslot (Orchestra's
new_time_source() calls remove_uc_link() on the old time source, which removes every link at that timeslot; packets
still addressed to it, e.g. RPL probes, are put in the unicast slotframe and never leave; contiki-ng #3354, fixed by
PR #3355). "3354 shared slot" = the blocking neighbor was never the time source, but shares its unicast timeslot
with a former time source (testbed boards share address bytes), so the same removal took its Tx link too.
The timeslot of a neighbor is its last address byte modulo the unicast slotframe length, checked against each node's
own Rx link. For every sender that stops being delivered (last packet at the root more than 5 min before the end,
as in late_stops.py) the script names the first stalled node on its path at that time (the sender itself or a node
upstream of it, by time source), the stall's kind, and the time-source change that led to it.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from to_cooja_log import node_order, read_meta   # noqa: E402

RE_LINE = re.compile(r"^(\d+\.\d+);(m3-\d+);(.*)$")
RE_LINK = re.compile(r"TSCH Sched\] (add|remove)_link sf=(\d+) opt=([A-Za-z|]+) type=\w+ ts=(\d+)")
RE_TS = re.compile(r"update time source: (\S+(?: LL addr\))?) -> (\S+(?: LL addr\))?)")
RE_CANT = re.compile(r"can't send packet to ([0-9a-f.]+) with seqno \d+, queue (\d+)/(\d+) (\d+)/(\d+)")
RE_ENQ = re.compile(r"TSCH      \] send packet to ([0-9a-f.]+) with seqno \d+, queue (\d+)/\d+ \d+/\d+")
RE_SENT = re.compile(r"TSCH      \] packet sent to ([0-9a-f.]+), seqno")
RE_TX = re.compile(r"\] TX (\d+) (\d+)")
RE_RX = re.compile(r"\] RX (\d+) (\d+) ")
RE_BOOT = re.compile(r"Node ID: (\d+)")
RE_UCSIZE = re.compile(r"Initializing rule unicast[^,]*, size (\d+)")
RE_RULE = re.compile(r"Initializing rule (unicast[^(]*)\(")
STOP_S = 300


def short(addr):
    """LL address 0200.0000.0000.9683 -> int 0x9683; (NULL ...) -> None."""
    return int(addr.split(".")[-1], 16) if addr and "." in addr and not addr.startswith("(") else None


def analyse_run(d):
    meta = read_meta(d)
    order = node_order(meta)
    t0, run_s = float(meta["t0_epoch"]), float(meta["run_s"])
    ev = collections.defaultdict(list)
    fwid, uc_size, rule = {}, None, None
    for raw in open(os.path.join(d, "serial.log"), errors="replace"):
        m = RE_LINE.match(raw.rstrip("\n"))
        if not m:
            continue
        t, n, msg = float(m.group(1)) - t0, m.group(2), m.group(3)
        if n not in order or t > run_s:
            continue
        b = RE_BOOT.search(msg)
        if b and t >= -1 and n not in fwid:
            fwid[n] = int(b.group(1))
        s = RE_UCSIZE.search(msg)
        if s:
            uc_size = int(s.group(1))
            rule = RE_RULE.search(msg).group(1).strip()
        if t < 0:
            continue
        ev[n].append((t, msg))
    name = {v: k for k, v in fwid.items()}                       # firmware id (= last 2 address bytes) -> m3 name
    rx_last, tx_count = {}, collections.Counter()
    root = order[0]
    for t, msg in ev[root]:
        r = RE_RX.search(msg)
        if r:
            rx_last[int(r.group(1))] = t
    nodes = {}
    for n in order:
        tx_links, ts_hist, stalls, removed_at = set(), [], [], {}
        ts_now, own_rx = None, None
        cnt = collections.Counter()   # packets queued per neighbor, from the enqueue and sent lines
        former, to_former = set(), [0, 0]   # former time sources; packets queued to them after the switch / sent
        pend = collections.Counter()
        full_since = None
        for t, msg in ev[n]:
            if RE_TX.search(msg):
                tx_count[n] += 1
            lk = RE_LINK.search(msg)
            if lk and lk.group(2) == "1":
                op, opts, slot = lk.group(1), lk.group(3), int(lk.group(4))
                if "Tx" in opts:
                    if op == "add":
                        tx_links.add(slot)
                    else:
                        tx_links.discard(slot)
                        removed_at[slot] = t
                elif op == "add" and "Rx" in opts and own_rx is None:
                    own_rx = slot
            tsm = RE_TS.search(msg)
            if tsm:
                old, new = short(tsm.group(1)), short(tsm.group(2))
                ts_hist.append((t, old, new))
                ts_now = new
                if old is not None:
                    former.add(old)
                former.discard(new)
            q = RE_ENQ.search(msg)
            if q:
                cnt[short(q.group(1))] = int(q.group(2))
                if short(q.group(1)) in former:
                    to_former[0] += 1
                    pend[short(q.group(1))] += 1
                full_since = None   # a packet was queued: the queue is not full
            sm = RE_SENT.search(msg)
            if sm and pend[short(sm.group(1))] > 0:
                pend[short(sm.group(1))] -= 1
                to_former[1] += 1
            if sm and cnt[short(sm.group(1))] > 0:
                cnt[short(sm.group(1))] -= 1
            c = RE_CANT.search(msg)
            if c:
                dest, g, G = short(c.group(1)), int(c.group(4)), int(c.group(5))
                cnt[dest] = int(c.group(2))
                if g >= G and full_since is None:
                    full_since = t
                    stalls.append({"t": t, "tx_links": sorted(tx_links), "ts_now": ts_now,
                                   "maxq": {k: v for k, v in cnt.items() if v > 0}})
        nodes[n] = {"tx_links_end": sorted(tx_links), "ts_hist": ts_hist, "stalls": stalls, "own_rx": own_rx,
                    "removed_at": removed_at, "to_former": to_former}
    # unicast timeslot of a neighbor: last address byte % slotframe length (checked against own Rx links)
    slot = (lambda a: (a & 0xFF) % uc_size) if uc_size else (lambda a: None)
    rb = bool(rule and "non-storing" in rule)   # receiver-based rule (unicast per neighbor RPL non-storing)
    hash_ok = (not rb) or all(nodes[n]["own_rx"] in (None, slot(fwid[n])) for n in order if n in fwid)
    for n in order:
        for s in nodes[n]["stalls"]:
            blk = max(s["maxq"].items(), key=lambda kv: kv[1])[0] if s["maxq"] else None
            s["blocking"] = name.get(blk, "%04x" % blk if blk is not None else None)
            former = [h for h in nodes[n]["ts_hist"] if h[1] == blk and h[0] <= s["t"]]
            s["former_time_source"] = bool(former)
            s["switch_t"] = former[-1][0] if former else None
            bslot = slot(blk) if blk is not None else None
            s["blocking_slot"] = bslot
            s["no_tx_link"] = rb and bslot is not None and bslot not in s["tx_links"]
            former_slots = {slot(h[1]) for h in nodes[n]["ts_hist"] if h[1] is not None and h[0] <= s["t"]}
            s["kind"] = ("3354" if s["former_time_source"] and s["no_tx_link"] else
                         "3354 shared slot" if s["no_tx_link"] and bslot in former_slots else
                         "no_tx_link" if s["no_tx_link"] else "other")
    # stopping senders and the first stalled node on their path
    stops = []
    by_fw = {fwid[n]: n for n in order if n in fwid}
    for n in order[1:]:
        last = rx_last.get(fwid.get(n), -1.0)
        if tx_count[n] and last < run_s - STOP_S:
            hop, seen, cause = n, set(), None
            while hop and hop != root and hop not in seen:
                seen.add(hop)
                st = [s for s in nodes[hop]["stalls"] if last - 120 <= s["t"] <= last + 600]
                if st:
                    cause = (hop, st[0])
                    break
                tsrc = [h for h in nodes[hop]["ts_hist"] if h[0] <= last + 60]
                hop = by_fw.get(tsrc[-1][2]) if tsrc and tsrc[-1][2] is not None else None
            stops.append({"sender": n, "last_min": last / 60 if last >= 0 else None, "cause": cause})
    return {"meta": meta, "rule": rule, "rb": rb, "uc_size": uc_size, "hash_ok": hash_ok, "nodes": nodes, "stops": stops,
            "ts_changes": sum(sum(1 for h in nodes[n]["ts_hist"] if h[1] is not None and h[2] is not None)
                              for n in order),
            "to_former": [sum(nodes[n]["to_former"][i] for n in order) for i in (0, 1)],
            "stalled_nodes": sorted(n for n in order if nodes[n]["stalls"])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("logs")
    ap.add_argument("--out", default=os.path.join(BENCH, "results", "testbed", "stall_cause.md"))
    ap.add_argument("--with-pilots", action="store_true")
    a = ap.parse_args()
    runs = []
    for d in sorted(glob.glob(os.path.join(a.logs, "*", "*", "*", "rep_*"))):
        if d.endswith("rep_0") and not a.with_pilots:
            continue
        try:
            runs.append((d, analyse_run(d)))
        except SystemExit as e:
            print("skipped %s: %s" % (d, e), file=sys.stderr)
    L = ["# Testbed: why senders stop being delivered", "",
         "A node *stalls* when its global queue is full (\"can't send packet ..., queue q/Q G/G\"). Kind 3354 = the",
         "neighbor holding the queued packets is a former time source, and the node has no Tx link at its unicast",
         "timeslot (contiki-ng #3354); \"shared slot\" = that timeslot is a former time source's. Per run: time-source changes (all nodes), stalled nodes, and each stopping",
         "sender with the first stalled node on its path. Generated by `benchmark/testbed/iotlab/stall_cause.py`.", "",
         "| Scheduler | Profile | run | time-source changes | packets to a former time source, queued / sent | stalled nodes (kind) | stopping senders: stall on path |",
         "|---|---|---|---|---|---|---|"]
    summ = collections.defaultdict(lambda: collections.Counter())
    for d, r in runs:
        m = r["meta"]
        key = (m["submission"], m["profile"])
        stalled = []
        for n in r["stalled_nodes"]:
            s = r["nodes"][n]["stalls"][0]
            stalled.append("%s (%s, blocked by %s, at %.1f min)" % (n, s["kind"], s["blocking"], s["t"] / 60))
            summ[key]["stalled nodes"] += 1
            summ[key]["stalls of kind 3354"] += s["kind"].startswith("3354")
        st = []
        for x in r["stops"]:
            summ[key]["stopping senders"] += 1
            if x["cause"]:
                hop, s = x["cause"]
                summ[key]["stops explained by a stall of kind 3354"] += s["kind"].startswith("3354")
                st.append("%s → %s %s" % (x["sender"], "itself" if hop == x["sender"] else hop, s["kind"]))
            else:
                st.append("%s → no stall found" % x["sender"])
        summ[key]["runs"] += 1
        summ[key]["packets queued to a former time source"] += r["to_former"][0]
        summ[key]["of them sent"] += r["to_former"][1]
        summ[key]["time-source changes"] += r["ts_changes"]
        summ[key]["runs with a stall"] += bool(r["stalled_nodes"])
        L.append("| %s | %s | exp%s rep %s | %d | %d / %d | %s | %s |" % (m["submission"], m["profile"], m["exp_id"], m["rep"],
                 r["ts_changes"], r["to_former"][0], r["to_former"][1], "; ".join(stalled) or "—", "; ".join(st) or "—"))
    cols = ["runs", "time-source changes", "packets queued to a former time source", "of them sent", "runs with a stall", "stalled nodes", "stalls of kind 3354",
            "stopping senders", "stops explained by a stall of kind 3354"]
    L += ["", "## Per cell", "", "| Scheduler | Profile | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for (sub, pr), c in sorted(summ.items()):
        L.append("| %s | %s | %s |" % (sub, pr, " | ".join(str(c[k]) for k in cols)))
    bad = [os.path.relpath(d, a.logs) for d, r in runs if not r["hash_ok"]]
    L += ["", "Timeslot rule (last address byte mod unicast slotframe length), checked against every node's own Rx link "
          "in the Orchestra RB runs (the only rule where kind 3354 applies): "
          + ("holds in every run." if not bad else "does NOT hold in " + ", ".join(bad))]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
