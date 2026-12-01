Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); 1.15 m tag, landing off, filter option B (L2.1, PROPOSED) against the even split; scripted players; CPU (RTX 5090 workstation, 0 GPU-h). Observed in the training simulator; not a flight result.

# 2026-12-01 ste_optb_screen_1p15 record

****Reviewed** (one reviewer, 1 Dec 2026: numbers checked against the run folder; one tag wording corrected).** Written by the STE technical writer from the run folder `runs/2026-12-01_ste_optb_screen_1p15` (5090 only, not in git) and its reader output `optb_1p15_readings.md` / `.json`. Owner ruling R65 (`ste_learning/DISCUSSION_2026-11-19_20.md`): screen option B now on the CPU, **LS1.4 keeps the even split whatever the screen shows**; the result is evidence for LS2's ruling P2. Spec `ste_learning/drafts/OPTB_1P15_SPEC.md`, written before the run (reading words, plumbing check, withholding rule).

## Purpose

STE task L2.1 (filter option B), INFO, no gate and no pass mark; the controls are gated. Option B: in a Guard-Strike pair only the Guard drone gives way; the default splits each correction evenly. At 1.6 m option B was not testable with scripted play (T70, `records/2026-11-24_ste_l25_screen_record.md`: the tag fires before the filter acts). This screen plays the 30 scripted cells (5 Guard scripts × 6 Strike scripts) at the 1.15 m tag, even split against option B, and counts how often the filter fails to converge.

## Commit, config and time

Commit `867e18ad` (the run folder's `code.json`, pinned at launch, empty diff). Gate file `configs/ste_l2/optb_1p15_screen_gates.toml`, sha256 `a69ae50eeda9456cf4fea80307a3f20835f1fe60888350d9fe1b8a651762b0d6` (pinned at launch: the folder's `gates.sha256`; the launch passed `--expect-gates-sha256`; the file in the working tree hashes to the same value). `scripts/ste_sweep_l011.py`, device CPU, seed 110000, 1,000 games per cell on T44's 1,000 3v3 starts, up to 2,400 ticks, fitted PX4 response. Game: 3v3, tag 1.15 m one for one at 3-D centres, zone 1.6 m, 6.5 m arena (`configs/ste_l011/tag_1p15.toml`, T50's game; option B file `configs/ste_l2/optb_1p15_gy.toml`). Launched by `ste_job.py launch --task L2.1 --gpu-h 0` at 09:36:49, ended 09:50:58 (+08:00, 1 Dec), exit 0; effective 848 s of the 3.0 h cap (`results.md`). Readings written 09:51.

| Group | Filter share | Cells | Games | Batch time (500 ticks) |
|---|---|---|---|---|
| ctl_reference_replay (the even split, must replay T50) | equal | 30 | 30,000 | 141.7 s |
| gy (option B) | guard_yields | 30 | 30,000 | 218.0 s |

The two groups are paired game for game (same start, same player seeds). Option B's batch took 1.54 times the even split's (218.0 / 141.7, same tick count; the spec's timing probe projected 1.39). The other batches: `ctl_same_seed` 217.7 s, `ctl_tiny_tag` 234.3 s (5 cells, 600 ticks), the rest under 26 s each (`job.log`). No tag-off group was run (spec: T70's tag-off pair is cited, not re-run).

## Controls

All 10 hold (`controls.json`, `results.md`):

| Control | Result |
|---|---|
| ctl_tag_fires_3v3 (10 m tag, zero v zero) | PASS: 1,000 games, 3 tags each, all ended at step 1 |
| ctl_reach_fires_3v3 | PASS: 1,000 reaches in 1,000 games |
| ctl_reference_replay | PASS: the 30 cells replay the reference's cells on its starts |
| ctl_same_seed (gy batch played twice) | PASS: 30,000 games equal |
| ctl_stand_still | PASS: 0 reaches in 5,000 games |
| ctl_still_3v3 | PASS: 0 tags in 1,000 games |
| ctl_tiny_tag (0.05 m tag) | PASS: 0 tags in 5,000 games |
| tags_one_for_one | PASS: every played game one for one |
| paired_starts | PASS: 1 start setting, one set of starts each |
| no_nonfinite_actions | PASS: 0 non-finite actions |

**Plumbing check P-b** (option B reached the game; gy against ctl_reference_replay, outcome, end step or closest 3-D approach): **29,080 of 30,000 games differ: option B shown to reach the game.** Nothing is withheld.

## Result (INFO), in the spec's words

Hold = Guard team wins of 1,000 games (Wilson 95 %). "No change detected" means no change larger than this test can see (about 40 to 60 games in 1,000), not "no effect". One seed, one start set, 30 cells, no multiplicity correction: a single distinguishable cell is read with care.

**Reading 1, option B on and off (P2).** 29 of 30 cells read "no change detected"; one cell reads "option B lowers it": `guard_mark_edge` v `strike_flank`, 500 (46.9 to 53.1 %) with option B against 607 (57.6 to 63.7 %) with the even split (113 hold to reach, 6 reach to hold). The driver's maximin cell is `guard_field` v `strike_straight` in both groups: H 0.640 with option B, 0.645 with the even split.

Per Guard script (30,000 paired games; 1,000 a cell, 6 cells a script):

