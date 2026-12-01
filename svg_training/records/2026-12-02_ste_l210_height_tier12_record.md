Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, position noise on; the blocking game, tag off) and tier 2 (Isaac Lab 2.3.2 rigid-body Starling in PhysX, PX4 1.14 cascade copy, SIM-ONLY yaw gains, nominal state error EXPLORATORY); scripted players; tier 1 on the CPU, tier 2 on the RTX 5090. Observed in the training simulator; not a flight result.

# 2026-12-02 ste_l210 record

**Not yet reviewed.** Written by the STE technical writer from the run folders `runs/2026-12-02_ste_l210_tier1`, `_smoke`, `_t2_2v1`, `_t2_3v2`, `_t2_4v3` and `_read` (RTX 5090 only, not in git) and the job ledger (`scripts/ste_job.py status`). Spec `ste_learning/drafts/L2_10_SPEC.md` (written before any run; frozen by the lead's review 2 Dec 2026, section "Lead's review"). Plan `ste_learning/drafts/HG_TASK_PLAN.md` "L2.10"; owner rulings R70 (point 4) and R71 (the cap of 1.6 GPU-h and the machine), `ste_learning/DISCUSSION_2026-11-19_20.md`. Copies of the small text evidence and the six 2-D clips are in `records/evidence/2026-12-02_ste_l210/` (absolute paths and the host name are stripped from the copies; nothing else is changed).

## Purpose

STE task L2.10, INFO, no pass mark on the result; the controls are gated. R70 point 4: before L2.9, does tier 1 with position noise predict tier 2 for the height-matching Guard scripts? Per cell, the same 1,000 starts are played on both simulators and the hold counts are compared with L2.6's words (spec "Reading"). Owner flag (FIXED by the plan): any size where the `_z` Guard's tier 2 hold minus its tier 1 hold is -0.10 or lower against strike_high or strike_low, on the main arm or the `_true` arm, goes to the owner before L2.9 launches.

## What ran

- **Cells** (spec "Cells and starts"): sizes 2v1, 3v2 and 4v3; per size two Guard scripts, the height-matching `_z` script (guard_mirror_z at 2v1, guard_field_z at 3v2 and 4v3) and its parent (guard_mirror, guard_field); five Strike scripts (strike_straight, strike_high, strike_low, strike_late_low, strike_late_high). 10 cells per size, 30 cells, 1,000 games each (up to 2,400 ticks of 0.05 s, 120 s). Game seed 110000. A **hold** = the 120 s clock ends first; a **reach** = a live Strike drone inside the zone circle. Tag off.
- **Starts**: per size one draw of 1,000 starts, tiled over the size's cells, drawn by tier 1 on the CPU; tier 2 loads tier 1's starts (`starts.npz`; every control `starts_*` PASS). The `starts.npz` sha256 (first 12 characters, `starts.sha256`): 2v1 `bacc3155c072`, 3v2 `5d387515416d`, 4v3 `689dacd84f41`. These starts are a new draw, not T114's (spec).
- **Tier 1 arms**: the main file `configs/ste_l2/blocking_1p15_noise.toml` (the commander reads the position estimate; the file the L2.9 plan uses) and the `_true` arm `blocking_1p15_noise_true.toml` (the commander reads the true state, as tier 2's does), same starts. Readings 1 to 5 use the main arm; the `_true` arm is shown beside, INFO.
- **Tier 2**: one Isaac process per size (one world per process); per size 11 cells x 1,000 games = 11,000 games at once, i.e. the 10 cells plus one repeat cell (the `_z` Guard against strike_straight again; each copy draws its own state error). Three batches per size: reach fires (200 ticks), stand still (600 ticks), main (2,400 ticks). Game built from the main file with the estimate error reset to off, `starling.backend = "physics"` and `params/starling_physics_v1_nominal.toml` (spec "Game and parameter files"; `condition_*` PASS).
- **Reader**: `scripts/ste_l210_read.py`, CPU, reads the tier 1 run and the three tier 2 runs, refuses unless every control PASS; writes `results.md`, `results.json`, the 2-D clips and `pick3d.json`.

## Commit, config and time

| | Tier 1 CPU job (T115) | Isaac smoke, 4v3 (T116) | Tier 2 2v1 (T117) | Tier 2 3v2 (T118) | Tier 2 4v3 (T119) | CPU read (T120) |
|---|---|---|---|---|---|---|
| Run folder | `runs/2026-12-02_ste_l210_tier1` | `_smoke` | `_t2_2v1` | `_t2_3v2` | `_t2_4v3` | `_read` |
| Gate file | `configs/ste_l2/l210_tier1_gates.toml`, sha256 `3024cc98c7fa5b5aee5fee8e04ea33a4f98b9ed0d4f4004b50c729ec7f49b585` | `configs/ste_l2/l210_tier2_gates.toml`, sha256 `47b8da604944d8caac1dff1f73be6aedfd5b8054675831c7312957fef4a9cca4` (all four tier 2 folders, `settings.sha256`) | same | same | same | settings sha256 as tier 2 (`results.json`) |
| Commit (`code.json`) | `04bad94c618b`, empty diff | `04bad94c618b`, empty diff | same | same | same | not recorded (no `code.json`) |
| Device | CPU | CUDA, RTX 5090 | CUDA, RTX 5090 | CUDA, RTX 5090 | CUDA, RTX 5090 | CPU |
| Started, ended (+08:00, 2 Dec; `launches.jsonl`) | 03:23:37, 03:57:44, exit 0 | 03:58:37, 03:59:19, exit 0 | 03:59:38, 04:03:32, exit 0 | 04:03:38, 04:08:16, exit 0 | 04:08:24, 04:15:26, exit 0 | ended about 04:16:43 (file times; start not recorded), `read.log`: "owner flags 0" |
| Wall time | 2,047 s (`results.md`: effective 2,046 s of a 2.0 h cap) | 42 s | 233 s | 278 s | 422 s | not recorded |
| GPU-h asked a job (`ste_job.py status`) | 0.0 | 0.1 | 0.24 | 0.32 | 0.52 | none (CPU, no job row) |

`code.json`: `04bad94c618beffbac413ca4e9078344c6eddc8f` in every run folder with a `code.json`; the working tree's `git log -1` is `04bad94c`. The tier 1 gate file's pinned hash (`gates.sha256`) and the tier 2 gate file's hash (`settings.sha256`) equal the files in the working tree (`sha256sum`). Order as the spec's: tier 1 first , then the smoke, then the three tier 2 sizes one after another, then the reader. Tier 2 jobs ran with `--rates-from` the passed smoke (spec, lead's review).

## Controls

Every control PASS; the reader wrote its words (it would have withheld them otherwise).

**Tier 1** (`controls.json`, `results.md`): 14 of 14 PASS.

| Control | Result |
|---|---|
| ctl_reach_fires_2v1, _3v2, _4v3 | PASS: 1,000 reaches in 1,000 games each |
| ctl_stand_still_2v1, _3v2, _4v3 | PASS: 0 reaches in 2,000 games each |
| ctl_k1_2v1 (noiseless game, guard_mirror v strike_high) | PASS: 0 holds in 1,000 games, band 0-5 |
| ctl_k1_3v2 (guard_field v strike_straight) | PASS: 819 holds in 1,000 games, band 766-870 (T114: 818) |
| ctl_k1_4v3 (guard_field v strike_straight) | PASS: 618 holds in 1,000 games, band 585-713 (T114: 649) |
| ctl_same_seed | PASS: 10,000 games equal (2v1 main batch played twice) |
| tags_one_for_one, no_nonfinite_actions | PASS; 0 non-finite actions |
| paired_starts | PASS: 3 start settings, one set of starts each |
| no_tags | PASS: 0 tags in 82,000 games |

K1 is the known-answer check that the noiseless blocking game still gives counts inside the bands around T114's counts on the new starts (the starts are a new 1,000-game draw, so the counts differ from T114's) (bands PROPOSED in the spec, T114's count +- 3 SD of the difference; 0-5 at 2v1).

**Tier 2** (`controls.json`, `results.md` of each run), per size, all PASS: `tier1_run_ok` (tier-1 run complete, every control PASS, gate file `3024cc98c7fa`, one start set); `condition_<size>` (tier 2 differs from the blocking file only in backend and physics parameter file; the parameter file flies its position error); `starts_*` (1 start set over 11 cells, three batches each); `reach_fires_<size>` 11,000 of 11,000 reaches; `stand_still_<size>` 0 reaches in 11,000 games; `tier2_<size>` ran the physics drone (`physics/isaaclab-2.3.2`), 0 non-finite wrench or setpoint, 0 non-finite actions, 0 tags, 0 upset games (INFO); `z_lift` (below). C-1a (Isaac Lab against its torch twin, 20 ticks, limit 0.02 m), largest gap per batch:

| Size | reach batch | stand batch | main batch |
|---|---|---|---|
| 2v1 | 0.01484 m | 0.01459 m | 0.01459 m |
| 3v2 | 0.01506 m | 0.01474 m | 0.01474 m |
| 4v3 | 0.01587 m | 0.01607 m | 0.01607 m |

**z_lift** (the height rule reached each tier; reader, `results.md`; median over games of the live Guard drones' mean height at tick 40, 2.0 s): PASS on both tiers at all three sizes. `_z` v strike_high at least 1.40 m: tier 1 1.607 m at all three sizes, tier 2 1.598 m (2v1, 3v2) and 1.600 m (4v3). `_z` v strike_low at most 1.00 m: tier 1 0.755 m (2v1), 0.756 m (3v2, 4v3); tier 2 0.736 m, 0.736 m, 0.737 m. Parents within 1.20 +- 0.05 m: tier 1 1.198 to 1.200 m; tier 2 1.178 to 1.220 m (4v3: 1.178 and 1.220).

**Smoke** (T116, 4v3 only, 100 ticks of each batch, 11,000 games at once): all PASS: C-1a 0.01587 / 0.01607 / 0.01607 m; `reach_fires_4v3` 11,000 of 11,000; `stand_still_4v3` 0 of 11,000; non-finite 0; memory guard (device-wide plus 0.5 GB at most 10.5 GB, gated in the smoke only): 4.13 GiB after each batch, PASS. The smoke ran the main batch for 100 ticks only, so its cell counts are not results (6,015 of 11,000 main games unfinished at 100 ticks).

## Speed and memory (tier 2, RTX 5090, 11,000 games at once)

Seconds per tick, run of record (`results.md` "Batches"); the smoke's 4v3 rates in brackets:

| Size | reach batch (100 ticks) | stand batch (600 ticks) | main batch (2,400 ticks) | torch peak reserved | device-wide after a batch | peak RSS |
|---|---|---|---|---|---|---|
| 2v1 | 0.0583 s/tick (5.8 s) | 0.0681 (40.8 s) | 0.0721 (173.0 s) | 0.18 GiB | 3.76 GiB | 3,875 to 3,953 MB |
| 3v2 | 0.0632 (6.3 s) | 0.0775 (46.5 s) | 0.0875 (210.0 s) | 0.30 GiB | 3.94 to 3.95 GiB | 4,188 to 4,306 MB |
| 4v3 | 0.0879 (8.8 s) | 0.0859 (51.6 s) | 0.1435 (344.5 s) [smoke 0.0936] | 0.42 GiB | 4.13 to 4.14 GiB | 4,346 to 4,479 MB |

(The "ticks" column of the reach batch reads 100; the job log says "up to 200 ticks".) The spec's laptop-rate PROPOSED estimates were 0.13, 0.19 and 0.32 s/tick for the main batches; the 5090's measured rates are about 0.55 to 0.45 of them. Tier 1 on the CPU (`job.log`, 10 cells x 1,000 games at once): m2v1 136.2 s (176,223 game-steps/s), m3v2 235.8 s (101,790), m4v3 472.8 s (50,762); the `_true` arm 133.4, 231.9 and 445.2 s; the same-seed repeat 126.3 s; K1 3v2 82.8 s and 4v3 112.1 s.

## Readings (INFO)

Hold = Guard team wins of 1,000 games, Wilson 95 % in `results.md`. "Gap" = tier 2 hold fraction minus tier 1 hold fraction (main arm). Words are L2.6's (spec reading 1): "predicts" = the intervals overlap and the gap is at most 0.10; "inside 0.10" = the intervals do not overlap but the gap is at most 0.10; "differs > 0.10" = the gap is above 0.10. Source of every number below: `records/evidence/2026-12-02_ste_l210/read/results.md` (the reader), the tier 2 `results.md` files and the tier 1 `results.md`.

### Reading 4: owner flag

**None.** The reader (`results.md`, "Owner flag"): "No flag: no _z Guard falls 0.10 or more below tier 1 against strike_high or strike_low." The tier 2 minus tier 1 gaps of the `_z` Guards against strike_high and strike_low are all positive on the main arm (+0.047 to +0.188; 2v1 +0.093 and +0.188, 3v2 +0.112 and +0.108, 4v3 +0.053 and +0.047) and on the `_true` arm (calculated from the tier 1 `_true` and tier 2 counts: +0.030 to +0.189).

### Readings 1 and 2: tier 1 against tier 2, per cell (the `_z` Guard)

| Size | Strike | tier 1 (main) | tier 1 `_true` | tier 2 | gap | reading 1 (main) | reading 1 (`_true`) | same outcome |
|---|---|---|---|---|---|---|---|---|
| 2v1 | strike_straight | 1000 | 1000 | 1000 | +0.000 | predicts | predicts | 1.000 |
| 2v1 | strike_high | 907 | 929 | 1000 | +0.093 | inside 0.10 | inside 0.10 | 0.907 |
| 2v1 | strike_low | 812 | 811 | 1000 | +0.188 | differs > 0.10 | differs > 0.10 | 0.812 |
| 2v1 | strike_late_low | 620 | 603 | 997 | +0.377 | differs > 0.10 | differs > 0.10 | 0.623 |
| 2v1 | strike_late_high | 768 | 766 | 1000 | +0.232 | differs > 0.10 | differs > 0.10 | 0.768 |
| 3v2 | strike_straight | 697 | 698 | 689 | -0.008 | predicts | predicts | 0.958 |
| 3v2 | strike_high | 722 | 743 | 834 | +0.112 | differs > 0.10 | inside 0.10 | 0.858 |
| 3v2 | strike_low | 712 | 741 | 820 | +0.108 | differs > 0.10 | inside 0.10 | 0.860 |
| 3v2 | strike_late_low | 704 | 742 | 821 | +0.117 | differs > 0.10 | inside 0.10 | 0.845 |
| 3v2 | strike_late_high | 719 | 765 | 845 | +0.126 | differs > 0.10 | inside 0.10 | 0.844 |
| 4v3 | strike_straight | 377 | 381 | 365 | -0.012 | predicts | predicts | 0.960 |
| 4v3 | strike_high | 391 | 408 | 444 | +0.053 | predicts | predicts | 0.939 |
| 4v3 | strike_low | 395 | 412 | 442 | +0.047 | predicts | predicts | 0.933 |
| 4v3 | strike_late_low | 394 | 415 | 429 | +0.035 | predicts | predicts | 0.943 |
| 4v3 | strike_late_high | 409 | 421 | 441 | +0.032 | predicts | predicts | 0.936 |

The five parent cells per size: 2v1 guard_mirror v strike_straight 7 (tier 1), 6 (`_true`), 4 (tier 2) of 1,000; its other four cells 0, 0, 0. 3v2 guard_field and 4v3 guard_field: 0 of 1,000 in all five cells on every arm (tier 1, `_true`, tier 2). Every parent cell reads "predicts" (gap -0.003 or 0.000; same outcome 0.989 to 1.000). Reading 2 (per size, reader): 2v1 and 3v2 "the fast engine does not predict tier 2 in this rule set (a gap larger than T13's 0.10)"; 4v3 "the fast engine predicts tier 2 in every scripted cell of this rule set". Counts of cells over 0.10: 2v1 3 of 10, 3v2 4 of 10, 4v3 0 of 10 on the main arm; on the `_true` arm 3, 0 and 0. 30 cells, no multiplicity correction.

### Reading 3: does height matching help on both tiers? (parent -> `_z` hold)

| Size | Strike | tier 1 | tier 2 | across tiers |
|---|---|---|---|---|
| 2v1 | strike_straight | 7 -> 1000 | 4 -> 1000 | raises on both |
| 2v1 | strike_high | 0 -> 907 | 0 -> 1000 | raises on both |
| 2v1 | strike_low | 0 -> 812 | 0 -> 1000 | raises on both |
| 2v1 | strike_late_low | 0 -> 620 | 0 -> 997 | raises on both |
| 2v1 | strike_late_high | 0 -> 768 | 0 -> 1000 | raises on both |
| 3v2 | strike_straight | 0 -> 697 | 0 -> 689 | raises on both |
| 3v2 | strike_high | 0 -> 722 | 0 -> 834 | raises on both |
| 3v2 | strike_low | 0 -> 712 | 0 -> 820 | raises on both |
| 3v2 | strike_late_low | 0 -> 704 | 0 -> 821 | raises on both |
| 3v2 | strike_late_high | 0 -> 719 | 0 -> 845 | raises on both |
| 4v3 | strike_straight | 0 -> 377 | 0 -> 365 | raises on both |
| 4v3 | strike_high | 0 -> 391 | 0 -> 444 | raises on both |
| 4v3 | strike_low | 0 -> 395 | 0 -> 442 | raises on both |
| 4v3 | strike_late_low | 0 -> 394 | 0 -> 429 | raises on both |
| 4v3 | strike_late_high | 0 -> 409 | 0 -> 441 | raises on both |

The reader's cross word is "both tiers agree on the rule's effect" in 15 of 15 rows, on the main arm and the `_true` arm.

### Reading 5: maximin and "defended" (T114's rule: Wilson lower bound of the best Guard script's worst hold at least 50 %)

| Size | tier 1 (main) | tier 1 `_true` | tier 2 |
|---|---|---|---|
| 2v1 | guard_mirror_z, worst 620 v strike_late_low: defended | 603 v strike_late_low: defended | 997 v strike_late_low: defended |
| 3v2 | guard_field_z, worst 697 v strike_straight: defended | 698 v strike_straight: defended | 689 v strike_straight: defended |
| 4v3 | guard_field_z, worst 377 v strike_straight: **not defended** | 381: not defended | 365: not defended |

So tier 2 does not change the word at any of the three sizes. At 4v3 the best `_z` hold is 365 to 444 of 1,000 on tier 2 (`_z` cells; interval of the worst cell 0.336 to 0.395, below 0.50).

### Also INFO

- Closest 3-D approach in every tier 2 cell: 0.985 to 1.056 m (tier 2 `results.md`, "closest 3-D min"; the filter's bubble is 1.10 m). The median height difference at the closest approach (`pass_dz`, last column of the reader's tables) of the parent cells against the four vertical Strike scripts is +0.69 to +0.76 m (against the high scripts) and -0.76 to -0.86 m (against the low scripts) on both tiers; for the `_z` cells it is within 0.02 m against strike_straight, strike_high and strike_low on both tiers; against the late scripts it is up to 0.23 m on tier 1 and, on tier 2, -0.253 m at 4v3 strike_late_low (the late scripts' timing, not examined further).
- Tier 2 game length (`results.md`, "length median"): the `_z` cells' median is 120 s at 2v1 and 3v2 and 19.7 to 33.3 s at 4v3; the parent cells' median is 4.05 to 10.05 s.
- Tier 2's `_z` hold at 2v1 is 1,000 of 1,000 in four of five cells (997 in strike_late_low), 3 reaches in all.

## The repeat cell on tier 2 (copy noise, INFO)

The `_z` Guard against strike_straight played again in the same world (each copy draws its own state error): 2v1 1,000 and 1,000 holds; 3v2 689 and 682; 4v3 365 and 377 (tier 2 `results.md`, repeat cells). Differences of 0, 7 and 12 games in 1,000; the Wilson intervals overlap (3v2 0.660-0.717 and 0.652-0.710; 4v3 0.336-0.395 and 0.347-0.407). So the noise between two tier 2 copies of one cell is about 0.01, an order of magnitude below the gaps of 0.09 to 0.38 above (2v1, 3v2). The files also print "39 games end otherwise" (3v2) and "24" (4v3) for the pair; the files do not define the phrase further.

## Main finding (INFO)

1. **Position noise kills level blocking.** With about 1 cm of position noise the parent Guard scripts hold 0 to 0.7 % at every size on both tiers: 2v1 guard_mirror v strike_straight 7 of 1,000 on tier 1 and 4 on tier 2, every other parent cell 0 of 1,000 on every arm. T114's noiseless 2v1, 3v2 and 4v3 results (100 %, 81.8 %, 64.9 % in the noiseless blocking game) rest on drones at exactly equal heights, as the later finding in the L2.7 record said. K1 puts the noiseless game's counts inside the bands around T114's counts on these new starts (0, 819, 618 holds; T114: 818 at 3v2, 649 at 4v3, so 4v3 is 31 lower, inside band 585-713).
2. **The `_z` scripts defend 2v1 and 3v2 on both tiers; 4v3 is not defended on either.** Worst `_z` hold: 2v1 620 (tier 1) and 997 (tier 2); 3v2 697 and 689; 4v3 377 and 365, with every control PASS. At 4v3 no `_z` cell on tier 2 reaches 500 of 1,000 (365 to 444).
3. **Tier 2 holds at or above tier 1, so, for the `_z` Guard against the vertical Strike scripts on these starts, tier 1 reads lower.** For `_z` against strike_high, strike_low and the late scripts the gap is +0.03 to +0.38 (smallest +0.032, 4v3 strike_late_high; largest +0.377, 2v1 strike_late_low); against strike_straight it is 0.000, -0.008 and -0.012. So there are 7 cells at 2v1 and 3v2 where tier 2's `_z` hold exceeds tier 1's by more than 0.10 (3 at 2v1, 4 at 3v2) and none at 4v3. The word of reading 2 for 2v1 and 3v2 follows from these cells.
4. **The difference is in tier 2's favour, with a cause not tested.** The `_true` arm (commander reads the true state, as in tier 2) moves tier 1's `_z` counts by at most 46 games (3v2 strike_late_high 719 -> 765) and does not close the gap at 2v1 strike_late_low (603 against tier 2's 997). Other differences between the simulators (spec "What it cannot show"): tier 1 carries a 0.148 s lumped delay and tier 2 none; the noise enters at different places; tier 2's vertical response. Which of these matters is likely but not tested here.
5. **The height rule acts on both tiers** (z_lift PASS): at tick 40 the parent Guards stay at about 1.20 m and the `_z` Guards climb to about 1.60 m against strike_high and descend to about 0.74 m against strike_low.

## Clips

The six 2-D clips (top view with the height panel, one held and one reached game per size, from tier 2's counted games, picked by the spec's rule, `read/results.md` "Clips (pick rule)" and `read/pick3d.json`; each 75 kB to 1.3 MB) are in `records/evidence/2026-12-02_ste_l210/clips/`:

![2v1 guard_mirror_z v strike_late_low, hold, game 0](evidence/2026-12-02_ste_l210/clips/2v1_hold_guard_mirror_z_v_strike_late_low_g0.gif)

![2v1 guard_mirror v strike_high, reach, game 0](evidence/2026-12-02_ste_l210/clips/2v1_reach_guard_mirror_v_strike_high_g0.gif)

![3v2 guard_field_z v strike_straight, hold, game 0](evidence/2026-12-02_ste_l210/clips/3v2_hold_guard_field_z_v_strike_straight_g0.gif)

![3v2 guard_field_z v strike_straight, reach, game 3](evidence/2026-12-02_ste_l210/clips/3v2_reach_guard_field_z_v_strike_straight_g3.gif)

![4v3 guard_field_z v strike_straight, hold, game 1](evidence/2026-12-02_ste_l210/clips/4v3_hold_guard_field_z_v_strike_straight_g1.gif)

![4v3 guard_field_z v strike_straight, reach, game 0](evidence/2026-12-02_ste_l210/clips/4v3_reach_guard_field_z_v_strike_straight_g0.gif)

The picked games are tier 2's counted games (the first kept games, one cell per size): the 2v1 reach is a parent game (guard_mirror), so it shows the parent's failure, not the `_z` Guard's. Likely because no kept `_z` game at 2v1 was a reach and the pick rule then falls to the parent cells; this was not checked in the kept games. The picks are by the pre-set rule, not chosen after the results, and a single game does not stand for its cell.

**3-D clips** (added by the lead, 2 Dec 2026): the six picked games (`read/pick3d.json`) drawn in Isaac Lab by `scripts/ste_clips3d_picks.py` (commit `56c42e7a`; job `l210_clips3d`, task L2.10, asked 0.43 GPU-h, 485 s = 0.135 GPU-h measured from its `launches.jsonl`; exit 0, 6 games, 24 clips, 0 failed). Top view and 3-D view, MP4 and GIF each, holds every 4th tick (speed in the caption), positions and yaw only (tier 2's tilt not drawn), in `runs/2026-12-02_ste_l210_read/clips3d/` (RTX 5090 only). Two GIFs and the manifest are in the evidence folder (`clips3d/`): `4v3_hold_guard_field_z_v_strike_straight_g1_3d.gif` and `2v1_hold_guard_mirror_z_v_strike_late_low_g0_3d.gif`.

## What it supports, and what it does not

- **Supports (INFO)**: with scripted players in the blocking game (tag off) with position noise, the height-matching Guard scripts hold at 2v1 and 3v2 against all five Strike scripts on both simulators (worst `_z` hold: 2v1 620 on tier 1 and 997 on tier 2; 3v2 697 and 689, of 1,000) and do not at 4v3 on either (365 to 377 worst); the parent scripts hold almost nothing on both; tier 2 holds at or above tier 1 for the `_z` scripts against strike_high, strike_low and the late scripts of the five Strike scripts at 2v1, 3v2 and 4v3 on these starts (INFO; the cause of the difference is not tested), and against strike_straight tier 2 is 0.008 and 0.012 lower at 3v2 and 4v3 (697 v 689, 377 v 365); no owner flag.
- **Not**: flight (neither simulator is the AirStack simulator or a real drone); the real vertical response (neither tier is fitted to vertical flight logs); the same noise on both tiers (tier 1 reads an estimate with a 0.148 s delay; tier 2 puts position, velocity and attitude error inside the cascade, with the commander reading the true state); observation noise (scripts see exact positions); adaptive or trained attackers; other sizes (L2.9), arenas or speeds; one start set per size, one seed, 1,000 games a cell (shifts under about 40 to 60 games are not seen); paired games read with unpaired intervals; 30 cells, no multiplicity correction; why tier 2 holds more (not tested); whether the late scripts' gap at 2v1 (+0.377) would persist on other starts. Tier 2 is another drone model, not a correction of tier 1.

## GPU-hours

Task L2.10: **0.406 GPU-h** in all with the 3-D clip job (0.135, above); before it, **0.271 GPU-h** measured as the wall time of the four GPU jobs from `launches.jsonl` (smoke 42 s, 2v1 233 s, 3v2 278 s, 4v3 422 s; sum 975 s = 0.271 h); the job ledger asked 0.1 + 0.24 + 0.32 + 0.52 = 1.18 GPU-h against the cap of 1.6 (FIXED, R71); the spec's expected 1.0. The tier 1 job and the reader ran on the CPU (0). The budget line `budget_l1_l2` went from 5.054 to 5.325 of 13.0 GPU-h across L2.10's jobs (lead's reading, matches 0.271); `ste_job.py status` at writing reads 5.384 of 13.0 after other jobs (it was 5.358 at first writing). The 3-D render is not yet counted.

## Deviations

- Tier 2 ran on the RTX 5090 (R71), not the laptop of the spec; its measured rates are below the laptop estimates (spec's lead review).
- `tier1_run_ok` is a refusal before Isaac, and the memory guard is gated in the smoke only and INFO in the runs of record (lead's review, spec): in the runs of record `memory_*` rows read INFO.
- The tier 2 noise check is position-only (a `state_error_pos*` key above 0 counts as noise-on), as the lead's review records; everything the spec refuses is still refused.
- The tier 1 results file also prints a "Shortlist for L0.12" (m2v1, m4v3, m3v2) from the older sweep driver wording; it is outside this record's INFO reading and not used.
- The `read` job has no `code.json`; its commit is not recorded in a file.

## Reviews

None yet. The spec had one Sonnet review of the build (7 findings, fixed) and a verifier (spec, "Lead's review").
