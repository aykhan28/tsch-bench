"""Run-level KPIs from raw simulator logs, reusing the PoC v3 parsers (scripts/analyze_poc_v3.py).  [VERIFIED reuse]

The parsers and the KPI definitions (measurement window, PDR_net, node-mean PDR/latency/duty cycle, control
rate) are exactly those behind docs/POC_V3_RESULTS.md and docs/POC_V4_RESULTS.md, so benchmark numbers are
directly comparable with the PoC tables. The data-frame length used in the duty-cycle model is fixed to the
value measured on the scenario's Cooja corpus (analysis/summary.json: l_data_mac_B) so that all submissions
are scored with the same constant.
"""
import json
import math
import re
import os
import sys

from harness.kpi_outcome import formed_fraction, outcome

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_MOD = {}


def _module(scenario):
    mat = scenario["materialization"]
    exp = mat["kpi_exp"].split("/")[-1] if "kpi_exp" in mat else mat["6tisch"]["config"].split("/")[1]
    if exp not in _MOD:
        # analyze_poc_v3 reads its scenario at import time (V3_EXP), so each experiment gets its own module
        # instance; otherwise a second scenario in the same process would be parsed with the first one's nodes.
        import importlib.util
        os.environ["V3_EXP"] = exp
        sys.path.insert(0, os.path.join(WS, "scripts"))
        import matplotlib
        matplotlib.use("Agg")
        spec = importlib.util.spec_from_file_location("analyze_poc_v3__" + exp, os.path.join(WS, "scripts", "analyze_poc_v3.py"))
        a3 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(a3)
        a3.set_run(scenario["measurement"]["duration_s"])
        summ = os.path.join(WS, "experiments", exp, "analysis", "summary.json")
        if not os.path.exists(summ):   # new scenarios: same constant as the tree16_v3 Cooja corpus [PROPOSED]
            summ = os.path.join(WS, "experiments", "pilot_v3_3sim", "analysis", "summary.json")
        l_data = json.load(open(summ))["l_data_mac_B"] if os.path.exists(summ) else a3.L_DATA_B
        _MOD[exp] = (a3, l_data)
    return _MOD[exp]


def _clean(v):
    return None if (v is None or (isinstance(v, float) and math.isnan(v))) else v


RE_COOJA = re.compile(r"^(\d+) ID:(\d+) (.*)$")


def _rpl_classic_fix(a3, p, run_dir):
    """The v3 Cooja parser knows only RPL-Lite log strings (rpl-lite/rpl-icmp6.c, rpl-neighbor.c). For firmware
    built with RPL Classic (rpl-classic/rpl-icmp6.c:281-283, 705-720, 1543-1551; rpl-dag.c:246-258) count
    DIO/DAO/DIS transmissions and parent set/loss from the Classic strings instead. [VERIFIED strings: agy audit
    docs/tmp/bench_v1_contiki_audit_20261210.md q6]"""
    classic = False
    for line in open(os.path.join(run_dir, "COOJA.testlog"), errors="replace"):
        m = RE_COOJA.match(line)
        if not m or "RPL" not in m.group(3):
            continue
        ts, nid, msg = int(m.group(1)) * 1e-6, int(m.group(2)), m.group(3)
        if "rpl_set_preferred_parent" in msg:
            classic = True
            new = msg.split("rpl_set_preferred_parent", 1)[1].split(" used to be ")[0].strip()
            p["jev"][nid].append((ts, "parent", new not in ("", "NULL")))
        elif a3.WIN[0] <= ts <= a3.T_RUN and "[INFO: RPL" in msg:
            if "Sending a multicast-DIO" in msg or "Sending unicast-DIO" in msg:
                p["ctrl"][nid]["dio"] += 1
                classic = True
            elif "Sending a " in msg and "DAO with sequence number" in msg:
                p["ctrl"][nid]["dao"] += 1
            elif "Sending a DIS" in msg:
                p["ctrl"][nid]["dis"] += 1
    p["rpl_classic"] = classic
    return p


def run_kpis(scenario, sim, run_dir, profile):
    a3, l_data = _module(scenario)
    p = a3.parse(sim, run_dir)
    if sim == "cooja" and p is not None:
        p = _rpl_classic_fix(a3, p, run_dir)
    if p is None or (sim == "cooja" and not p.get("ok")):
        return None
    r = a3.run_record(sim, p, l_data)
    net = {k: _clean(v) for k, v in r["net"].items() if k != "drops"}
    net["drops"] = sum(r["net"]["drops"].values())
    if sim == "cooja":
        net["rpl_classic"] = bool(p.get("rpl_classic"))
    rule = scenario["measurement"]["collapse_rule"]
    lat = net.get("lat_s")
    # v1 rule (v1.0-v1.4), kept for comparison and for the frozen M2/translator models fitted on it
    net["collapse_v1"] = int(net["pdr_net"] < rule.get("v1_pdr_net_below", 0.95) or lat is None
                             or lat > rule["lat_s_above"])
    # v2 rule (v1.5): offered-load PDR and network formation, see kpi_outcome.py
    formed = formed_fraction(p, list(r["nodes"]), scenario["measurement"]["warmup_s"])
    net.update({k: _clean(v) for k, v in outcome(scenario, profile, r, formed, rule).items()})
    net["collapse"] = int(net["state"] != "healthy")
    return net
