"""TSCH-Sim adapter (Node.js).  [PROPOSED]

A submission may ship its own scheduler module (`plugin`: a .mjs exporting the TSCH-Sim scheduler API).
TSCH-Sim registers schedulers by static import (source/simulator.mjs:58-62), so the adapter builds a
private overlay copy of the simulator once per plugin version (benchmark/results/.tschsim_overlay/<hash>/),
copies the plugin into its source/ and appends it to the `schedulers` list. repos/tsch-sim is not modified.
"""
import hashlib
import json
import os
import shutil
import threading

from .base import WS, Adapter, fill, overlay, register

SIM = os.path.join(WS, "repos", "tsch-sim")
OVERLAYS = os.path.join(WS, "benchmark", "results", ".tschsim_overlay")
PROTECTED = {"POSITIONING_NUM_NODES", "POSITIONS", "LINKS", "CONNECTIONS", "SIMULATION_WITH_PACKET_COLLISIONS",
             "MAC_SLOT_DURATION_US", "MAC_HOPPING_SEQUENCE", "MAC_MAX_RETRIES", "MAC_MIN_BE", "MAC_MAX_BE",
             "MAC_QUEUE_SIZE", "APP_PACKET_PERIOD_SEC", "APP_PACKET_SIZE", "RPL_OBJECTIVE_FUNCTION",
             "SIMULATION_DURATION_SEC", "SIMULATION_SEED", "RESULTS_DIR", "SIMULATION_NUM_RUNS"}
_lock = threading.Lock()


def overlay_sim(plugin):
    src = os.path.join(WS, plugin)
    code = open(src, "rb").read()
    h = hashlib.sha1(code + open(os.path.join(SIM, "source", "simulator.mjs"), "rb").read()).hexdigest()[:12]
    root = os.path.join(OVERLAYS, h)
    with _lock:
        if not os.path.exists(os.path.join(root, ".ready")):
            shutil.rmtree(root, ignore_errors=True)
            shutil.copytree(SIM, root, ignore=shutil.ignore_patterns(".git", "results"))
            mod = "scheduler_bench_" + os.path.splitext(os.path.basename(src))[0].replace("-", "_") + ".mjs"
            shutil.copy(src, os.path.join(root, "source", mod))
            sm = os.path.join(root, "source", "simulator.mjs")
            t = open(sm).read()
            anchor = "const schedulers = ["
            assert t.count(anchor) == 1, "TSCH-Sim scheduler list not found"
            t = t.replace(anchor, "import * as bench_plugin from './%s';\n%sbench_plugin, " % (mod, anchor))
            open(sm, "w").write(t)
            open(os.path.join(root, ".ready"), "w").write(plugin + "\n")
    return root


@register("tschsim")
class TschSimAdapter(Adapter):
    sim = "tschsim"

    def prepare(self, spec):
        a = spec.adapter_cfg(self.sim)
        cfg = json.load(open(spec.base_path("tschsim", "config")))
        extra = fill(dict(a.get("config", {})), spec)
        if "scheduling_algorithm" in a:
            extra["SCHEDULING_ALGORITHM"] = a["scheduling_algorithm"]
        cfg = overlay(cfg, extra, PROTECTED)
        cfg.update(SIMULATION_SEED=int(spec.seed), SIMULATION_DURATION_SEC=int(spec.minutes * 60),
                   RESULTS_DIR=spec.outdir)
        path = os.path.join(spec.outdir, "config_used.json")
        json.dump(cfg, open(path, "w"), indent=1)
        sim = overlay_sim(a["plugin"]) if a.get("plugin") else SIM
        return [os.path.join(sim, "tsch-sim.sh"), path], spec.outdir, dict(os.environ)
