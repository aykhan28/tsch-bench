"""Run-level KPIs from raw simulator logs, reusing the PoC v3 parsers (scripts/analyze_poc_v3.py).  [VERIFIED reuse]

The parsers and the KPI definitions (measurement window, PDR_net, node-mean PDR/latency/duty cycle, control
rate) are exactly those behind docs/POC_V3_RESULTS.md and docs/POC_V4_RESULTS.md, so benchmark numbers are
directly comparable with the PoC tables. The data-frame length used in the duty-cycle model is fixed to the
value measured on the scenario's Cooja corpus (analysis/summary.json: l_data_mac_B) so that all submissions
are scored with the same constant.
"""
import json
import math
import os
import sys

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_MOD = {}


def _module(scenario):
    exp = scenario["materialization"]["6tisch"]["config"].split("/")[1]
    if exp not in _MOD:
        os.environ["V3_EXP"] = exp
        sys.path.insert(0, os.path.join(WS, "scripts"))
        import matplotlib
        matplotlib.use("Agg")
        import analyze_poc_v3 as a3
        a3.set_run(scenario["measurement"]["duration_s"])
        summ = os.path.join(WS, "experiments", exp, "analysis", "summary.json")
        l_data = json.load(open(summ))["l_data_mac_B"] if os.path.exists(summ) else a3.L_DATA_B
        _MOD[exp] = (a3, l_data)
    return _MOD[exp]


def _clean(v):
    return None if (v is None or (isinstance(v, float) and math.isnan(v))) else v


def run_kpis(scenario, sim, run_dir):
    a3, l_data = _module(scenario)
    p = a3.parse(sim, run_dir)
    if p is None or (sim == "cooja" and not p.get("ok")):
        return None
    r = a3.run_record(sim, p, l_data)
    net = {k: _clean(v) for k, v in r["net"].items() if k != "drops"}
    net["drops"] = sum(r["net"]["drops"].values())
    rule = scenario["measurement"]["collapse_rule"]
    lat = net.get("lat_s")
    net["collapse"] = int(net["pdr_net"] < rule["pdr_net_below"] or lat is None or lat > rule["lat_s_above"])
    return net
