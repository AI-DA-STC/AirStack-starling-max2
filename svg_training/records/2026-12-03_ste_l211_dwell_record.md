Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy reading the noisy position estimate, safety filter on every pair, fitted PX4 response, exploratory; position noise on; the blocking game, tag off, with the Strike dwell rule `win_steps_in_zone` = N); scripted players; GPU (RTX 5090) for every job, CPU for the readers; the three 3-D clips are drawn in Isaac Lab for viewing only. Observed in the training simulator; not a flight result.

# 2026-12-03 ste_l211 strike-dwell sweep: record

**Reviews: two reviewers ran on 3 Dec 2026 (numbers and sources; completeness), each checked by a refuter; the confirmed findings are fixed (see "Reviews").** Written by the STE technical writer, 3 Dec 2026, from the run folders `runs/2026-12-02_ste_l211_pilot`, `_repro`, `_n40`, `_trip40`, `_check40`, `_check40_r76`, `runs/2026-12-03_ste_l211_n20`, `_check20`, `_n10`, `_check10`, `_compare`, `_clips` and `_clips3d` (all RTX 5090 only, not in git), the N = 1 arm `runs/2026-12-02_ste_l29_main` (T123, [L2.9 record](2026-12-02_ste_l29_ratio_noise_record.md)), the diagnosis scripts and logs of the session scratchpad, and the job ledger (`scripts/ste_job.py`, `ste/budget.py`). Spec `ste_learning/drafts/L2_11_SPEC.md` (written before any run; frozen 2 Dec 2026 at `0e4f42bc`, freeze notes, and "Amendment R76" at its end). Owner rulings R75 (the sweep) and R76 (the C-dwell amendment), `ste_learning/DISCUSSION_2026-11-19_20.md`. Ledger rows [T136 to T142](LEDGER.md). Copies of the small evidence (readers' tables, checks, pilot, replay files, picks, the three 3-D GIFs, the diagnosis files) are in `evidence/2026-12-03_ste_l211_dwell/`; nothing in the copies was changed, except that I added the three small trajectory files of the clip games, `clips/trajectories/`, the 40-line check `clips/dwell_save_check.py` with its output `clips/dwell_save_check.txt` (see "Clips"), the cap computation `caps/cap_check.py` with its output `caps/cap_check.txt`, and the last lines of the three full-suite logs, `suite/` (see "What ran").

## In plain words

1. **What was tested:** a "dwell" is the time a Strike drone must stay inside the zone before the Strike team wins; today's game has none (one tick). The sweep made it 0.5, 1.0 or 2.0 seconds (10, 20 or 40 ticks) and asked whether that lets a scripted Guard team defend against three Strike drones with four Guard drones (4v3). "Defended" means the Guard team stops the Strike team in about half the games or more: at least 531 of 1,000 games, so that the lower end of a 95 % interval is still 50 %.
2. **What happened:** it did not. At 4v3 the best of nine scripted Guard teams held 128 of 1,000 games at one tick and 136 of 1,000 at 2.0 s, against the 531 needed; the Strike team still won 864 of 1,000 against that Guard team. 3v3 and 5v3 are also far from 531 (43 to 61 and 136 to 154 of 1,000). No team size changed from defended to not defended, or the reverse, at any dwell. The dwell mostly helped where the Guard team was already close: 2v1 was already defended at one tick (worst case 603 of 1,000) and reached 1,000 of 1,000 at 2.0 s. One check failed against its frozen wording at all three dwells (7, 11 and 14 early finishes out of about 800,000 games each, 14 at 2.0 s). The cause was measured in the one game replayed (a rounding difference in the safety filter, not a fault in the dwell rule); the owner accepted the runs and changed the wording of that check (R76).
3. **Why it matters, and what the owner decides:** a dwell alone does not make 4v3 defendable with these scripts. The owner chooses between adopting a dwell of 10, 20 or 40 ticks as a game rule (it helps at 2v1 and changes nothing at 4v3), keeping the one-tick rule, or running the next idea of the sweep ruling (R75), a contested-strike test. Scripted players only, in the training simulator only, and neither side's scripts react to the dwell, so a trained team could change the answer. The cost was 3.429 GPU-hours logged by the job ledger (a diagnosis outside the ledger is estimated at about 0.6 more).

## Purpose and question

STE task L2.11, INFO: no gate and no pass mark on the result; the controls and the checks are gated. Owner ruling R75 (2 Dec 2026): test the strike dwell alone first, with the scripts. Spec "Question": with `[partner_rules] win_steps_in_zone` = N (a Strike drone must stay inside the zone circle N consecutive ticks; its count resets on leaving or on dropping out; the Strike team wins on the tick any live Strike drone reaches N), N = 10, 20, 40 (0.5, 1.0, 2.0 s; tick 0.05 s) beside N = 1 (today's game), how does L2.9's defended map change, and does a dwell make 4v3 defendable by the scripted Guard teams? Everything else is L2.9's: the blocking game with tag off and position noise on, L2.9's starts (seed 110000, so cells pair game by game), nine Guard and eight Strike scripts, 15 sizes (1 to 5 Guard drones against 1 to 3 Strike drones), 1,000 games a cell, 2,400 ticks (120 s), and L2.9's "defended" (reading 1: the Wilson 95 % lower bound of the best Guard script's worst hold over every Strike script is at least 50 %, i.e. 531 or more of 1,000; "not defended" = upper bound at most 469; between = "cannot tell"). Readings 2 and 3 (without the two late scripts; without the four vertical scripts) are printed beside it. All three N run, N = 40 first (spec, freeze note 5). The N = 1 arm is L2.9's main run T123, not played again; N1-REPRO shows the dwell build plays it bit for bit.

## What ran

All jobs on the RTX 5090 (NVIDIA GeForce RTX 5090, torch 2.7.0+cu128), through `scripts/ste_job.py`, one launch each (`launches.jsonl`), exit 0. Times +08:00 from `launches.jsonl`; wall = end minus start; "used" = wall / 3,600 (the ledger's `task_gpu_h`).

| Job (task) | Run folder | Gate file (`configs/ste_l2/`), sha256 | Commit (`code.json` / `replay3d.json`) | Start, end | Wall | GPU-h used of asked |
|---|---|---|---|---|---|---|
| T136 pilot (L2.11.1) | `runs/2026-12-02_ste_l211_pilot` | `dwell_pilot_gates.toml` `959220d21695b68dd226fbc08fa18ec47382ba2f8194cf46e1a52528a948fc2d` | `621713379ceb` (C0), empty diff | 2 Dec 22:22:53, 22:25:29 | 155.8 s | 0.043 of 0.2 |
| T137 N1-REPRO (L2.11.0) | `runs/2026-12-02_ste_l211_repro` | none (a replay of T123; `replay3d.json` pins T123's gates `5e06cce74acd...`) | `19d825fb6500` (C) | 2 Dec 22:36:28, 22:48:44 | 736.0 s | 0.204 of 0.5 |
| T138 N = 40 (L2.11.2) | `runs/2026-12-02_ste_l211_n40` | `dwell_n40_gates.toml` `a33850ce577bf5aae781c3ab335ebe1f81d52d3ae075b2ef7871e3451ca0015e` | `19d825fb6500` (full `19d825fb65007ab1cadc8d21114dab52a886e10f`), empty diff | 2 Dec 22:49:25, 23:45:46 | 3,381.3 s | 0.939 of 1.8 |
| T139 N = 20 (L2.11.3) | `runs/2026-12-03_ste_l211_n20` | `dwell_n20_gates.toml` `0e14c9c9e54a83744c1bc72c60abb62933458625a1aaf895fe669267aefce4f5` | `19d825fb6500`, empty diff | 3 Dec 00:39:02, 01:35:10 | 3,368.1 s | 0.936 of 1.8 |
| T140 N = 10 (L2.11.4) | `runs/2026-12-03_ste_l211_n10` | `dwell_n10_gates.toml` `bb2a0cbfe5057f35b223e49725d3a5a4b9b38006c352b34fd8332ba5a807585d` | `19d825fb6500`, empty diff | 3 Dec 01:40:30, 02:36:18 | 3,348.7 s | 0.930 of 1.8 |
| T142 clip replay (L2.11.5) | `runs/2026-12-03_ste_l211_clips` | none (replay) | `fd4fbede3f7b` | 3 Dec 02:45:39, 03:01:45 | 966.0 s | 0.268 of 0.8 |
| T142 3-D render (L2.11.5) | `runs/2026-12-03_ste_l211_clips3d` | none (render) | `fd4fbede3f7b` | 3 Dec 03:02:38, 03:09:06 | 387.8 s | 0.108 of 0.35 |

Each gate file's sha256 above equals the `gates.sha256` pinned in its run folder and the file in the working tree (recomputed with `sha256sum`); each run's `results.json` meta carries the same value, device `cuda`, `dirty` false, seed 110000, 1,000 games per cell, 72 cells per batch, up to 2,400 ticks. The N runs were launched with `--expect-gates-sha256` and `--cap-h 1.8` (`cmd.txt`). Commits: C0 `62171337` (the build merged into `development`; pilot), C `19d825fb` (the three projection tables filled from the pilot; every sweep job and N1-REPRO), R76 amendment `399ddce6` and its test `365cdf3d` (after the N = 40 run, before N = 20; the N = 20 and N = 10 jobs ran at C and the amendment is in the compare script that read them), clip pick fix `fd4fbede` (the clip replay and render ran at it). The build was reviewed by one workflow QC (five Sonnet lenses with refuters; one confirmed minor finding, table 3's grid missing from the `.md`, fixed in `62171337`). The full suite (CPU, `-n 8`): at C0 4,240 passed, 3 failed; at C 4,243 passed, 3 failed; after the R76 merge (`fd4fbede`) 4,248 passed, 2 failed (the last lines of `suite_c0.log`, `suite_c.log` and `suite_r76.log` are copied unchanged into `evidence/2026-12-03_ste_l211_dwell/suite/`; the counts are read from them, the suites were not rerun). The failing tests are named in those lines: `test_ste_l014` (the one-real-match test) and `test_ste_hg_imit_gates` (the block test) at all three commits, and `test_ste_l210` at C0 and C only. The lead's notes say the first two predate this work, that the `test_ste_hg_imit_gates` failure flags `245c15d3` record files and that `test_ste_l210` is load-flaky and passed alone at C0 and C; these notes are not in the copies and were not checked here.

CPU jobs (no GPU, no ledger hours; file times of the outputs, 2 Dec / 3 Dec): tripwire `runs/2026-12-02_ste_l211_trip40/dwell_trip.md` (22:58, during the N = 40 run); `ste_ratio_read.py` per run (`ratio_readings.md/.json`); checks `runs/2026-12-02_ste_l211_check40` (23:51), `_check40_r76` (00:39), `runs/2026-12-03_ste_l211_check20` (01:40), `_check10` (02:41); the final compare `runs/2026-12-03_ste_l211_compare` (02:41; ledger T141).

**Speed, memory and caps.** Pilot (N = 40 file, 15 sizes at 72 cells, 20 warm-up and 120 timed ticks, alone on the GPU; `pilot.md`): 37.4 ms per tick at 1v1 to 205.3 ms at 5v3; peak reserved 1.92 GiB at 5v3. Every rate is within 1.11 times L2.9's pilot (largest ratio 5v3, 205.3 against 185.5 ms = 1.107; the spec stops at 1.3); the memory stop (above 8 GiB at 5v3) did not fire. Each N run: 22 batches, 1,084 cells, 1,084,000 games (990 sweep cells, K1 2, reach fires 2, stand still 18, same seed 72), peak reserved 2.13 GiB (N = 40), 2.15 GiB (N = 20 and N = 10) (`results.json`, the largest `batches[].peak_reserved_bytes`), effective time 3,380.0 s (N = 40), 3,366.8 s (N = 20), 3,347.4 s (N = 10) against the 1.8 GPU-h cap (6,480 s); the driver's group-boundary projections never cut a group (`results.json` "cut": none, first projection 5,489.28 s against about 6,390 s of cap left in each run). N = 40's first group r4v3 took 445.9 s (72 cells, 2,400 ticks); the filled table rate for r4v3 is 0.218 s per tick (pilot 145.1 ms x 1.5, rounded up), 523.2 s for 2,400 ticks, so the measured 445.9 s (0.186 s per tick) is below the table rate.

**Computed cap per N run** (spec "Cap per N run": sum over batches of tick cap x filled table rate, x 1.1 + 600 s, rounded up to 0.1 h; recomputed for this record with the driver's own plan builder, `evidence/2026-12-03_ste_l211_dwell/caps/cap_check.py`, output `caps/cap_check.txt`, rates from each gate file's `[projection.seconds_per_batch_tick]`, the same table in the three files):

| Run | Sum of tick cap x rate (22 groups) | x 1.1 + 600 s | Computed cap | Rounded up (launched with `--gpu-h` = `--cap-h`) | Task line |
|---|---|---|---|---|---|
| N = 40 | 5,138.10 s | 6,251.9 s | 1.737 GPU-h | 1.8 | 1.8 |
| N = 20 | 5,138.10 s | 6,251.9 s | 1.737 GPU-h | 1.8 | 1.8 |
| N = 10 | 5,138.10 s | 6,251.9 s | 1.737 GPU-h | 1.8 | 1.8 |

The computed cap is not above the task line, so no stop-and-ask was needed. The cap is not taken from `pilot.md`'s projection table (headed "L0.11 cap of 0.2"). Neither stop fired: the rate stop (any size above 1.3 times L2.9's pilot; the largest ratio is 1.107) and the memory stop (above 8 GiB at 5v3; 1.92 GiB in the pilot, 2.15 GiB at most in a run); no group was cut.

## Controls and checks, per N

**Run controls** (each run's `controls.json`, `results.md`; identical in the three runs): all 11 PASS: `ctl_k1_2v1` 0 holds of 1,000 (band 0 to 5; T114 and L2.9: 0), `ctl_k1_3v2` 818 holds (band 766 to 870; T114 and L2.9: 818), `ctl_reach_fires_1v1` and `_5v3` 1,000 reaches of 1,000 (the dwell win fires), `ctl_stand_still_1v1` and `_5v3` 0 reaches in 9,000 games, `ctl_same_seed` (r3v2 played twice) 72,000 games equal, `tags_one_for_one`, `paired_starts` (15 start settings), `no_tags` (0 tags in 1,084,000 games), `no_nonfinite_actions`. **N1-REPRO** (T137, INFO: no gate file; its control, every batch EQUAL, is PASS; `repro/replay3d.json`): the merged build at C replayed T123's batches r2v1 (54,000 games), r3v2 (72,000), r4v3 (72,000), 198 cells and 198,000 games, every batch EQUAL (outcome, end tick, tags, Strike drones left, starts; closest approach within 1e-6 m), `all_equal` true, `complete` true, commit `19d825fb6500`: the build with the counter at N = 1 plays L2.9's games exactly.

**Checks of `scripts/ste_dwell_compare.py`** (`compare/dwell_readings.md`, "Checks"; the text in brackets is the reader's):

| Check | N = 10 | N = 20 | N = 40 |
|---|---|---|---|
| C-code (N1-REPRO's commit equals every run's `code.json`, no diff) | PASS (`19d825fb6500`) | PASS | PASS |
| C-pair (cells and starts equal to L2.9's) | PASS, 15 batches | PASS, 15 batches | PASS, 15 batches (tripwire on r4v3 alone, during the run: PASS) |
| C-mono (games held at N = 1 and won at N; 1 % of a cell allowed) | PASS, 0 violations in 990 cells; 2,669 games won at N = 1 held at N | PASS, 1 violation; 5,414 held at N | PASS, 2 violations; 8,387 held at N (tripwire r4v3: 0 in 72 cells, 627 held at N) |
| C-dwell, reach-fires games (win tick at N minus N = 1 tick at least N - 1) | PASS: 2,000 games, every delay at least 9, 100 % exactly 9 | PASS: 2,000 games, 100 % exactly 19 | PASS: 2,000 games, 100 % exactly 39 |
| C-dwell, sweep (every game won at both N has its N tick at least its N = 1 tick + N - 1) | 7 early of 799,836 games won at both; **frozen clause FAIL**, R76 clause PASS | 11 early of 797,091; frozen FAIL, R76 PASS | 14 early of 794,118; **frozen clause FAIL**, R76 clause PASS (none of the cells over 1 %) |
| H2 (parked scripts never defended; 15 sizes) | PASS, silent | PASS, silent | PASS, silent |

H2 (table 6): `guard_parked_centre` and `guard_parked_ring` hold 0 of 1,000 in every cell at every size and N (table 6 of `compare/dwell_readings.md`), so no N is flagged trivial.

### The N = 40 C-dwell FAIL against the frozen clause

The frozen clause (spec "Checks", C-dwell; the whole sweep clause, no allowance) read: every game won at both N = 1 and N has its win tick at least its N = 1 tick + N - 1. At N = 40 the first check (`check40_frozen_clause/dwell_readings.md`) gave **C-dwell FAIL: 14 games won at both with the N tick below the N = 1 tick + N - 1** (14 of 794,118 games), and by the spec's rule withheld every word and stopped the sequence ("A check failed or H2 fired: every word is withheld; the lead stops before the next launch"). The reach-fires part of C-dwell was exact (2,000 of 2,000 at 39 ticks). The 14 games (`diagnosis/early_games.txt`; N = 1 tick, N = 40 tick): 10 had an N = 40 tick later than the N = 1 tick but short of N - 1 by 1 to 8 ticks (for example game 17712 of r2v2, `guard_mark_edge` v `strike_flank`, ticks 638 and 674, 3 short); 4 had an N = 40 tick before the N = 1 tick, by 82 to 108 ticks (r4v3 games 57203, 1,040 and 940, and 57347, 1,636 and 1,554; r5v3 games 49244, 1,973 and 1,865, and 49526, 2,109 and 2,016). Nine of the 14 are in `_z` Guard cells (11 of the 16 "drifted" games counting C-mono's two). The two C-mono violations are r5v3 game 49614 (`guard_mirror_z` v `strike_flank`, held at N = 1, won at tick 1,898 at N = 40) and r5v2 game 57504 (`guard_mark_edge_z` v `strike_flank`, held, won at tick 2,016). Under the frozen clause the same sweep also fails at N = 20 and N = 10 (the reader keeps the frozen verdict as `original_clause` = FAIL in `check10`, `check20` and `check40_r76` `dwell_readings.json`).

**Diagnosis** (`diagnosis/`; scripts `find_early.py`, `diverge.py`, outputs `early_games.txt`, `stage1.log`, `stage2.log`; run on the GPU outside `ste_job`): the spec had already named one coupling between games of a batch, the safety filter's early stop (`filter_check_every` 8; `core/safety_filter.py:52-57`): it sweeps only the games not yet converged, gathered batch-wide, and equals the fixed loop "up to float rounding", so a game's float result depends on which batch-mates are still running, and at N > 1 batch-mates run longer. The test: replay game 17712 of T123's r2v2/b00 at N = 1 and at N = 40 in the same batch and find the first tick at which its drones' positions differ. With the early stop on (as in the runs): first difference at **tick 113**, largest position difference there **1.49e-08 m**, with 15,569 batch-mates whose game had ended in one run and not in the other (`stage1.log`); the N = 1 replay equals T123's record. With the early stop off (`filter_check_every` 0, 200 ticks): **no tick differs** (`stage2.log`: "first tick positions differ: None"). So the early finishes come from float-level drift that later grows into a different trajectory in a few games, not from a fault in the dwell rule, in the one game replayed (17712); the rest are consistent with it, not shown. Two Sonnet reviewers, each with a refuter, agreed. **The cause is measured on one game only** (17712); the other 13 early games and the 2 C-mono games were not replayed.

**Ruling R76** (owner, 3 Dec 2026, "Accept and continue", the answer to the lead's question; DISCUSSION R76; spec "Amendment R76"): (a) the N = 40 C-dwell FAIL stays in the record against the frozen clause, with its cause, and N = 40's readings may be reported; (b) for N = 20, N = 10 and the final compare the sweep clause becomes: per cell, at most 1 % of the games won at both N may be early (as C-mono), counted and reported (`DWELL_SWEEP_SHARE` in `scripts/ste_dwell_compare.py`; the frozen verdict kept as `original_clause`); the reach-fires clause is unchanged and exact; (c) game-by-game paired comparisons (C-mono, table 3's converted counts, the clip pick "held at N = 20 and won at N = 1") carry the float-level drift: a clip is called a dwell save only after its replay shows the dwell at work; (d) the runs stay at commit C. The N = 40 run was not played again.

**Amended verdicts.** With the R76 clause the N = 40 check (`check40_r76/dwell_readings.md`) reads C-dwell PASS: 14 early of 794,118, none of the cells over 1 %, reach fires exact; the frozen-clause check reads FAIL and stays in the record (`check40_frozen_clause/`). At N = 20 (11 early) and N = 10 (7 early) the same R76 clause reads PASS. Every other check is PASS and H2 is silent, so the readings of all three N are reported (below), under that label: **all N = 40 words are reported under the owner's R76 acceptance of a frozen-clause FAIL.** The table 1 counts come from the run's own games; 14 early games out of 794,118 are the drifted games, and the 4v3 cell counts are listed in full above.

## Results

All from `compare/dwell_readings.md` and `.json` (tables numbered as the spec's "Reading"). Hold = games held of 1,000 by the best Guard script's worst cell (reading 1), script and hardest Strike script in brackets (guard_ and strike_ dropped); the Wilson 95 % interval is in the compare table. N = 1 is T123.

### Table 1: best Guard script's worst-cell hold per size and N

| Size | N = 1 | N = 10 | N = 20 | N = 40 | Word at every N |
|---|---|---|---|---|---|
| 1v1 | 0 (parked_centre v straight) | 0 | 0 | 0 | not defended |
| 2v1 | 603 (field_z v late_low) | 797 (mirror_z v late_low) | 997 (field_z v flank) | 1000 (mirror_z v straight) | defended |
| 3v1 | 1000 (mirror_z v straight) | 1000 | 1000 | 1000 | defended |
| 4v1 | 1000 (mirror_z v straight) | 1000 | 1000 | 1000 | defended |
| 5v1 | 1000 (mirror_z v straight) | 1000 | 1000 | 1000 | defended |
| 1v2 | 0 (parked_centre v straight) | 0 | 0 | 0 | not defended |
| 2v2 | 260 (field_z v late_low) | 261 | 261 | 261 | not defended |
| 3v2 | 693 (field_z v late_low) | 696 (field_z v late_low) | 697 (field_z v late_low) | 705 (field_z v straight) | defended |
| 4v2 | 851 (field_z v straight) | 851 | 851 | 851 | defended |
| 5v2 | 889 (field_z v straight) | 889 | 889 | 889 | defended |
| 1v3 | 0 (parked_centre v straight) | 0 | 0 | 0 | not defended |
| 2v3 | 0 (parked_centre v straight) | 0 | 0 | 0 | not defended |
| 3v3 | 43 (mirror_z v sacrifice) | 45 | 49 | 61 | not defended |
| **4v3** | **128 (mark_edge_z v straight)** | **129** | **132** | **136** | **not defended** |
| 5v3 | 136 (mark_edge_z v straight) | 139 | 145 | 154 | not defended |

Cells with a changing script show it; where the cell shows only a number the script and hardest Strike script are those of the cell to its left. Readings 2 and 3 give the same word as reading 1 in all 60 rows. The Wilson intervals: 2v1 603 is 0.572 to 0.633, 797 is 0.771 to 0.821, 997 is 0.991 to 0.999; 4v3 128 is 0.109 to 0.150, 136 is 0.116 to 0.159 (upper bound at most 0.159, far below 0.469); 5v3 154 is 0.133 to 0.178. Rows with one hold equal at all N (3v1 to 5v1, 4v2, 5v2, the parked rows) have the same script at every N.

**Defended map** (table 2; `compare/figures/defended_map.png`). The 5 by 3 grid is the same at N = 1, 10, 20 and 40 (rows x = Strike drones, columns n = Guard drones; D defended, - not defended): x = 1: - D D D D; x = 2: - - D D D; x = 3: - - - - -. At every N the smallest defended number of Guard drones n is **2** for one Strike drone (x = 1), **3** for x = 2 and **none up to 5** for x = 3, identical to L2.9 (T123) at N = 1; "Sizes whose word changes from N = 1: none" at N = 10, 20 and 40. 2v1 is defended at every N (the dwell raises its worst hold from 603 to 1,000); 2v2 stays at 261 of 1,000 (L2.9: 260), not defended.

### The 4v3 detail (table 3)

Worst hold over the eight Strike scripts, per Guard script, games held of 1,000 (hardest Strike script in brackets):

| Guard script | N = 1 | N = 10 | N = 20 | N = 40 |
|---|---|---|---|---|
| guard_parked_centre, guard_parked_ring, guard_mark_edge, guard_mark_inside, guard_mirror, guard_field (the six level scripts) | 0 (straight) | 0 | 0 | 0 |
| guard_mirror_z | 52 (sacrifice) | 57 | 67 | 103 |
| **guard_mark_edge_z** | **128 (straight)** | **129** | **132** | **136** |
| guard_field_z | 0 (sacrifice) | 0 | 0 | 0 |

The best script, `guard_mark_edge_z`, at every N against `strike_straight` (its hardest cell): 872, 871, 868, 864 Strike wins of 1,000; games won at N = 1 and held at N 1, 4, 8 (N = 10, 20, 40), the reverse 0 (these paired counts carry the float-level drift of R76 (c): some of them may be drift, not dwell). The 9 by 8 cell tables, N = 1 first (games held of 1,000; both are in `compare/dwell_readings.md`, table 3; the N = 1 table is also in the [L2.9 record](2026-12-02_ste_l29_ratio_noise_record.md), "Hold counts"):

N = 1 (T123):

| Guard \ Strike | straight | flank | high | low | sacrifice | converge | late_low | late_high |
|---|---|---|---|---|---|---|---|---|
| guard_parked_centre | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | 0 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_field | 0 | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | 170 | 414 | 280 | 266 | 52 | 864 | 277 | 284 |
| guard_mark_edge_z | 128 | 516 | 288 | 280 | 510 | 885 | 273 | 290 |
| guard_field_z | 394 | 809 | 434 | 434 | 0 | 940 | 435 | 442 |

N = 40:

| Guard \ Strike | straight | flank | high | low | sacrifice | converge | late_low | late_high |
|---|---|---|---|---|---|---|---|---|
| guard_parked_centre | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | 0 | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_field | 0 | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | 186 | 475 | 296 | 292 | 103 | 900 | 300 | 308 |
| guard_mark_edge_z | 136 | 593 | 314 | 309 | 605 | 907 | 300 | 314 |
| guard_field_z | 395 | 809 | 442 | 441 | 0 | 940 | 441 | 451 |

Against `strike_straight` the best script gains 8 games of 1,000 from a 2.0 s dwell (128 to 136); `strike_sacrifice` stays at 0 of 1,000 for `guard_field_z` at every N.

### Table 4: reach times at 4v3 (s; tick 0.05 s; `compare/figures/win_time_cdf_4v3.png`)

| N | Hardest cell wins (of 1,000) | median | p10 to p90 | Pooled wins (of 72,000) | median | p10 to p90 | Delay v N = 1 (ticks), median, p10, p90 | N = 1 wins clipped by the clock |
|---|---|---|---|---|---|---|---|---|
| 1 | 872 | 3.5 | 2.9 to 23.6 | 62,280 | 4.2 | 3.4 to 19.9 | 0, 0, 0 | 0 |
| 10 | 871 | 4.0 | 3.4 to 24.1 | 62,187 | 4.7 | 3.8 to 20.4 | 9, 9, 9 | 4 |
| 20 | 868 | 4.5 | 3.9 to 24.6 | 62,020 | 5.2 | 4.3 to 21.1 | 19, 19, 19 | 8 |
| 40 | 864 | 5.6 | 4.9 to 26.5 | 61,653 | 6.2 | 5.4 to 22.5 | 39, 39, 39 | 10 |

The hardest cell is `guard_mark_edge_z` v `strike_straight`; "pooled" is all 72 cells of 4v3 (nine Guard scripts, eight Strike scripts, 1,000 games each); the delay is the N tick minus the N = 1 tick among games won at both (62,187, 62,020 and 61,653 games; the median, p10 and p90 are all exactly N - 1); the clipped column counts N = 1 wins whose first entry came after tick 2,400 - N + 1 (they cannot win at N). The Strike team wins 62,280 of 72,000 pooled 4v3 games at N = 1 (86.5 %) and 61,653 at N = 40 (85.6 %): the dwell delays the typical win by N - 1 ticks (0.45 s, 0.95 s, 1.95 s) and turns about 0.9 percentage points of pooled wins into holds.

Table 5 (passes and filter) is not copied into this record; it is in `compare/dwell_readings.md`, and its reaching-drone counts and closest-approach labels are not like-for-like across N (games run longer at N > 1). Table 6 (H2) is the H2 paragraph under "Controls and checks". Per-size readings per run are in each run's `ratio_readings.md` (`n10/`, `n20/`, `n40/`).

## The answer, in the spec's wording

**"A dwell alone does not make 4v3 defendable with these scripts."** 4v3 is "not defended" at every N including N = 40 (best script `guard_mark_edge_z`, worst hold 136 of 1,000, Wilson 0.116 to 0.159, against the 531 needed), with every run control PASS, N1-REPRO EQUAL, C-code and C-pair PASS, C-mono within its 1 % allowance (0, 1 and 2 violations at N = 10, 20 and 40: 3 in 2,970 cells over the three runs), C-dwell PASS under the R76 clause (not under the frozen clause, at any N), and H2 silent; by nesting (which holds up to the float drift: 3 violations in 2,970 cells over the three runs) no smaller N would defend it, and the N = 10 and N = 20 runs agree (129 and 132). No N* exists. No size changes its word from N = 1 at any N. The dwell has its largest effect at 2v1 (worst hold 603, 797, 997, 1,000), a size that is defended at one tick already, and small effects of 0 to 18 games per size elsewhere (3v3 43 to 61, 5v3 136 to 154, 3v2 693 to 705). All the changes are towards more holds, and 3v3 and 5v3 are far from the 531 needed.

## Clips

Pick rule (spec builder item 4, fixed before any run), at 4v3 in the N = 20 run (the lab's 1.0 s), the best script's hardest cell `guard_mark_edge_z` v `strike_straight` (132 of 1,000 held): (a) the lowest-index game held at N = 20 and won at N = 1 (called "win stopped by the dwell" below, after the check); (b) the lowest-index win at N = 20; (c) game (a) replayed from T123 (N = 1). The replay (`runs/2026-12-03_ste_l211_clips`, `scripts/ste_l211_clips.py` at `fd4fbede3f7b`) replayed r4v3/b00 of the N = 20 run (72 cells, 72,000 games) and of T123 and checked each batch and each picked game against the run: every check EQUAL (`clips/replay3d.json`: `all_equal` true, `complete` true).

| Pick | Game | Run | Outcome | End tick |
|---|---|---|---|---|
| (a) win stopped by the dwell | 199 (global index 56,199) | N = 20 | hold | 2,400 (120.0 s) |
| (b) win at N = 20 | 0 (global 56,000) | N = 20 | reach | 78 (3.9 s; 79 rows) |
| (c) game (a) at N = 1 | 199 (global 56,199) | T123 | reach | 115 (5.75 s; 116 rows) |

**Game 9 was skipped.** The rule as frozen picked the lowest-index game held at N = 20 and won at N = 1, which was game 9 of this cell (won at N = 1 on tick 2,382). A win at tick 2,382 plus the 19 ticks the N = 20 rule adds passes the 2,400-tick clock, so game 9 is held at N = 20 only because the clock ran out, not because the Guard team did anything the dwell changed. The fix `fd4fbede` makes (a) skip such games (commit message and test `test_a_clock_clipped_save_is_not_a_dwell_save`; the lead's call under R76 (c)); game 199 is then the first. The frozen spec text is not edited.

**Check of game 199** (the file names keep "dwell_save" from the first draft; R76 (c): "a clip is called a dwell save only after its replay shows the dwell at work"; `clips/dwell_save_check.py`, `clips/dwell_save_check.txt`, from the trajectories in `clips/trajectories/`; I wrote the check from the replayed positions for this record, it is not an output of the job). Caveat first (R76 (c)), and this is one game: the two games are paired across N and carry the float-level drift of the early-stop filter, which the replay shows none of before tick 116; the later N = 20 play is a different game from N = 1 and is not compared tick by tick. The N = 20 hold and the N = 1 reach have **identical positions and alive flags for every tick from 0 to 115** (largest absolute difference 0.0); that is nearly automatic, because the N = 1 game ends at tick 115. At tick 115 Strike drone 1 of the three (the first Strike drone) enters the zone circle (horizontal distance at most 1.6 m from the zone centre): at N = 1 that is the win (tick 115). At N = 20 it stays inside **6 consecutive ticks (ticks 115 to 120) and then leaves**; the other two Strike drones are never inside; so no Strike drone reaches 20 consecutive ticks in the whole 2,400-tick game (the longest run is 6, the total time inside 6 ticks), and the game ends as a hold at the clock. What the check shows: the dwell rule stopped a win at tick 115. Why the Strike drone then left is not shown, and the check does not say the Guard team caused it.

Files: `evidence/2026-12-03_ste_l211_dwell/clips3d/` holds the three 3-D GIFs, `clips3d_picks.json` (captions, stems, speeds, files written) and the pick and replay files are in `clips/`. The render (`runs/2026-12-03_ste_l211_clips3d`, `ste_clips3d_picks.py` at `fd4fbede3f7b`, Isaac Lab, drawing only: no physics runs, drones drawn level, tagged drones disappear) made 3 games, 12 clips, 6 real-time MP4s, 0 failed (`job.log`); each game has a top and a 3-D view as MP4, GIF and real-time MP4 in the run folder (RTX 5090 only; not copied: the MP4s). Embedded:

![4v3 hold, game 199 at N = 20 (win stopped by the dwell at tick 115), guard_mark_edge_z v strike_straight (3-D, 2x real time)](evidence/2026-12-03_ste_l211_dwell/clips3d/4v3_hold_guard_mark_edge_z_v_strike_straight_g199_3d.gif)

![4v3 reach, game 199 at N = 1, guard_mark_edge_z v strike_straight (3-D, 0.5x real time)](evidence/2026-12-03_ste_l211_dwell/clips3d/4v3_reach_guard_mark_edge_z_v_strike_straight_g199_3d.gif)

![4v3 reach, game 0 at N = 20, guard_mark_edge_z v strike_straight (3-D, 0.5x real time)](evidence/2026-12-03_ste_l211_dwell/clips3d/4v3_reach_guard_mark_edge_z_v_strike_straight_g0_3d.gif)

Figures: `evidence/2026-12-03_ste_l211_dwell/compare/figures/defended_map.png` and `win_time_cdf_4v3.png`.

**The other clips** (2-D top-down with a height panel, made by the jobs, in each run's `videos/`; **not copied into the evidence folder**). The driver's own three `[clips]` GIFs (spec "Files"; the noisy dwell game at r4v3, game 0, chosen before the run) are in each of the three N runs: `guard_mark_edge_z_v_strike_straight.gif` (hold at 120.0 s in the N = 40 run), `guard_field_z_v_strike_sacrifice.gif` (reach at 25.1 s) and `guard_field_v_strike_straight.gif` (reach at 10.4 s), as listed in `results.json` "clips" and `job.log` of the N = 40 run. Then the reader's clips (per size, the best Guard script against its hardest Strike script, `ratio_<size>_<guard>_v_<strike>_<outcome>.gif`): 20 in `runs/2026-12-02_ste_l211_n40/videos/` (23 GIFs there in all), 18 in `runs/2026-12-03_ste_l211_n20/videos/` and 18 in `runs/2026-12-03_ste_l211_n10/videos/` (21 GIFs in each). The counts are file counts of those folders on 3 Dec 2026; I did not view the clips for this record.

## GPU-hours (booked to `[budget_l211]`)

Section `[budget_l211]` of `configs/ste_learning.toml` (phase `L211`, cap 7.1 GPU-h, lead's cap, no owner limit, R71; task lines L2.11.0 0.5, .1 0.2, .2 .3 .4 1.8 each, .5 1.0). Used through `ste_job`, per task (`ste/budget.py` `task_gpu_h`): L2.11.0 0.204, L2.11.1 0.043, L2.11.2 0.939, L2.11.3 0.936, L2.11.4 0.930, L2.11.5 0.376 (replay 0.268 + render 0.108); **sum 3.429 GPU-h** (`phase_gpu_h('L211')` = 3.4288), against the spec's expectation of about 3.7. Outside `ste_job`: the diagnosis of the C-dwell FAIL, **about 0.6 GPU-h** wall-clock (the lead's estimate; the logged stages are 129 s + 129 s with the early stop on and 74 s + 74 s with it off = 406 s = 0.113 GPU-h, the rest being an attempt cut by a 1,500 s timeout with `filter_check_every` 0 that left no log). Total: **3.54 GPU-h** if only logged hours are counted (3.429 + 0.113), **about 4.0** with the lead's estimate of the diagnosis (3.429 + 0.6); the ledger figure is 3.429; the line is 7.1. The jobs asked 7.25 in all (0.2 + 0.5 + 3 x 1.8 + 0.8 + 0.35), the two clip jobs asking 1.15 against their task line of 1.0 (approval of the 1.15 asked against the 1.0 line: not found, see "Deviations and notes"); used hours are what the ledger books. Each N run used 52 % of its 1.8 cap.

## Deviations and notes

- **R76 amendment to C-dwell.** The frozen sweep clause had no allowance for the filter's early-stop drift (the spec named the coupling and gave C-mono an allowance but not C-dwell: the lead's slip, R76 row). N = 40's FAIL against the frozen clause is the result of record for that check; N = 20, N = 10 and the final compare use the R76 clause (per cell at most 1 % early). A `check40_r76` re-read of the N = 40 files with the amended clause is in the evidence. The N = 20 launch is logged at 00:39:02 on 3 Dec and `check40_r76`'s output at 00:39:09; the owner's answer came before both: the ruling was committed at 00:38:53 (`399ddce6`; the R76 row first said "about 00:40" and was corrected).
- **Clip pick fix `fd4fbede`** (see "Clips"): the frozen rule (a) would have picked game 9, a clock-clipped game; the fix is the lead's, under R76 (c), before the clip replay; the spec text is not edited.
- **Full-suite counts** come from the copied log tails in `suite/`; the suites were not rerun for this record. The two failures predate this work: the build's QC review (3 Dec 2026, `test` lens) ran both tests on `development` at `6ae3f1f8`, without the L2.11 branch, and both failed there (2 failed, 19 passed).
- **Builder used the built-in advisor tool.** R70's session rules (1 Dec 2026) say the advisor is an Opus agent briefed with full context, not the built-in advisor tool; the builder of this task's code used the built-in tool. Noted; the build's results were also checked by the workflow QC and the full suite.
- **Diagnosis GPU time outside `ste_job`** (the scratchpad scripts `diverge.py`, `find_early.py`; no ledger row, no hours booked in the section; about 0.6 GPU-h by the lead's estimate, 0.113 GPU-h logged).
- **Wording of `results.md`.** Every run's `results.md` prints "L0.11" run notes and a "Shortlist for L0.12" from older wording, and `pilot.md` is headed "L0.11 pilot" with an L0.11 cap of 0.2; none is used. `replay3d.json` of N1-REPRO says "STE L2.9 3-D picks" (the tool is L2.9's `ste_l29_clips.py`, run with `--only replay`).
- **Clip jobs asked 1.15 GPU-h against a task line of 1.0** (L2.11.5; 0.8 + 0.35 asked, 0.376 used): I found no approval of the 1.15 in the files I read; the hours used are inside the line.
- **Diagnosis hours**: the total (3.54 to about 4.0 GPU-h) depends on an estimate that has no file; the logged stages are the 406 s in "GPU-hours".
- The compare's reading-2 and reading-3 words equal reading 1 in every row, so the record gives one word.
- N = 1 is T123 at its own commit (`results.json` meta `56c42e7aaa00`, launch commit `357f66d0a730`, see the L2.9 record), not replayed at C except through N1-REPRO's three batches.
- `ste_job.py status` prints budget lines for `budget_l1_l2` and `budget_ls` only; the L2.11 figures above are from `ste/budget.py` directly (I did not look for why the status does not list `budget_l211`).

## Limits

- **The cause of the C-dwell FAIL is measured on one game** (17712 of r2v2/b00): drift from the filter's early stop first shows at tick 113 at 1.49e-08 m and is absent with the early stop off for 200 ticks; the other 13 early games and the 2 C-mono games were not replayed. The R76 allowance rests on the share (at most 1 % of a cell) and on this one case.
- **The float-level drift contaminates game-by-game comparisons**: C-mono, table 3's "won at N = 1 held at N" counts, table 4's delay and the clip picks pair games across N and carry the drift (R76 (c)); cell and size counts (table 1) do not pair games and are affected only through the games' own outcomes.
- **Scripted players only; neither team's scripts are dwell-aware**, so the direction of the bias is unknown (spec "Limits"): the Strike scripts steer for the zone centre and stay there and none waits, dodges out and back or uses a decoy (this favours the Guard team); the Guard scripts hold edge or ring stations and none tries to push a Strike drone already inside back out, which is how a dwell is defended (this favours the Strike team). The record claims no net direction. A trained team could change the answer.
- **Tier 1 only**: the fast engine, an unfitted vertical response (the four height-attacking Strike scripts are labelled `z_up_info`), exploratory position noise (one sigma), one seed and one start set per size, no multiplicity correction over 4 x 990 cells; no tier 2 check of the dwell.
- **The clock clips dwells**: a Strike drone entering in the last N - 1 ticks cannot win; table 4 counts 4, 8 and 10 such N = 1 wins at 4v3 (pooled), a small effect towards the Guard team.
- Dropping out never happens in this game (tag off): the reset-on-drop-out rule is covered by the engine's unit tests only.
- Table 5's passes and filter-busy counts are not like-for-like across N (longer games), and the reaching-drone counts mix games that end at different ticks.
- The N = 40 words rest on the owner's R76 acceptance of a frozen-clause FAIL.
- The 3-D clips draw positions and yaw only (drones level), in Isaac Lab for viewing, not a tier 2 physics result; the check of game 199 covers one game, and the label "dwell save" in the copied run files (`clips3d_picks.json`, `pick3d.json`, the trajectory JSON) is the jobs' own and was left unchanged.
- **The 2-D clips are not in the evidence folder** (the driver's three per run and 20, 18 and 18 reader clips, see "Clips"); they sit in the run folders, which are RTX 5090 only and not in git.

## Reviews

Two reviewers ran on 3 Dec 2026: one checked the numbers and sources against the run files, one checked completeness, each from the files and not from the lead's conclusion; each finding was checked by a refuter. None was refuted. Fixed in this record (each finding verified against the files first):

- peak reserved memory: 2.13 GiB is N = 40 only; N = 20 and N = 10 are 2.15 GiB (recomputed from `results.json`).
- the cause of the early finishes is stated as measured in the one game replayed, in the plain words, the diagnosis and the three frozen-clause failures (7, 11, 14).
- game 199: the check shows the dwell rule stopped a win at tick 115, not why the Strike drone left; drift caveat first; "dwell save" renamed in the table, caption and alt-text here and in the T142 row.
- "In plain words" rewritten (dwell explained, the 531 of 1,000 mark, the owner's options, the cost).
- computed cap per N (1.737, rounded up to 1.8), the r4v3 table rate against 445.9 s, and the two stops, in "What ran" (script and output in `caps/`).
- the clips the jobs made (driver's three, reader's 2-D) are listed; not copied, said in Limits.
- results: the N = 1 9 by 8 table added, the 5 by 3 grid per N, tables 5 and 6 labelled, the drift caveat on the converted and reverse counts.
- GPU-hours: range 3.54 to about 4.0 with the ledger 3.429; the 1.15 asked against 1.0 listed as not found.
- T137 set to INFO (controls PASS) in the ledger and here; T141 tagged.
- the answer: C-mono "within its 1 % allowance" and nesting "up to the float drift"; all changes towards more holds; 3v3 and 5v3 far from 531.
- full-suite counts: log tails copied to `suite/`; the two failures shown to predate this work by the QC review's run on `6ae3f1f8`.

Declined: renaming "dwell save" inside the copied run files (`clips3d_picks.json`, `pick3d.json`, trajectory JSON), because the copies stay as the jobs wrote them (header); the Limits line says so.
