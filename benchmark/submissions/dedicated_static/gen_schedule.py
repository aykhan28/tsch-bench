#!/usr/bin/env python3
"""Offline, topology-aware, collision-free static schedule (control reference, not ranked).  [PROPOSED]

Computed once from the scenario's known positions before the run and never changed; no central controller runs
during the simulation.

  python3 benchmark/submissions/dedicated_static/gen_schedule.py --scenario tree16_v3

Input: the scenario's positions file (nodes, comm/interference links). Output, next to this script:
  schedule_<scenario>.json   cells for the TSCH-Sim / 6TiSCH plugins
  schedule_<scenario>.h      the same table for the Contiki-NG Orchestra rule (Cooja)

Construction (all ids are the common 1-based Cooja/TSCH-Sim ids; the root is scenario.topology.root_id):
  * Routing tree: each node's parent is its unique min-hop neighbour towards the root (the generator
    refuses topologies where that choice is ambiguous, because RPL/OF0 could then pick another parent).
  * Uplink: one cell per (source, hop). The cells of a source's path have strictly increasing slot
    offsets, so a packet generated before the first cell reaches the root within one slotframe.
  * Downlink: one cell per tree link (parent -> child), for DAO-ACKs/keep-alives/downward unicast.
  * Constraints per slot: a node takes part in at most one cell (half duplex); two cells on the same
    channel offset are only allowed when no endpoint of one is within interference range (comm or
    interference link in the positions file) of an endpoint of the other. Slot 0 is left free for the
    shared Minimal/common cell; dedicated cells use slots 1..L-1 and channel offsets 0..C-1.
  * Sources are placed deepest first; slots and channels are chosen first-fit.
  * If a downlink cell does not fit (e.g. a root with many children: the half-duplex root needs one slot per
    uplink flow), that link falls back to the shared cell and is listed in "down_on_shared_cell".
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def build(scenario):
    topo = json.load(open(os.path.join(WS, scenario["topology"]["positions_file"])))
    L = scenario["tsch"]["default_slotframe"]
    C = scenario["tsch"]["channels"]
    root = scenario["topology"]["root_id"]
    ids = [n["cooja_id"] for n in topo["nodes"]]
    to_c = {n["sixtisch_id"]: n["cooja_id"] for n in topo["nodes"]}
    depth = {n["cooja_id"]: n["min_hops"] for n in topo["nodes"]}
    comm, near = {i: set() for i in ids}, {i: set() for i in ids}
    for l in topo["links"]:
        a, b = to_c[l["src"]], to_c[l["dst"]]
        near[a].add(b)
        if l["kind"] == "comm":
            comm[a].add(b)
    parent = {}
    for n in ids:
        if n == root:
            continue
        cand = sorted(m for m in comm[n] if depth[m] == depth[n] - 1)
        if len(cand) != 1:
            raise SystemExit("node %d has %d min-hop parent candidates %s: tree not unique" % (n, len(cand), cand))
        parent[n] = cand[0]

    used = {}  # slot -> list of (tx, rx, ch)

    def free(slot, tx, rx, ch):
        for (t, r, c) in used.get(slot, []):
            if {t, r} & {tx, rx}:
                return False
            if c == ch and ({t, r} & (near[tx] | near[rx] | {tx, rx})):
                return False
        return True

    cells = []

    def place(tx, rx, after, kind, flow):
        for slot in range(after + 1, L):
            for ch in range(C):
                if free(slot, tx, rx, ch):
                    used.setdefault(slot, []).append((tx, rx, ch))
                    cells.append({"slot": slot, "ch": ch, "tx": tx, "rx": rx, "dir": kind, "flow": flow})
                    return slot
        return None

    for src in sorted(parent, key=lambda n: (-depth[n], n)):
        last, n = 0, src
        while n != root:
            s = place(n, parent[n], last, "up", src)
            if s is None:
                raise SystemExit("no room for flow %d hop %d->%d after slot %d (L=%d, C=%d)" % (src, n, parent[n], last, L, C))
            last, n = s, parent[n]
    skipped = []
    for child in sorted(parent, key=lambda n: (depth[n], n)):
        if place(parent[child], child, 0, "down", None) is None:
            # Downlink carries only DAO-ACKs/keep-alives/downward unicast; without a dedicated cell it uses the
            # shared cell at slot 0 (the plugins' fallback). Uplink cells are never skipped.  [PROPOSED, v1.2]
            skipped.append([parent[child], child])
    if skipped:
        print("note: %d downlink cell(s) did not fit and use the shared cell: %s" % (len(skipped), skipped))
    cells.sort(key=lambda c: (c["slot"], c["ch"]))
    return {"scenario": scenario["id"], "slotframe": L, "channels": C, "root": root, "parent": parent,
            "n_up": sum(c["dir"] == "up" for c in cells), "n_down": sum(c["dir"] == "down" for c in cells),
            "slots_used": len(used), "cells": cells, **({"down_on_shared_cell": skipped} if skipped else {})}


def header(s):
    rows = ",\n".join("  {%d, %d, %d, %d}" % (c["tx"], c["rx"], c["slot"], c["ch"]) for c in s["cells"])
    par = ",\n".join("  {%d, %d}" % (int(k), v) for k, v in sorted(s["parent"].items(), key=lambda kv: int(kv[0])))
    return ("/* Generated by benchmark/submissions/dedicated_static/gen_schedule.py for scenario %s. Do not edit. */\n"
            "#define DS_SLOTFRAME_LEN %d\n#define DS_NUM_CELLS %d\n#define DS_NUM_PARENTS %d\n"
            "/* {tx_id, rx_id, timeslot, channel_offset} */\n"
            "static const uint16_t ds_cells[DS_NUM_CELLS][4] = {\n%s\n};\n"
            "/* {child_id, parent_id} of the static tree */\n"
            "static const uint16_t ds_parent[DS_NUM_PARENTS][2] = {\n%s\n};\n"
            % (s["scenario"], s["slotframe"], len(s["cells"]), len(s["parent"]), rows, par))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(WS, "benchmark"))
    from adapters.base import scenario_path
    sc = json.load(open(scenario_path(a.scenario)))
    s = build(sc)
    json.dump(s, open(os.path.join(HERE, "schedule_%s.json" % a.scenario), "w"), indent=1)
    open(os.path.join(HERE, "schedule_%s.h" % a.scenario), "w").write(header(s))
    print("scenario %s: %d uplink + %d downlink cells in %d/%d slots, %d channels" % (
        a.scenario, s["n_up"], s["n_down"], s["slots_used"], s["slotframe"] - 1, s["channels"]))


if __name__ == "__main__":
    main()
