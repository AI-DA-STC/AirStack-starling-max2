Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory; position noise on; the blocking game, tag off); a learning Guard team (IPPO) against one scripted Strike script; GPU (RTX 5090) for every job, CPU for nothing here. Observed in the training simulator; not a flight result.

# 2026-12-02 ste_hg run 0 record (HG.0 pilot, B12 held line, HG.1 run 0 win-only and decision 6 = B)

**Not yet reviewed. All jobs have ended; the last, `ste_hg_b_r0b_fu`, ended 2026-12-02T14:05:48+08:00. Written by the STE technical writer from the run folders `runs/2026-12-02_ste_hg_*` (pilot_4v3, pilot_4v3_b, pilot_2v1, b12_2v1, b12_4v3, r0a, r0b, r0c, r0a_fu, r0b_fu, r0c_fu, b_r0a, b_r0b, b_r0c, b_r0a_fu, b_r0c_fu, b_r0b_fu; the refused launches r0r0a, r0r0b, r0r0c), RTX 5090 only, not in git; the job ledger (`scripts/ste_job.py status`); the spec `ste_learning/drafts/TRAIN_HG_SPEC.md` (§8, §14, §21, §22), the draft `ste_learning/drafts/HG_DECISION6.md`, owner rulings R70 (point 5), R71 and R72 in `ste_learning/DISCUSSION_2026-11-19_20.md`, and `configs/ste_hg/`. Small evidence (CSV and JSON summaries, 22 two-dimensional clips; absolute paths and the host name left out) is in `records/evidence/2026-12-02_ste_hg_run0/`.

## Plain summary

1. The trained Guard team did not learn to hold the zone in any finished run 0 job, under either reward (all 12 jobs ended): 0 or 2 holds of 1,000 at the half read, where each arm needed 324 to 587.
2. The mean training game length of ended games rose from 3.7 to 4.9 s at update 1 to 5.1 to 11.0 s at update 88 in the win-only runs; whether that is delay by the learner is not separated from other effects (the reach-time distribution was not kept, and ended games lean short). A hold needs 120 s. The distance reward (decision 6 = B) made games shorter than the win-only reward for R0a and R0c, and equal for R0b (5.07 to 5.08 s in both seeds).
3. By R72's pre-registered rule, an arm that fails B on both seeds goes to A (the scripts are the answer): all three arms (R0a, R0b, R0c) failed on both seeds, so every arm goes to A for this recipe. Under spec §14 rule 2 the R0a FAIL means no main or control run. Run 0 FAIL in every arm, under win-only and under B.

## Purpose

STE task HG.0, HG.1 and HG.3 (the held-script line). R70 point 5: can training teach the Guard team to hold the zone where the scripts fail (4v3), with the 2v1 case as the positive control that the scripts already hold? Run 0 is the cheap learner check before the main runs (spec §8): one fixed Strike script per arm, the learner trained at a run's budget and read at pre-listed updates; PASS at the first read at or above the arm's mark; a seed FAILS at the half-budget read (update 88 of 176) if it has not learned (R71: "stop early if training does not learn"). Gate files and marks were written before any run (spec §21, §22; D4: frozen with the post-FILL sha256).

## What ran

