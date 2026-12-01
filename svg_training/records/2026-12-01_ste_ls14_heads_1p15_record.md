Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory), on the GPU of the RTX 5090 workstation (the exports and the read on the CPU). Observed in the training simulator; not a flight result.

# 2026-12-01 LS1.4 at the 1.15 m tag: route 3 heads against route 2 heads (record)

**Reviewed** (two reviewers, 1 Dec 2026: numbers reproduced (both words recomputed); completeness: sound to act on after the fixes folded in). Written by the STE technical writer from the run folders (`runs/2026-12-01_ste_ls14_*`, 5090 only, not in git), the read (`runs/2026-12-01_ste_ls14_read_1p15/`, copied to `records/evidence/2026-12-01_ste_ls14_heads_1p15/`), the plan `ste_learning/drafts/LS14_1P15_PLAN.md` (sections 5 to 7, "Gate files of record") and rulings R40, R46, R57, R58, R64 and R66 in `ste_learning/DISCUSSION_2026-11-19_20.md`. Task LS1.4 (head training at 1.15 m, route 3 against route 2, two training pairs per arm). Preparation: `records/2026-12-01_ste_ls14_prep_1p15_record.md` (T105 to T107). Pipeline check, not for flight.

## Purpose

LS1.4 trains the heads (the team-level choice among the skills, on both teams) twice per arm and compares two arms at the 1.15 m tag. Route 2: the heads choose among the scripts, which fly the chosen skill. Route 3: the same heads on the distilled skill networks (LS1.1 and LS1.2, T101 and T102), which fly the chosen skill. A training pair is one seed on both sides of one arm; pair s1 is route 2 seed 1 against route 3 variant `base`, pair s2 route 2 seed 2 against route 3 variant `base_s2`. The question asked of the read: does route 3's score drop below route 2's by more than the owner's margins (R64, option B: `margin_pooled` 0.03 for the Guard team, `margin_cell` 0.02 for the Strike run 0 cell). The distilled networks, not the scripts, are what the AirStack copy would carry, so this is the check that the copy can carry training.

## Gate files and sha256 pinned at each launch

Every job below launched with `--expect-gates-sha256` and its folder's `gates.sha256` holds the same value (read from `cmd.txt` and `gates.sha256` of each of the 12 training folders). The three files are those of commit `0ec1282c` (prep record, "Gate files of record"):

| File | sha256 | Jobs |
|---|---|---|
| `configs/ste_ls1/skills_seed1_gates_1p15.toml` (route 2, seed 1) | `2a59bb759d9074148f2ea924a373114ea6e9c3efbdbf4d66650006c448884d32` | `run0_r2_s1`, `r2_s1_guard`, `r2_s1_strike` |
| `configs/ste_ls1/skills_seed2_gates_1p15.toml` (route 2, seed 2) | `3a9d4b8a0101721ca08a1e01f109b33887b4ac5e75008f952f3654900dfa90aa` | `run0_r2_s2`, `r2_s2_guard`, `r2_s2_strike` |
| `configs/ste_ls1/heads_gates_1p15.toml` (route 3, both seeds) | `84756670b83999ead23508a577e6fde7dc9f528fc3a3225db37eebe3670c2759` | the six route 3 jobs and the four exports (`gates_sha256` of each `interface.toml`) |

Code: each training folder's `code.json` names commit `cdce91fd3b93ac925246c10d87d1efa66be2c484` with no changes (empty diff, sha256 `e3b0c442…`). Each export's `interface.toml` names the same commit. Route 2's pilot job (T106) is the pilot of both route 2 seeds (read.json `pilots`).

## Order and pairing of the jobs, and why

Times are the `launches.jsonl` launch and end events of each folder (+08:00, 1 Dec 2026). Jobs launched side by side share the 32 GB card.

