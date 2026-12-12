"""6TiSCH Simulator adapter (Python).  [PROPOSED]"""
import json
import os
import sys

from .base import WS, Adapter, fill, overlay, register

SIM = os.path.join(WS, "repos", "6tisch-simulator")
PROTECTED = {"exec_numMotes", "conn_class", "conn_trace", "phy_numChans", "tsch_max_payload_len", "tsch_probBcast_ebProb",
             "app_pkPeriod", "app_pkLength", "rpl_of", "tsch_tx_queue_size", "tsch_max_tx_retries", "exec_minutesPerRun",
             "exec_randomSeed", "secjoin_enabled", "rpl_daoPeriod", "tsch_keep_alive_interval"}


@register("6tisch")
class SixTischAdapter(Adapter):
    sim = "6tisch"

    def prepare(self, spec):
        a = spec.adapter_cfg(self.sim)
        cfg = json.load(open(spec.base_path("6tisch", "config")))
        r = cfg["settings"]["regular"]
        if isinstance(r.get("conn_trace"), str):   # configs store a workspace-relative "{ws}/..." path
            r["conn_trace"] = r["conn_trace"].replace("{ws}", WS)
        extra = fill(dict(a.get("settings", {})), spec)
        if "sf_class" in a:
            extra["sf_class"] = a["sf_class"]
        r = overlay(r, extra, PROTECTED)
        r["exec_randomSeed"] = int(spec.seed)
        r["exec_minutesPerRun"] = float(spec.minutes)
        cfg["settings"]["regular"] = r
        path = os.path.join(spec.outdir, "config_used.json")
        json.dump(cfg, open(path, "w"), indent=2)
        argv = [sys.executable, os.path.join(WS, "benchmark", "adapters", "sixtisch_launcher.py"), "--config=" + path]
        if a.get("plugin"):
            argv.append("--plugin=" + os.path.join(WS, a["plugin"]))
        env = dict(os.environ, PYTHONPATH=os.path.join(WS, ".pydeps"))
        return argv, spec.outdir, env
