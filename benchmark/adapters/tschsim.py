"""TSCH-Sim adapter (Node.js).  [PROPOSED]"""
import json
import os

from .base import WS, Adapter, overlay, register

SIM = os.path.join(WS, "repos", "tsch-sim")
PROTECTED = {"POSITIONING_NUM_NODES", "POSITIONS", "LINKS", "CONNECTIONS", "SIMULATION_WITH_PACKET_COLLISIONS",
             "MAC_SLOT_DURATION_US", "MAC_HOPPING_SEQUENCE", "MAC_MAX_RETRIES", "MAC_MIN_BE", "MAC_MAX_BE",
             "MAC_QUEUE_SIZE", "APP_PACKET_PERIOD_SEC", "APP_PACKET_SIZE", "RPL_OBJECTIVE_FUNCTION",
             "SIMULATION_DURATION_SEC", "SIMULATION_SEED", "RESULTS_DIR", "SIMULATION_NUM_RUNS"}


@register("tschsim")
class TschSimAdapter(Adapter):
    sim = "tschsim"

    def prepare(self, spec):
        a = spec.adapter_cfg(self.sim)
        cfg = json.load(open(spec.base_path("tschsim", "config")))
        extra = dict(a.get("config", {}))
        if "scheduling_algorithm" in a:
            extra["SCHEDULING_ALGORITHM"] = a["scheduling_algorithm"]
        cfg = overlay(cfg, extra, PROTECTED)
        cfg.update(SIMULATION_SEED=int(spec.seed), SIMULATION_DURATION_SEC=int(spec.minutes * 60),
                   RESULTS_DIR=spec.outdir)
        path = os.path.join(spec.outdir, "config_used.json")
        json.dump(cfg, open(path, "w"), indent=1)
        return [os.path.join(SIM, "tsch-sim.sh"), path], spec.outdir, dict(os.environ)