| Step | Jobs | Launched | Why |
|---|---|---|---|
| 1 | route 2 run 0 seed 1 + route 2 Guard seed 1 | 11:54:07 and 11:55:07 | route 2 pairs fit the card (pilot peaks 18.07 GiB Strike and 8.52 GiB Guard, T106) |
| 2 | route 2 run 0 seed 2 + route 2 Guard seed 2 | 12:15:03 and 12:15:04 | as step 1 |
| 3 | route 3 run 0 seed 1, then route 3 run 0 seed 2, each alone | 12:35:36; 12:53:30 | route 3's Strike-side jobs peak at 21.62 GiB reserved at 16,384 games (T107), so two cannot share the card; run 0 is a Strike-side job (R66) |
| 4 | route 2 Strike seed 1 + route 3 Guard seed 1 | both 13:10:46 | route 2's Strike-side job runs beside a Guard job (R66); route 3's Guard peak is 8.28 GiB (T107); a Strike seed launches after its run 0 PASS (all four run 0 passed) |
| 5 | route 2 Strike seed 2 + route 3 Guard seed 2 | both 13:36:51 | as step 4 |
| 6 | route 3 Strike seed 1, then route 3 Strike seed 2, each alone | 14:02:47; 14:24:11 | route 3's Strike-side jobs alone (R66) |
| 7 | the read (CPU) | `read.md` and `read.json` file times 14:45:29 | `scripts/ste_ls1_read.py` on `read.toml`; file times only, no launch event recorded in the read folder |
| 8 | the four LS1.4-X exports (CPU) | 14:45:41 | after all route 3 runs; `reload_checks.txt` file time 14:46:00, after the exports |

The steps differ from plan section 5's table, which paired the two route 3 Guard jobs together and the two route 2 Strike jobs together. After the pilots the lead fixed the pairing by R66: route 3's Strike-side jobs alone, route 2's Strike-side jobs beside a Guard job. The pairs across arms in steps 4 and 5 are therefore the observed pairing, not an arm-matched one. The 3-D clip jobs (`post-clips3d`, 0.1 GPU-h asked each) ran after each of the eight Guard and Strike runs and so overlapped the next launch in some steps (for example the clip job of `r2_s1_guard`, 12:14:16 to 12:15:07, against step 2).

## Asks and the cap

Each of the 12 training jobs launched with `--gpu-h 0.9` and `--cap-h 0.9` (`cmd.txt` of each folder), the lead's announced route 2 ask of plan section 5 (was 0.6 at 1.6 m, R46) and the same for route 3; run 0 and its Strike run ask the same (plan section 5). The cap of LS1.4 is 6.5 GPU-h (owner R66: "allow 6.5 hours"; was 5.5, R57); route 3's Strike-side jobs run alone, the projection re-checked after the first route 3 job, above 6.5 the lead stops and asks. The prep record's lead projection was about 5.6 GPU-h; the ledger figure after this work is in "GPU-hours" below.

## The jobs

All 12 training jobs and all four exports ended with exit 0 and every control PASS. Run 0 = the learner positive control (Strike against `guard_parked_ring`, mark 0.916, R58: a plumbing check that the learner improves on the untrained team, not a strong learner control). Controls: 10 in each run 0, 14 in each Guard and Strike run (`controls.json`). Training in every job: 88 updates, 553,648,128 of 550,000,000 game-steps, 16,384 games (`results.json`, `learner_control.json`). "Rate" is the median game-steps/s of the run (`results.json` `game_steps_per_s_median`; run 0 rates not tabled).

