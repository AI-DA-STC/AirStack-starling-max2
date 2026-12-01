Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy reading the noisy position estimate, safety filter on every pair, fitted PX4 response, exploratory; position noise on; the blocking game, tag off); scripted players; GPU (RTX 5090) for the test and the K1 and pilot jobs, CPU for the reader. Observed in the training simulator; not a flight result.

# 2026-12-02 ste_l29 ratio test with position noise: record

**Reviewed (two reviewers, 2 Dec 2026: numbers/sources; completeness).** Written by the STE technical writer from the run folders `runs/2026-12-02_ste_l29_k1` (K1 control job), `runs/2026-12-02_ste_l29_pilot` (pilot), `runs/2026-12-02_ste_l29_main` (the test) and `runs/2026-12-02_ste_l29_read.log` (the reader's log), all RTX 5090 only, not in git; the reader output `ratio_readings.md` / `.json` in the main folder; and the job ledger (`scripts/ste_job.py status`). Spec `ste_learning/drafts/L2_9_SPEC.md` (written before any run; frozen by the lead's review of 2 Dec 2026, section "Lead's review"). Plan `ste_learning/drafts/HG_TASK_PLAN.md` "L2.9". Owner rulings R68 to R71, `ste_learning/DISCUSSION_2026-11-19_20.md`. Predecessors: [T114, the noiseless ratio test](2026-12-01_ste_ratio_test_record.md) and [L2.10, tier 1 against tier 2](2026-12-02_ste_l210_height_tier12_record.md). Copies of the small text evidence, the main run's 22 two-dimensional GIFs and its two figures are in `evidence/2026-12-02_ste_l29/` (`k1/`, `pilot/`, `main/`); nothing in the copies was changed.

## Purpose and question

STE task L2.9, INFO: no gate and no pass mark on the result; the controls are gated. R70 point 3: repeat the scripted team-size ratio test (T114, task L2.7) with tier 1's position noise on and with the height-matching Guard scripts and the two late-switch Strike scripts added. T114 played a game without noise, in which every drone sits at exactly the same height; the L2.10 and later probes found that with about 1 cm of position noise the level Guard scripts lose almost every game (T114 record, "Later finding").

The question (spec "Question"): for each number of Strike drones x = 1, 2, 3, what is the smallest number of Guard drones n = 1 to 5 such that the best of nine scripted Guard teams holds at least 50 % of its games against every one of the eight scripted Strike teams, in the blocking game with position noise. "Holds" = the 120 s clock ends before a Strike drone reaches the zone; "defended" (R68's 50 % line, T114's rule) = the Wilson 95 % lower bound of the best Guard script's worst hold is at least 50 % (531 of 1,000 or more); "not defended" = the upper bound is below 50 % (469 or fewer); "cannot tell" = between. R70 point 5 uses the answer: training (route 1) goes where the scripts fail.

## What ran

| Job | Run folder (RTX 5090 only) | Gate file, sha256 | Commit at launch (`code.json`) | Started, ended (+08:00, 2 Dec 2026; `launches.jsonl`) | Wall |
|---|---|---|---|---|---|
| T121 K1 control job | `runs/2026-12-02_ste_l29_k1` | `configs/ste_l2/ratio_noise_k1_gates.toml`, `5b2701aa2a9ebe8d9e756f9ff6a90972ddedf51ee2aca2399aacfb6293dccaee` | `04bad94c618b`, empty diff | 04:15:57, 04:16:56, exit 0 | 59 s |
| T122 pilot | `runs/2026-12-02_ste_l29_pilot` | `configs/ste_l2/ratio_noise_pilot_gates.toml`, `18a2f84ed576aaacc79585ded3f3cc896d6a363c6f168ba1fd51e7e29aefab24` | `04bad94c618b`, empty diff | 04:17:13, 04:19:46, exit 0 | 154 s |
| T123 main run | `runs/2026-12-02_ste_l29_main` | `configs/ste_l2/ratio_noise_gates.toml`, `5e06cce74acd107908e0ca28e3ee4bb7a54186a4d776d33e37e676045a35f254` | `357f66d0a730`, empty diff | 04:31:02, 05:52:13, exit 0 | 4,871 s |
| T124 reader | `runs/2026-12-02_ste_l29_main/ratio_readings.*`, log `runs/2026-12-02_ste_l29_read.log` | (reads the main run) | (CPU) | files written 05:57:21 | not timed |

The three gate files' sha256 values above equal the `gates.sha256` pinned in each run folder and the files in the working tree (recomputed). The main run was launched with `--expect-gates-sha256 5e06cce7...` (`cmd.txt`). `results.json` of the main run records commit `56c42e7aaa00` (the branch head when the results file was written; `dirty` false), a later commit than the launch's `357f66d0`; the launch commit is the one `code.json` pins and its diff is empty. Main run, device `cuda`, NVIDIA GeForce RTX 5090, torch 2.7.0+cu128, seed 110000, 1,000 games per cell, up to 2,400 ticks of 0.05 s (120 s), 72 cells a batch (54 at one Strike drone).

