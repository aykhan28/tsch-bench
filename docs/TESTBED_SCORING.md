# Scoring the FIT IoT-LAB runs against the Cooja twin  `[PROPOSED]`

`benchmark/testbed/iotlab/score_testbed.py` scores the testbed runs with the benchmark's own KPI code
(`harness/kpi.py`, v2 collapse rule) and compares every cell with the Cooja twin of the same 16 nodes
(`docs/COOJA_TWIN_GRENOBLE.md`). This page is the morning procedure and what the outputs mean.

## 1. Copy the logs (WSL)

The campaign writes every run into `~/tschbench/logs` on the Grenoble frontend (day batch, experiment 467387, night
batch, experiment 467453, and night 2, experiment 468224, into the same directory). Pack them there, copy the archive, unpack it:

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

## 5. Result of the whole campaign (experiments 467387, 467453 and 468224, 2026-12-29 to 2027-01-01)  `[VERIFIED]`

Logs: `tschbench_logs_20261230` (day 1 and night 1, copied by Aykhan after both experiments had ended; the night 1
campaign log ends with "campaign done: 25 runs started, 9 not run") and `tschbench_logs_20270101` (night 2,
experiment 468224, `-d 330`, the 9 runs night 1 left out; only files written after 2027-01-01 08:50 UTC plus
`night2.log`, which ends with "campaign done: 9 runs started, 0 not run"). The two trees do not overlap; they were
unpacked into one `logs/` and scored together. All 46 runs planned in `runs_all.txt` are scored (12 day 1, 25
night 1, 9 night 2); none failed, interrupted, left out or not run. All 46 runs on the 143 node set; the firmware
node id of every board matches its uid. Outputs in `benchmark/results/testbed/` (`late_stops.md` from
`late_stops.py`, `stall_cause.md` from `stall_cause.py`).

| Scheduler | not healthy, R1 / R3 | twin (143, published hash), R1 / R3 | PDR vs offered, median R1 / R3 |
|---|---|---|---|
| Minimal | 5/5 / 5/5 | 10/10 / 10/10 | 0.29 / 0.22 |
| Orchestra RB (stock) | 1/5 / 2/5 | 10/10 / 10/10 | 0.95 / 0.91 |
| Orchestra RB + PR #3355 | 0/3 / 0/3 | 0/10 / 0/10 | 1.01 / 1.00 |
| Orchestra SB | 0/5 / 0/5 | 4/10 / 7/10 | 1.01 / 1.00 |
| Orchestra link-based | 0/5 / 0/5 | 7/10 / 6/10 | 1.01 / 1.00 |

- **What night 2 changed.** Every cell now has its planned repetitions (5, or 3 for the fixed firmware). No
  verdict moved: the 9 new runs fall where the earlier runs of their cell were (both new stock RB runs healthy with
  PDR 0.954 and 0.949, the 2 new fixed runs at 1.012 and 1.000, Minimal 0.22 and 0.25, SB and link-based
  0.99–1.01). The fixed firmware now ran in two experiments (467453 and 468224), stock RB in all three.
- **Stock RB vs the #3355 fix.** All 10 stock RB runs deliver less than all 6 fixed runs (PDR against the offered
  load 0.74–0.95 vs 1.00–1.02; Mann–Whitney exact p = 0.00025; with 8 vs 4 runs it was 0.004). In every stock RB
  run 1–6 senders stop being delivered 10–25 min into the run (10 of 10 runs; the two night 2 runs lose 2 and 1
  senders); in none of the 6 fixed runs, and in none of the 20 SB and link-based runs (`late_stops.md`). The
  direction is the twin's (stock 20/20 not healthy, fixed 0/20), the size is not: on the testbed stock RB stays
  above 0.90 in 7 of 10 runs, so "not healthy" counts alone (3/10 vs 0/6, Fisher p = 0.25) do not separate the two.
- **Cause of the stops (`stall_cause.py`, `stall_cause.md`) `[VERIFIED]` from the firmware's own log lines.** Every
  one of the 22 stopping senders in the 10 stock RB runs has, on itself or upstream on its path, a node whose TSCH
  queue is full (10/10) with the packets held for a former time source that has no Tx link left in Orchestra's
  unicast slotframe. The sequence is the one of contiki-ng#3354: the node switches time source, `remove_uc_link()`
  removes the Tx link at the old time source's timeslot, RPL keeps probing the old parent (unicast DIO about once a
  minute), these packets go to the unicast slotframe and never leave, and after about 10 of them the global queue
  is full and the node sends nothing more. Of 43 stalled nodes in stock RB, 38 are blocked this way, 4 by a
  neighbor that shares the old time source's timeslot (testbed boards share address bytes, so the same removal
  takes its link too) and 1 by the root (not explained; unchanged from night 1). The 3 new stalls of night 2 are all
  of the direct kind. After a switch, stock RB nodes queued 686 packets to a former time source and sent 153; with
  the #3355 firmware 272 and 272, with SB and link-based 3119 and 3116. The fixed runs switch time source as often
  (161 switches in 6 runs, against 229 in 10 stock runs) and stall never. Pilot 2b (m3-142 set) shows the same: all
  3 stopping senders explained.
- **Twin vs testbed.** The twin is harsher than the testbed for every Orchestra variant (SB and link-based 0/20 not
  healthy on the testbed vs 4–7 of 10 in the twin; latency 0.16–0.25 s vs 0.47–1.29 s; duty cycle 0.58–0.78 of the
  twin's), as expected from its missing capture effect (`COOJA_TWIN_GRENOBLE.md` §4). It gets the ordering right:
  Minimal collapses, stock RB is the only Orchestra variant that loses packets, the fix removes the loss. On this
  node set the testbed's Orchestra variants are closer to tree16_v3 Cooja (0/10 not healthy, latency 0.21–0.35 s)
  than to the twin. With the testbed address hash the twin's verdicts do not move toward the testbed in a
  consistent way.
- **Not checked.** The testbed has 5 runs per cell (3 for the fixed firmware), so a testbed–twin difference must be
  large to show (Fisher p < 0.05 for stock RB, SB R3 and link-based; not for SB R1 or the fixed firmware). All
  runs used one node set at one site; other sites or node sets were not tried.
