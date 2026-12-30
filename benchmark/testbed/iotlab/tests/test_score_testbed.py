"""Tests for the testbed scoring path (to_cooja_log.py, score_testbed.py).

  python3 -m pytest benchmark/testbed/iotlab/tests -q

The unit tests build small synthetic run directories in the layout run_campaign.sh writes. The end-to-end tests
score real pilot logs and run when a directory with them is found: $TSCH_IOTLAB_PILOTS, or
/mnt/project-files/tsch-bench-testbed (pilot_467261, pilot2_467263, pilot2b_467268); otherwise they are skipped.
"""
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
IOTLAB = os.path.dirname(HERE)
sys.path.insert(0, IOTLAB)
import score_testbed as st       # noqa: E402
import to_cooja_log as tc        # noqa: E402

SET143 = "138+139+143+144+145+148+149+152+154+157+162+164+167+169+171"
SET142 = "138+139+142+144+145+148+149+152+154+157+162+164+167+169+171"
T0 = 1798500000.0
PILOTS = os.environ.get("TSCH_IOTLAB_PILOTS", "/mnt/project-files/tsch-bench-testbed")


def uids(key):
    return st.node_sets()[key]


def make_run(logs, sub="minimal", prof="R1_light", rep=1, senders=SET143, exp=467387, ok=1, meta=True,
             silent=(), no_boot=(), stop_at=1800, fw_override=None):
    d = os.path.join(logs, "tree16_v3", sub, prof, "rep_%d" % rep)
    os.makedirs(d, exist_ok=True)
    order = tc.node_order({"root": "m3-135", "senders": senders})
    ids = dict(uids("143"), **uids("142"))
    ids.update(fw_override or {})
    lines = []
    for n in order:
        if n in silent:
            continue
        lines.append("%.6f;%s;[INFO: Main      ] Starting Contiki-NG" % (T0 - 0.5, n))
        if n not in no_boot:
            lines.append("%.6f;%s;[INFO: Main      ] Node ID: %d" % (T0 + 0.1, n, ids[n]))
    for i, n in enumerate(order[1:]):
        if n in silent:
            continue
        lines.append("%.6f;%s;[INFO: App       ] TX %d 0" % (T0 + 60 + i, n, ids[n]))
        lines.append("%.6f;m3-135;[INFO: App       ] RX %d 0 1" % (T0 + 60.2 + i, ids[n]))
    lines.append("%.6f;m3-135;[INFO: App       ] alive" % (T0 + stop_at))
    lines.append("%.6f;m3-200;[INFO: App       ] TX 1 0" % (T0 + 70))   # node outside the experiment
    open(os.path.join(d, "serial.log"), "w").write("\n".join(lines) + "\n")
    if meta:
        json.dump({"exp_id": exp, "site": "grenoble", "root": "m3-135", "senders": senders, "scenario": "tree16_v3",
                   "submission": sub, "profile": prof, "rep": rep, "t0_epoch": T0, "run_s": 1800, "ok": ok},
                  open(os.path.join(d, "meta.json"), "w"))
    return d


# ---------------------------------------------------------------- to_cooja_log
def test_expand_nodes():
    assert tc.expand_nodes("138+139+143") == [138, 139, 143]
    assert tc.expand_nodes("101-103+105") == [101, 102, 103, 105]
    assert tc.expand_nodes("m3-7") == [7]


def test_node_order_143_keeps_cooja_id_4():
    order = tc.node_order({"root": "m3-135", "senders": SET143})
    assert order[0] == "m3-135" and order[3] == "m3-143" and len(order) == 16
    twin = json.load(open(os.path.join(st.TWIN_DIR, "grenoble16_nodes_143.json")))["nodes"]
    assert [n["node"] for n in sorted(twin, key=lambda n: n["cooja_id"])] == order


def test_convert_remaps_ids(tmp_path):
    d = make_run(str(tmp_path / "logs"))
    n, fw = tc.convert(d, str(tmp_path / "out"))
    assert n == 16 and fw["m3-143"] == uids("143")["m3-143"]
    log = open(tmp_path / "out" / "COOJA.testlog").read().splitlines()
    tx = [x for x in log if "] TX " in x]
    assert tx[0].split()[1] == "ID:2" and " TX 2 0" in tx[0]          # m3-138 -> cooja id 2
    assert any(" ID:4 " in x and " TX 4 0" in x for x in tx)         # m3-143 -> cooja id 4
    assert any(" RX 4 0 1" in x for x in log)
    assert not any("ID:17" in x for x in log)                        # m3-200 is dropped
    assert log[-1] == "TEST OK"