| Guard script | Words | hold to reach | reach to hold | other | same outcome, end step changed |
|---|---|---|---|---|---|
| guard_parked_centre | no change detected × 6 | 8 | 10 | 0 | 580 |
| guard_parked_ring | no change detected × 6 | 5 | 2 | 0 | 448 |
| guard_mark_edge | no change detected × 5, **option B lowers it × 1** | 322 | 77 | 0 | 2,104 |
| guard_mirror | no change detected × 6 | 247 | 52 | 0 | 1,902 |
| guard_field | no change detected × 6 | 93 | 20 | 0 | 1,769 |
| **all** | 29 no change, 1 lowers | **675** | **161** | **0** | **6,803** |

Most of the outcome flips sit in the moving Guards (`mark_edge`, `mirror`, `field`: 662 of the 675 hold to reach flips and 149 of the 161 reach to hold flips); the two parked Guards flip 25 games in all. Point estimates, cell by cell (not the rule's words): option B's hold is below the even split's in 5 of 6 `mark_edge` cells (the exception: against `strike_converge`, 740 v 727), in all 6 `mirror` cells, and in 4 of 6 `field` cells (2 equal); the rule reads each of these as "no change detected" except the one flank cell above.

**Reading 2, the convergence count** (the filter call not converging within its 1,000 sweeps; the sweep driver records it per game for the slot's first game):

| | Option B (gy) | Even split |
|---|---|---|
| Finished games, game ticks | 30,000; 2,583,483 | 30,000; 2,594,445 |
| Games with an unconverged tick | **149 of 30,000 (0.4 to 0.6 %)**; 176 ticks | 0 of 30,000; 0 ticks |
| Games with an emergency action | 0 of 30,000; 0 ticks | 0 of 30,000; 0 ticks |
| Option B fallback to the even split | 310 of 30,000 (0.9 to 1.2 %); 653 ticks | 0 of 30,000; 0 ticks |

Pooled word: **option B raises the share of games with an unconverged filter tick.** Cell by cell: 15 of 30 cells have at least one unconverged game under option B (none under the even split); the reader flags 4 cells as "option B raises the share": `guard_parked_centre` v `strike_straight` (25 of 1,000, 1.7 to 3.7 %), `guard_parked_centre` v `strike_converge` (36 of 1,000, 2.6 to 4.9 %, the highest), `guard_mark_edge` v `strike_straight` (22 of 1,000) and `guard_mirror` v `strike_straight` (26 of 1,000). The other 26 cells read "no change detected" (at most 6 unconverged games a cell). Per Guard script: `guard_parked_centre` flagged × 2, `guard_mark_edge` × 1, `guard_mirror` × 1, `guard_parked_ring` and `guard_field` none (`guard_field`: 0 unconverged games in all six cells). No emergency action in either group. The spec's T31 comparison (about 40 % of games in the hangar scene) is a different game and is not compared here.

**Reading 3, the wall-shortfall count** (in the spec; given for completeness): 0 games with a breach of the 1.10 m filter distance in either group; the smallest closest 3-D approach is 1.150 m in both; option B has 310 games with a fallback tick (a Guard drone that could not give way; at a wall or between two Strike drones, which one is not recorded). The wall scene itself cannot develop in a tag-on game (a live opposite pair inside 1.15 m is tagged out), so these closeness figures are bounded near the tag radius.

## Clips

Three replays of the option B game, chosen before the run (gate file `[clips]`: the cell option B lowered at 1.15 m in T71, T71's tier gap cell, T70's wall-like blocking cell), game 0 of each cell, drawn inside the run (8 game steps a frame, 10 frames/s). Each GIF is under 61 KB (largest 60,824 bytes), well under 2 MB; copies in `records/evidence/2026-12-01_ste_optb_screen_1p15/`.

![guard_mark_edge v strike_straight, option B, game 0: hold at 2.5 s](evidence/2026-12-01_ste_optb_screen_1p15/guard_mark_edge_v_strike_straight.gif)

![guard_mark_edge v strike_low, option B, game 0: hold at 3.1 s](evidence/2026-12-01_ste_optb_screen_1p15/guard_mark_edge_v_strike_low.gif)

![guard_parked_ring v strike_flank, option B, game 0: reach at 4.0 s](evidence/2026-12-01_ste_optb_screen_1p15/guard_parked_ring_v_strike_flank.gif)

A single game does not stand for its cell (each cell is 1,000 games; `mark_edge` v `straight` reads "no change detected").

## What it supports, and what it does not

- Supports (INFO): for scripted players at 1.15 m with landing off, option B changes the end of 29,080 of 30,000 games (mostly the end step) and the outcome of 836 (675 hold to reach, 161 reach to hold); it lowers the Guard team's hold in one of 30 cells; it makes the filter fail to converge in 149 games (0.5 %) where the even split fails in none, and falls back to the even split in 310 games; no emergency action and no breach of 1.10 m. LS1.4 keeps the even split as pre-registered (R65). The result is evidence for LS2's ruling P2.
- Not: anything about a trained team (a team that learned the even split as a wall may lose more, T70); tier 2 (T71: tier 1 did not predict tier 2 in one cell at 1.15 m with option B); landing on (T71 had it on; LS1.4 runs landing off); the wall scene itself; flight; a rule for LS1.4. Tier 1's vertical response is not fitted (`strike_high`, `strike_low`); scripted players decide every tick (L011-F1); option B is PROPOSED; one seed.
- 0 GPU-h (task L2.1, cap 0.0, CPU).
