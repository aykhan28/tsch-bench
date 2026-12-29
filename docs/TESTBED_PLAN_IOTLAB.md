# Testbed check on FIT IoT-LAB: experiment plan

Date: 2026-12-28. Status: firmware built and the log pipeline tested; **no run on hardware yet**.
Tooling: `benchmark/testbed/iotlab/`.

## 1. Question

Cooja is the benchmark's reference, but it is still a simulator (UDGM disk model, native motes). The testbed
step checks the claims that the paper rests on, on real radios:

1. 6TiSCH Minimal collapses at the heavy profile (R3) and much less at R1, while the three Orchestra variants
   stay healthy (tree16_v3 in Cooja: Minimal 4/10 not healthy at R1, 10/10 at R3; every Orchestra variant 0/10).
2. The healthy-mode levels (PDR against the offered load, latency, duty cycle) are in the same range as in Cooja.

It does not try to reproduce tree16_v3 link by link: the testbed topology is set by the building. The result is
therefore a check of the qualitative findings and of the order of magnitude, not a per-run calibration.

## 2. Setup

| Item | Choice | Why |
|---|---|---|
| Site | Grenoble | 380 M3 nodes in long corridors (J, F1–F4, G), the usual choice for multi-hop tests |
| Nodes | 16 M3 (1 root + 15 senders) along one corridor, e.g. F2 = m3-95…178, picked with `pick_nodes.py` | same node count as tree16_v3, and the v3 parser expects ids 1..16 |
| TX power | −17 dBm (`RF2XX_TX_POWER`, build option) | so that a 16-node line forms 3–4 hops instead of one; adjusted after the pilot |
| Firmware | the tree16_v3 Cooja firmware and each submission's Cooja settings, unchanged; only TARGET=iotlab BOARD=m3 | `build_iotlab.py`; Contiki-NG at the pinned commit 0c5e78b9f, IoT-LAB arch from iot-lab/iot-lab-contiki-ng |
| Schedulers | minimal, orchestra (RB, rpl_ns), orchestra_sender, orchestra_link | the static control reference needs a known fixed tree; it can be added once the pilot has measured the testbed tree |
| Profiles | R1_light (60 s), R3_heavy (30 s) | the two ends used in the generalization suite |
| Run | 30 min (warm-up 600 s, window 600–1770 s), as in Cooja | same KPI window |
| Repetitions | 5 per cell (40 runs, about 21 h with flashing) | Jeffreys 95 % interval for 0/5 is [0, 0.38]; enough to separate 0/5 from 5/5 |
| Channels | hopping sequence 4_4 (15, 25, 26, 20), as in Cooja | not changed, so Wi-Fi on these channels is part of what the testbed adds |

Built firmware (`benchmark/testbed/iotlab/firmware/tree16_v3/<scheduler>/<profile>/`): text 113–117 kB,
RAM (data + bss) 27–28 kB, well inside the M3's 512 kB flash and 64 kB RAM. `build_info.json` holds the commits,
the make command and the sha256 of each ELF.

## 3. Procedure

0. **Pilot (1 run).** `runs_pilot.txt`: Minimal R1, 30 min. Checks that every node boots and logs, and gives the
   hop counts from the root's `RX <id> <seq> <hops>` lines. Target: up to 4 hops, mean about 2.4 (tree16_v3).
   If the network is flatter, pick nodes further apart (`pick_nodes.py --step`) or lower the power; if some nodes
   never join, move closer.
1. **Main campaign.** `runs_main.txt`: 40 runs, repetition by repetition, with the scheduler order rotated so that
   no scheduler always runs at the same time of night. Same 16 nodes for every run.