def test_convert_rejects_silent_node(tmp_path):
    d = make_run(str(tmp_path / "logs"), silent=("m3-152",))
    with pytest.raises(SystemExit, match="no serial output from m3-152"):
        tc.convert(d, str(tmp_path / "out"))


def test_convert_rejects_missing_boot_and_duplicate_id(tmp_path):
    d = make_run(str(tmp_path / "a"), no_boot=("m3-164",))
    with pytest.raises(SystemExit, match="no boot line"):
        tc.convert(d, str(tmp_path / "o1"))
    d = make_run(str(tmp_path / "b"), fw_override={"m3-139": uids("143")["m3-138"]})
    with pytest.raises(SystemExit, match="same firmware node id"):
        tc.convert(d, str(tmp_path / "o2"))


def test_convert_rejects_short_output(tmp_path):
    d = make_run(str(tmp_path / "logs"), stop_at=600)
    with pytest.raises(SystemExit, match="stops"):
        tc.convert(d, str(tmp_path / "out"))


def test_read_meta_missing(tmp_path):
    d = make_run(str(tmp_path / "logs"), meta=False)
    with pytest.raises(SystemExit, match="no meta.json"):
        tc.read_meta(d)


# ---------------------------------------------------------------- statistics
def test_jeffreys_and_fisher():
    lo, hi = st.jeffreys(1, 1)
    assert abs(lo - 0.1464) < 1e-3 and hi == 1.0
    lo, hi = st.jeffreys(4, 10)
    assert abs(lo - 0.1531) < 1e-3 and abs(hi - 0.6963) < 1e-3
    assert abs(st._betainc(4.5, 6.5, 0.15306710) - 0.025) < 1e-3          # pure-Python fallback
    assert abs(st.fisher_p(0, 5, 10, 10) - 0.000333) < 1e-5          # scipy.stats.fisher_exact
    assert abs(st.fisher_p(3, 5, 29, 30) - 0.047364) < 1e-5
    assert st.fisher_p(1, 1, 30, 30) == 1.0 and st.fisher_p(0, 0, 1, 2) is None


# ---------------------------------------------------------------- statuses
def test_statuses_day_batch_layout(tmp_path, monkeypatch):
    logs = str(tmp_path / "logs")
    make_run(logs, "minimal", "R1_light", 1, ok=0)                              # flash failed
    make_run(logs, "minimal", "R3_heavy", 1, meta=False)                        # cut by the experiment end
    make_run(logs, "orchestra", "R1_light", 1, silent=("m3-171",))              # dead board
    make_run(logs, "orchestra", "R3_heavy", 1, senders=SET142, exp=467268)      # pilot node set, fake KPIs below
    open(os.path.join(logs, "not_run_467387.txt"), "w").write(
        "tree16_v3 orchestra_sender R1_light 1\ntree16_v3 orchestra R3_heavy 1\n")   # 2nd one was run later
    plan = tmp_path / "runs.txt"
    plan.write_text("# list\ntree16_v3 minimal R1_light 1\ntree16_v3 minimal R3_heavy 1\n"
                    "tree16_v3 orchestra R1_light 1\ntree16_v3 orchestra R3_heavy 1\ntree16_v3 orchestra R3_heavy 1\n"
                    "tree16_v3 orchestra_sender R1_light 1\ntree16_v3 orchestra_link R1_light 1\n")
    import harness.kpi
    fake = {"collapse": 1, "state": "collapsed", "pdr_offered": 0.5, "lat_s": 1.0, "dc": 0.02}
    monkeypatch.setattr(harness.kpi, "run_kpis", lambda *a: dict(fake))
    roots, entries, planned = st.collect([str(tmp_path)], str(plan), str(tmp_path / "runs"))
    assert roots == [logs] and len(planned) == 6
    by = {(e["submission"], e["profile"]): e for e in entries}
    assert by[("minimal", "R1_light")]["status"] == "failed"
    assert by[("minimal", "R3_heavy")]["status"] == "interrupted"
    assert by[("orchestra", "R1_light")]["status"] == "left out"
    assert "m3-171" in by[("orchestra", "R1_light")]["reason"]
    assert by[("orchestra", "R3_heavy")]["status"] == "scored"
    assert by[("orchestra", "R3_heavy")]["node_set"] == "142"
    assert by[("orchestra", "R3_heavy")]["uid_mismatch"] == []
    assert by[("orchestra_sender", "R1_light")]["status"] == "not run"
    assert by[("orchestra_link", "R1_light")]["status"] == "missing"
    out = str(tmp_path / "out")
    os.makedirs(out)
    st.write_status(entries, planned, roots, out)
    txt = open(os.path.join(out, "iotlab_status.md")).read()
    assert "| tree16_v3 | orchestra | R3_heavy | 1 | 1 | 1 | — |" in txt
    rows = st.compare(entries)
    assert [(r["submission"], r["node_set"], r["testbed"]["n"]) for r in rows] == [("orchestra", "142", 1)]
    assert rows[0]["ref"]["twin"]["n"] == 30 and rows[0]["ref"]["twin_tbhash"]["n"] == 10


