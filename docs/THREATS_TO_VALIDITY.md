# Threats to validity (draft for the paper)

Date: 2026-12-29. Branch `threats-validity`; this copy on `v2-integration` adds TSCH-Sim PR #39 (rows marked below). A draft for the author to edit, written from the repository's own documents
and from the analyses on the unmerged branches of 28–29 December 2026. Every threat names its evidence; "Open" marks
what is not yet addressed. Nothing here is new data.

## 1. Construct validity: do the metrics measure what we claim?

| Threat | Evidence | Mitigation in the repository | Open |
|---|---|---|---|
| The collapse rule decides most headline numbers, and its threshold is a choice. | v1.5 sweep: 108 / 122 / 139 / 149 of 720 runs not healthy at θ = 0.80 / 0.85 / 0.90 / 0.95 (`METRIC_REVISION_V1_5.md` §3). | The rule is in each scenario file; the site states that 0.90 is a choice; per-cell counts are shown with Jeffreys intervals. | Rankings against θ: no tree16 order changes between θ = 0.80 and 0.90; at 0.95 a one-run effect reorders R2; T_dense_24n depends on θ (branch `rank-stability`, `RANK_STABILITY.md` §5). |
| PDR over sent packets hides silent nodes. | v1 rule let networks with mostly silent nodes count as healthy (`METRIC_REVISION_V1_5.md` §1). | v2 rule: PDR against the offered load, plus a formation criterion. Tested in `tests/test_outcome_rule.py` (branch `tests-ci`). | — |
| PDR against the offered load exceeds 1 (up to 1.015) through window-edge effects, and the leaderboard key uses it as a tie-break. | 58% of healthy Cooja runs have PDR > 1; the tree16 order of the Orchestra variants in R1/R2 is decided by 0.1–0.3-point PDR differences (branch `rank-stability`, `RANK_STABILITY.md` §1). | Proposal: compare PDR at 1% resolution, which gives a stable order decided by latency (§2 there). | Decide on the key before the paper; the leaderboard still uses the exact PDR. |
| CSCS has an arbitrary scale τ. | Mean CSCS 0.41–0.74 for τ = 0.25–4; scheduler order by CSCS nearly unchanged (Spearman ≥ 0.98) (`RANK_STABILITY.md` §4). | — | Report CSCS comparatively, not against a fixed bar; or validate it against an external criterion. |
| Duty cycle in the 6TiSCH Simulator does not translate to Cooja. | M2 DC slope −0.9 [−1.13, −0.28] (`METRIC_REVISION_V1_6.md`), confirmed with 30 seeds (`SEEDS30_CRITICAL_CELLS.md` §4). | Reported as a negative finding. | — |

## 2. Internal validity: are the differences caused by the schedulers?