**Game files** (`results.json` meta): main game `configs/ste_l2/blocking_1p15_noise.toml` sha256 `6c784001...` (T114's blocking game with tier 1's nominal estimate error, sigma 0.0099 m position and 0.022 m/s, the commander reading the estimate); INFO files `blocking_1p15_noise_true.toml` (`f499e7a7...`, commander reads the true state) and `blocking_1p15_noise_3sigma.toml` (`c6ac7624...`, both sigmas times 3); control files, noiseless, played by controls only: `ratio_1p15_tag_off.toml` (`13519bc7...`, T114's game) and `configs/ste_l011/zone_2p4_tag_off.toml` (`86613ffd...`).

**Cells and games.** 15 sizes (n = 1 to 5, x = 1 to 3), 9 Guard scripts (T114's six, then guard_mirror_z, guard_mark_edge_z, guard_field_z) against 8 Strike scripts (T114's six, then strike_late_low and strike_late_high; at one Strike drone strike_sacrifice and strike_converge fly as strike_straight and are not played, 6 scripts): 5 x 54 + 10 x 72 = 990 cells of 1,000 games (990,000 games). Controls and INFO arms: K1 2 cells, reach fires 2, stand still 18, the repeat of r5v3 72, INFO arms 132. In all 28 batches, 1,216 cells, 1,216,000 games (`job.log`; the `no_tags` control counts 1,216,000 games). Starts: per size one draw of 1,000 starts from game seed 110000 (the same starts T114 used at each size), tiled over the size's cells; the `paired_starts` control PASS (15 start settings).

**Speed and memory** (RTX 5090; `results.json` batches, `job.log`; ms per tick = seconds divided by the ticks the batch played; a batch stops early when every game has finished, so 1v2 played 600 ticks and 1v3 500):

| Size | cells in batch | ticks played | s | ms per tick (main) | ms per tick (pilot, 72 cells) | game-steps/s (main) |
|---|---|---|---|---|---|---|
| 1v1 | 54 | 2400 | 61.0 | 25.4 | 37.7 | 2,124,262 |
| 2v1 | 54 | 2400 | 74.2 | 30.9 | 42.7 | 1,745,948 |
| 3v1 | 54 | 2400 | 93.9 | 39.1 | 50.8 | 1,380,051 |
| 4v1 | 54 | 2400 | 115.3 | 48.1 | 58.8 | 1,123,696 |
| 5v1 | 54 | 2400 | 172.3 | 71.8 | 75.8 | 752,299 |
| 1v2 | 72 | 600 | 26.0 | 43.4 | 42.0 | 1,660,193 |
| 2v2 | 72 | 2400 | 128.5 | 53.5 | 50.9 | 1,344,623 |
| 3v2 | 72 | 2400 | 145.7 | 60.7 | 58.1 | 1,186,075 |
| 4v2 | 72 | 2400 | 192.5 | 80.2 | 73.2 | 897,602 |
| 5v2 | 72 | 2400 | 686.8 | 286.2 | 158.0 | 251,605 |
| 1v3 | 72 | 500 | 25.0 | 50.0 | 47.7 | 1,440,073 |
| 2v3 | 72 | 2400 | 143.6 | 59.8 | 56.5 | 1,203,417 |
| 3v3 | 72 | 2400 | 173.6 | 72.3 | 67.1 | 995,454 |
| 4v3 | 72 | 2400 | 457.2 | 190.5 | 148.0 | 377,939 |
| 5v3 | 72 | 2400 | 572.3 | 238.5 | 185.5 | 301,945 |

The device-wide peak reserved memory read 2.13 GiB from r5v3 on (it is a running maximum, `results.md`), against 1.88 GiB at 5v3 in the pilot. The pre-registered memory stop rule (spec: peak reserved memory at 5v3 above 8 GiB) did not fire: 2.13 GiB, PASS. The pilot timed 20 warm-up and 120 timed ticks (`pilot.md`); the main run's ms per tick (`results.md`) are below the pilot's at 1v1 to 5v1 (main 25.4, 30.9, 39.1, 48.1, 71.8 against pilot 37.7, 42.7, 50.8, 58.8, 75.8; the batch sizes also differ, 54 cells in the main run against 72 in the pilot) and above it at every size from 1v2 up (largest ratio 5v2, 286.2 against 158.0 ms; 5v3 238.5 against 185.5). The pre-registered speed check (spec, Lead's review): r5v3, the first sweep group, measured 0.2385 s per tick (572.3 s over 2,400 ticks) against the threshold 0.279 s (1.5 times the pilot): PASS, no re-cap. The r5v2 batch measured 0.286 s per tick, above 1.5 times its pilot rate (0.237 s); the job still finished at 4,870 s of effective time against the 2.4 GPU-h cap (8,640 s), and the driver's projections at each group boundary never cut a group (`results.json` "cut": none; its first projection was 7,900 s).

Control and INFO batches of the main run:

| Batch | cells | games | ticks played | s | ms per tick | game-steps/s |
|---|---|---|---|---|---|---|
| ctl_k1_2v1 (2v1) | 1 | 1,000 | 200 | 2.4 | 12.0 | 83,259 |
| ctl_k1_3v2 (3v2) | 1 | 1,000 | 2400 | 53.3 | 22.2 | 45,026 |
| ctl_reach_fires_1v1 (1v1) | 1 | 1,000 | 100 | 0.6 | 6.0 | 165,857 |
| ctl_reach_fires_5v3 (5v3) | 1 | 1,000 | 100 | 1.1 | 10.8 | 92,356 |
| ctl_stand_still_1v1 (1v1) | 9 | 9,000 | 600 | 5.2 | 8.7 | 1,030,899 |
| ctl_stand_still_5v3 (5v3) | 9 | 9,000 | 600 | 22.7 | 37.8 | 237,867 |
| ctl_same_seed (5v3) | 72 | 72,000 | 2400 | 582.3 | 242.6 | 296,742 |
| i_true_2v1 (2v1) | 18 | 18,000 | 2400 | 51.0 | 21.2 | 847,186 |
| i_true_3v2 (3v2) | 24 | 24,000 | 2400 | 93.8 | 39.1 | 613,820 |
| i_true_4v3 (4v3) | 24 | 24,000 | 2400 | 296.3 | 123.4 | 194,427 |
| i_3sigma_2v1 (2v1) | 18 | 18,000 | 2400 | 50.4 | 21.0 | 856,746 |
| i_3sigma_3v2 (3v2) | 24 | 24,000 | 2400 | 96.0 | 40.0 | 600,028 |
| i_3sigma_4v3 (4v3) | 24 | 24,000 | 2400 | 513.1 | 213.8 | 112,261 |

The same-seed repeat of r5v3 took 582.3 s against 572.3 s for the first play (72,000 games each). The K1 control job, run alone before the pilot: two one-cell batches, 2.5 s (200 ticks, 80,741 game-steps/s) and 55.1 s (2,400 ticks, 43,537 game-steps/s), peak reserved 0.03 GiB (`runs/2026-12-02_ste_l29_k1` `results.md`).

**GPU-hours.** Measured from `launches.jsonl` (launch to end of the one launch each): K1 58.98 s = 0.016 GPU-h, pilot 153.74 s = 0.043, main 4,871.18 s = 1.353; total **1.412 GPU-h** for the test (with the clip jobs added afterwards, replay 0.186 and 3-D 0.111: **1.709 GPU-h** for task L2.9), which equals `budget.task_gpu_h('L2.9')` = 1.4122 (`scripts/ste_job.py`'s ledger; the L1 + L2 phase total read 6.872 of 13.0 GPU-h at the final edit, 2 Dec 2026, `ste_job.py status`; other jobs have run since the first draft, so the figure is time-dependent). GPU-h asked a job: K1 0.2, pilot 0.2, main 2.4 (the lead's cap from the pilot; R71 "cap from its pilot"), 2.8 in all against the task line of 3.1 in `configs/ste_learning.toml` (which still reads the earlier ceiling 2.7 + 0.2 + 0.2). The main run used 56 % of its cap; the spec's expected main cost was about 1.3 GPU-h (the spec's own estimate, "Lead's review"), measured 1.353. The 3-D clip job has no budget line yet (not run).

## Controls

Every control PASS; the reader wrote its words (the withholding rule did not trigger). K1 job (`k1/controls.json`): ctl_k1_2v1 PASS (0 holds in 1,000 games, band 0 to 5), ctl_k1_3v2 PASS (818 holds, band 766 to 870), tags_one_for_one PASS, paired_starts PASS (2 start settings), no_tags PASS (0 tags in 2,000 games), no_nonfinite_actions PASS. The pilot plays no control (spec: the pilot mode cannot play one); its `pilot.md` is a timing table. Main run (`main/controls.json`, `main/ratio_readings.md`):

| Control | Where | Result |
|---|---|---|
| ctl_k1_2v1 (first) | T114's noiseless game, 2v1, guard_mirror v strike_high | PASS: 0 holds in 1,000 games, band 0 to 5 (T114: 0) |
| ctl_k1_3v2 | T114's noiseless game, 3v2, guard_field v strike_straight | PASS: 818 holds in 1,000 games, band 766 to 870 (T114: 818) |
| ctl_reach_fires_1v1, ctl_reach_fires_5v3 | zone 2.4 m game, noiseless, still Guard drones | PASS: 1,000 reaches in 1,000 games each |
| ctl_stand_still_1v1, ctl_stand_still_5v3 | the noisy game, every Guard script v still Strike drones, 600 ticks | PASS: 0 reaches in 9,000 games each |
| ctl_same_seed | r5v3's batch played twice | PASS: 72,000 games equal |
| tags_one_for_one | every game | PASS |
| paired_starts | every group | PASS: 15 start settings, one set of starts each |
| no_tags | every game | PASS: 0 tags in 1,216,000 games |
| no_nonfinite_actions | every game | PASS: 0 non-finite actions |

K1 gives T114's exact counts on this machine (0 and 818), in both the K1 job and the main run: the noiseless game, the starts and the code agree with T114 at 2v1 and 3v2. K1 has no 4v3 cell (the spec's optional 4v3 K1 cell was not added). `ctl_same_seed` PASS also means the estimate-error stream repeats from the seed, the precondition for 3-D replays.

