Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); the blocking game (1.15 m game with the tag off, landing off); scripted players; GPU (RTX 5090) for the test, CPU for its control job. Observed in the training simulator; not a flight result.

# 2026-12-01 ste_ratio_test record

**Reviewed** (two reviewers, 1 Dec 2026: numbers CONFIRMED, recomputed from the per-game files; completeness: sound to act on after the fixes folded in). Written by the STE technical writer from the run folders `runs/2026-12-01_ste_ratio_test` (the test) and `runs/2026-12-01_ste_ratio_t70_replay` (its CPU control job), both 5090-only, not in git, and the reader output `ratio_readings.md` / `.json`. Spec `ste_learning/drafts/RATIO_TEST_SPEC.md`, written before any run (its "cannot tell" range was corrected before the run after QC, commit `b43b20ec`). Owner rulings R68 (the test) and R69 (what followed), `ste_learning/DISCUSSION_2026-11-19_20.md`. Copies of the evidence are in `records/evidence/2026-12-01_ste_ratio_test/`.

## Purpose

STE task L2.7, INFO, no gate and no pass mark; the controls are gated. R68: the candidate main game is a blocking game with no tag (area denial: the Guard team wins by keeping the Strike team out of the zone until the 120 s clock ends; the filter's 1.10 m bubble makes a Guard drone a wall). The test asks, for each number of Strike drones x = 1, 2, 3, the smallest number of Guard drones n = 1..5 such that the best scripted Guard team holds at least half its games against every scripted Strike team ("find the optimal ratio where n amount of guard drones can successfully defend against x amt of strike drones", R68).

## The game, sizes, cells and starts

- **The game** (spec "The game"): `configs/ste_l2/ratio_1p15_tag_off.toml` = T50's 1.15 m game (`configs/ste_l011/tag_1p15.toml`) with one key changed, `[tag] mode` from "nearest_pair_1for1" to "off". Nothing else changed: zone radius 1.6 m, 6.5 m lab arena, Strike 0.5 m/s, Guard 0.333 m/s, all start at 1.2 m height, safety filter 1.10 m on every pair (even split), landing off. A **reach** = a live Strike drone inside the zone circle at any height; a **hold** = the 120 s clock (2,400 ticks of 0.05 s) ends first. The only height limit is the lab's band 0.5 to 1.8 m (spec). Game file sha256 `13519bc7...` (`results.json` meta).
- **Sizes**: all 15, n Guard v x Strike, n = 1..5, x = 1..3.
- **Scripts**: 6 Guard (guard_parked_centre, guard_parked_ring, guard_mark_edge, guard_mark_inside, guard_mirror, guard_field) and 6 Strike (strike_straight, strike_flank, strike_high, strike_low, strike_sacrifice, strike_converge); at x = 1 sacrifice and converge fly as straight and are not played (4 Strike scripts).
- **Cells**: 6 Guard × 6 Strike scripts (24 cells at x = 1, 36 at x = 2 and 3): 5 × 24 + 10 × 36 = **480 cells**, 1,000 games each (spec). The run played 530 cells in 20 batches (the 480 plus the control groups, `job.log`; `no_tags` control: 530,000 games).
- **Starts**: per size one draw of 1,000 starts from game seed 110000, tiled over the size's cells, so every cell of a size meets the same starts; sizes meet different starts (spec; `paired_starts` PASS, 15 start settings).
- **"Defended" (pre-registered, spec "Reading")**: the best Guard script (maximin: the highest worst hold over the Strike scripts played at that size) is **defended** when its worst hold has a Wilson 95 % lower bound of at least 50 %; **not defended** when the upper bound is below 50 %; **cannot tell** when the interval holds 50 % (at 1,000 games, 470 to 530 holds). The point-estimate word ("defended" at 50 % or more) is shown beside it.

## Commit, config and time

| | CPU control job (T113) | GPU test (T114) |
|---|---|---|
| Run folder | `runs/2026-12-01_ste_ratio_t70_replay` | `runs/2026-12-01_ste_ratio_test` |
| Gate file | `configs/ste_l2/ratio_t70_replay_gates.toml`, sha256 `7ada6b39042b56b21ddf748240e64610c235efeea1d5205027a69eeee1e71225` | `configs/ste_l2/ratio_test_gates.toml`, sha256 `ef1ae046374294b356ba1aa2bda07d709d7d6b5f2caeb48aa3f5f92ac9b2a9c5` |
| Commit (`code.json`) | `b43b20ec60c8`, empty diff | `b43b20ec60c8`, empty diff |
| Device | CPU | CUDA, NVIDIA GeForce RTX 5090 |
| Started, ended (+08:00, 1 Dec; `launches.jsonl`) | 22:00:26, 22:05:31, exit 0 | 22:05:52, 22:42:20, exit 0 |
| Wall time | 305 s | 2,188 s |
| Effective time (`results.md`) | 304 s of a 0.5 h cap | 2,187 s of a 1.2 h cap |
| GPU-h asked a job | 0 | 1.2 |

Each launch passed `--expect-gates-sha256`; the pinned hashes (`gates.sha256` in each folder) equal the gate files in the working tree. Seed 110000, 1,000 games per cell, up to 2,400 ticks, fitted PX4 response. The control job was run first and passed before the test was launched (spec "Launch"). Largest batches (`job.log`): 5v3 283.6 s (36 cells, 304,683 game-steps/s), the same-seed repeat of it 284.6 s, 1v1 35.9 s, 5v1 134.1 s.

## Controls

**CPU control job (T113)**: `ctl_t70_replay` PASS, "12 cells replay the reference's cells on its starts" (T70's tag-off 3v3 cells, 2 parked Guard scripts × 6 Strike scripts, game for game on T44's 1,000 starts; one batch, 283.0 s); tags_one_for_one PASS; paired_starts PASS (1 start setting); no_tags PASS (0 tags in 12,000 games); no_nonfinite_actions PASS (`controls.json`, `results.md` of the control job). "Every control holds."

**GPU test (T114)**: all 9 PASS (`controls.json`, `ratio_readings.md`):

| Control | Result |
|---|---|
| ctl_reach_fires_1v1, ctl_reach_fires_5v3 | PASS: 1,000 reaches in 1,000 games each |
| ctl_stand_still_1v1, ctl_stand_still_5v3 | PASS: 0 reaches in 6,000 games each |
| ctl_same_seed (r5v3's batch played twice) | PASS: 36,000 games equal |
| tags_one_for_one | PASS: every played game one for one |
| paired_starts | PASS: 15 start settings, one set of starts each |
| no_tags | PASS: 0 tags in 530,000 games |
| no_nonfinite_actions | PASS: 0 non-finite actions |

Not a control, INFO: the GPU run's 12 parked 3v3 cells agree with T70's tag-off cells within the CUDA tolerances (12 of 12; at most 1 of 1,000 games differs in a cell, none in outcome; `ratio_readings.md`). Every control holds and every cell was played, so the reader wrote its words (the withholding rule did not trigger).

## Ratio tables (INFO)

Hold = Guard team wins of 1,000 games. Smallest n that defends, from `ratio_readings.md`:

| Strike drones x | every Strike script, lower bound | every Strike script, point estimate | without strike_high, strike_low, lower bound | without strike_high, strike_low, point estimate |
|---|---|---|---|---|
| 1 | none up to 5 | none up to 5 | **2** | 2 |
| 2 | none up to 5 | none up to 5 | **3** | 3 |
| 3 | none up to 5 | none up to 5 | **4** | 4 |

No larger n is "not defended" in any row (no non-monotone row). The "without" tables leave out the two vertical Strike scripts because tier 1's vertical response is not fitted (`s2b.toml` `z_up_info`); a row that changes without them leans on that unfitted response, and every row here does.

## Best Guard script per size, with its hardest Strike script and hold

Hold with Wilson 95 % in brackets (`ratio_readings.md`, "Best Guard script per team size"). Every Strike script: the word is "not defended" at all 15 sizes, on the lower bound and on the point estimate.

| Size | every Strike script: best Guard, hardest Strike, hold | without strike_high, strike_low: best Guard, hardest Strike, hold, word |
|---|---|---|
| 1v1 | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4) | guard_parked_centre, strike_straight, 0.0 % (0.0 to 0.4), not defended |
| 2v1 | guard_parked_centre, strike_straight, 0.0 % | guard_mirror, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 3v1 | guard_parked_centre, strike_straight, 0.0 % | guard_mark_edge, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 4v1 | guard_parked_centre, strike_straight, 0.0 % | guard_mark_edge, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 5v1 | guard_mark_edge, strike_low, 24.5 % (21.9 to 27.3) | guard_parked_ring, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 1v2 | guard_parked_centre, strike_straight, 0.0 % | guard_parked_centre, strike_straight, 0.0 %, not defended |
| 2v2 | guard_parked_centre, strike_straight, 0.0 % | guard_field, strike_straight, 36.8 % (33.9 to 39.8), not defended |
| 3v2 | guard_parked_centre, strike_straight, 0.0 % | guard_field, strike_straight, 81.8 % (79.3 to 84.1), defended |
| 4v2 | guard_parked_centre, strike_straight, 0.0 % | guard_field, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 5v2 | guard_parked_centre, strike_straight, 0.0 % | guard_parked_ring, strike_straight, 100.0 % (99.6 to 100.0), defended |
| 1v3 | guard_parked_centre, strike_straight, 0.0 % | guard_parked_centre, strike_straight, 0.0 %, not defended |
| 2v3 | guard_parked_centre, strike_straight, 0.0 % | guard_parked_centre, strike_straight, 0.0 %, not defended |
| 3v3 | guard_parked_centre, strike_straight, 0.0 % | guard_field, strike_straight, 31.3 % (28.5 to 34.2), not defended |
| 4v3 | guard_parked_centre, strike_straight, 0.0 % | guard_field, strike_straight, 64.9 % (61.9 to 67.8), defended |
| 5v3 | guard_parked_centre, strike_straight, 0.0 % | guard_field, strike_straight, 76.4 % (73.7 to 78.9), defended |

In the left column the 0.0 % entries are ties: at those 14 sizes every Guard script's worst hold (against strike_high or strike_low) is 0.0 %, so "the best" is the first in list order (guard_parked_centre). The only left-column size where a Guard script holds anything against every Strike script is 5v1 (24.5 %, guard_mark_edge against strike_low).

## How the Strike drones got through

**The pass rule** (spec "How the Strike drones got through"; thresholds PROPOSED): each Strike drone that reached is classified at its closest 3-D approach to any Guard drone in its game. **clear**: no Guard drone within 1.10 + 0.5 = 1.60 m (the Guard team was elsewhere). **over** / **under**: in plan view inside the filter distance (horizontal distance under 1.10 m) of that Guard drone and at least 0.05 m above / below it. **around**: every other reach (beside a Guard drone, through a gap, or level with one).

**Builder's note (spec, "Geometry to keep in mind")**: Guard scripts command no vertical speed, so Guard drones stay near 1.2 m. A Strike drone directly above or below one would need a height gap of at least 1.10 m (2.3 m or 0.1 m), outside the band 0.5 to 1.8 m. "So a Strike drone cannot pass straight over or under a Guard drone here; what height buys it is a closer pass in plan view" (T70, tag off: closest horizontal approach 0.83 to 0.92 m for strike_high and strike_low against 1.03 to 1.07 m for the level scripts). So "over" and "under" in the tables below mean a pass inside the bubble in plan view at a small height difference, not a clean pass above or below.

Reaching drones over all cells of a size (`ratio_readings.md`), selected sizes:

| Size | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|
| 2v1 | 16,156 | 4,813 (29.8 %) | 4,811 (29.8 %) | 5,415 (33.5 %) | 1,117 (6.9 %) |
| 3v2 | 25,607 | 4,443 (17.4 %) | 4,765 (18.6 %) | 15,946 (62.3 %) | 453 (1.8 %) |
| 4v3 | 28,379 | 5,106 (18.0 %) | 5,578 (19.7 %) | 17,544 (61.8 %) | 151 (0.5 %) |
| 5v1 | 12,390 | 4,635 (37.4 %) | 5,755 (46.4 %) | 2,000 (16.1 %) | 0 (0.0 %) |
| 5v3 | 22,774 | 5,810 (25.5 %) | 5,986 (26.3 %) | 10,838 (47.6 %) | 140 (0.6 %) |

Small teams are mostly passed unopposed ("clear" at 1v2 63.1 %, 1v3 71.1 %); with three or more Guard drones almost no reach is clear. In the best defending cells the pattern is split by Strike script. At 4v3 guard_field against strike_high: 1,026 reaching drones, 978 over, 42 around, 6 clear; against strike_low: 1,058 reaching, 1,004 under, 36 around, 18 clear. Against strike_straight at 4v3 the 351 reaching drones were all "around" (351 of 351). At 3v2 and 2v1 the same pattern holds (3v2 field v high 1,012 of 1,012 over, v low 1,005 of 1,005 under; 2v1 mirror v high 1,000 over, v low 1,000 under). The filter was busy on 97.0 % of game ticks at 4v3 and 98.7 % at 5v1; 10 games in all had an unconverged filter tick (5v2: 8 games, 4v3: 1, 5v3: 1; no other size) and none had an emergency action (`ratio_readings.md`, "How often the safety filter was busy").

## Main finding (INFO)

Against level attackers (every Strike script except strike_high and strike_low), the best scripted Guard team defends at **n = x + 1**: 2v1 (guard_mirror, 100 % (99.6 to 100.0)), 3v2 (guard_field, 81.8 % (79.3 to 84.1)) and 4v3 (guard_field, 64.9 % (61.9 to 67.8); the thinnest case, the one nearest the 50 % line). At n = x it does not: 2v2 36.8 % (33.9 to 39.8), 3v3 31.3 % (28.5 to 34.2), "not defended"; 1v1, 1v2, 1v3 and 2v3 hold 0.0 %. Larger teams defend too (3v1, 4v1, 5v1, 4v2, 5v2 at 100 %, 5v3 at 76.4 %). "n = x + 1" is three points whose best scripts differ (guard_mirror at 2v1, guard_mark_edge at 3v1 and 4v1, guard_field at 3v2, 4v3 and 5v3; `ratio_readings.md`), not a fitted law. No size fell in the "cannot tell" band (470 to 530 holds) in either reading: every size reads "defended" or "not defended".

Attackers flying high or low beat every Guard script at every size: with every Strike script the best Guard script is "not defended" at all 15 sizes; the best worst hold is 24.5 % (5v1, guard_mark_edge against strike_low, 245 of 1,000, 21.9 to 27.3) and 0.0 % at the other 14 sizes (every Guard script's worst hold there is 0.0 %). At 4v3, guard_field holds 0.0 % against both strike_high and strike_low (1,026 and 1,058 reaching drones over the cell's 1,000 games, 978 of them over and 1,004 under).

**Why: a missing Guard capability in the scripts, not a physical limit.** Every Guard script builds its action through `_pack` (`source/svg_training/opponents/scripted.py` line 32, "vz and yaw rate zero"; the Guard scripts' `act` return through it at lines 112 (mark), 145 (field), 161 (mirror), 299 (parked_centre) and 347 (parked_ring)), so no scripted Guard drone ever commands a vertical speed and each holds its start height (about 1.2 m). Only strike_high and strike_low command height (`_StrikeHeight`, lines 350 to 368: climb or descend to 0.1 m inside the band edge first, then fly at the zone). So the 0.0 % says the scripts do not cover height; it does not show that Guard drones could not.

**Does adding Guard drones help against high and low?** Almost never, from the cell table (`ratio_readings.md`, "Every cell"). Against strike_low every Guard script holds 0.0 % at every size except one cell: 5v1 guard_mark_edge, 245 of 1,000 (21.9 to 27.3), one Guard script at one size on one start set. Against strike_high the only non-zero cells are at x = 1: 4v1 guard_mark_edge 35.6 % (32.7 to 38.6) and guard_mirror 6.2 % (4.9 to 7.9); 5v1 guard_mark_edge 96.1 % (94.7 to 97.1) and guard_mirror 40.4 % (37.4 to 43.5). Every cell against strike_high or strike_low at x = 2 and x = 3 (including 5v2 and 5v3) holds 0.0 %. The cause of the 5v1 and 4v1 cells (team size or start set) is unknown, not tested.

**Caveat**: tier 1's vertical response is not fitted (`z_up_info`), so strike_high and strike_low are exploratory and the height result cannot be trusted as a measure of real vertical flight; on the physics drone a 1 mm offset flipped over/under outcomes (T13, spec). The ratio without them is the less exposed number, and the heat map shows both readings.

## Later finding: position noise (1 Dec 2026, scratch probes, not of record)

The game file played here has no `[estimate_error]` block, so every drone's height is exact and every Guard and Strike
drone flies at the same 1.20 m. An advisor's CPU probes after this record (200 games a cell, seed 110000, tier 1's
nominal estimate error σ 0.0099 m added; scratch, not of record, `ste_learning/drafts/HEIGHT_GUARD_DESIGN.md` review)
found that with about 1 cm of noise the Guard scripts lose almost every game **even against level attackers** (2v1
guard_mirror v strike_straight 200 → 4 of 200; 3v2 guard_field v strike_straight 170 → 0 of 200): the block in this
record works because the drones sit at exactly equal heights (as `docs/notes/2026-11-17_s2b_vertical_pass_note.md`
found for S2b). **Read the "n = x + 1 against level attackers" result as a noiseless result only.** A height-matching
Guard rule held about 75–90 % at 2v1 and 3v2 with the noise, about 34–38 % at 4v3 (same probes). A ratio test of
record with the noise on and the height-matching scripts is proposed (lead, 1 Dec 2026; owner's go pending).

**Note added 2 Dec 2026 (laptop, after the advisor's review):** no code for those noisy probes was saved. A later probe
(`ste_learning/drafts/hg_probes/probe4_noise.py`, 200 games, CPU, not of record) reproduces the level collapse with the
commander reading the noisy estimate (2v1 guard_mirror v strike_straight 4 of 200; 1 of 200 reading the true state). The
75–90 % and 34–38 % figures for the height-matching rule are not reproduced. Owner ruling R70 (GO) followed; the ratio test
with noise is task L2.9 (`ste_learning/drafts/HG_TASK_PLAN.md`).

## Deviations

- The spec's "cannot tell" range was corrected before the run after QC (commit `b43b20ec`): 470 to 530 holds.
- The pre-registered clips: every Guard script ties at 0 % against strike_high and strike_low, so the maximin rule's tie-break to list order picked guard_parked_centre (see Clips).
- The 8 extra clips were chosen after the results (see Clips).
- guard_mark_inside is one of the six Guard scripts in the pre-registered list (spec "Team sizes, players and cells"): no deviation.
- Two QC items on the reader stay open and minor: its JSON keeps per-size words when a control fails, and `best_guard` with missing cells is unflagged. Neither bit here: every control PASS and every cell played.
- `results.md` of the driver also prints a shortlist for L0.12 (r5v1; without the vertical scripts r2v2, r4v3, r3v3, r5v3) from the older L0.11 driver wording; it is outside this record's INFO reading and is not used here.

## Clips

![ratio heat map: the best Guard script's worst hold by Guard drones and Strike drones, every Strike script beside without strike_high and strike_low](evidence/2026-12-01_ste_ratio_test/ratio_heatmap.png)

**The reader's clips, chosen before the run** (STANDARDS section 8; R68, "clips of the best defending script per size"): for each of the 15 sizes the best Guard script against its hardest Strike script, 4 clip games each on the CPU from clip seed 680000 (first reach and first hold if one exists), `videos/ratio_<size>_...`. Because every Guard script ties at 0 % against strike_high and strike_low, the maximin rule's tie-break to list order picked guard_parked_centre against strike_straight at 14 of the 15 sizes (5v1: guard_mark_edge against strike_low), and none of the 15 cells had a hold among its 4 clip games (`ratio_readings.md`, "Clips"), so these clips are all reaches and show little. They are in the run folder only, not copied. The driver's own two clips (3v3 guard_mark_edge v strike_high and guard_mirror v strike_flank, game 0 each, reaches at 3.6 s and 4.2 s, `results.md`) are likewise in the run folder.

**Extra clips, chosen after the results (INFO).** The lead then drew 8 more 2-D clips (`videos/extra_*.gif` in the run folder) to show the working defences and the high and low attackers beating them. They were chosen after seeing the results, so they illustrate and do not stand for their cells. Four are copied here (each under 2 MB; largest 930,405 bytes; others 925,483, 143,298 and 133,287 bytes):

![4v3 guard_field v strike_straight, hold](evidence/2026-12-01_ste_ratio_test/extra_4v3_guard_field_v_strike_straight_hold.gif)

![4v3 guard_field v strike_high, reach](evidence/2026-12-01_ste_ratio_test/extra_4v3_guard_field_v_strike_high_reach.gif)

![4v3 guard_field v strike_low, reach](evidence/2026-12-01_ste_ratio_test/extra_4v3_guard_field_v_strike_low_reach.gif)

![2v1 guard_mirror v strike_straight, hold](evidence/2026-12-01_ste_ratio_test/extra_2v1_guard_mirror_v_strike_straight_hold.gif)

The other four extra clips (3v2 guard_field v strike_straight hold, 4v3 guard_field v strike_straight reach, 5v1 guard_mark_edge v strike_low hold and reach) stay in the run folder (two of them are over 1 MB: 1.02 MB and 1.45 MB).

**3-D clips: pending.** Feasible with existing tooling, not built (spec "Clips"): a post-step script of about 200 lines plus tests that replays the chosen sizes' batches on the run's device, proves them equal to the run's own games, and draws them from two cameras. The builder's estimate: about 0.3 to 0.75 GPU-h for 3 to 6 games (replay up to about 5 min at 5v3; a 120 s hold about 8 min for two cameras, a reach about 1 min). Not run, not counted below.

## What it supports, and what it does not

- **Supports (INFO)**: with scripted players in the tier 1 blocking game (the 1.15 m game with the tag off), the best of six scripted Guard teams holds at least half its games against every level scripted Strike team at n = x + 1 (2v1, 3v2, 4v3) and not at n = x, on the Wilson lower bound; no scripted Guard team holds against attackers that climb or descend first, at any of the 15 sizes (5v1 at most 24.5 %), because no scripted Guard drone commands a vertical speed (`scripted.py` line 32), a gap in the scripts and not a physical limit; how reaches happen and how busy the filter is.
- **Not**: trained play (trained Guard teams may need fewer drones, trained Strike teams may need more: scripts are not best responses); the vertical response (tier 1's is not fitted, `z_up_info`); tier 2 (Isaac Lab; T71 found tier 1 did not predict tier 2 in a cell) or flight; other arenas, zones, speeds or starts; one seed and one start set per size, no multiplicity correction over 480 cells; scripted players decide every 0.05 s tick (L011-F1); a statement about the tag game (its results stand as recorded).
- **What followed**: owner ruling R69 (1 Dec 2026): (1) the blocking game (tag off, full 3-D inside the lab's height band) is the main game from now; the tag game's results stand as recorded; (2) the next training target is Guard teams that cover height, at 2v1, 3v2 and 4v3, with its design note first; (3) the vertical-response fit (L1.3, fit to real logs, with the NEAR-962 flight) is pursued, flights are the owner's.

## GPU-hours

Task L2.7: **0.608 GPU-h** (`budget.task_gpu_h('L2.7')` = 0.6077948, against the cap of 1.2 GPU-h PROPOSED; the CPU control job asked 0). Wall times: control job 305 s, test 2,188 s (36.5 min); the spec's expected range was 0.5 to 0.75 GPU-h.

## Reviews

Two reviewers, 1 Dec 2026.

- Numbers, Sonnet 5.5: CONFIRMED (recomputed from the per-game files); two low items.
- Completeness, Sonnet 5.5: must-fix items 1 and 2 (why every Guard script fails against high and low; the 5v1 case) and should-fix items 3 to 6 (intervals and the three-point n = x + 1, the Deviations list, no "cannot tell" size, the driver's shortlist) are folded in above.