def test_same_run_copied_twice_counts_once(tmp_path, monkeypatch):
    for day in ("a", "b"):
        make_run(str(tmp_path / day / "logs"), "minimal", "R1_light", 2)
    import harness.kpi
    monkeypatch.setattr(harness.kpi, "run_kpis", lambda *a: {"collapse": 0, "state": "healthy", "pdr_offered": 0.95,
                                                             "lat_s": 1.0, "dc": 0.01})
    roots, entries, _ = st.collect([str(tmp_path)], None, str(tmp_path / "runs"))
    assert len(roots) == 2 and len(entries) == 1 and entries[0]["node_set"] == "143"


def test_uid_mismatch_is_reported(tmp_path, monkeypatch):
    make_run(str(tmp_path / "logs"), fw_override={"m3-143": 12345})
    import harness.kpi
    monkeypatch.setattr(harness.kpi, "run_kpis", lambda *a: {"collapse": 0, "state": "healthy", "pdr_offered": 0.95,
                                                             "lat_s": 1.0, "dc": 0.01})
    _, entries, _ = st.collect([str(tmp_path / "logs")], None, str(tmp_path / "runs"))
    assert entries[0]["uid_mismatch"] == ["m3-143"]


# ---------------------------------------------------------------- end to end on the pilot logs
def pilot_dir(name):
    p = os.path.join(PILOTS, name, "logs")
    return p if os.path.isdir(p) else None


@pytest.mark.skipif(not pilot_dir("pilot2b_467268"), reason="pilot logs not available")
def test_pilots_end_to_end(tmp_path):
    entries, rows = st.main([PILOTS, "--with-pilots", "--out", str(tmp_path / "o"), "--runs-dir", str(tmp_path / "r"),
                             "--no-figure"])
    sc = {(e["exp_id"], e["submission"]): e for e in entries if e["status"] == "scored"}
    p2, p2b, p1 = sc[(467263, "minimal")], sc[(467268, "orchestra")], sc[(467261, "minimal")]
    assert (p2["node_set"], p2b["node_set"], p1["node_set"]) == ("142", "142", "other")
    assert abs(p2["kpi"]["pdr_offered"] - 0.301) < 1e-3 and abs(p2["kpi"]["lat_s"] - 18.4) < 0.05
    assert abs(p2b["kpi"]["pdr_offered"] - 0.882) < 1e-3 and p2b["kpi"]["state"] == "collapsed"
    assert p2["uid_mismatch"] == [] and p2b["uid_mismatch"] == []
    assert [(r["submission"], r["node_set"]) for r in rows] == [("minimal", "142"), ("orchestra", "142")]