| Job (folder `2026-12-01_ste_ls14_…`) | Start to end | Wall (s) | Exit | Controls | Result line |
|---|---|---|---|---|---|
| `run0_r2_s1` | 11:54:07 to 12:13:41 | 1,174 | 0 | 10 PASS | run 0 **PASS**: reads at updates 10 to 88: 966, 966, 971, 977, 982, 990, 991, 993, 993 of 1,000 (mark 0.916) |
| `run0_r2_s2` | 12:15:03 to 12:34:52 | 1,188 | 0 | 10 PASS | run 0 **PASS**: 963, 966, 969, 980, 983, 992, 993, 994, 993 |
| `run0_r3_s1` | 12:35:36 to 12:52:57 | 1,040 | 0 | 10 PASS | run 0 **PASS**: 966, 966, 985, 983, 988, 993, 994, 994, 993 |
| `run0_r3_s2` | 12:53:30 to 13:10:35 | 1,025 | 0 | 10 PASS | run 0 **PASS**: 962, 966, 973, 980, 982, 992, 994, 994, 993 |
| `r2_s1_guard` | 11:55:07 to 12:14:16 | 1,149 | 0 | 14 PASS | Guard 662/1,000 v best script (`guard_field` v `strike_straight`) 645/1,000, untrained 101: driver word "weak (learned, not clearly above the script)"; rate 498,594 |
| `r2_s2_guard` | 12:15:04 to 12:34:30 | 1,167 | 0 | 14 PASS | Guard 679 v 645, same word; rate 499,062 |
| `r3_s1_guard` | 13:10:46 to 13:34:29 | 1,423 | 0 | 14 PASS | Guard 665 v 645, same word; rate 407,910 |
| `r3_s2_guard` | 13:36:51 to 14:00:28 | 1,417 | 0 | 14 PASS | Guard 671 v 645, same word; rate 408,593 |
| `r2_s1_strike` | 13:10:46 to 13:36:15 | 1,529 | 0 | 14 PASS | Strike 365/1,000 v `guard_field` best script 355/1,000 (untrained 355): "INCONCLUSIVE: the exploiter did not learn (trained not above untrained)"; rate 399,590 |
| `r2_s2_strike` | 13:36:51 to 14:02:25 | 1,534 | 0 | 14 PASS | Strike 365 v 355, same word; rate 397,215 |
| `r3_s1_strike` | 14:02:47 to 14:23:47 | 1,260 | 0 | 14 PASS | Strike 366 v 355, same word; rate 499,881 |
| `r3_s2_strike` | 14:24:11 to 14:45:08 | 1,257 | 0 | 14 PASS | Strike 365 v 355, same word; rate 500,826 |

Training seeds (read.md): pair s1 Strike run 0 140203, Guard 140202; pair s2 run 0 140213, Guard 140212 (the Strike runs 140201 and 140211, `results.json`). The Guard finals' Wilson 95 % intervals are about 0.058 wide, so about 0.03 either side of the count (for example route 3 seed 1: 0.635 to 0.694); the gain over the best script is "real (intervals disjoint)": False in all four Guard runs and all four Strike runs (`results.json` `side_result.gain.real`).

No job was aborted and no control failed (STANDARDS records ABORTED and FAIL; none occurred in the 12 training jobs, the 4 exports or the read). The driver's per-run word INCONCLUSIVE on the four Strike runs of record is not the read's INCONCLUSIVE (the third-pair word of `ste_ls1_read.py`): the read gave NO DROP BEYOND THE MARGIN on both teams, so no third pair per arm is needed.

## The read (INFO; `scripts/ste_ls1_read.py`)

The reader script is cited by path (last commit touching it `65f1fa94`, unmodified in the working tree at writing); the evidence folder `records/evidence/2026-12-01_ste_ls14_heads_1p15/` holds `read.toml` and the read's outputs (`read.md`, `read.json`, `reload_checks.txt`), not the script. Quoted from `read.md` (label INFO; manifest `read.toml`, sha256 `fc14486020ca28c3a4b5fed7204350c7d952d2d71200efd0a5209da3fd174358`, `read.json`; margins from `heads_gates_1p15.toml` `[reading]`: `margin_pooled` 0.03, `margin_cell` 0.02, `last_reads` 3, `strike_read` run0). Draft until two independent reviewers have checked it (R22).