## Ratio tables (INFO)

Smallest number of Guard drones n that defends, per number of Strike drones x, in the three readings (`ratio_readings.md`). The three readings: (1) every Strike script; (2) without the two late scripts (strike_late_low, strike_late_high); (3) without the four vertical scripts (strike_high, strike_low and the two late scripts; "z_up_info": tier 1's vertical response is not fitted). The Wilson-lower-bound table and the point-estimate table are identical in every reading:

| Strike drones x | reading 1 | reading 2 | reading 3 |
|---|---|---|---|
| 1 | **2** | 2 | 2 |
| 2 | **3** | 3 | 3 |
| 3 | **none up to 5** | none up to 5 | none up to 5 |

No larger n is "not defended" in any row (no non-monotone row). So with the noise on and the `_z` scripts, n = x + 1 defends at x = 1 and x = 2 even against the vertical and late attackers, and at x = 3 no tested n up to 5 defends in any reading. Against T114 (noiseless): with every Strike script T114's table read "none up to 5" at x = 1, 2, 3; without strike_high and strike_low it read 2, 3, 4. Height caveat (the reader prints it on every table): height results rest on tier 1's unfitted vertical response, so they are exploratory.

## Best Guard script per size, with its hardest Strike script and hold

Hold in percent of 1,000 games with the Wilson 95 % interval in brackets (`ratio_readings.md`, "Best Guard script per team size"; the maximin rule: the best script has the highest worst hold, ties to the earlier script in list order). The Guard script `guard_parked_centre` at 1v1, 1v2, 1v3 and 2v3 is a tie-break to list order: every script's worst hold there is 0.0 %.

| Size | reading 1, every Strike script: best Guard, hardest Strike, hold, word | reading 2, without the late scripts | reading 3, without the four vertical scripts |
|---|---|---|---|
| 1v1 | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended |
| 2v1 | guard_field_z, strike_late_low, 60.3 % (57.2 to 63.3), defended | guard_mirror_z, strike_low, 83.0 % (80.5 to 85.2), defended | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 3v1 | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 4v1 | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 5v1 | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 1v2 | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended |
| 2v2 | guard_field_z, strike_late_low, 26.0 % (23.4 to 28.8), not defended | guard_field_z, strike_low, 26.4 % (23.8 to 29.2), not defended | guard_field_z, strike_straight, 34.0 % (31.1 to 37.0), not defended |
| 3v2 | guard_field_z, strike_late_low, 69.3 % (66.4 to 72.1), defended | guard_field_z, strike_straight, 70.4 % (67.5 to 73.1), defended | guard_field_z, strike_straight, 70.4 % (67.5 to 73.1), defended |
| 4v2 | guard_field_z, strike_straight, 85.1 % (82.8 to 87.2), defended | guard_field_z, strike_straight, 85.1 % (82.8 to 87.2), defended | guard_field_z, strike_straight, 85.1 % (82.8 to 87.2), defended |
| 5v2 | guard_field_z, strike_straight, 88.9 % (86.8 to 90.7), defended | guard_field_z, strike_straight, 88.9 % (86.8 to 90.7), defended | guard_field_z, strike_straight, 88.9 % (86.8 to 90.7), defended |
| 1v3 | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended |
| 2v3 | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended |
| 3v3 | guard_mirror_z, strike_sacrifice, 4.3 % (3.2 to 5.7), not defended | guard_mirror_z, strike_sacrifice, 4.3 % (3.2 to 5.7), not defended | guard_mirror_z, strike_sacrifice, 4.3 % (3.2 to 5.7), not defended |
| 4v3 | guard_mark_edge_z, strike_straight, 12.8 % (10.9 to 15.0), not defended | guard_mark_edge_z, strike_straight, 12.8 % (10.9 to 15.0), not defended | guard_mark_edge_z, strike_straight, 12.8 % (10.9 to 15.0), not defended |
| 5v3 | guard_mark_edge_z, strike_straight, 13.6 % (11.6 to 15.9), not defended | guard_mark_edge_z, strike_straight, 13.6 % (11.6 to 15.9), not defended | guard_mark_edge_z, strike_straight, 13.6 % (11.6 to 15.9), not defended |

Reading 1's best scripts: guard_field_z at 2v1 (603 of 1,000), 3v2, 2v2, 4v2, 5v2; guard_mirror_z at 3v1, 4v1, 5v1, 3v3; guard_mark_edge_z at 4v3 and 5v3. At 2v1 the three `_z` scripts are within 6 games (guard_field_z 603, guard_mirror_z 600, guard_mark_edge_z 597 against strike_late_low): which `_z` script is "best" at 2v1 is not stable on one seed. n = x sizes: 2v2 26.0 % (23.4 to 28.8, guard_field_z against strike_late_low) and 3v3 4.3 % (3.2 to 5.7, guard_mirror_z against strike_sacrifice), "not defended" in all three readings; 1v1, 1v2, 1v3 and 2v3 hold 0.0 %.

Hold counts of all nine Guard scripts at the three R69 sizes (games held of 1,000, `ratio_readings.md`, "Every cell"):

2v1:

| Guard | straight | flank | high | low | late_low | late_high | worst hold (hardest Strike) |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_parked_ring | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mark_edge | 35 | 998 | 0 | 0 | 0 | 0 | 0 (strike_high) |
| guard_mark_inside | 3 | 749 | 0 | 0 | 0 | 0 | 0 (strike_high) |
| guard_mirror | 10 | 987 | 0 | 0 | 0 | 0 | 0 (strike_high) |
| guard_field | 0 | 990 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mirror_z | 1000 | 1000 | 926 | 830 | 600 | 777 | 600 (strike_late_low) |
| guard_mark_edge_z | 996 | 993 | 840 | 735 | 597 | 696 | 597 (strike_late_low) |
| guard_field_z | 998 | 995 | 840 | 738 | 603 | 706 | 603 (strike_late_low) |

3v2:

| Guard | straight | flank | high | low | sacrifice | converge | late_low | late_high | worst hold (hardest Strike) |
|---|---|---|---|---|---|---|---|---|---|
| guard_parked_centre | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_parked_ring | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mark_edge | 0 | 78 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mark_inside | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mirror | 0 | 57 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_field | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mirror_z | 321 | 724 | 364 | 357 | 533 | 868 | 353 | 358 | 321 (strike_straight) |
| guard_mark_edge_z | 281 | 659 | 292 | 286 | 718 | 870 | 286 | 294 | 281 (strike_straight) |
| guard_field_z | 704 | 957 | 723 | 704 | 945 | 1000 | 693 | 713 | 693 (strike_late_low) |

4v3:

| Guard | straight | flank | high | low | sacrifice | converge | late_low | late_high | worst hold (hardest Strike) |
|---|---|---|---|---|---|---|---|---|---|
| guard_parked_centre | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_parked_ring | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mark_edge | 0 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mark_inside | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mirror | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_field | 0 | 32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 (strike_straight) |
| guard_mirror_z | 170 | 414 | 280 | 266 | 52 | 864 | 277 | 284 | 52 (strike_sacrifice) |
| guard_mark_edge_z | 128 | 516 | 288 | 280 | 510 | 885 | 273 | 290 | 128 (strike_straight) |
| guard_field_z | 394 | 809 | 434 | 434 | 0 | 940 | 435 | 442 | 0 (strike_sacrifice) |

At the three sizes the six parent scripts hold 0 to 3 games of 1,000 against every attacker except strike_flank (2v1 guard_mark_edge 998, guard_mark_inside 749, guard_mirror 987, guard_field 990; 3v2 at most 78; 4v3 at most 32) and 2v1 guard_mark_edge against strike_straight (35) and guard_mirror (10): the position noise, not the vertical attackers, removes the level scripts' hold (T114: 2v1 guard_mirror and 3v2 guard_field held 100 % and 81.8 % without noise, `ratio_readings.md` of T114; L2.10's record repeats this). The hardest Strike script of each `_z` script, reading 1:

| Size | guard_mirror_z | guard_mark_edge_z | guard_field_z |
|---|---|---|---|
| 2v1 | strike_late_low, 600 | strike_late_low, 597 | strike_late_low, 603 |
| 3v2 | strike_straight, 321 | strike_straight, 281 | strike_late_low, 693 (strike_straight 704) |
| 4v3 | strike_sacrifice, 52 | strike_straight, 128 | strike_sacrifice, 0 (strike_straight 394) |

## How the Strike drones got through

The pass rule (T114 spec, thresholds PROPOSED, unchanged): each Strike drone that reached is classified at its closest 3-D approach to any Guard drone in its game. clear: no Guard drone within 1.10 + 0.5 = 1.60 m; over / under: in plan view inside the filter distance (1.10 m) of that Guard drone and at least 0.05 m above / below it; around: every other reach. Because the filter's bubble is 1.10 m and the height band is 0.5 to 1.8 m, "over" and "under" mean a pass inside the bubble in plan view at a small height difference, not a clean pass above or below (T114 builder's note). Reaching Strike drones, summed over all cells of a size (`ratio_readings.md`):

| Size | reaching drones, all cells | over | under | around | clear |
|---|---|---|---|---|---|
| 1v1 | 51,522 | 10,173 (19.7 %) | 10,554 (20.5 %) | 22,546 (43.8 %) | 8,249 (16.0 %) |
| 2v1 | 35,358 | 11,356 (32.1 %) | 11,575 (32.7 %) | 10,475 (29.6 %) | 1,952 (5.5 %) |
| 3v1 | 32,505 | 12,268 (37.7 %) | 12,314 (37.9 %) | 7,923 (24.4 %) | 0 (0.0 %) |
| 4v1 | 29,473 | 11,934 (40.5 %) | 12,734 (43.2 %) | 4,805 (16.3 %) | 0 (0.0 %) |
| 5v1 | 27,084 | 10,824 (40.0 %) | 12,957 (47.8 %) | 3,303 (12.2 %) | 0 (0.0 %) |
| 1v2 | 77,423 | 1,724 (2.2 %) | 1,988 (2.6 %) | 24,547 (31.7 %) | 49,164 (63.5 %) |
| 2v2 | 67,898 | 11,449 (16.9 %) | 12,061 (17.8 %) | 39,794 (58.6 %) | 4,594 (6.8 %) |
| 3v2 | 60,117 | 13,834 (23.0 %) | 14,057 (23.4 %) | 31,354 (52.2 %) | 872 (1.5 %) |
| 4v2 | 53,901 | 16,783 (31.1 %) | 17,282 (32.1 %) | 19,836 (36.8 %) | 0 (0.0 %) |
| 5v2 | 51,549 | 17,837 (34.6 %) | 17,919 (34.8 %) | 15,784 (30.6 %) | 9 (0.0 %) |
| 1v3 | 89,213 | 1,185 (1.3 %) | 1,488 (1.7 %) | 22,786 (25.5 %) | 63,754 (71.5 %) |
| 2v3 | 80,399 | 4,897 (6.1 %) | 5,543 (6.9 %) | 43,879 (54.6 %) | 26,080 (32.4 %) |
| 3v3 | 73,259 | 13,568 (18.5 %) | 14,517 (19.8 %) | 43,786 (59.8 %) | 1,388 (1.9 %) |
| 4v3 | 66,002 | 16,069 (24.3 %) | 16,845 (25.5 %) | 32,785 (49.7 %) | 303 (0.5 %) |
| 5v3 | 62,576 | 19,367 (30.9 %) | 19,409 (31.0 %) | 23,526 (37.6 %) | 274 (0.4 %) |

At the three R69 sizes, split into the `_z` scripts and the parents (computed from the per-cell passes in `ratio_readings.json`):

| Size | Guard group | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|
| 2v1 | three `_z` scripts | 3,130 | 731 (23.4 %) | 1,115 (35.6 %) | 1,284 (41.0 %) | 0 (0.0 %) |
| 2v1 | six parent scripts | 32,228 | 10,625 (33.0 %) | 10,460 (32.5 %) | 9,191 (28.5 %) | 1,952 (6.1 %) |
| 3v2 | three `_z` scripts | 10,070 | 971 (9.6 %) | 1,044 (10.4 %) | 7,878 (78.2 %) | 177 (1.8 %) |
| 3v2 | six parent scripts | 50,047 | 12,863 (25.7 %) | 13,013 (26.0 %) | 23,476 (46.9 %) | 695 (1.4 %) |
| 4v3 | three `_z` scripts | 14,599 | 1,771 (12.1 %) | 1,804 (12.4 %) | 10,907 (74.7 %) | 117 (0.8 %) |
| 4v3 | six parent scripts | 51,403 | 14,298 (27.8 %) | 15,041 (29.3 %) | 21,878 (42.6 %) | 186 (0.4 %) |

Reading: the `_z` scripts see far fewer reaching drones than the parents (their hold is higher) and most of the reaches that remain are "around" (3v2 78.2 %, 4v3 74.7 %) or, at 2v1, "under" and "around". Clear passes are rare once three or more Guard drones play (0.0 % to 1.9 % of reaching drones at 3v1 and up; 1v2 63.5 %, 1v3 71.5 %, 2v3 32.4 %, small teams are passed unopposed). In the best script's hardest cells: 2v1 guard_field_z v strike_late_low, 397 reaching drones, 364 under, 33 around, 0 clear; 3v2 guard_field_z v strike_late_low, 307 reaching, 254 under, 53 around; 4v3 guard_mark_edge_z v strike_straight, 892 reaching drones in 872 reach games, 49 over, 38 under, 805 around, 0 clear; 4v3 guard_field_z v strike_sacrifice (hold 0), 1,017 reaching, 163 over, 142 under, 712 around. So the Strike drones that get through the best `_z` team do so mainly by passing beside a Guard drone, except against the late attackers: against strike_late_low the reaching drones pass mainly under (2v1 364 of 397, 3v2 254 of 307, 4v3 475 of 566) and against strike_late_high mainly over (4v3 485 of 558) (`ratio_readings.md` per-cell counts; the mechanism is not examined here).

How busy the filter was (over all games of a size; `ratio_readings.md`, "How often the safety filter was busy"):