| Threat | Evidence | Mitigation | Open |
|---|---|---|---|
| Simulator bugs, not schedulers, drive some cells. | Contiki-NG `rpl_ns` bug (contiki-ng#3354/#3355) makes Orchestra RB collapse on T_dense_24n; TSCH-Sim timer-heap bug lowered the offered load (edi-riga/tsch-sim#37); 6TiSCH join wait makes all T_deep_20n runs not formed (`METRIC_REVISION_V1_5.md` §4–5). | Bugs reported upstream with fixes; the TSCH-Sim bug was confirmed by its maintainer and fixed upstream (PR #38, `52a55b2`), which reproduces all 320 TSCH-Sim runs of the patched simulator exactly (branch `tschsim-upstream-pin`); the affected cells are named on the site. | PR #39 (adopted on `v2-integration`, TSCH-Sim `2fe2cea`) stops TSCH-Sim from penalising a link for packets dropped before transmission, as Contiki-NG and the 6TiSCH Simulator already do; 28 of 240 published runs change, no ranking (`TSCHSIM_PR39.md`). The leaderboard counts the Contiki-NG cells with the bug. With the fix, T_dense_24n Orchestra RB is 0/30 not healthy in R1 and R3 under v2, and tree16 is unchanged (branch `rpl-ns-fix-v2`). |
| TSCH-Sim's Minimal is sturdier than in the other two simulators (added on `v2-integration`). | After PR #39, TSCH-Sim Minimal is not healthy in 0/30, 1/30, 4/30 runs (tree16 R1–R3), against 13, 27, 30 in Cooja and 14, 25, 24 in the 6TiSCH Simulator; T_deep_20n R1 2/30 against 30 and 30 (`TSCHSIM_PR39.md` §3). Before PR #39 a spurious link penalty made TSCH-Sim collapse more, which partly hid the gap. | TSCH-Sim never enters the ranking or M1/M2; its Minimal CSCS is shown as low on the site. | Cause unknown (shared-cell contention, queue size or backoff model are candidates); not investigated. |
| Ported schedulers may not behave like the originals. | `fidelity` = native / port per simulator in every `submission.json`; deviations are declared there. | Only Cooja (native firmware) decides the ranking. | A per-port conformance test (same slots used as in Cooja) exists only as `verify_cells.py` for cell usage. |
| Non-default Contiki-NG settings. | OF0 instead of MRHOF, QUEUEBUF 10, 29-slot slotframe, per-slot TSCH log on (`experiments/pilot_v3_3sim/contiki/project-conf.h`). | Kept identical for every submission (protected defines in `adapters/cooja.py`). | State them in the paper. Their effect on the results is not measured. |
| Node numbering decides Orchestra latency in Contiki-NG. | Orchestra's default hash is the last address byte (= Cooja node id); tree16 ids grow with depth, so an RB relay waits 11.9 of 17 slots per hop on average, against 9 on average for random ids (branch `m2-scheduler-variance`, `M2_SCHEDULER_VARIANCE.md` §3a). The 6TiSCH RB port used another hash, which caused its 1.6× latency gap. | A port variant with Contiki-NG's hash removes the gap (same document). In Cooja, renumbering alone moves Orchestra RB latency between 0.15 and 0.35 s and inverts the order of the three Orchestra variants (`NODE_NUMBERING.md`, same branch); over 10 random numberings the published one is the slowest for RB and SB, and the published order of the three variants appears in 1 of 10. | Report Orchestra latencies over random node numberings; align the published RB port. |
| Seed count. | 10 seeds (tree16) and 5 (other topologies) per cell. | 30-seed reruns: no tree16 verdict changes direction (`SEEDS30_CRITICAL_CELLS.md`); generalization topologies with 30 seeds on branch `gen-30-seeds` (see its report). | — |
| The M2 translator's intervals are too narrow for a new scheduler. | Orchestra RB latency/DC coverage 0.00 with 30 seeds (`SEEDS30_CRITICAL_CELLS.md` §4). | Scheduler-level variance terms tested on branch `m2-scheduler-variance`. | Adopt one, or present M2 as valid only within the calibrated schedulers. |

## 3. External validity: does it carry over?

| Threat | Evidence | Mitigation | Open |
|---|---|---|---|
| Cooja is not reality. UDGM is a disk model with perfect links and no capture; native motes have no hardware timing. | `source_code_audit.md` axis 1; Halkes & Langendoen 2010 (disk models unfit even for relative comparison). | FIT IoT-LAB Grenoble testbed runs and a Cooja twin with measured links (branches `testbed-iotlab`, `cooja-twin-grenoble`). | Testbed campaign results are pending. |
| Foreign traffic on the same channels. | The Grenoble pilot logs show frames of another PAN (0xb56d) on the benchmark channels. | Cooja interference test with one foreign transmitter at 1.6 / 6.3 / 25% airtime per channel (branch `foreign-traffic`): latency rises 14–20% at 6.3% for the Orchestra variants, their verdicts hold up to that level, Minimal degrades first. | One interferer placement and frame size, no capture; report foreign frames heard per testbed run. |
| One training topology for the calibration models. | M1 and M2 are fitted on tree16_v3 only. | Zero-shot check on three other topologies (`GENERALIZATION_RESULTS.md`); collapse component does not transfer (17 of 18 cells outside the training range). | More topologies, or a calibration that includes topology features. |
| Scheduler coverage. | Minimal, three Orchestra variants, one static control; MSF and an MSF variant only in the 6TiSCH Simulator. | Contribution guide for new submissions. | Autonomous schedulers from the literature (ALICE, OST, …) are not yet included. |

## 4. Conclusion validity

| Threat | Evidence | Mitigation | Open |
|---|---|---|---|
| Many comparisons, few seeds. | Pairwise tests with Holm correction: with 10 seeds Minimal vs Orchestra in tree16 R1 (4/10 vs 0/10) is not significant (Holm p = 1), with 30 seeds it is (p = 6e-4) (`RANK_STABILITY.md`). | Jeffreys intervals on every count; rank probabilities from a seed bootstrap. | Put rank probabilities or tie markers on the site. |
| Hyperparameters tuned on the evaluation data. | The M2 / V4 method is described as fixed before the case-study script was first run (`CASE_STUDIES_VALIDATION.md` §1). The commit history cannot show this where method and results were committed together. | New analyses on the branches fix their parameters before looking at held-out results (stated in each document). | — |

## 5. Reliability: can others get the same numbers?

| Threat | Evidence | Mitigation | Open |
|---|---|---|---|
| Results depend on exact simulator versions and on the environment. | `VERSIONS.md` pins all commits. | One-command reproduction with a Docker image; the smoke tier gives 15/15 records identical to the published ones, natively and in Docker (branch `reproduce-docker`, `REPRODUCE.md`). | Larger tiers: see `REPRODUCE_CHECK.md` on that branch. |
| Derived files can go stale. | — | 45 tests check that every committed `scores.json`, the leaderboard and the GitHub Pages copy follow from the run records (branch `tests-ci`). | — |
| Raw logs are not public. | Raw outputs are git-ignored. | Zenodo package builder with checksums (branch `reproduce-docker`); upload by the author. | Upload and DOI. |