2. **Per run** (`run_campaign.sh`, on the site's SSH frontend inside one experiment): flash root and sender
   firmware, start `serial_aggregator` on the 16 nodes, reset all 16 at once (t = 0), record 1800 s, stop.
3. **Scoring** (`score_testbed.py`): converts each serial log into the Cooja log format (`to_cooja_log.py`:
   time since the reset, ids 1..16 with the root as 1, firmware node ids in TX/RX lines mapped from each node's
   boot line) and runs the benchmark's own KPI code on it. Output: `benchmark/results/testbed/`.

The converter was checked end to end: a Cooja run (tree16_v3, Minimal, R3, seed 3002) was rewritten into
serial_aggregator format with other node names and 16-bit firmware ids, converted back and scored. All 18 KPIs
were identical to the original run's.

**Night 2 with the #3355-fixed Orchestra RB (branch `cooja-twin-grenoble`).** The Cooja twin and pilot 2b point to
the Orchestra rpl_ns stall of contiki-ng#3354/#3355 on this node set (`docs/COOJA_TWIN_GRENOBLE.md`). The submission
`orchestra_fix3355` is the `orchestra` submission built on Contiki-NG 0c5e78b9f with PR #3355 (commit 0ed1445,
`patches/contiki-ng-pr3355-0ed1445.patch`); `build_iotlab.py` builds it into `firmware/tree16_v3/orchestra_fix3355/`
(boot line `Contiki-NG-develop/v5.2-240-g0c5e78b9f-contiki-ng-pr3355-0ed1445`). Rebuilding the unpatched firmware
here with `RELSTR=develop/v5.2-240-g0c5e78b9f` gives byte-identical ELFs to the committed ones (sha256 checked for
minimal and orchestra, R1 and R3). `runs_night2.txt` now has 22 runs: repetitions 4–5 of the four schedulers
(16) plus `orchestra_fix3355` 3 × R1 and 3 × R3, one fixed run after every third run.

Time: in the pilots a run took 1800 s plus 24–25 s for flashing and the start (campaign.log start to t0), so about
30.5 min; the plan's 31.5 min per run is kept as the margin. 22 runs = 11.2–11.6 h. With `-d 720` (12 h) and a start at
19:00 Grenoble time the experiment ends by 07:00, two hours before the 09:00 limit; a start as late as 20:45 still ends
by 08:45. Five repetitions each (26 runs, 13.2–13.7 h, `-d 830`) would only fit with a start before about 19:15, so 3 + 3
was chosen. Night 1 is unchanged.

**Cooja twin.** `benchmark/testbed/twin/` runs the same cells in Cooja on these 16 nodes' own positions, with links
fitted to pilot 2; `score_testbed.py --twin grenoble16_dgrm grenoble16_udgm` puts the twin next to each testbed cell.
Results and limits: `docs/COOJA_TWIN_GRENOBLE.md`.

## 4. Testbed rules that shape the schedule

From the IoT-LAB Terms of Service (checked 2026-12-28):

- Use is free; accounts are personal and may not be shared.
- From 09:00 to 19:00 (site time) at most 3 hours per day on the sensor nodes of one site. Large experiments
  belong at night (19:00–09:00) or at weekends.
- No more than 2 reservations in advance; otherwise submit jobs.
- 2 GB storage per user per site; experiment monitoring directories are deleted after 6 months, no backups.
- Publications must cite FIT IoT-LAB (Adjih et al., IEEE WF-IoT 2015) and acknowledge it.

Plan: the pilot fits in daytime (about 40 min). The main campaign runs as two night experiments of about 13 h
(about 25 runs each) starting after 19:00 Grenoble time. The maximum experiment length is not stated in the pages
read; if a long experiment is refused, the run list is split into shorter experiments.

## 5. Known differences from Cooja

- Real radio and building: multipath, interference (Wi-Fi on channels 15–26), asymmetric links. Other users'
  IEEE 802.15.4 / TSCH traffic shares the channels: the first pilot log shows frames from another network
  (PAN 0xb56d). Our nodes ignore foreign EBs, but the frames still occupy the air.
- Clock drift and TSCH resynchronisation, which Cooja does not model for native motes.
- Serial logging over UART at the same verbosity as in Cooja (TSCH per-slot log included); this costs CPU time
  on the node. If the pilot shows lost lines or timing problems, the per-slot log is the first thing to drop
  (the EB count would then come from the RPL/TSCH INFO lines only).
- Reset is near-simultaneous, not exact; the warm-up of 600 s absorbs this.
- Latency uses the serial_aggregator timestamps of the sender's TX line and the root's RX line, both taken on the
  same frontend.

## 6. How to run it

This cloud session cannot reach IoT-LAB (no route to the SSH frontends or the web API), so the campaign is
started from a computer that can. On that computer:

