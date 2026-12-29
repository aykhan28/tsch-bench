"""Consistency of the committed results: every derived file must follow from the committed run records.

These tests need no simulator. They catch a scores.json, leaderboard or state that was not regenerated after a
change of the rule or of the records.
"""
import json
import os

import pytest
from conftest import ROOT, records, run_files
from kpi_outcome import V2_DEFAULTS

RUNS = run_files()


def state_from_fields(k, rule=V2_DEFAULTS):
    if k["formed"] < rule["formed_below"]:
        return "not_formed"
    lat = k["lat_s"]
    if k["pdr_offered"] < rule["pdr_offered_below"] or lat is None or lat != lat or lat > rule["lat_s_above"]:
        return "collapsed"
    return "healthy"


@pytest.mark.parametrize("path", RUNS, ids=lambda p: os.path.relpath(p, ROOT))
def test_state_matches_rule(path):
    for r in records(path):
        k = r["kpi"]
        assert k is not None, (r["sim"], r["profile"], r["seed"])
        assert k["state"] == state_from_fields(k), (r["sim"], r["profile"], r["seed"])
        assert k["collapse"] == int(k["state"] != "healthy")


@pytest.mark.parametrize("path", RUNS, ids=lambda p: os.path.relpath(p, ROOT))
def test_scores_follow_from_records(path):
    from adapters.base import scenario_path
    from metrics.tri_modal_scorer import score_submission
    from run_benchmark import load
    recs = records(path)
    sc_id, sub_id = recs[0]["scenario"], recs[0]["submission"]
    scen = json.load(open(scenario_path(sc_id)))
    sub = load("submission", sub_id)
    new = json.loads(json.dumps(score_submission(scen, sub, recs)))
    old = json.load(open(os.path.join(os.path.dirname(path), "scores.json")))
    for p in new["profiles"]:
        for sim in ("6tisch", "tschsim", "cooja"):
            a, b = new["cells"][p][sim], old["cells"][p][sim]
            assert a.get("n") == b.get("n")
            if a.get("n"):
                assert a["c1_collapse"] == b["c1_collapse"], (p, sim)
                assert json.dumps(a["c2_healthy"], sort_keys=True) == json.dumps(b["c2_healthy"], sort_keys=True), (p, sim)
        for sim in ("6tisch", "tschsim"):
            if new["consistency"][p].get(sim):
                assert new["consistency"][p][sim]["cscs"] == pytest.approx(old["consistency"][p][sim]["cscs"], abs=1e-12)


def test_leaderboard_follows_from_scores():
    import glob
    import sys
    sys.path.insert(0, os.path.join(ROOT, "benchmark", "leaderboard"))
    from build_leaderboard import is_testbed_twin, rows_from
    scores = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(ROOT, "benchmark", "results", "*", "*", "scores.json")))
              if not is_testbed_twin(p.split(os.sep)[-3])]
    rows = {(r["scenario"], r["submission"], r["profile"]): r["rank"] for r in rows_from(scores)}
    lb = json.load(open(os.path.join(ROOT, "benchmark", "leaderboard", "leaderboard.json")))
    pub = {(r["scenario"], r["submission"], r["profile"]): r["rank"] for r in lb["rows"]}
    assert rows == pub


def test_site_matches_leaderboard_page():
    a = open(os.path.join(ROOT, "benchmark", "leaderboard", "index.html")).read()
    b = open(os.path.join(ROOT, "docs", "index.html")).read()
    assert a == b, "docs/index.html (GitHub Pages) differs from benchmark/leaderboard/index.html"