| Step | Jobs (run folders `runs/2026-12-02_ste_hg_<name>`) | What |
|---|---|---|
| HG.0 pilot | `pilot_4v3`, `pilot_4v3_b`, `pilot_2v1` | training rates at 8,192, 16,384 and 32,768 games, peak memory, one timed evaluation batch; `pilot_4v3` stopped at its cap (exit 3, too small) and was run again as `pilot_4v3_b` |
| HG.3 B12 held line | `b12_2v1`, `b12_4v3` | the best scripts played with their command held 12 ticks (the learner's 0.6 s decision), 1,000 games a cell on L2.9's starts; its results are the committed files `configs/ste_hg/held12_2v1.json` and `held12_4v3.json` and set the marks (§21 D1) |
| HG.1 run 0, win-only | `r0a`, `r0b`, `r0c` (first seeds 170301-170303); `r0a_fu`, `r0b_fu`, `r0c_fu` (follow-up seeds 170311-170313) | reward +1 hold, -1 reach, no shaping, on the frozen gate files; three arms, two seeds each |
| HG.1 run 0, decision 6 = B | `b_r0a`, `b_r0b`, `b_r0c` (first seeds 170401-170403); `b_r0a_fu`, `b_r0c_fu` (follow-up 170411, 170413); `b_r0b_fu` (follow-up 170412) | the same plus the Guard distance reward `shaping_weight = 1.0` (R72; spec §22), on the shaped gate files |
| Refused | `r0r0a`, `r0r0b`, `r0r0c` | launch refused (exit 2) in 1 s: the arm name was typed `R00a`, `R00b`, `R00c`; no GPU time (below) |

The three arms (spec §8): **R0a** 2v1 against strike_high (the positive control; the best Guard script there is guard_mirror_z); **R0b** 4v3 against strike_straight (the script guard_field_z); **R0c** 4v3 against strike_sacrifice (the script guard_mark_edge_z). "Hold" = the 120 s clock ends with no Strike drone inside the zone; "reach" = a Strike drone reaches the zone. A Strike team is the opponents; the Guard team is the learner.

## Settings

- **Game** (all runs): the blocking game, tag off (R68, R69), position noise on (R70 point 1), 2,400 ticks of 0.05 s (120 s), Starling layer on. Sizes 2v1 (R0a) and 4v3 (R0b, R0c).
- **Recipe** (`learner_control.json`, "T41 recipe"): IPPO, 16,384 games at once, 32 decisions of 12 ticks (384 ticks, 19.2 s of game time) a game per update, 6,291,456 game steps an update, learning rate 0.0003, hidden layers 128 and 128, initial log standard deviation -1.6, discount 0.99, GAE lambda 0.95, 5 epochs, 4 mini-batches, entropy 0. **Planned 176 updates** (1,107,296,256 game steps; spec §21 D2); **stopped at update 88** by the half read in every run that ended.
- **Reward**: win-only: +1 for a hold, -1 for a reach. Decision 6 = B adds, for the Guard side, `shaping_weight = 1.0`: each tick w x (the change in the nearest Strike drone's distance to the zone edge, over the arena half-side); the code's form is phi' - phi, not gamma phi' - phi, which pays about 0.26 over a 120 s game at w = 1.0, about twice a hold's discounted +1 (spec §22, draft appendix C; the lead accepted this). Only the nearest Strike drone counts. Holds are still scored win-only.
- **Reads**: at updates [20, 44, 88, 132, 176] (spec §21 D3: ceil(N x 0.11, 0.25, 0.5, 0.75, 1) with N = 176), half read at 88, on run 0's own 1,000 starts (seed 170320, not L2.9's scoring starts). Only 20, 44 and 88 were played in every run that ended: the half-read stop fired at 88. A read passes when the trained hold is at least the mark and "learned" (the Wilson lower bound of the trained hold above the untrained Guard's upper bound, 0.38 % at 0 of 1,000, about 8 holds).
- **Marks** (spec §21 D1; code `exploit.run0_mark`; the lower of the closed-loop share and the held-12 share, minus 0.05):

| Arm | Mark script and cell | Closed loop (L2.9, T123) | Held 12 ticks (B12) | Used | Needs (of 1,000) |
|---|---|---|---|---|---|
| R0a | guard_mirror_z v strike_high | 926 | 637 | held 12 ticks | 587 (closed-loop 876 beside, INFO) |
| R0b | guard_field_z v strike_straight | 394 | 404 | closed loop | 344 |
| R0c | guard_mark_edge_z v strike_sacrifice | 510 | 374 | held 12 ticks | 324 (closed-loop 460 beside, INFO) |

  The decision-rate rule exists because the learner decides every 0.6 s and the scripts every 0.05 s: the same scripts held 12 ticks lose 0.289 (R0a's cell), 0.136 (R0c's) of their hold and gain 0.010 at R0b's (`held12_*.json`, B12 `results.md`).
- **Seeds**: win-only 170301 to 170303 (first) and 170311 to 170313 (follow-up); decision 6 = B 170401 to 170403 and 170411 to 170413; read starts 170320; the pilot records no training seed (main-run seeds C-2v1 170211 to 170213 and T-4v3 170231 to 170233 are in the spec and gate files, not run here).

## Commit, config and time

| Job | Gate file sha256 (`gates.sha256`) | Commit (`code.json`) | Started, ended (+08:00, 2 Dec; `launches.jsonl`) | Exit | GPU-h asked |
|---|---|---|---|---|---|
| `pilot_4v3` | `1caa1dd9b6244e67660d833f5f55b88ffd1802ad659594d38e2a5f4e281b4f40` (4v3, pre-FILL) | `75e253d2` (build merge), empty diff | 09:10:35, 09:24:33 (838 s) | 3 (CAP) | 0.2 |
| `pilot_4v3_b` | same | `75e253d2`, non-empty diff (sha256 `589006af...`, equal to `git diff 75e253d2 750232cc`: the uncommitted HG.0 cap change of `750232cc`, touching `CLAUDE.md`, `configs/ste_learning.toml`, `tests/test_ste_config.py`) | 09:28:36, 09:40:50 (734 s) | 0 | 0.6 |
| `pilot_2v1` | `d63c2c2c249ac470e1afcacfe9581613969441e775d65d577b87f98edad6efd1` (2v1, pre-FILL) | `750232cc` (HG.0 cap 0.3 to 1.0) | 09:41:09, 09:43:23 (134 s) | 0 | 0.4 |
| `b12_2v1` | `317967777b8f85257c0c5622597ca45027b9d9b485af09ff2b9da88aac33da00` | `d8908176` (B12 and §21) | 10:10:32, 10:11:54 (83 s) | 0 | 0.2 |
| `b12_4v3` | `2f9f9dc0e1966f81159aff3111f657a846b7f14c192839b94a5ea8a5c1f140bb` | `d8908176` | 10:12:02, 10:19:48 (467 s) | 0 | 0.3 |
| `r0a`, `r0a_fu` (2v1) | `169eda2ef81c1a3e9c101fc14431bf24c6cc94446798efa8ac2737bcc313b017` (frozen, post-FILL; commit `9bf98c15`) | `9bf98c15`, empty diff | 10:31:17, 10:51:29; 11:26:51, 11:46:27 | 0, 0 | 0.8 each |
| `r0b`, `r0b_fu`, `r0c`, `r0c_fu` (4v3) | `b75c46539f07631c73213ffa82d092a72e3a57f422e4da5f23c00daaba7a8b00` (frozen, post-FILL) | `9bf98c15`, empty diff | r0b 10:31:17, 11:26:19; r0c 10:31:17, 11:10:12; r0b_fu 11:26:51, 12:26:23; r0c_fu 11:26:52, 12:05:59 | 0 each | 1.8 each |
| `b_r0a`, `b_r0a_fu` (2v1, shaped) | `cfdcd679dafbb9563a25aaf784d7c41eccd42e49ecfb75f83e65602b3d852007` (commit `206419f6`) | `5890aaad` (HG.1 cap 8.0 to 16.0), empty diff | 12:13:40, 12:32:12; 12:50:42, 13:09:33 | 0, 0 | 0.8 each |
| `b_r0b`, `b_r0c`, `b_r0c_fu` (4v3, shaped) | `fcd3c19cf3a2668f2d9d5cbbb18e735af854dfa9a6b28458822688212bb4ea4f` (commit `206419f6`) | `5890aaad`, empty diff | b_r0b 12:26:34, 13:26:48; b_r0c 12:14:56, 12:50:13; b_r0c_fu 12:50:42, 13:26:30 | 0 each | 1.8 each |
| `b_r0b_fu` | same shaped 4v3 file | `5890aaad`, empty diff (`code.json`); gate sha `fcd3c19c...` | 13:26:59, 14:05:48 | 0 | 1.8 |

Held-line files (committed, with the post-FILL gate files in the commit `9bf98c15`): `configs/ste_hg/held12_2v1.json` sha256 `4208ffbfe2acfde5e252f3ae73d28d6c2cd4c5b4fd970e5709246ac229a7fd18`, `held12_4v3.json` sha256 `d74b8a3506d9c92991ab69e596c08b4e98113bcbd31c8be45df46f80f389997c`. Shaped gate files (commit `206419f6`; the §22 launch preconditions were added in `13a69481`): shas above; one key differs from the frozen files (`side_overrides.guard = { shaping_weight = 1.0 }`; `tests/test_ste_hg_shaped_gates.py` pins the rest). The win-only rounds ran three jobs at a time on the GPU (siblings, 10:31:17 and 11:26:51); the shaped jobs were staggered (`b_r0a` 12:13:40, `b_r0c` 12:14:56, `b_r0b` 12:26:34, then `b_r0a_fu` and `b_r0c_fu` 12:50:42), two or three overlapping at different times. Effective seconds of all of these include sharing.

## Pilot (HG.0, INFO, no pass mark; controls gated)

| Size | Games | Game steps/s | s an update | Peak reserved (GiB) |
|---|---|---|---|---|
| 2v1 (`pilot_2v1`) | 8,192 / 16,384 / 32,768 | 546,398 / 1,065,012 / 2,092,829 | 5.8 / 5.9 / 6.0 | 0.88 / 2.05 / 4.23 |
| 4v3 (`pilot_4v3_b`) | 8,192 / 16,384 / 32,768 | 232,655 / 431,556 / 806,817 | 13.5 / 14.6 / 15.6 | 1.22 / 3.00 / 6.48 |

One evaluation batch took 47.5 s at 2v1 (15 cells) and 309.5 s at 4v3 (16 cells; the first 4v3 attempt measured 384.0 s for its controls batch and 434.7 s for the timing batch before reaching its cap). Every pilot control PASS (`pilot.json`). The spec's choice of 16,384 games and 176 updates followed (14.6 s an update at 4v3, 5.9 s at 2v1; gate file comment).

## B12 held line (HG.3, INFO; hold-1 control gated)

Controls PASS in both (`ctl_hold1_band`, `ctl_paired_starts`, `tags_one_for_one`, `no_nonfinite_actions`). Holds of 1,000, closed loop (L2.9 reference) / hold 1 (this run) / held 12 ticks:

| Cell | Closed loop | Hold 1 | Held 12 |
|---|---|---|---|
| 2v1 guard_mirror_z v strike_high (R0a's) | 926 | 929 | 637 |
| 2v1 guard_mirror_z v strike_low | 830 | 835 | 545 |
| 2v1 guard_mirror_z v strike_straight, v strike_flank | 1,000, 1,000 | 1,000, 1,000 | 1,000, 1,000 |
| 4v3 guard_field_z v strike_straight (R0b's) | 394 | 400 | 404 |
| 4v3 guard_mark_edge_z v strike_sacrifice (R0c's) | 510 | 481 | 374 |
| 4v3 guard_mark_edge_z v strike_straight / flank / high / low / converge | 128 / 516 / 288 / 280 / 885 | 131 / 516 / 291 / 280 / 880 | 122 / 514 / 251 / 215 / 883 |

So the decision rate costs the scripts 0.285 to 0.289 at 2v1's two hard cells and 0.136 at R0c's cell, and nothing at R0b's: scripts held 12 ticks hold about as often as the closed-loop scripts at R0b's cell and lose 0.136 to 0.289 elsewhere; no learned team was played in B12 (`results.md` of each run).

## Controls

Every control PASS in every run of run 0 (`controls.json`; 8 of 8 at 2v1, 7 of 7 at 4v3, which has no K6): `ctl_reference_replay` (the mark script replayed in its cell on the run's device, inside its band around the L2.9 reference: R0a 929 v 926 (band 41), R0b 399 v 394 (77), R0c 505 v 510 (79)), `ctl_untrained_is_still` (untrained Guard v zero script: 0 holds, 1,000 reaches), `ctl_untrained_holds_at_most` (K6, 2v1 only: 0 holds of 1,000, at most 50), `ctl_paired_starts`, `tags_one_for_one`, `no_nonfinite_actions` and `no_nonfinite_actions_read` (0 non-finite actions in any update of any run), `ctl_trained_against` (every update played the arm's Strike script). Every ended training game was a reach (`games_ended` = `reaches` in every update of every run); 0 of the ended training games was a hold. `ste_hg_b_r0b_fu`: all 7 of 7 PASS (`ctl_reference_replay`, `ctl_untrained_is_still`, `ctl_paired_starts`, `tags_one_for_one`, `no_nonfinite_actions`, `no_nonfinite_actions_read`, `ctl_trained_against`), exit 0.

## Results: run 0, win-only reward (frozen gate files; FAIL in all three arms)

| Run | Arm, seed | Mark script's holds of 1,000 -> holds needed | Holds of 1,000 at updates 20 / 44 / 88 | Half-read verdict | INFO: mean training game length (s) at 20 / 44 / 88 | GPU-h asked | Effective time |
|---|---|---|---|---|---|---|---|
| `ste_hg_r0a` | R0a, first 170301 | 637 (held 12 ticks) -> 587 (closed-loop 876, INFO) | 0 / 0 / 2 | FAIL: not learned at update 88 | 4.28 / 5.13 / 10.73 | 0.8 | 1,211 s (0.34 h) |
| `ste_hg_r0a_fu` | R0a, follow-up 170311 | 637 (held 12 ticks) -> 587 | 0 / 0 / 0 | FAIL: not learned at update 88 | 4.21 / 5.13 / 9.51 | 0.8 | 1,174 s (0.33 h) |
| `ste_hg_r0b` | R0b, first 170302 | 394 (closed loop) -> 344 | 0 / 0 / 0 | FAIL: not learned at update 88 | 3.69 / 4.56 / 5.08 | 1.8 | 3,301 s (0.92 h) |
| `ste_hg_r0b_fu` | R0b, follow-up 170312 | 394 (closed loop) -> 344 | 0 / 0 / 0 | FAIL: not learned at update 88 | 3.68 / 4.58 / 5.13 | 1.8 | 3,571 s (0.99 h) |
| `ste_hg_r0c` | R0c, first 170303 | 374 (held 12 ticks) -> 324 (closed-loop 460, INFO) | 0 / 0 / 0 | FAIL: not learned at update 88 | 6.73 / 8.72 / 11.0 | 1.8 | 2,333 s (0.65 h) |
| `ste_hg_r0c_fu` | R0c, follow-up 170313 | 374 (held 12 ticks) -> 324 | 0 / 0 / 0 | FAIL: not learned at update 88 | 6.65 / 8.59 / 10.96 | 1.8 | 2,346 s (0.65 h) |

Holds are on run 0's own 1,000 starts (read seed 170320); the untrained Guard holds 0 of 1,000 in every cell. R0a's first seed held 2 of 1,000 at update 88 (Wilson lower bound 0.0005, not above the untrained upper bound 0.0038); every other read in every run holds 0. Training game length (INFO, no gate): mean over the games that ended in the update, 16,384 x 384 / games ended, in seconds at 20 ticks a second (computed from `train_log.jsonl`, `games_ended_per_update.csv`; the win-only runs did not print it). It counts ended games only, so it leans short.

**Arm verdicts (win-only, `run0_arm.json`):** R0a FAIL (seeds 170301 and 170311), R0b FAIL (170302, 170312), R0c FAIL (170303, 170313). Each first seed was INCONCLUSIVE until its follow-up seed also failed (spec §8).

## Results: run 0, decision 6 = B (shaped gate files)

| Run | Arm, seed | Mark script's holds of 1,000 -> holds needed | Holds of 1,000 at updates 20 / 44 / 88 | Half-read verdict | INFO: mean training game length (s) at 20 / 44 / 88 | GPU-h asked | Effective time |
|---|---|---|---|---|---|---|---|
| `ste_hg_b_r0a` | R0a, first 170401 | 637 (held 12 ticks) -> 587 (closed-loop 876, INFO) | 0 / 0 / 0 | FAIL: not learned at update 88 | 4.09 / 5.15 / 6.16 | 0.8 | 1,111 s (0.31 h) |
| `ste_hg_b_r0a_fu` | R0a, follow-up 170411 | 637 (held 12 ticks) -> 587 | 0 / 0 / 0 | FAIL: not learned at update 88 | 4.06 / 5.07 / 6.08 | 0.8 | 1,130 s (0.31 h) |
| `ste_hg_b_r0b` | R0b, first 170402 | 394 (closed loop) -> 344 | 0 / 0 / 0 | FAIL: not learned at update 88 | 3.61 / 4.35 / 5.08 | 1.8 | 3,613 s (1.00 h) |
| `ste_hg_b_r0b_fu` | R0b, follow-up 170412 | 394 (closed loop) -> 344 | 0 / 0 / 0 | FAIL: not learned at update 88 | 3.59 / 4.27 / 5.07 | 1.8 | 2,328 s (0.65 h) |
| `ste_hg_b_r0c` | R0c, first 170403 | 374 (held 12 ticks) -> 324 (closed-loop 460, INFO) | 0 / 0 / 0 | FAIL: not learned at update 88 | 6.13 / 7.61 / 9.24 | 1.8 | 2,116 s (0.59 h) |
| `ste_hg_b_r0c_fu` | R0c, follow-up 170413 | 374 (held 12 ticks) -> 324 | 0 / 0 / 0 | FAIL: not learned at update 88 | 6.11 / 7.35 / 9.05 | 1.8 | 2,147 s (0.60 h) |

**Arm verdicts (decision 6 = B):** R0a FAIL (170401 and 170411), R0c FAIL (170403 and 170413), R0b FAIL (170402 and 170412; final, the follow-up failed the half read: `run0_arm.json` says "arm FAIL (final)"). All three arms FAIL on both seeds; by R72 every arm goes to A (the scripts are the answer for this recipe).

## Training game length and the half read (INFO)

Mean training game length at update 1 (win-only runs, from the log): R0a 3.85 s, R0b 3.69 s, R0c 4.85 s. At update 88: win-only R0a 10.73 s (first seed) and 9.51 s (follow-up), R0b 5.08 and 5.13 s, R0c 11.00 and 10.96 s; decision 6 = B R0a 6.16 and 6.08 s, R0b 5.08 and 5.07 s, R0c 9.24 and 9.05 s. The shaped runs' printed values equal the same formula (`learner_control.json` `train_game_length_s`). A hold needs 120 s and the hold share cannot exceed the mean length over 120 s (R0a at update 88: at most 0.089 win-only, 0.051 shaped, mean-based; an upper bound, not an estimate), against marks of 0.324 to 0.587. The safety filter's share of drone ticks grew in every run (update 1 to 88: R0a 0.05 to 0.52-0.56 win-only and 0.36-0.37 shaped; R0b 0.40 to 0.64-0.66 win-only and 0.66 shaped; R0c 0.36 to 0.60-0.61 win-only and 0.40 shaped; `games_ended_per_update.csv`); that the Guard drones crowd close is an inference and was not checked in the clips.

## What it means

The learner moved: mean training game length rose in all three arms (R0b least: 3.69 to 5.08 s, first seed) and it was still lengthening in R0a (3.85 s at update 1 to 10.73 s at update 88 in the first win-only seed). It never held the zone for 120 s in a counted read, in any arm, under either reward. B made games shorter than the win-only reward in R0a (6.1 s against 9.5 to 10.7 s at update 88) and R0c (9.0 to 9.2 s against 11.0 s), and made no difference in R0b (5.08 and 5.07 s under B against 5.08 and 5.13 s win-only). Likely mechanism, not tested by a control: the win-only +1 never occurs in training (0 holds in all ended games), so the learner only gets "reach later is less bad"; B's distance term did not turn that into holds in 88 updates. The pre-registered rule of R72 reads the result: an arm that fails B on both seeds goes to A, the scripts are the answer for that arm. R0a (2v1) and R0c (4v3 against strike_sacrifice) have reached that point. At 2v1 the scripts already hold (L2.9, L2.10); at 4v3 no script holds the zone (L2.9), and this run 0 gives no trained Guard team that does. R0b's second B seed (170412) also failed, so the 4v3 strike_straight arm reached that point too: **run 0 FAIL in every arm, under win-only and under B, and by R72 the HG task ends at A for this recipe**. Under spec §14 rule 2 the R0a FAIL means no main or control run (and an R0b or R0c FAIL stops T-4v3). This is not evidence that no training method can hold the zone: it is this recipe, these two rewards, this budget. What follows is the owner's choice, not this record's.

## Limits

- One recipe (T41 recipe, IPPO, discount 0.99), one learner, one network size (128 and 128), 16,384 games, **a 176-update budget stopped at 88 updates by the half read** (R71's early stop; spec §8 notes that a slow learner can still reach a mark later). Whether it would hold at 176 updates, or at thousands, is not known: the draft's log-linear fits (appendix A) put R0a's mean game length at the mark's level between about update 134 and 193 and R0b and R0c far beyond 176, and those fits are trends, not forecasts.
- Decision 6 = B is one reward form, phi' - phi (not gamma phi' - phi), and only the nearest Strike drone; at 4v3 a decoy could hide a flank drone. w = 1.0 was fixed from the Strike side's precedent, never tuned. A third reward (C a longer discount, D a shorter-game curriculum) was not tried; R72 pre-registered "no third reward".
- Reads count holds on 1,000 starts; the reach-time distribution was not stored, so "delays" rests on mean training game length of ended games, which leans short.
- Two seeds an arm, one first and one follow-up; marks are compared unpaired to scripts played on L2.9's starts (SD of the difference about 0.022 near p = 0.4, spec §8).
- Not evidence that no training method can hold the zone at 4v3: it shows that this recipe, with these two rewards, at this budget, did not learn it in run 0. Not a tier 2 or flight result; the tier 2 cross-check (HG.4) was not run.

## GPU-hours

Measured from `launches.jsonl` (launch to end) and `progress.json` (effective seconds; three jobs side by side, so effective seconds sum to more than the GPU's busy time). Pilot: 838 + 734 + 134 = 1,706 s (0.474 h); B12: 83 + 467 = 550 s (0.153 h). Win-only run 0: six jobs, 13,936 effective seconds (3.87 h) in two rounds of three, the GPU busy 3,302 s + 3,572 s = 6,874 s (1.91 h wall; first seeds 10:31:17 to 11:26:19, follow-ups 11:26:51 to 12:26:23). Decision 6 = B: six jobs, 12,445 effective seconds (3.46 h: the five jobs that shared the GPU, 10,117 s, plus `b_r0b_fu`, 2,328 s); the GPU busy 12:13:40 to 13:26:48 = 4,388 s (1.22 h wall) for the first seeds and the two follow-ups, then `b_r0b_fu` 13:26:59 to 14:05:48 (2,329 s wall, 2,328 s effective), so 12:13:40 to 14:05:48 = 6,728 s (1.87 h) in all. `b_r0b_fu` started after `b_r0c_fu` (13:26:30) and `b_r0b` (13:26:48) ended, so it ran alone: its effective seconds are not comparable with `b_r0b`'s 3,613 s, which shared the GPU. HG.1 effective total: win-only 13,936 + decision 6 = B 12,445 = 26,381 s (7.33 h), under the 16.0 cap; with HG.0 (0.47 h) and HG.3 (0.15 h) about 8.0 GPU-h effective today (a per-job sum; the union-of-intervals count is lower). Asked (job ledger): pilot 0.2 + 0.6 + 0.4 = 1.2, B12 0.2 + 0.3 = 0.5, win-only 8.8, decision 6 = B 8.8; the three refused launches are listed as 0.8 + 1.8 + 1.8 and used 0. The asked hours are a per-job sum (win-only 8.8 + decision 6 = B 8.8 = 17.6 against the 16.0 cap), not a budget draw; HG.1's budget counts the union of GPU intervals (`ste/budget.py`); on effective seconds HG.1 used 7.33 h against 16.0 (above). Its cap was raised 8.0 to 16.0 on 2 Dec for decision 6 = B (commit `5890aaad`; lead's cap, no owner limit (R71)). HG.0's cap was raised 0.3 to 1.0 after the first 4v3 pilot (commit `750232cc`). The `ste_job.py status` budget lines printed at writing are the L1 + L2 and LS budgets only (used 7.169 of 13.0 and 5.097 of 200.0 GPU-h); no HG line is printed there, so the HG hours above are from the run folders.

## Deviations and incidents

- **Pilot cap too small, re-run.** The first 4v3 pilot (`pilot_4v3`, asked 0.2 GPU-h) spent its cap on the controls batch (384 s) and the timing batch (435 s) and stopped (exit 3, CAP) before any rate point. The lead raised HG.0's cap 0.3 to 1.0 and re-ran 4v3 as `pilot_4v3_b` (asked 0.6) and 2v1 as `pilot_2v1` (asked 0.4). `pilot_4v3_b` ran with a non-empty working-tree diff on commit `75e253d2` (diff sha256 `589006af...`); that hash equals `git diff 75e253d2 750232cc`, so the diff is the HG.0 cap change committed 9 s after launch as `750232cc` (launch 09:28:36, commit 09:28:45). The spec's pilot estimate was at most 0.1 GPU-h each (cap 0.2); the 4v3 evaluation batch alone took 5 to 6.5 minutes (309.5 s and 384.0 s).
- **Refused launch.** `r0r0a`, `r0r0b`, `r0r0c` (10:31:03) were refused in 1 s (exit 2: "a Guard run 0 names its arm", got `R00a`, `R00b`, `R00c`): a typo in the launch script's arm name. No GPU time, no training. The jobs were launched again as `r0a`, `r0b`, `r0c` at 10:31:17. The refused rows stay in the job ledger.
- **Host name.** The run folders' `results.json` and `pilot.json` carry the machine's host name; none is copied here. The committed copies `configs/ste_hg/held12_*.json` carry a generic host label (`rtx5090-workstation`), so they differ from the run folders' `results.json` in that field (the sha256 pinned in the gate files is the committed file's).
- **B12 built and run before run 0.** After the Opus advisor agent's read of the gate files (not the built-in advisor tool), the lead's amendment (spec §21, D1 to D5) made the marks depend on a held-12-tick line; B12 (`scripts/ste_hg_held_line.py`) was built, passed one QC round, and run on commit `d8908176` before the FILL and freeze (`9bf98c15`). Run 0's marks therefore came from B12, not from the closed-loop cells alone (R0a and R0c use the held share).
- **Order of the decision 6 launch.** Spec §22 asked for the shaped files to go live "only after the win-only follow-up seeds have ended". `b_r0a` (12:13:40) and `b_r0c` (12:14:56) started while `r0b_fu` was still running (ended 12:26:23). `r0b_fu`'s own `code.json` records `9bf98c15` with no change, and its result is read as recorded; whether the working tree changed under the running process was not checked. `r0a_fu` and `r0c_fu` had ended by 12:05:59, so only R0b's win-only follow-up was still open; `b_r0b` started 12 s after `r0b_fu` ended. Who accepted the order deviation is not recorded in the sources read here.
- **Jobs side by side.** The two win-only rounds ran three jobs at once (`--allow-siblings`); the shaped jobs overlapped two or three at a time (staggered starts, see above). The rates quoted in the draft's appendix E are of that kind.
- **Half read, not full budget.** Every seed ended at update 88 of 176 by the half-read stop, so the reads at updates 132 and 176 were never played (spec §8; by design).
- The first-seed run folders' `run0_arm.json` say INCONCLUSIVE (written before the follow-up); the arm verdicts above are those of the follow-up folders.

## Clips

The 22 two-dimensional clips (top view; game 0 and game 1 of each finished run, recorded inside the run; each 0.06 to 0.35 MB) are in `records/evidence/2026-12-02_ste_hg_run0/`, named `ste_hg_<run>_<file>`. They are the two first kept games of each run and show **reaches**: no counted read of any run held, so no hold clip exists. The three-dimensional clips (HG.5) were not made.

![R0a first seed 170301, game 0, reach at 32.6 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0a_blocking_s1_guard_game0_reach.gif)

![R0a first seed 170301, game 1, reach at 5.1 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0a_blocking_s1_guard_game1_reach.gif)

![R0a follow-up seed 170311, game 0, reach at 9.6 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0a_fu_blocking_s1_guard_game0_reach.gif)

![R0a follow-up seed 170311, game 1, reach at 3.5 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0a_fu_blocking_s1_guard_game1_reach.gif)

![R0b first seed 170302, game 0, reach at 9.5 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0b_blocking_s1_guard_game0_reach.gif)

![R0b first seed 170302, game 1, reach at 3.1 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0b_blocking_s1_guard_game1_reach.gif)

![R0b follow-up seed 170312, game 0, reach at 9.6 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0b_fu_blocking_s1_guard_game0_reach.gif)

![R0b follow-up seed 170312, game 1, reach at 3.1 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0b_fu_blocking_s1_guard_game1_reach.gif)

![R0c first seed 170303, game 0, reach at 14.0 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0c_blocking_s1_guard_game0_reach.gif)

![R0c first seed 170303, game 1, reach at 12.7 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0c_blocking_s1_guard_game1_reach.gif)

![R0c follow-up seed 170313, game 0, reach at 13.0 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0c_fu_blocking_s1_guard_game0_reach.gif)

![R0c follow-up seed 170313, game 1, reach at 14.6 s](evidence/2026-12-02_ste_hg_run0/ste_hg_r0c_fu_blocking_s1_guard_game1_reach.gif)

![R0a first seed 170401, game 0, reach at 8.7 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0a_blocking_s1_guard_game0_reach.gif)

![R0a first seed 170401, game 1, reach at 3.4 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0a_blocking_s1_guard_game1_reach.gif)

![R0a follow-up seed 170411, game 0, reach at 11.1 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0a_fu_blocking_s1_guard_game0_reach.gif)

![R0a follow-up seed 170411, game 1, reach at 3.5 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0a_fu_blocking_s1_guard_game1_reach.gif)

![R0b first seed 170402, game 0, reach at 8.0 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0b_blocking_s1_guard_game0_reach.gif)

![R0b first seed 170402, game 1, reach at 3.0 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0b_blocking_s1_guard_game1_reach.gif)

![R0c first seed 170403, game 0, reach at 8.1 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0c_blocking_s1_guard_game0_reach.gif)

![R0c first seed 170403, game 1, reach at 7.8 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0c_blocking_s1_guard_game1_reach.gif)

![R0c follow-up seed 170413, game 0, reach at 5.6 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0c_fu_blocking_s1_guard_game0_reach.gif)

![R0c follow-up seed 170413, game 1, reach at 12.2 s](evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0c_fu_blocking_s1_guard_game1_reach.gif)

## Evidence in this folder

`records/evidence/2026-12-02_ste_hg_run0/`: `reads_per_run.csv` (every read of the 11 runs finished when the folder was first written; `b_r0b_fu` ended later: its two GIFs were added, its reads and per-update rows are in its run folder, not in the CSV and JSON files: holds, mark script's holds, untrained holds, mark, learned, pass, computed game length), `games_ended_per_update.csv` (every update of every run with a log: games ended, reaches, mean training game length, safety-filter share, non-finite actions; 968 rows), `run_summary.json` (per run: arm, seed, verdicts, updates, asked cap, effective seconds, wall seconds, gate sha256 (12 characters), commit, controls, mark), and the 22 GIFs (2.9 MB in all). **Skipped:** `train_log.jsonl`, `learner_control.json`, `controls.json`, `job.log`, `cmd.txt` and the `checkpoint` files of each run (they carry absolute paths and the host name, or are large; they stay in the run folders, RTX 5090 only); the two pilot and two B12 `results.md` files (their numbers are in the tables above); `ste_hg_b_r0b_fu`'s CSV and JSON rows (it ended after the copy); the policy files (`agent_final.pt`, never exported: no run passed).

## Reviews

None yet.