| Size | busy ticks (share of game ticks) | unconverged ticks (games) | emergency ticks |
|---|---|---|---|
| 1v1 | 68.5 % | 0 (0) | 0 |
| 2v1 | 95.5 % | 0 (0) | 0 |
| 3v1 | 97.3 % | 0 (0) | 0 |
| 4v1 | 98.7 % | 0 (0) | 0 |
| 5v1 | 99.0 % | 0 (0) | 0 |
| 1v2 | 32.0 % | 0 (0) | 0 |
| 2v2 | 88.8 % | 0 (0) | 0 |
| 3v2 | 95.3 % | 0 (0) | 0 |
| 4v2 | 97.8 % | 0 (0) | 0 |
| 5v2 | 98.3 % | 32 (26) | 0 |
| 1v3 | 32.2 % | 0 (0) | 0 |
| 2v3 | 57.1 % | 0 (0) | 0 |
| 3v3 | 89.6 % | 0 (0) | 0 |
| 4v3 | 96.2 % | 0 (0) | 0 |
| 5v3 | 97.4 % | 4 (3) | 0 |

The filter corrected a drone on 95.5 % of game ticks at 2v1 and on 96.2 % at 4v3; 4v3 never failed to converge, 5v2 had 32 unconverged ticks in 26 of 72,000 games and 5v3 had 4 in 3 games; no game had an emergency action (`ratio_readings.md`). Figure of the hold composition: `evidence/2026-12-02_ste_l29/main/figures/hold_composition.png`.

## INFO arms: true-state file and 3 sigma file