| Team | Word | Margin | Route 2 mean | Route 3 mean | No drop needs route 3 mean at least | each pair at least | Below when mean under |
|---|---|---|---|---|---|---|---|
| Strike (run 0 cell, last 3 reads) | **NO DROP BEYOND THE MARGIN** | 0.02 | 0.9928 | 0.9937 | 0.9728 | 0.9723 | 0.9528 |
| Guard (pooled row of the final batch) | **NO DROP BEYOND THE MARGIN** | 0.03 | 0.7395 | 0.7368 | 0.7095 | 0.7040 | 0.6795 |

| Pair | Team | Route 2 score | Route 2 lowest read | Route 3 score | Route 3 lowest read |
|---|---|---|---|---|---|
| s1 | Strike | 0.9923 (2977/3000) | 0.9910 | 0.9937 (2981/3000) | 0.9930 |
| s2 | Strike | 0.9933 (149/150, as printed) | 0.9930 | 0.9937 (2981/3000) | 0.9930 |
| s1 | Guard | 0.7340 (367/500, as printed) | 0.6289 | 0.7357 (2207/3000) | 0.6289 |
| s2 | Guard | 0.7450 (149/200, as printed) | 0.6289 | 0.7378 (4427/6000) | 0.6289 |

The fractions marked "as printed" (149/150, 367/500, 149/200) are the reader's exact fractions in lowest terms, not game counts (149/150 = 2980/3000). The Guard lowest reads are the lowest of the last three curve reads (INFO, 256 games each), the same 0.6289 in all four cells; the next section says why.

Paired INFO lines (read.md):

- Guard pair s1, route 3 minus route 2, paired start by start: +0.0017 [-0.0038, +0.0072], not distinguishable. Cells with route 3 below route 2 by more than `margin_cell`: none.
- Guard pair s2: -0.0072 [-0.0195, +0.0051], not distinguishable. Cells below by more than `margin_cell`: none.
- Strike runs of record, pair s1: route 2 pooled 0.7202, route 3 pooled 0.7204; difference +0.0002 [-0.0030, +0.0034]. Pair s2: both 0.7210; +0.0000 [-0.0018, +0.0018].
- Best single fixed choice per run, and the choice shares per opponent for both arms: in `read.json` only (described, not worded; the best single fixed choice of a route 3 run is computed from the scripts' reference cells, not from the network).

## The flat Guard curve, and what it means for the Guard word

`curve.json` of each Guard run (k of 256 reaches, 256 games on the curve starts against `strike_straight`) reads k = 161 (0.6289) at updates 10, 20, 30, 40, 50, 60 and 70 in all four runs, then at updates 80 and 88:

| Run | Update 80 | Update 88 |
|---|---|---|
| route 2 seed 1 | 169 | 170 |
| route 2 seed 2 | 163 | 164 |
| route 3 seed 1 | 166 | 171 |
| route 3 seed 2 | 161 | 162 |

So the "lowest of the last 3 reads" in the table above is the update-70 plateau read, identical in all four runs because the first seven reads are identical. The heads held the same behaviour for 70 of 88 updates and gained 1 to 10 games of 256 at the end. The curve plays the held mean-action team against `strike_straight`; the choice is not logged (`curve.json` stores k and n only). A constant greedy choice is the likely reason (0.63 is near `guard_field` v `strike_straight`, 645 of 1,000), but this was not tested. What it means for the read: the Guard "no drop" compares two nearly fixed teams. It shows that the copy gives the same team as the scripts, and it is weak evidence that the copy supports learning on the Guard side. The Strike side's evidence of learning is run 0: 966 to 993 of 1,000 on every arm, above the scripts' best constant choice of 966 (the job 0b and 2 ceilings, T105), a plumbing check (R58); the Strike runs of record did not learn on either arm.

**Departure from workflow section 6 (W3), quoted:** a run of record saves only `curve.json` reads (256 games on the curve starts against one opponent) and one final batch, so its last reads are not paired start by start. The Guard score is the final batch's pooled row, paired start by start (OP-30 (a)); the lowest and the mean of the last `curve.json` reads are written beside it as INFO. The Strike score is the run 0 cell (its reads are on the reference starts).

**What the read cannot show (read.md):** two training pairs per arm, a spread over two seeds, not a population; the run 0 cell is one opponent (the parked Guard) and the Strike runs of record are INFO; tier 1 training only, no flight; the network's own errors beyond what LS1.2's equivalence read bounds (T102); the scripted opponents of the pool only, no unseen opponent.

Margins against the data: route 3's Guard mean is 0.00275 under route 2's (0.73675 v 0.7395, `read.json`), against the 0.03 margin; route 3's Strike run 0 mean is 0.00083 above route 2's (0.99367 v 0.99283). The Strike word carries little: the run 0 cell spans untrained 873 to best constant 966 of 1,000 at the mark 0.916 (plan section 6, prep record), and every run 0 of both arms reads 993 at the final checkpoint.

## LS1.4-X: the exports of the route 3 teams

`ste_l6_export.py` on each route 3 Guard and Strike run, CPU, commit `cdce91fd`, gate file `84756670…`; schema `ste-check-skills-net-0`, status "pipeline check, not for flight", tag radius 1.15 m (each `interface.toml`). Folders `2026-12-01_ste_ls14x_export_r3_{s1,s2}_{guard,strike}`, all exit 0, 5 to 8 s each (`launches.jsonl`), 0 GPU-h.

| Export | `ctl_team_equals_export` | Largest output in the golden rows |
|---|---|---|
| s1 Guard | PASS, max abs diff 0.00e+00 | 8.01 |
| s1 Strike | PASS, 0.00e+00 | 4.07 |
| s2 Guard | PASS, 0.00e+00 | 6.69 |
| s2 Strike | PASS, 0.00e+00 | 4.31 |

The control compares the run's team (route loader) against the exported golden rows, 8 games x 3 drones, tolerance 1e-06 + 1e-06 x the largest golden row (`controls.json`). Fresh-process reload (`reload_checks.txt`, the read's reload check; `ok` True and `choices_equal` True in all four):

