#!/usr/bin/env python3
"""Build the tsch-bench firmware for FIT IoT-LAB M3 nodes (testbed check of the Cooja results).  [PROPOSED]

  python3 benchmark/testbed/iotlab/build_iotlab.py --scenario tree16_v3 \
      --submissions minimal orchestra orchestra_sender orchestra_link --profiles R1_light R3_heavy

The firmware is the scenario's Cooja firmware (node-root.c, node-sender.c, project-conf.h, Makefile) with each
submission's Cooja adapter settings applied exactly as benchmark/adapters/cooja.py does (routing, modules,
defines, conf_lines, sources, files). Only the platform changes: TARGET=iotlab BOARD=m3, using the IoT-LAB arch
directory from https://github.com/iot-lab/iot-lab-contiki-ng (ARCH_PATH) on top of the Contiki-NG commit pinned
in docs/VERSIONS.md. Testbed-only additions, all in the Makefile block marked "iotlab":
  * RF2XX_TX_POWER: radio TX power (default -17 dBm) so that 16 nodes in one corridor form a multi-hop network;
  * __int64_t_defined: the M3 build picks GCC's freestanding <stdint.h>, which leaves newlib's PRIx64 undefined
    (os/lib/random.c uses it in a debug log line). The define only enables those printf macros.
A submission whose Cooja adapter sets contiki_patch (e.g. orchestra_fix3355) is built on a copy of the pinned Contiki-NG
with that patch applied, as in Cooja; build_info.json records the patch and its sha256, and the boot line reads
"Contiki-NG-<RELSTR>-<patch name>". Set RELSTR=develop/v5.2-240-g0c5e78b9f when
building from a shallow clone, so that unpatched builds stay byte-identical to the committed ones.
Output: benchmark/testbed/iotlab/firmware/<scenario>/<submission>/<profile>/{node-root,node-sender}.elf (debug info
stripped)
and build_info.json (commits, flags, sha256).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, "..", ".."))
WS = os.path.dirname(BENCH)
sys.path.insert(0, BENCH)
from adapters.base import scenario_path                                  # noqa: E402
from adapters.cooja import CONTIKI, ROUTING, apply_conf_lines, apply_defines, patched_contiki  # noqa: E402

TX_POWERS = {"3": "PHY_POWER_3dBm", "0": "PHY_POWER_0dBm", "-3": "PHY_POWER_m3dBm", "-9": "PHY_POWER_m9dBm",
             "-17": "PHY_POWER_m17dBm"}


def git_head(path):
    try:
        return subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return None


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def build(scenario, sub, profile, arch, tx_power, out_root, jobs):
    a = dict(sub["adapters"]["cooja"])
    patch = a.get("contiki_patch")
    contiki = patched_contiki(patch) if patch else CONTIKI
    src = os.path.join(WS, scenario["materialization"]["cooja"]["firmware_dir"])
    out = os.path.join(out_root, scenario["id"], sub["id"], profile)
    fw = os.path.join(out, "src")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(fw)
    for f in ("node-root.c", "node-sender.c"):
        shutil.copy(os.path.join(src, f), fw)
    make_routing, rdefs = ROUTING[a.get("routing", "rpl-lite")]
    conf = apply_defines(open(os.path.join(src, "project-conf.h")).read(), dict(rdefs, **a.get("defines", {})))
    conf = apply_conf_lines(conf, a.get("conf_lines", []))
    open(os.path.join(fw, "project-conf.h"), "w").write(conf)
    mk = open(os.path.join(src, "Makefile")).read()
    mk = re.sub(r"^CONTIKI = .*$", "CONTIKI = " + contiki, mk, flags=re.M)
    mk = re.sub(r"^MAKE_ROUTING = .*$", "MAKE_ROUTING = " + make_routing, mk, flags=re.M)
    for dst, f in a.get("files", {}).items():
        shutil.copy(os.path.join(WS, f.format(scenario=scenario["id"])), os.path.join(fw, dst))
    extra = ["# --- benchmark submission: %s ---" % sub["id"]]
    extra += ["MODULES += %s" % m for m in a.get("modules", [])]
    for s in a.get("sources", []):
        shutil.copy(os.path.join(WS, s), fw)
        extra.append("PROJECT_SOURCEFILES += %s" % os.path.basename(s))
    extra += ["CFLAGS += %s" % c for c in a.get("cflags", [])]
    extra += ["# --- iotlab (testbed only) ---", "ifeq ($(TARGET),iotlab)",
              "  CFLAGS += -D__int64_t_defined=1", "  CFLAGS += -DRF2XX_TX_POWER=%s" % TX_POWERS[tx_power], "endif"]
    mk = mk.replace("include $(CONTIKI)/Makefile.include", "\n".join(extra) + "\ninclude $(CONTIKI)/Makefile.include")
    open(os.path.join(fw, "Makefile"), "w").write(mk)
    period = scenario["traffic"]["profiles"][profile]["period_s"]
    cmd = ["make", "-j%d" % jobs, "TARGET=iotlab", "BOARD=m3", "ARCH_PATH=" + arch, "SEND_INTERVAL_S=%d" % period]
    if patch:   # boot line names the patch ("Starting Contiki-NG-<RELSTR>"); a shallow clone has no tags to describe
        cmd.append("RELSTR=%s-%s" % (os.environ.get("RELSTR", "develop/v5.2-240-g0c5e78b9f"),
                                     os.path.splitext(os.path.basename(patch))[0]))
    r = subprocess.run(cmd, cwd=fw, capture_output=True, text=True)
    open(os.path.join(out, "build.log"), "w").write(r.stdout + r.stderr)
    if r.returncode:
        raise SystemExit("build failed: %s/%s (see %s)" % (sub["id"], profile, os.path.join(out, "build.log")))
    info = {"scenario": scenario["id"], "submission": sub["id"], "profile": profile, "send_interval_s": period,
            "tx_power": TX_POWERS[tx_power], "contiki_ng": git_head(CONTIKI),
            "contiki_ng_patch": ({"file": patch, "sha256": sha256(os.path.join(WS, patch))} if patch else None), "iotlab_arch": git_head(os.path.dirname(arch)),
            "make": " ".join(cmd), "files": {}}
    for prog in ("node-root", "node-sender"):
        elf = os.path.join(fw, "build", "iotlab", "m3", prog + ".iotlab")
        dst = os.path.join(out, prog + ".elf")
        shutil.copy(elf, dst)
        subprocess.run(["arm-none-eabi-strip", "--strip-debug", dst], check=True)   # flashable ELF without DWARF
        info["files"][prog + ".elf"] = sha256(dst)
    shutil.rmtree(os.path.join(fw, "build"))
    json.dump(info, open(os.path.join(out, "build_info.json"), "w"), indent=1)
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="tree16_v3")
    ap.add_argument("--submissions", nargs="+", default=["minimal", "orchestra", "orchestra_sender", "orchestra_link"])
    ap.add_argument("--profiles", nargs="+", default=["R1_light", "R3_heavy"])
    ap.add_argument("--arch", default=os.path.join(WS, "repos", "iot-lab-contiki-ng", "arch"),
                    help="arch/ directory of iot-lab/iot-lab-contiki-ng")
    ap.add_argument("--tx-power", default="-17", choices=sorted(TX_POWERS))
    ap.add_argument("--out", default=os.path.join(HERE, "firmware"))
    ap.add_argument("-j", type=int, default=8)
    a = ap.parse_args()
    scenario = json.load(open(scenario_path(a.scenario)))
    for s in a.submissions:
        sub = json.load(open(os.path.join(BENCH, "submissions", s, "submission.json")))
        for p in a.profiles:
            info = build(scenario, sub, p, a.arch, a.tx_power, a.out, a.j)
            print("built %s/%s/%s  %s" % (a.scenario, s, p, info["files"]["node-sender.elf"][:12]))


if __name__ == "__main__":
    main()
