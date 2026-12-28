"""Unit tests of the tri-modal scorer and CSCS (benchmark/metrics/tri_modal_scorer.py)."""
import numpy as np
import pytest
from metrics.tri_modal_scorer import component_cell, cscs


def run(collapse, pdr=0.99, lat=0.3, dc=0.03, ctrl=2.0):
    return {"collapse": collapse, "state": "collapsed" if collapse else "healthy", "pdr": pdr, "lat_s": lat,
            "dc": dc, "ctrl_rate": ctrl, "pdr_offered": pdr, "pdr_net": pdr, "participation": 1.0}


def test_jeffreys_interval_zero_of_ten():
    c = component_cell([run(0)] * 10)["c1_collapse"]
    assert c["p"] == 0 and c["ci95_jeffreys"][1] == pytest.approx(0.2172, abs=1e-4)


def test_modes_are_split():
    c = component_cell([run(0, lat=0.2)] * 3 + [run(1, lat=20.0)] * 2)
    assert c["c1_collapse"]["k"] == 2
    assert c["c2_healthy"]["lat_s"]["median"] == pytest.approx(0.2)
    assert c["c3_collapse"]["lat_s"]["median"] == pytest.approx(20.0)


def test_cscs_identity_and_range():
    rng = np.random.default_rng(0)
    xs = [run(0, lat=float(v)) for v in rng.uniform(0.2, 0.4, 10)]
    assert cscs(xs, xs)["cscs"] == pytest.approx(1.0)
    ys = [run(0, lat=float(v) * 3) for v in rng.uniform(0.2, 0.4, 10)]
    v = cscs(xs, ys)["cscs"]
    assert 0 < v < 1


def test_cscs_collapse_disagreement():
    healthy = [run(0)] * 10
    collapsed = [run(1, pdr=0.3, lat=30)] * 10
    assert cscs(healthy, collapsed)["cscs"] == pytest.approx(0.0)