| Pair, team | skill_net max abs diff | commands max abs diff | max abs diff |
|---|---|---|---|
| s1 Guard | 1.25e-06 | 4.77e-07 | 1.91e-06 |
| s2 Guard | 1.25e-06 | 5.66e-07 | 2.86e-06 |
| s1 Strike | 6.56e-06 | 2.98e-07 | 1.43e-06 |
| s2 Strike | 6.56e-06 | 2.98e-07 | 9.54e-07 |

The skill-network values equal T104's reload values for the distilled networks (Guard 1.25e-06, Strike 6.56e-06), as expected for the same two networks. The reload tolerance of T104 (2e-05) is not restated in these files; the check status is the `ok` flag.

## Clips

2-D clips with the height panel are in each run's `videos/` folder (5090 only; two clips a run, 12 runs, each 0.05 to 0.07 MB, the largest `run0_r2_s1` game 1, 67,248 bytes). Two are copied here and play on GitHub (each under 2 MB):

- Route 3 Guard run, pair s1, game 0, hold at 2.1 s (`runs/2026-12-01_ste_ls14_r3_s1_guard/videos/base_guard_game0_hold.gif`, 0.05 MB): ![route 3 Guard, pair s1, game 0](evidence/2026-12-01_ste_ls14_heads_1p15/route3_s1_guard_game0_hold.gif)
- Route 3 Strike run 0, pair s1, game 0, reach at 3.7 s (`runs/2026-12-01_ste_ls14_run0_r3_s1/videos/base_strike_game0_reach.gif`, 0.06 MB): ![route 3 Strike run 0, pair s1, game 0](evidence/2026-12-01_ste_ls14_heads_1p15/route3_s1_run0_strike_game0_reach.gif)