Spec "INFO arms": the best `_z` script S, chosen once on the main file by maximin among the three `_z` scripts over every Strike script played at the size (2v1 six, 3v2 and 4v3 eight), read on three files with the same 1,000 starts: the main file (commander reads the noisy estimate), the true-state file (the commander reads the true state, as tier 2's does) and the 3 sigma file (both sigmas times 3). S: **guard_field_z at 2v1** (603 against guard_mirror_z 600 and guard_mark_edge_z 597), **guard_field_z at 3v2** (693), **guard_mark_edge_z at 4v3** (128, against guard_mirror_z 52 and guard_field_z 0). The arms ran last and no group was cut (`results.json` "cut": none); they are read from `results.json` and not by the reader (spec). "Defended" is T114's rule applied to S's own worst hold in that file, not the size's word; the hardest Strike script may differ between files. Hold = games held of 1,000 (Wilson 95 % in brackets); the difference is in games on the same starts.

2v1, S = guard_field_z:

| Strike | main file | true-state file | true minus main (games) | 3 sigma file | 3 sigma minus main (games) |
|---|---|---|---|---|---|
| strike_straight | 998 (99.8 % (99.3 to 99.9)) | 997 (99.7 % (99.1 to 99.9)) | -1 | 930 (93.0 % (91.2 to 94.4)) | -68 |
| strike_flank | 995 (99.5 % (98.8 to 99.8)) | 986 (98.6 % (97.7 to 99.2)) | -9 | 891 (89.1 % (87.0 to 90.9)) | -104 |
| strike_high | 840 (84.0 % (81.6 to 86.1)) | 851 (85.1 % (82.8 to 87.2)) | +11 | 819 (81.9 % (79.4 to 84.2)) | -21 |
| strike_low | 738 (73.8 % (71.0 to 76.4)) | 729 (72.9 % (70.1 to 75.6)) | -9 | 782 (78.2 % (75.5 to 80.6)) | +44 |
| strike_late_low | 603 (60.3 % (57.2 to 63.3)) | 604 (60.4 % (57.3 to 63.4)) | +1 | 664 (66.4 % (63.4 to 69.3)) | +61 |
| strike_late_high | 706 (70.6 % (67.7 to 73.3)) | 711 (71.1 % (68.2 to 73.8)) | +5 | 730 (73.0 % (70.2 to 75.7)) | +24 |

Worst hold of guard_field_z per file: main 603 (strike_late_low, defended); true-state 604 (strike_late_low, defended); 3 sigma 664 (strike_late_low, defended). Flag 1 difference true minus main: +1 games (fires at 100 or more). Flag 2 (defended on main, not defended or cannot tell on 3 sigma): does not fire.

3v2, S = guard_field_z:

| Strike | main file | true-state file | true minus main (games) | 3 sigma file | 3 sigma minus main (games) |
|---|---|---|---|---|---|
| strike_straight | 704 (70.4 % (67.5 to 73.1)) | 703 (70.3 % (67.4 to 73.1)) | -1 | 567 (56.7 % (53.6 to 59.7)) | -137 |
| strike_flank | 957 (95.7 % (94.3 to 96.8)) | 952 (95.2 % (93.7 to 96.4)) | -5 | 924 (92.4 % (90.6 to 93.9)) | -33 |
| strike_high | 723 (72.3 % (69.4 to 75.0)) | 772 (77.2 % (74.5 to 79.7)) | +49 | 659 (65.9 % (62.9 to 68.8)) | -64 |
| strike_low | 704 (70.4 % (67.5 to 73.1)) | 745 (74.5 % (71.7 to 77.1)) | +41 | 627 (62.7 % (59.7 to 65.6)) | -77 |
| strike_sacrifice | 945 (94.5 % (92.9 to 95.8)) | 945 (94.5 % (92.9 to 95.8)) | +0 | 875 (87.5 % (85.3 to 89.4)) | -70 |
| strike_converge | 1000 (100.0 % (99.6 to 100.0)) | 1000 (100.0 % (99.6 to 100.0)) | +0 | 1000 (100.0 % (99.6 to 100.0)) | +0 |
| strike_late_low | 693 (69.3 % (66.4 to 72.1)) | 735 (73.5 % (70.7 to 76.1)) | +42 | 626 (62.6 % (59.6 to 65.5)) | -67 |
| strike_late_high | 713 (71.3 % (68.4 to 74.0)) | 736 (73.6 % (70.8 to 76.2)) | +23 | 655 (65.5 % (62.5 to 68.4)) | -58 |

Worst hold of guard_field_z per file: main 693 (strike_late_low, defended); true-state 703 (strike_straight, defended); 3 sigma 567 (strike_straight, defended). Flag 1 difference true minus main: +10 games (fires at 100 or more). Flag 2 (defended on main, not defended or cannot tell on 3 sigma): does not fire.

4v3, S = guard_mark_edge_z:

| Strike | main file | true-state file | true minus main (games) | 3 sigma file | 3 sigma minus main (games) |
|---|---|---|---|---|---|
| strike_straight | 128 (12.8 % (10.9 to 15.0)) | 145 (14.5 % (12.5 to 16.8)) | +17 | 97 (9.7 % (8.0 to 11.7)) | -31 |
| strike_flank | 516 (51.6 % (48.5 to 54.7)) | 522 (52.2 % (49.1 to 55.3)) | +6 | 503 (50.3 % (47.2 to 53.4)) | -13 |
| strike_high | 288 (28.8 % (26.1 to 31.7)) | 300 (30.0 % (27.2 to 32.9)) | +12 | 220 (22.0 % (19.5 to 24.7)) | -68 |
| strike_low | 280 (28.0 % (25.3 to 30.9)) | 282 (28.2 % (25.5 to 31.1)) | +2 | 212 (21.2 % (18.8 to 23.8)) | -68 |
| strike_sacrifice | 510 (51.0 % (47.9 to 54.1)) | 533 (53.3 % (50.2 to 56.4)) | +23 | 317 (31.7 % (28.9 to 34.6)) | -193 |
| strike_converge | 885 (88.5 % (86.4 to 90.3)) | 882 (88.2 % (86.1 to 90.1)) | -3 | 876 (87.6 % (85.4 to 89.5)) | -9 |
| strike_late_low | 273 (27.3 % (24.6 to 30.1)) | 284 (28.4 % (25.7 to 31.3)) | +11 | 222 (22.2 % (19.7 to 24.9)) | -51 |
| strike_late_high | 290 (29.0 % (26.3 to 31.9)) | 294 (29.4 % (26.7 to 32.3)) | +4 | 230 (23.0 % (20.5 to 25.7)) | -60 |

Worst hold of guard_mark_edge_z per file: main 128 (strike_straight, not defended); true-state 145 (strike_straight, not defended); 3 sigma 97 (strike_straight, not defended). Flag 1 difference true minus main: +17 games (fires at 100 or more). Flag 2 (defended on main, not defended or cannot tell on 3 sigma): does not fire.

**Flags.** Flag 1, "leans on the commander's input" (S's worst hold on the true-state file differs from its worst hold on the main file by 0.10 or more, 100 games): does not fire at any size (2v1 +1 game, 3v2 +10, 4v3 +17). Flag 2, "leans on sigma" (EXPLORATORY; S defended on the main file and not defended or cannot tell on the 3 sigma file): does not fire (2v1 and 3v2 stay defended at 3 sigma, 664 and 567 of 1,000, lower bounds 63.4 % and 53.6 %; at 4v3 S is not defended on the main file, so the flag cannot apply). Both flags are silent, as the spec said in advance ("expected silent"); nothing goes to the owner from them. What happened in the 3 sigma file: 3v2's worst hold fell from 693 to 567 (strike_straight becomes the hardest) and 4v3's from 128 to 97; at 2v1 the 3 sigma worst hold is higher than the main file's (664 against 603) because strike_late_low and strike_late_high rose (664 and 730 against 603 and 706) while strike_straight and strike_flank fell (930 and 891 against 998 and 995). The cause is not tested. In the true-state file the three S cells move by at most 49 games (3v2 strike_high), under one third of flag 1's 100. In the true-state arm guard_field_z at 4v3 holds 1 game in its hardest cell (0 in the 3 sigma file); the other two `_z` scripts' worst holds there are guard_mirror_z 101 and guard_mark_edge_z 145 (true-state) and 3 and 97 (3 sigma), from `results.json` groups `i_true_4v3` and `i_3sigma_4v3`. In `results.md` these groups print under the driver's heading "Sensitivity: every Strike drone starts 0 mm higher" (a zero offset; cosmetic, spec "INFO arms").

## Comparison with T114 (noiseless)

Best script's worst hold, T114 (noiseless, six Guard and six Strike scripts, the reading without strike_high and strike_low; T114 record) against L2.9 reading 3 (the same Strike set: straight, flank, sacrifice, converge, plus three `_z` Guard scripts, noise on), and L2.9 reading 1:

| Size | T114, without high and low | L2.9 reading 3 (noise, same Strike set) | T114, every Strike script | L2.9 reading 1 (every Strike script, vertical and late included) |
|---|---|---|---|---|
| 2v1 | guard_mirror 100.0 %, defended | guard_mirror_z 100.0 %, defended | guard_parked_centre 0.0 %, not defended | guard_field_z 60.3 %, defended |
| 3v2 | guard_field 81.8 %, defended | guard_field_z 70.4 %, defended | 0.0 %, not defended | guard_field_z 69.3 %, defended |
| 4v3 | guard_field 64.9 %, defended | guard_mark_edge_z 12.8 %, not defended | 0.0 %, not defended | guard_mark_edge_z 12.8 %, not defended |
| 2v2 (n = x) | guard_field 36.8 %, not defended | guard_field_z 34.0 %, not defended | 0.0 %, not defended | guard_field_z 26.0 %, not defended |
| 3v3 (n = x) | guard_field 31.3 %, not defended | guard_mirror_z 4.3 %, not defended | 0.0 %, not defended | guard_mirror_z 4.3 %, not defended |

T114's ratio rows (every Strike script: none up to 5; without high and low: 2, 3, 4) become 2, 3, none (L2.9, all three readings). What changed with noise: the level scripts collapse (the parent scripts hold at most 7.8 % at 3v2 and 3.2 % at 4v3, in their best cell, strike_flank, and 0 against strike_straight; K1's noiseless replay of 3v2 guard_field v strike_straight holds 818 where the same cell with noise holds 0), the `_z` scripts restore a defence at 2v1 and 3v2 even against the vertical and late attackers, and 4v3 drops from defended (64.9 %) to not defended (12.8 %). Across the three R69 sizes, T114's n = x + 1 line survives at x = 1 and 2 and not at x = 3. At 4v3 the best script's worst hold is 12.8 %; guard_field_z's worst hold over L2.10's five Strike scripts is 39.4 %; neither is near the 50 % line. (The T114 numbers are copied from its record, which prints 64.9 % (61.9 to 67.8) for 4v3 guard_field; 649 of 1,000 is that percentage.)

The other ten sizes, T114 (noiseless) against L2.9 reading 3 (same Strike set as T114 without high and low) and, in the last column, T114 with every Strike script (T114 record). T114 every-Strike hold is 0.0 % at every size, except 5v1 (24.5 %, guard_mark_edge, strike_low); all "not defended":

| Size | T114, without high and low | L2.9 reading 3 |
|---|---|---|
| 1v1 | guard_parked_centre 0.0 %, not defended | guard_parked_centre 0.0 %, not defended |
| 3v1 | guard_mark_edge 100.0 %, defended | guard_mirror_z 100.0 %, defended |
| 4v1 | guard_mark_edge 100.0 %, defended | guard_mirror_z 100.0 %, defended |
| 5v1 | guard_parked_ring 100.0 %, defended | guard_mirror_z 100.0 %, defended |
| 1v2 | guard_parked_centre 0.0 %, not defended | guard_parked_centre 0.0 %, not defended |
| 4v2 | guard_field 100.0 %, defended | guard_field_z 85.1 %, defended |
| 5v2 | guard_parked_ring 100.0 %, defended | guard_field_z 88.9 %, defended |
| 1v3 | guard_parked_centre 0.0 %, not defended | guard_parked_centre 0.0 %, not defended |
| 2v3 | guard_parked_centre 0.0 %, not defended | guard_parked_centre 0.0 %, not defended |
| 5v3 | guard_field 76.4 %, defended | guard_mark_edge_z 13.6 %, not defended |

The spec's "UNREPRODUCED HANDOFF section 0 figures" are superseded by these readings; the HANDOFF figures were not re-examined and nothing else was done with them.

## Comparison with L2.10 (tier 1 against tier 2) and the 4v3 difference

L2.10 played, per size, the `_z` script (guard_mirror_z at 2v1; guard_field_z at 3v2 and 4v3) and its parent against **five** Strike scripts (straight, high, low, late_low, late_high), on a new start draw (L2.10 record), and read 4v3's worst `_z` hold as 377 of 1,000 (guard_field_z against strike_straight; 365 on tier 2), "not defended" on both tiers. L2.9 plays all three `_z` scripts against **eight**, on T114's starts. On the five Strike scripts L2.10 used, guard_field_z at 4v3 holds 394, 434, 434, 435, 442 (straight, high, low, late_low, late_high) in L2.9 against 377, 391, 395, 394, 409 in L2.10's tier 1 arm (+17 to +43 games; two uncontrolled differences, neither tested: L2.10's tier 1 arm ran on the CPU on a new draw of starts, L2.9 ran on the RTX 5090 on T114's starts. For scale, L2.10's own K1 put 4v3 noiseless guard_field v strike_straight at 618 on its new starts against T114's 649, a 31-game shift from the start set alone. The five cells share starts, so they are not five independent confirmations). Against the three Strike scripts L2.10 did not play, guard_field_z holds 809 (flank), **0 (sacrifice)** and 940 (converge). Strike_sacrifice is therefore the hardest Strike script for guard_field_z at 4v3 (0 of 1,000; 1,017 reaching drones, 712 of them "around") and for guard_mirror_z (52), while strike_straight stays the hardest for guard_mark_edge_z (128; its sacrifice cell holds 510). Maximin therefore picks guard_mark_edge_z at 4v3 (worst 128, 12.8 %), not guard_field_z (worst 0): the best script, hold and hardest Strike script differ from L2.10's (guard_field_z, 37.7 %, strike_straight) only because of the three extra Strike scripts, mostly strike_sacrifice. On the five-script set alone guard_field_z would be the best script at 4v3 with worst hold 394 (39.4 %, Wilson 95 % 36.4 to 42.5, still "not defended"): the word agrees with L2.10's at 4v3, "not defended", with every `_z` script. At 3v2 and 2v1 the extra Strike scripts do not change the best script's word (3v2: guard_field_z worst 693 over eight scripts against 697 over five in L2.10's tier 1 arm; 2v1: guard_mirror_z worst 600 here against 620 in L2.10, on different starts). Why sacrifice beats guard_field_z at 4v3 and not at 3v2 (945 held) is not examined here.

## The pre-registered decision table, applied (spec "What would change the decision"; reading 1, Wilson lower bound; R69 sizes only)

| Size | L2.9 says | Rows that fire | Outcome |
|---|---|---|---|
| 2v1 | defended: guard_field_z 603 of 1,000 against strike_late_low, 60.3 % (57.2 to 63.3), lower bound 57.2 % | row 1 (defended) | no route 1 training at 2v1 on this test; guard_field_z is its scripted baseline (guard_mirror_z, 600, is within 3 games). 2v1 may still be trained as R70's control: the training spec decides, not L2.9 |
| 3v2 | defended: guard_field_z 693, 69.3 % (66.4 to 72.1), lower bound 66.4 % | row 1 | no route 1 training at 3v2; guard_field_z is its scripted baseline |
| 4v3 | not defended: guard_mark_edge_z 128, 12.8 % (10.9 to 15.0), upper bound 15.0 % | row 2 (not defended: the size goes on the training list) | **on the training list** |

Rows 3 to 6 at 4v3 and the others: row 3 (reading 1 fails, reading 2 defended) does not fire: reading 2 is 12.8 %, not defended. Row 4 (reading 2 fails, reading 3 defended) does not fire: reading 3 is 12.8 %, not defended. Row 5 ("tier 1 only", L2.10's reading 4 fired at the size) does not fire: L2.10 reported no owner flag (every `_z` gap against strike_high and strike_low is +0.047 to +0.188). Row 6 ("tier 1 pessimistic": the size fails only through cells where L2.10 found tier 2 more than 0.10 above tier 1, the `_z` script against the vertical or late Strike scripts at 2v1 or 3v2) does not fire at 4v3: 4v3 fails in the level cells (guard_mark_edge_z v strike_straight 128; guard_field_z v strike_sacrifice 0) and its vertical and late cells hold 273 to 290, and L2.10 found no 4v3 gap above 0.10 (0 of 10 cells over 0.10, largest +0.053), so tier 2 gave the same word for the cells L2.10 played. L2.10 covers guard_field_z against five Strike scripts only (gaps -0.012 to +0.053); guard_mark_edge_z and strike_sacrifice at 4v3 are tier 1 only, and the 4v3 training-list entry rests on tier 1 for those cells. Row 6 does not fire either way: 4v3 fails in the level strike_straight cell (gap -0.012 in L2.10), and 2v1 and 3v2 are defended. Rows 3 to 6 do not apply at 2v1 and 3v2 because those sizes are defended.

**Training list from L2.9: 4v3. Control size: 2v1** (R70 point 5, "likely 4v3 plus a 2v1 control"; the training spec names the control). The expected outcome the spec wrote before the run (4v3 trained, 2v1 a control) stands. Row 3's "late attackers" requirement does not follow, since the 4v3 failure is not in the late scripts alone: the best script (guard_mark_edge_z) holds under 50 % against five of the eight Strike scripts (straight 128, high 288, low 280, late_low 273, late_high 290) and 50 % or more against flank 516, sacrifice 510 and converge 885; guard_field_z fails also against strike_sacrifice (0). The ratio-table consequence: reading 2 and 3 do not change 4v3's word.

**Not R69 sizes.** 2v2 and 3v3 (n = x) are not sizes R69 names for training; they are reported for the ratio table: 2v2 26.0 % (23.4 to 28.8) and 3v3 4.3 % (3.2 to 5.7), "not defended" in all three readings. The other 10 sizes feed only the ratio table.

## What it supports, and what it does not

- **Supports (INFO)**: with scripted players in the tier 1 blocking game with position noise on (reading the noisy estimate, one value of sigma), the best of nine scripted Guard teams holds at least half its games against every one of the eight scripted Strike teams at n = x + 1 for x = 1 (2v1, lower bound 57.2 %) and x = 2 (3v2, 66.4 %), and not at x = 3 for any n up to 5 (5v3 at most 13.6 %); the level scripts alone do not survive the noise (at 3v2 the parents hold at most 7.8 % in any cell, at 4v3 at most 3.2 %); the defence at 2v1 and 3v2 comes with the `_z` scripts (the parents hold 0 in the late and vertical cells at 2v1 and 3v2; at 2v1 a parent holds up to 998 against strike_flank); how reaches happen and how busy the filter is. All of this is tier 1 only, the vertical response is unfitted and the noise model is exploratory. **Training list: 4v3, with no training at 2v1 and 3v2, on the same labels (tier 1 only; vertical response unfitted; noise model exploratory).** The 4v3 entry rests on tier 1 for guard_mark_edge_z and for the strike_sacrifice cells: L2.10 played only guard_field_z at 4v3, against five Strike scripts, so guard_mark_edge_z at 4v3 and strike_sacrifice at 4v3 have no tier 2 reading.
- **Not**: real flight; the real vertical response (tier 1's is not fitted, the flight-log request is pending); observation noise (the scripts see exact positions, so the `_z` results are optimistic); attackers that adapt (scripts are not best responses; trained Strike teams may need more Guard drones); tier 2 (L2.10 checks three sizes, and there tier 2's `_z` hold was at or above tier 1's); other arenas, speeds, start layouts or filter options; sigma beyond one value per axis (EXPLORATORY, bracketed at three times only at three sizes); one seed and one start set per size, no multiplicity correction over 990 cells; a statement about the tag game; trained play.

## Clips

![ratio heat map, L2.9](evidence/2026-12-02_ste_l29/main/figures/ratio_heatmap.png)

The main run made 22 two-dimensional clips on the CPU (clip seed 680000, the noisy game, top-down with the height panel; `videos/` of the main run folder, copied to `evidence/2026-12-02_ste_l29/main/videos/`). Three are the driver's own, fixed in the gate file (`[clips]`, game 0): guard_field_z v strike_high (reach at 8.3 s), guard_field_z v strike_late_low (reach at 4.2 s), guard_field v strike_high (reach at 4.7 s; the parent). Nineteen are the reader's, the best Guard script (reading 1) against its hardest Strike script, the first reach and the first hold among 4 clip games where one exists (sizes whose best script is guard_parked_centre show reaches only; 1v1, 1v2, 1v3, 2v3):

| Clip (`evidence/2026-12-02_ste_l29/main/videos/`) | Outcome |
|---|---|
| ratio_2v1_guard_field_z_v_strike_late_low_hold.gif, _reach.gif | hold at 120.0 s (game 3); reach at 4.3 s (game 0) |
| ratio_3v1_guard_mirror_z_v_strike_straight_hold.gif | hold (game 0); no reach among 4 games |
| ratio_4v1_..., ratio_5v1_guard_mirror_z_v_strike_straight_hold.gif | holds |
| ratio_2v2_guard_field_z_v_strike_late_low_hold.gif, _reach.gif | hold (game 1); reach at 27.2 s |
| ratio_3v2_guard_field_z_v_strike_late_low_hold.gif | hold (game 0); no reach among 4 games |
| ratio_4v2_guard_field_z_v_strike_straight_hold.gif, _reach.gif; ratio_5v2_..._hold.gif | holds; reach at 33.6 s |
| ratio_3v3_guard_mirror_z_v_strike_sacrifice_reach.gif | reach at 7.6 s; no hold among 4 games |
| ratio_4v3_guard_mark_edge_z_v_strike_straight_reach.gif, _hold.gif | reach at 3.0 s (game 0); hold (game 1) |
| ratio_5v3_guard_mark_edge_z_v_strike_straight_reach.gif | reach at 4.3 s; no hold among 4 games |
| ratio_1v1, 1v2, 1v3, 2v3 guard_parked_centre v strike_straight _reach.gif | reaches at 2.9 s (each) |

Embedded (best script at the three R69 sizes, hold and reach):

![2v1 guard_field_z v strike_late_low, hold (game 3)](evidence/2026-12-02_ste_l29/main/videos/ratio_2v1_guard_field_z_v_strike_late_low_hold.gif)

![2v1 guard_field_z v strike_late_low, reach (game 0)](evidence/2026-12-02_ste_l29/main/videos/ratio_2v1_guard_field_z_v_strike_late_low_reach.gif)

![3v2 guard_field_z v strike_late_low, hold (game 0)](evidence/2026-12-02_ste_l29/main/videos/ratio_3v2_guard_field_z_v_strike_late_low_hold.gif)

![4v3 guard_mark_edge_z v strike_straight, reach (game 0)](evidence/2026-12-02_ste_l29/main/videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_reach.gif)

![4v3 guard_mark_edge_z v strike_straight, hold (game 1)](evidence/2026-12-02_ste_l29/main/videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_hold.gif)

![the driver's clip: 3v2 guard_field_z v strike_high, game 0, reach](evidence/2026-12-02_ste_l29/main/videos/guard_field_z_v_strike_high.gif)

**Extra 2-D set and 3-D clips** (added by the lead, 2 Dec 2026). `scripts/ste_l29_clips.py` (commits `08540f2b`, `3d156d82`; one Sonnet QC) replayed the three batches that hold the picked games (r2v1, r3v2, r4v3: whole batches on CUDA, the run's device, since the noise is drawn per batch) and checked each batch and each picked game against the run: every check EQUAL (job `l29_clips_replay`, task L2.9, 671 s = 0.186 GPU-h measured from its `launches.jsonl`, asked 0.5). The extra 2-D set (25 GIFs with the height panel, pick rule as the spec, CPU) is in `runs/2026-12-02_ste_l29_clips/videos2d/` (RTX 5090 only); the 4v3 ones and the manifests are in the evidence folder (`clips2d_extra/`). The six 3-D games (`pick3d.json`: 2v1 and 3v2 guard_field_z v strike_late_low hold and reach; 4v3 guard_mark_edge_z v strike_straight hold, game 7, and reach, game 0) were drawn in Isaac Lab by `scripts/ste_clips3d_picks.py` (job `l29_clips3d`, 399 s = 0.111 GPU-h, asked 0.35; 6 games, 24 clips, 0 failed) into `runs/2026-12-02_ste_l29_clips3d/` (RTX 5090 only); the two 4v3 3-D GIFs and the manifest are in the evidence folder (`clips3d/`). Positions and yaw only; holds every 4th tick, speed in the caption.

![4v3 hold, guard_mark_edge_z v strike_straight, game 7 (3-D)](evidence/2026-12-02_ste_l29/clips3d/4v3_hold_guard_mark_edge_z_v_strike_straight_g7_3d.gif)

![4v3 reach, guard_mark_edge_z v strike_straight, game 0 (3-D)](evidence/2026-12-02_ste_l29/clips3d/4v3_reach_guard_mark_edge_z_v_strike_straight_g0_3d.gif)

## Deviations and notes

- The reader's header names the spec `RATIO_TEST_SPEC.md` (T114's), not `L2_9_SPEC.md`; the reader and the driver share that wording. `results.md` prints a "Shortlist for L0.12" from older wording and a pilot header "L0.11 pilot" with an L0.11 cap of 3.1 GPU-h in `pilot.md`; neither is used here.
- "T70's tag-off cells: Not compared: no [read] t70_reference" (spec: none for a noisy game).
- `results.json` meta commit (`56c42e7aaa00`) differs from `code.json`'s launch commit (`357f66d0a730`); see "What ran".
- The K1 job ran with `--no-clips` (`cmd.txt`); the pilot made no controls.
- The task line in `configs/ste_learning.toml` (3.1) was set before the pilot and still names the 2.7 ceiling; the jobs asked 2.8 and used 1.412.
- The `_z` script's hold at 2v1 depends on which `_z` script is "best" (three within 6 games); no multiplicity correction over 990 cells.
- The spec (Lead's review) expected 4v3 not defended in some readings with strike_straight hardest and a level-blocking gap. Observed: not defended in all three readings, as expected, but the hardest cell is strike_sacrifice for two of the three `_z` scripts (guard_field_z 0, guard_mirror_z 52) and strike_straight only for guard_mark_edge_z (128). Why strike_sacrifice gives 0 of 1,000 at 4v3 against 945 of 1,000 at 3v2 is not examined.
- A reaching-drone count above the number of reach games is normal (several Strike drones can reach in one game).

## Reviews

Two independent reviewers, 2 Dec 2026 (numbers/sources; completeness). Every finding was checked against the run files and the L2.10 and T114 records; none was rejected. Fixed: dated the phase GPU-h total (6.872 at the final edit); 4v3 strike_late_low denominator 475 of 566; ms per tick wording and batch sizes; the 7.8 % and 3.2 % per-size statement and the parents' 2v1 figure; T114's 4v3 cited as a percentage; row 6 and the 4v3 training-list entry labelled as tier 1 only for guard_mark_edge_z and strike_sacrifice; the L2.10 shift now names the CPU against RTX 5090 and start-set differences with K1's 31-game scale; the other ten T114 sizes added and the HANDOFF figures marked superseded; the spec's expectation of strike_straight as hardest noted as partly different; the 8 GiB memory stop rule stated (2.13 GiB, PASS); the 3-D tool wording; causal phrasing softened. No must_fix remained. The two cosmetic stale headings in `results.md` and the uncommitted state stay as noted.