@pytest.mark.skipif(not pilot_dir("pilot2b_467268"), reason="pilot logs not available")
def test_pilot_as_143_run(tmp_path):
    """Pilot 2b rewritten as if m3-143 had run in m3-142's place: scored against the 143 twin, same KPIs."""
    src = os.path.join(pilot_dir("pilot2b_467268"), "tree16_v3", "orchestra", "R1_light", "rep_0")
    dst = tmp_path / "logs" / "tree16_v3" / "orchestra" / "R1_light" / "rep_1"
    os.makedirs(dst)
    old, new = "Node ID: %d" % uids("142")["m3-142"], "Node ID: %d" % uids("143")["m3-143"]
    with open(dst / "serial.log", "w") as out:
        for line in open(os.path.join(src, "serial.log"), errors="replace"):
            line = line.replace(";m3-142;", ";m3-143;").replace(old, new)
            line = line.replace(" %d " % uids("142")["m3-142"], " %d " % uids("143")["m3-143"])
            out.write(line)
    meta = json.load(open(os.path.join(src, "meta.json")))
    meta.update(senders=SET143, rep=1, exp_id=467387)
    json.dump(meta, open(dst / "meta.json", "w"))
    for f in ("flash_root.json", "flash_senders.json", "reset.json"):
        shutil.copy(os.path.join(src, f), dst / f)
    entries, rows = st.main([str(tmp_path / "logs"), "--out", str(tmp_path / "o"), "--runs-dir", str(tmp_path / "r")])
    (e,) = entries
    assert e["status"] == "scored" and e["node_set"] == "143" and e["uid_mismatch"] == []
    assert abs(e["kpi"]["pdr_offered"] - 0.882) < 1e-3
    (r,) = rows
    assert r["twin"] == "grenoble16_143_dgrm" and r["ref"]["twin"]["n"] == 10 and r["ref"]["twin_tbhash"]["n"] == 10
    assert os.path.exists(tmp_path / "o" / "fig_testbed_vs_twin.png")


# ---------------------------------------------------------------- stall_cause.py
def test_stall_cause_finds_3354(tmp_path):
    """A sender switches time source 149 -> 145, its Tx link at 149's timeslot goes, probes to 149 fill the queue."""
    import stall_cause as sc
    logs = str(tmp_path / "logs")
    d = make_run(logs, "orchestra", "R1_light", 1)
    ids = uids("143")
    ll = lambda n: "0200.0000.0000.%04x" % ids[n]                      # noqa: E731
    slot = lambda n: (ids[n] & 0xFF) % 17                               # noqa: E731
    lines = []
    for n in ids:
        lines.append("%.6f;%s;[INFO: Orchestra ] Initializing rule unicast per neighbor non-storing (1), size 17" % (T0 - 0.4, n))
        lines.append("%.6f;%s;[INFO: TSCH Sched] add_link sf=1 opt=Rx type=NORMAL ts=%d ch=3 addr=ffff.ffff.ffff.ffff"
                     % (T0 + 0.2, n, slot(n)))
    s = "m3-154"
    lines += ["%.6f;%s;[INFO: TSCH Queue] update time source: (NULL LL addr) -> %s" % (T0 + 30, s, ll("m3-149")),
              "%.6f;%s;[INFO: TSCH Sched] add_link sf=1 opt=Tx|Sh type=NORMAL ts=%d ch=0 addr=ffff.ffff.ffff.ffff" % (T0 + 30, s, slot("m3-149")),
              "%.6f;%s;[INFO: TSCH Queue] update time source: %s -> %s" % (T0 + 60, s, ll("m3-149"), ll("m3-145")),
              "%.6f;%s;[INFO: TSCH Sched] remove_link sf=1 opt=Tx|Sh type=NORMAL ts=%d ch=0 addr=ffff.ffff.ffff.ffff" % (T0 + 60, s, slot("m3-149")),
              "%.6f;%s;[INFO: TSCH Sched] add_link sf=1 opt=Tx|Sh type=NORMAL ts=%d ch=0 addr=ffff.ffff.ffff.ffff" % (T0 + 60, s, slot("m3-145"))]
    for i in range(10):
        lines.append("%.6f;%s;[INFO: TSCH      ] send packet to %s with seqno %d, queue %d/16 %d/10, len 21 100"
                     % (T0 + 100 + 40 * i, s, ll("m3-149"), i, i + 1, i + 1))
    lines.append("%.6f;%s;[ERR : TSCH      ] ! can't send packet to %s with seqno 99, queue 0/16 10/10" % (T0 + 500, s, ll("m3-145")))
    open(os.path.join(d, "serial.log"), "a").write("\n".join(lines) + "\n")
    r = sc.analyse_run(d)
    (st,) = r["nodes"][s]["stalls"]
    assert st["kind"] == "3354" and st["blocking"] == "m3-149" and r["hash_ok"]
    assert r["to_former"] == [10, 0]
    assert any(x["sender"] == s and x["cause"] and x["cause"][0] == s for x in r["stops"])