3-D clips (post-run hook, `HOOK_STATUS` done, exit 0 in all eight): 5090 only, not copied. Each of the eight Guard and Strike run folders holds `videos3d/` with six GIFs and six MP4s (three games, each a 3-D view and a top view); the Guard folders: `2026-12-01_ste_ls14_{r2,r3}_{s1,s2}_guard/videos3d/`, the Strike folders `2026-12-01_ste_ls14_{r2,r3}_{s1,s2}_strike/videos3d/`. Each clip job took 49 to 64 s (`launches.jsonl`, asked 0.1 GPU-h each). The run 0 folders have no 3-D hook (plan section 5). Whether the 3-D renders meet the video standard VID-1 is not checked here (plan section 5: UNVERIFIED).

## GPU-hours, rates and the route 3 ask

`budget.task_gpu_h('LS1.4')` run at writing: **3.0960 GPU-h used** of the 6.5 cap (R66). It counts the launcher's wall times as a union (jobs side by side count once), the two pilots (0.2469, prep record) included. The twelve training jobs' wall times sum to 15,163 s (4.21 h) and ran in the pairs of the order table, which is why the union is lower. The 3-D clip jobs (eight, 0.1 asked each, 49 to 64 s) and the 0-GPU exports and read are inside or beside that figure and were not separated. The lead's projection was about 5.6 GPU-h (prep record); its arithmetic is not in the files and was not recomputed here.

**Measured rates against the pilots' alone rates** (game-steps/s; measured = `results.json` `game_steps_per_s_median` of the run; pilot = T106 and T107 at 16,384 games, alone but with CPU load beside them, prep record; ratio = measured / pilot; run 0 rate = game-steps / `train_s`):

| Job type | How it ran | Pilot rate | Measured | Ratio |
|---|---|---|---|---|
| route 3 Strike, seeds 1 and 2 | alone | 453,738 | 499,881; 500,826 | 1.10 |
| route 3 Guard, seeds 1 and 2 | beside a route 2 Strike job | 497,900 | 407,910; 408,593 | 0.82 |
| route 2 Strike, seeds 1 and 2 | beside a route 3 Guard job | 476,062 | 399,590; 397,215 | 0.84 |
| route 2 Guard, seeds 1 and 2 | beside a route 2 run 0 | 410,895 | 498,594; 499,062 | 1.21 |
| route 2 run 0, seeds 1 and 2 (Strike side) | beside a route 2 Guard job | 476,062 | 510,622; 512,883 | 1.07 |
| route 3 run 0, seeds 1 and 2 (Strike side) | alone | 453,738 | 583,587; 592,625 | 1.29 |

The plan's side-by-side factor is 0.64 (25 Nov, 1.6 m, plan section 5). The two cross-arm pairs of steps 4 and 5 ran at 0.82 to 0.84 of the pilot rate, not 0.64. The route 2 Guard pilot rate (410,895) is lower than its rate in the runs, which the prep record already left unexplained, so the 1.21 ratio says little about a slowdown. Run 0 plays a different opponent than the pilot's probe (the parked Guard), so its ratio is not a like-for-like speed-up. Plain reading from the numbers: the side-by-side slowdown at 1.15 m was smaller than the 0.64 the plan assumed (0.82 to 0.84 where both sides of a pair could be compared), route 3's Strike jobs alone ran at or above the pilot's rate, and each job's wall (1,025 to 1,534 s) is well under its 0.9 h ask (3,240 s). The jobs therefore took fewer hours than a projection built on 0.64 and on one Strike-side job at a time for every pair. LS2 can budget from the measured walls and ratios above, with the CPU-load caveat on the pilots.

