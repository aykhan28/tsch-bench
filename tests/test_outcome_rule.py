"""Unit tests of the v2 collapse rule (benchmark/harness/kpi_outcome.py)."""
import math

import pytest
from kpi_outcome import V2_DEFAULTS, outcome

SC = {"measurement": {"warmup_s": 600, "duration_s": 1800, "drain_s": 30},
      "traffic": {"profiles": {"R1_light": {"period_s": 60}}}}
OFFERED_PER_NODE = (1800 - 30 - 600) / 60     # 19.5 packets per sender in the window


def rec(rx_share, lat=0.3, n=15, silent=0):
    nodes = {}
    for i in range(n):
        tx = 0 if i < silent else 20
        nodes[i] = {"n_tx": tx, "n_rx": round(rx_share * OFFERED_PER_NODE) if tx else 0}
    return {"nodes": nodes, "net": {"lat_s": lat}}


def test_defaults_are_the_v15_values():
    assert V2_DEFAULTS == {"pdr_offered_below": 0.90, "lat_s_above": 10.0, "formed_below": 0.8}


def test_offered_load():
    o = outcome(SC, "R1_light", rec(1.0), formed=1.0)
    assert o["offered"] == pytest.approx(15 * OFFERED_PER_NODE)


def test_healthy():
    assert outcome(SC, "R1_light", rec(1.0), formed=1.0)["state"] == "healthy"


def test_not_formed_wins_over_everything():
    assert outcome(SC, "R1_light", rec(1.0), formed=0.79)["state"] == "not_formed"
    assert outcome(SC, "R1_light", rec(1.0), formed=0.80)["state"] == "healthy"


def test_pdr_against_offered_load_counts_silent_nodes():
    # 4 of 15 senders silent: PDR over the sent packets would be 1, against the offered load it is 11/15
    o = outcome(SC, "R1_light", rec(1.0, silent=4), formed=1.0)
    assert o["participation"] == pytest.approx(11 / 15)
    assert o["pdr_offered"] == pytest.approx(11 / 15, rel=0.03)   # 20 received per active node vs 19.5 offered
    assert o["state"] == "collapsed"


@pytest.mark.parametrize("lat,state", [(9.99, "healthy"), (10.0, "healthy"), (10.01, "collapsed"),
                                       (None, "collapsed"), (math.nan, "collapsed")])
def test_latency_threshold(lat, state):
    assert outcome(SC, "R1_light", rec(1.0, lat=lat), formed=1.0)["state"] == state


def test_custom_rule_from_scenario():
    o = outcome(SC, "R1_light", rec(0.93), formed=1.0, rule={"pdr_offered_below": 0.95})
    assert o["state"] == "collapsed"