```bash
git clone https://github.com/aykhan28/tsch-bench.git && cd tsch-bench && git checkout testbed-iotlab
scp -r benchmark/testbed/iotlab shirinza@grenoble.iot-lab.info:tschbench
ssh shirinza@grenoble.iot-lab.info
# on the frontend
iotlab-auth -u shirinza                       # once; asks for the password
iotlab-status --nodes --site grenoble --archi m3:at86rf231 --state Alive > nodes.json
python3 tschbench/pick_nodes.py nodes.json --first 95 --last 178 --step 3
iotlab-experiment submit -n tschbench-pilot -d 45 -l grenoble,m3,<root>+<senders>
cd tschbench && nohup ./run_campaign.sh <exp_id> grenoble <root> <senders> runs_pilot.txt 1800 > campaign.log 2>&1 &
# run_campaign.sh waits for the experiment to be Running itself (no iotlab-experiment wait in front)
```

`pick_nodes.py` prints the root and the sender list; `iotlab-experiment submit` prints the experiment id. In the
first pilot (2026-12-28) these were:

- `--step 3` on Grenoble F2 (m3-95…178). `--step 5` left only 10 alive nodes, too few for 16.
- root `178`, senders `176+171+170+166+162+157+154+149+145+141+140+135+114+108+104`.
- experiment id `467261`.

**Result of the first pilot (Minimal, R1_light).** Collapsed under the v2 rule (PDR against the offered load
0.38, latency 10.2 s, formed 0.80). The network was split: m3-104, 108 and 114 sit beyond a gap in the alive
nodes (115–134) and never associated; m3-135…145 associated but left the network 2–8 times each. The 11 nodes
from m3-140 to m3-176 delivered packets over 1–5 hops (mean 1.98). The run tests the node choice, not the
scheduler, so it is not part of the results. `pick_nodes.py` now stops with a warning when one spacing is more
than twice the median. Next pilot: `--first 135 --last 178 --step 2 --root-last` (root m3-178 again).

**Result of the second pilot (experiment 467263, Minimal, R1_light).** root m3-135, senders
138…171 (10.8 m, mean spacing 0.86 m). All 16 nodes associated (formed 1.0), but the run collapsed (PDR against
the offered load 0.30, latency 18.4 s). The six senders furthest from the root (m3-152, 162, 164, 167, 169, 171)
never delivered a packet: they associated 3 times each, left the network 4–8 times, had no route for almost every
packet (NOTREACH), and 88–96 % of their unicast transmissions got no ACK; the nodes next to the root delivered
28–29 of 29 packets. Hops 1–4, mean 1.40. This looks like contention in Minimal's single shared cell (Cooja:
Minimal R1 not healthy in 4/10 runs, 13/30 with 30 seeds), but weak links cannot be excluded from this run alone.
Pilot 2b (`runs_pilot_orchestra.txt`) runs Orchestra RB on the same nodes to separate the two.

**Result of pilot 2b (experiment 467268, Orchestra RB, R1_light, same 16 nodes).** All 16 nodes associated and
all 15 senders delivered (participation 1.0, formed 1.0, latency 0.17 s), against 9 of 15 with Minimal on the
same nodes. PDR against the offered load was 0.882, just under the 0.90 threshold, so the run counts as collapsed
under the v2 rule. The loss comes from four senders (m3-144, 149, 164, 171) that stopped delivering after 18–29
minutes; the other eleven delivered every packet. `[HYPOTHESIS]` For m3-164 the stop follows two time-source
changes, which fits the Orchestra rpl_ns bug of contiki-ng#3354, but this has not been checked. Decision: the node
set is usable (the gap between Minimal and Orchestra on the same nodes is large), so the night campaign starts;
whether the late stops repeat is one of the things it measures.

**Night 1 as run.** The reservation for 19:45 was refused (one node was booked until 20:19 Grenoble time), so the
experiment was submitted without a reservation: experiment 467285, started about 21:12 Grenoble time (20:12 UTC),
`-d 700`. To end before 09:00 it runs the first 22 runs of `runs_night1.txt` (`runs_night1a.txt`); the last two
(Orchestra RB R3_heavy and R1_light, repetition 3) move to night 2.

**Night 1 did not run (found 2026-12-29).** Experiment 467285 was submitted at 20:12 UTC but only started at
23:03 UTC, when the last of the 16 nodes became free. The campaign had been started behind
`iotlab-experiment wait`, whose wait limit ran out before 23:03 ("Timeout reached"), so `run_campaign.sh` never
ran: no logs, and the experiment held the nodes idle until it was stopped at 10:22 UTC. Since then
`run_campaign.sh` waits by itself until the experiment is Running, with no limit, and exits cleanly if the
experiment ends first; before each run it checks that the run fits before the experiment's end and before
`DEADLINE_UTC` (if set), lists the runs that do not fit in `logs/not_run_<exp_id>.txt`, and skips runs that
already have a `meta.json` with `"ok": 1`. `runs_all.txt` is the night 1 list followed by the night 2 list, so
the same list can be given to every experiment until it is done. Start the campaign right after
`iotlab-experiment submit`, without `iotlab-experiment wait`.

