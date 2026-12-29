#!/usr/bin/env python3
"""Foreign 802.15.4 traffic in Cooja: how sensitive are the schedulers to another network on their channels?
(benchmark/interference/README.md, docs/FOREIGN_TRAFFIC.md)

The FIT IoT-LAB pilot runs on tree16 nodes in Grenoble heard frames of another PAN (0xb56d) on the benchmark's
channels. This script adds one interferer mote (firmware/interferer.c) to the tree16_v3 Cooja scenario and reruns the
benchmark schedulers at several foreign-traffic rates. Everything else is the unchanged benchmark run: same .csc, same
firmware, same seeds, same KPI parser and v2 collapse rule.

  python3 benchmark/interference/run_interference.py --rates 5 20 80 --profiles R1_light R3_heavy --seeds 10 \
      --max-cooja 2

Rate 0 is the published benchmark run (benchmark/results/tree16_v3/<sub>/runs.jsonl), which is bit-identical to a
rerun (scripts/reproduce.sh smoke), so it is not rerun here.
Raw outputs: benchmark/results/runs_interference/<rate>/<sub>/<profile>/seed_<s>/ (git-ignored)
Records:     benchmark/interference/results/runs.jsonl (one line per run, with "ifr_rate")
"""
import argparse
import json
import os
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
sys.path.insert(0, os.path.join(BENCH, "harness"))
from adapters import RunSpec                       # noqa: E402
from adapters.cooja import CONTIKI, CoojaAdapter   # noqa: E402
from run_benchmark import load                     # noqa: E402
from harness.kpi import run_kpis                   # noqa: E402

FW = os.path.join(HERE, "firmware")
RAW = os.path.join(BENCH, "results", "runs_interference")
OUTREC = os.path.join(HERE, "results", "runs.jsonl")

MOTETYPE = """    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <description>foreign PAN 0xb56d, %(rate)g frames/s</description>
      <source>%(fw)s/interferer.c</source>
      <commands>$(MAKE) -j$(CPUS) interferer.cooja TARGET=cooja</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
      <mote>
        <interface_config>
          org.contikios.cooja.interfaces.Position
          <pos x="%(x)g" y="%(y)g" />
        </interface_config>
        <interface_config>
          org.contikios.cooja.contikimote.interfaces.ContikiMoteID
          <id>%(id)d</id>
        </interface_config>
      </mote>
    </motetype>
"""


def positions(csc):
    return [(float(x), float(y)) for x, y in re.findall(r'<pos x="([-\d.]+)" y="([-\d.]+)"', csc)]


class InterferenceCooja(CoojaAdapter):
    """CoojaAdapter + one interferer mote. spec.ifr = {'rate': frames/s, 'len': bytes, 'place': 'centroid'}."""

    def prepare(self, spec):
        argv, cwd, env = super().prepare(spec)
        csc_path = argv[-1]
        csc = open(csc_path).read()
        pos = positions(csc)
        x = sum(p[0] for p in pos) / len(pos)
        y = sum(p[1] for p in pos) / len(pos)
        fw = os.path.join(spec.outdir, "fw_ifr")
        shutil.rmtree(fw, ignore_errors=True)
        os.makedirs(fw)
        for f in ("interferer.c", "project-conf.h"):
            shutil.copy(os.path.join(FW, f), fw)
        mk = open(os.path.join(FW, "Makefile")).read()
        mk = re.sub(r"^CONTIKI = .*$", "CONTIKI = " + CONTIKI, mk, flags=re.M)
        mk = mk.replace("include $(CONTIKI)/Makefile.include",
                        "CFLAGS += -DIFR_RATE_MILLI=%d -DIFR_LEN=%d\ninclude $(CONTIKI)/Makefile.include"
                        % (round(spec.ifr["rate"] * 1000), spec.ifr["len"]))
        open(os.path.join(fw, "Makefile"), "w").write(mk)
        block = MOTETYPE % {"rate": spec.ifr["rate"], "fw": fw, "x": x, "y": y, "id": len(pos) + 1}
        i = csc.rindex("</motetype>") + len("</motetype>\n")
        csc = csc[:i] + block + csc[i:]
        open(csc_path, "w").write(csc)
        json.dump({"rate_fps": spec.ifr["rate"], "len_bytes": spec.ifr["len"], "pos": [x, y], "mote_id": len(pos) + 1,
                   "channels": [15, 25, 26, 20]}, open(os.path.join(spec.outdir, "interferer.json"), "w"))
        return argv, cwd, env

    def run(self, spec):
        meta = super().run(spec)
        shutil.rmtree(os.path.join(spec.outdir, "fw_ifr", "build"), ignore_errors=True)
        return meta


AD = InterferenceCooja()


def one(spec):
    meta_p = os.path.join(spec.outdir, "run_meta.json")
    if os.path.exists(meta_p) and json.load(open(meta_p)).get("exit_code") == 0:
        meta = json.load(open(meta_p))
    else:
        meta = AD.run(spec)
    rec = dict(meta, ifr_rate=spec.ifr["rate"], ifr_len=spec.ifr["len"])
    try:
        rec["kpi"] = run_kpis(spec.scenario, "cooja", spec.outdir, spec.profile) if meta["exit_code"] == 0 else None
    except Exception as e:
        rec["kpi"], rec["error"] = None, "%s: %s" % (type(e).__name__, e)
    k = rec["kpi"] or {}
    print("%-17s %-9s %4g fps %d rc=%s %6.1fs %s" % (spec.submission["id"], spec.profile, spec.ifr["rate"], spec.seed,
          meta["exit_code"], meta["wallclock_s"], k.get("state", "NO-KPI " + rec.get("error", ""))), flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rates", nargs="+", type=float, default=[5, 20, 80], help="foreign frames per second")
    ap.add_argument("--len", type=int, default=90, help="frame length in bytes (without FCS)")
    ap.add_argument("--submissions", nargs="+",
                    default=["minimal", "orchestra", "orchestra_sender", "orchestra_link", "dedicated_static"])
    ap.add_argument("--profiles", nargs="+", default=["R1_light", "R3_heavy"])
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--max-cooja", type=int, default=2)
    a = ap.parse_args()
    sc = load("scenario", "tree16_v3")
    seeds = sc["seeds"]["list"][:a.seeds]
    jobs = []
    for rate in a.rates:
        for sid in a.submissions:
            sub = load("submission", sid)
            for pr in a.profiles:
                for s in seeds:
                    out = os.path.join(RAW, "%g" % rate, sid, pr, "seed_%d" % s)
                    spec = RunSpec(sc, pr, s, sub, out)
                    spec.ifr = {"rate": rate, "len": a.len}
                    jobs.append(spec)
    print("%d interference jobs" % len(jobs), flush=True)
    with ThreadPoolExecutor(a.max_cooja) as ex:
        recs = list(ex.map(one, jobs))
    os.makedirs(os.path.dirname(OUTREC), exist_ok=True)
    old = []
    if os.path.exists(OUTREC):   # keep records of other rates/cells
        keys = {(r["ifr_rate"], r["submission"], r["profile"], r["seed"]) for r in recs}
        old = [r for r in map(json.loads, open(OUTREC)) if (r["ifr_rate"], r["submission"], r["profile"], r["seed"]) not in keys]
    with open(OUTREC, "w") as f:
        for r in sorted(old + recs, key=lambda r: (r["ifr_rate"], r["submission"], r["profile"], r["seed"])):
            f.write(json.dumps(r) + "\n")
    print("failed: %d" % sum(1 for r in recs if not r.get("kpi")))


if __name__ == "__main__":
    main()
