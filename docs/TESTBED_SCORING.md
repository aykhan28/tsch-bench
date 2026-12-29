# Scoring the FIT IoT-LAB runs against the Cooja twin  `[PROPOSED]`

`benchmark/testbed/iotlab/score_testbed.py` scores the testbed runs with the benchmark's own KPI code
(`harness/kpi.py`, v2 collapse rule) and compares every cell with the Cooja twin of the same 16 nodes
(`docs/COOJA_TWIN_GRENOBLE.md`). This page is the morning procedure and what the outputs mean.

## 1. Copy the logs (WSL)

The campaign writes every run into `~/tschbench/logs` on the Grenoble frontend (day batch, experiment 467387, and
night batch, experiment 467453, into the same directory). Pack them there, copy the archive, unpack it:

```bash
ssh shirinza@grenoble.iot-lab.info 'cd tschbench && tar cJf ~/tschbench_logs_20261230.tar.xz logs $(ls *.log 2>/dev/null) && ls -lh ~/tschbench_logs_20261230.tar.xz'
mkdir -p ~/tsch-bench-testbed
scp shirinza@grenoble.iot-lab.info:tschbench_logs_20261230.tar.xz ~/tsch-bench-testbed/
cd ~/tsch-bench-testbed && tar xJf tschbench_logs_20261230.tar.xz && ls logs logs/tree16_v3
```

Copying before the night batch has ended (2026-12-30T08:00Z) is safe: the run still in progress has no
`meta.json` yet and is reported as `interrupted`, not scored.

To have the logs scored in the Claude Duet chat instead: a file there can be at most 30 MB. The archive is about
7 % of the raw logs (about 25–35 MB for 48 runs), so split it and send both parts:

```bash
cd ~/tsch-bench-testbed && split -b 25M -d tschbench_logs_20261230.tar.xz tschbench_logs_20261230.tar.xz.part && ls -lh tschbench_logs_20261230.tar.xz.part*
```

## 2. Score (WSL)

```bash
sudo apt install -y python3-numpy python3-scipy python3-matplotlib
git clone -b testbed-scoring https://github.com/aykhan28/tsch-bench.git ~/tsch-bench-scoring
cd ~/tsch-bench-scoring
python3 benchmark/testbed/iotlab/score_testbed.py ~/tsch-bench-testbed/logs --plan benchmark/testbed/iotlab/runs_all.txt
python3 -m pytest benchmark/testbed/iotlab/tests -q
```

scipy is optional (a pure-Python fallback gives the same intervals); matplotlib is needed only for the figure
(`--no-figure` skips it). Results go to `benchmark/results/testbed/`.

## 3. What the script does

- **Runs and statuses.** Every `logs/<scenario>/<submission>/<profile>/rep_<n>/` is one run, identified by
  experiment id and repetition (so the pilots' `rep_0` runs and a run copied twice do not collide). Status:
  `scored`; `failed` (`meta.json` `"ok": 0`, flash or reset failed); `interrupted` (no `meta.json`: cut short by
  the end of the experiment, or still running); `left out` with the reason (a listed node without serial output,
  no boot line after the reset, two boards with the same firmware id, serial output that stops before 95 % of the
  run, no KPIs); `not run` (in a `logs/not_run_<exp_id>.txt` and not run later); `missing` (in `--plan` but no
  run directory and no `not_run` entry, e.g. logs not copied).
- **Node ids.** `to_cooja_log.py` takes the 16 nodes from `meta.json` (`root`, `senders`), not from whoever
  printed something, so a silent board cannot shift the Cooja ids of the others. Root → id 1, senders → 2..16 by
  M3 number, as in the twin; m3-143 keeps id 4 like m3-142 did. Each board's firmware node id is checked against
  the uid in the twin's node file; a mismatch is listed in `iotlab_status.md`.
- **Node set and twin.** Pilot set (root m3-135 with m3-142) → twin `grenoble16_dgrm` (30 seeds);
  campaign set from 2026-12-29 (m3-143) → twin `grenoble16_143_dgrm` (10 seeds). For Orchestra RB, SB and
  link-based the twin is also shown with the testbed's address-byte hash
  (`case_studies/results/twin_hash/*_tbhash`). tree16_v3 Cooja is the regular-topology reference. Pilot 1
  (other nodes) is scored but not compared. Pilots (`rep_0`) enter the comparison only with `--with-pilots`.
- **Statistics.** Not healthy k/n with Jeffreys 95 % intervals; Fisher's exact test (two-sided) of the testbed
  against each twin column; medians of PDR against the offered load, latency and duty cycle over all runs and over
  healthy runs. With five repetitions per cell, only large testbed–twin differences can reach p < 0.05.

## 4. Outputs

| File | Content |
|---|---|
| `iotlab_status.md` | every run with its status and reason; per cell of the run list: planned, scored, not healthy, not scored |
| `iotlab_vs_twin.md` | the comparison tables (outcome, medians over all and over healthy runs, every testbed run) |
| `iotlab_vs_twin.json` | the same, machine-readable |
| `iotlab_runs.jsonl` | one record per scored run (KPIs, experiment, node set, uid check) |
| `fig_testbed_vs_twin.png` | top: not-healthy fraction with Jeffreys interval per cell (testbed, twin, twin with testbed hash, tree16_v3 Cooja); bottom: PDR against the offered load per run, 0.90 line of the v2 rule |

`benchmark/results/testbed/pilots/` holds the same outputs for the three pilots (`--with-pilots`): Minimal R1
(pilot 2) and Orchestra RB R1 (pilot 2b), both on the m3-142 set and both not healthy, as in the twin
(30/30 and 29/30); pilot 1 used other nodes.