**Node swap m3-142 → m3-143 (2026-12-29).** m3-142 (and its neighbour m3-141) are reserved by another user until
2026-12-30T11:31Z; the other 15 nodes are free. From the day-1 experiment on, the campaign uses m3-143
(0.40, 12.03; 0.85 m from m3-142, 2.4 m from the root): root `135`, senders
`138+139+143+144+145+148+149+152+154+157+162+164+167+169+171`. m3-143 sorts between m3-139 and m3-144, so it keeps
cooja id 4 in `to_cooja_log.py` and the twin, and with the twin's link model it has the same hop role as m3-142
(1 hop from the root at ratio ≥ 0.5, 2 at ≥ 0.8). The pilots ran with m3-142; their logs keep that node.
Twin for the new set: scenario `grenoble16_143_dgrm` (pairs with m3-143 from a distance model, not fitted) and
`grenoble16_143proxy_dgrm` (pairs copied from m3-142), `docs/COOJA_TWIN_GRENOBLE.md` §8.
On the testbed Orchestra's cells come from the last byte of each board's uid, which several boards share: with
m3-143 (byte 0x79, as m3-154 and m3-171) the 16 nodes use 9 distinct RB cells, as with m3-142 (0x83, as m3-149).

**Two builds of the `orchestra_fix3355` firmware (resolved on `integration-all`, 2026-12-29).** `testbed-iotlab` built it
from a local Contiki-NG tree carrying the PR #3355 change (`build_iotlab.py --contiki <tree> --name orchestra_fix3355`;
sender ELF sha256 `f14bd5a73d75…` for R1); `cooja-twin-grenoble`/`testbed-scoring` build it from the submission
`orchestra_fix3355`, which applies `patches/contiki-ng-pr3355-0ed1445.patch` to the pinned tree, as in Cooja (sender
ELF `24f94e768486…` for R1). The source change is the same (one file, 26 insertions, 3 deletions); the ELFs differ only
in the build metadata, e.g. the boot line names the patch. This branch keeps the second, reproducible build. Each
run's `meta.json` embeds the `build_info.json` of the firmware that was flashed, so the scoring can tell which of the
two ran. `runs_night2.txt` keeps the `testbed-iotlab` order, the order of `runs_all.txt`, which is the list the
campaign actually runs.

**Night 2.** `runs_night2.txt`, 24 runs (about 12.2 h): the two runs from night 1, repetitions 4–5, and Orchestra RB
with the Contiki-NG PR #3355 fix (`orchestra_fix3355`, R1 and R3, 3 repetitions, spread over the night so that
they can be compared with stock Orchestra RB run at similar times). The fixed firmware is the stock Orchestra build
with the PR's change to `orchestra-rule-unicast-per-neighbor-rpl-ns.c` applied to the pinned Contiki-NG commit
(`build_iotlab.py --contiki <patched tree> --name orchestra_fix3355`; `build_info.json` records the local change).
A reservation can be refused when one of the 16 nodes is booked by someone else; then submit without `-r` at the
start of the window and shorten the run list to what fits before 09:00.

The campaign runs on the frontend, so the laptop can be closed after `nohup`. Under `nohup`, `serial_aggregator`
stops at once because its standard input is closed; `run_campaign.sh` therefore pipes `sleep` into it for the
length of the run (fixed after the first pilot attempt, which stopped after 27 lines).

The main campaign is the same with `runs_night1.txt` (24 runs, `-d 780`) and `runs_night2.txt` (22 runs with the #3355-fixed Orchestra RB on branch `cooja-twin-grenoble`, `-d 720`; 16 runs, `-d 540`, on `testbed-iotlab`),
each started after 19:00 Grenoble time (18:00 UTC in winter); with `-r <epoch>` both nights can be reserved in
advance (at most 2 reservations). Logs come back with
`scp -r shirinza@grenoble.iot-lab.info:tschbench/logs .` and are scored with
`python3 benchmark/testbed/iotlab/score_testbed.py logs`.