**Route 3 ask.** The plan's PROPOSED rule, ask = (553.6 M / (0.64 x the pilot's rate at 16,384) + 600 s) x 1.15, rounded up to 0.1 h, gives for route 3 Strike (453,738 game-steps/s) 1,907 s of training, 2,883 s in all, 0.801 h, so 0.9 h rounded up; for route 3 Guard (497,900) 1,737 s, 2,688 s in all, 0.747 h, so 0.8 h. Every job asked 0.9 h (route 2's announced ask; a run 0 and its Strike run must ask the same, plan section 5). Measured walls per job are in the jobs table (1,025 to 1,534 s, 0.28 to 0.43 h).

## LS1.4-H

LS1.4-H (scores against players of no pool) is dropped at 1.15 m: no 1.15 m route 1 team exists (plan sections 5 and 8, PROPOSED there, announced in plan section 9). It is not run and this record says nothing for unseen opponents.

## Job accounting against plan section 5

| Plan job | What | State | Where |
|---|---|---|---|
| 0a | three files, reader change, tests | done | commit `0ec1282c` for the filled files (prep record); tests not re-read here |
| 0b | scripts ceiling and oracle | done | T105 |
| 0c | option B screen at 1.15 m | done, even split kept | T108 (`records/2026-12-01_ste_optb_screen_1p15_record.md`) |
| 1 | route 2 pilot | done | T106 |
| 2 | network ceiling and oracle | done | T105 |
| 3 | margins written, files hashed together | done | prep record, R64 |
| 4 | route 3 pilot | done | T107 |
| 5, 6 | run 0s, route 3 then route 2 | done | T110, T109 |
| 7, 8 | Guard runs | done | T110, T109 |
| 9, 10 | Strike runs | done | T110, T109 |
| 11 | LS1.4-X exports | done | T111 |
| 12 | LS1.4-H | dropped: announced by the lead on 1 Dec (plan section 9), the owner did not object; no explicit ruling | plan sections 5, 8, 9 |
| 13 | the read, record, ledger, two reviewers | read done (T112); the two reviews are in the next section | T112, this record |

## What it supports, and what it does not

- Supports: route 3's heads on the distilled skill networks score with no drop beyond the owner's margins (0.03 Guard pooled, 0.02 Strike run 0 cell) against route 2's heads on the scripts at 1.15 m, two training pairs each, observed in the training simulator; that the copy of the skills (the distilled networks) gives the same teams as the scripts and can carry training at this tag in the training simulator (on the Guard side this is weak evidence, see the flat-curve section; the Strike side rests on run 0, a plumbing check); every one of the 12 training jobs and 4 exports ran with every control PASS, one gate-file hash each, one commit.
- Not: a better policy than the scripts. The trained Guard teams score 662 to 679 of 1,000 against `strike_straight` against the best script's 645, "real (intervals disjoint)" False, driver word "weak"; the trained Strike teams score 365 to 366 against `guard_field` against 355, not above the untrained team. The Strike runs of record did not learn against `guard_field` on either arm (the same reading as at 1.6 m, stated by the lead; the 1.6 m runs were not re-read for this record). One opponent for the Strike read (the parked Guard run 0 cell), which cannot say much at 1.15 m. Two seeds a side is a spread over two, not a population. No unseen opponent (LS1.4-H dropped). Pooled and per-cell differences in the Guard read are INFO with intervals that include zero. Tier 1 only: no result for tier 2, the AirStack simulator or flight; an export here is a pipeline check, not for flight.

## For LS2 and self-play

The exported route 3 teams are in `runs/2026-12-01_ste_ls14x_export_r3_{s1,s2}_{guard,strike}` and the run folders in `runs/2026-12-01_ste_ls14_*` (5090 only, not in git). These teams play at script level (the heads reproduce the scripts' behaviour through the copy): LS2 starts from script skill, not from a learned strategy. R40 said a new strategy is not expected before LS2.

## Reviews

- **Numbers** (Sonnet 5.5, 1 Dec 2026): both words recomputed and reproduced; CONFIRMED after fixes: the Wilson interval width and the flat-curve wording.
- **Completeness** (Sonnet 5.5, 1 Dec 2026): sound to act on; MUST 1 (the flat Guard curve) and SHOULD 2 to 7 (job accounting, the driver's INCONCLUSIVE, rates and hours, the route 3 ask, the LS2 paragraph) folded in. No advisor was consulted for this result.
