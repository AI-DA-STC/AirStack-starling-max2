INTERNAL · spec of the R70 point 5 training (route 1, velocity policy, Guard team, trained only where the height scripts fail), written before any of its runs; FROZEN for the build by the lead's review, 2 Dec 2026 (draft, L2.9 fill, two review rounds of two Sonnet reviewers each; the pilot's numbers are pinned before run 0); the numbers that rest on L2.9's read are filled from its cells (§3, §8, §9); the pilot's numbers stay OPEN until the pilot · links: [HEIGHT_GUARD_DESIGN.md](HEIGHT_GUARD_DESIGN.md) §2-§8, [HG_TASK_PLAN.md](HG_TASK_PLAN.md), [L2_9_SPEC.md](L2_9_SPEC.md) (decision table, lead's review), [record L2.9](../../records/2026-12-02_ste_l29_ratio_noise_record.md), [record L2.10](../../records/2026-12-02_ste_l210_height_tier12_record.md), [L3_L6_PIPELINE_SPEC.md](L3_L6_PIPELINE_SPEC.md), [pipeline record](../../records/2026-11-25_ste_l3_l6_pipeline_record.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R68-R71

# Route 1 height-guard training (R70 point 5): spec

**Status: DRAFT v2.1 (L2.9 filled, review round 2 applied), 2 Dec 2026.** Not frozen: "FROZEN for the build by the
lead's review" only after the lead's review of this version. One review round applied to v1 ("Review round 1", end);
the L2.9 fill and the lead's calls under R71 are listed in "v2: L2.9 fill", end; two reviewers' findings on v2 and the
answers in "Review round 2", end. Written by the architect (Opus 5.5) on branch
`train-hg-spec`, CPU reading only: nothing built, launched or run. L2.9 has read (T121-T124, record reviewed by two
reviewers); its cells fill §3, §8 and §9 here, computed from `runs/2026-12-02_ste_l29_main/cells/r<size>__b00.json`
(RTX 5090 run folder, not in git) and checked against the record's tables. Still OPEN until the pilot / test T8 and
pinned before run 0: `GAME_STEPS`, `RUN0_READS`, `CAP_<size>`, `REPLAY_TOL`. Paths from `svg_training/`. Labels: FIXED (a ruling or the code), MEASURED (a record or file),
PROPOSED (with a reason), OPEN (the owner's or the lead's, named), UNVERIFIED (not checked). Training simulator, tier 1
(fast engine, Starling layer on, position noise on) unless said; observed in the training simulator only.

## In plain words
- With 1 cm of position noise the height-matching scripts defend 2v1 and 3v2 but not 4v3 (L2.9, T123: best script's
  worst hold 60.3 %, 69.3 %, 12.8 % against all eight Strike scripts). This training asks whether a trained Guard team
  defends 4v3, where no script does.
- At 4v3 no script covers both hard attackers. guard_mark_edge_z, the best by maximin, holds 128 of 1,000 against
  strike_straight; guard_field_z holds 394 against strike_straight but 0 against strike_sacrifice; guard_mirror_z 170
  and 52. Even picking the best script for each attacker separately leaves 394 against strike_straight. So the pass mark
  at 4v3 is "defended" itself (at least 531 of 1,000 on the Wilson lower bound in the worst pool cell), not "within m of
  the script", which a copy of the script would meet.
- 2v1, which the scripts defend, is trained too, as a control: the learner must reach the best script's level there
  (guard_mirror_z, worst pool hold 830 of 1,000, against strike_low), else its 4v3 result means nothing.
- Order: three short "run 0" checks first, one fixed attacker each: 2v1 against strike_high, 4v3 against strike_straight
  and 4v3 against strike_sacrifice (the two attackers that break the 4v3 scripts). If the learner does not learn there
  (after one follow-up seed), stop. Then 3 seeds per size, scored on L2.9's own starts against L2.9's own script cells.
- Win-only reward (+1 hold, -1 reach), no shaping, as T114 is scored. The two late-switch attackers are never seen in
  training, only in scoring, and are not in any gate (an INFO line). The policy decides every 0.6 s, the scripts every
  0.05 s: a known handicap, read beside the result (§5). Before any trained result goes on a reader page: a tier 2
  (Isaac Lab) check.
- No owner limit on GPU-hours (R71: "as in no need for the cap limit , just train whatever"); each job still carries a
  cap the lead sets from the pilot. Estimate 3.5-5.5 GPU-h.

## 1. Question
At each size on the training list (§3), does a route 1 Guard team (velocity commands, IPPO), trained by win-only reward
against a pool of scripted Strike teams, **defend** (worst hold over the size's gated Strike scripts (§3), Wilson 95 % lower bound
≥ 50 %, 1,000 games a cell on L2.9's starts of that size) in at least 2 of 3 seeds? And at the control size, does it
reach the best script (no drop beyond m)? Gated per size; everything else INFO.

## 2. What is fixed, and the design note's decisions

| Item | Status | Source |
|---|---|---|
| Main game: blocking game, tag off, full 3-D in the 0.5-1.8 m band | FIXED | R68, R69 (1) |
| Train Guard teams that cover height at n = x + 1 | FIXED | R69 (2) |
| Every gated run plays with position noise; noiseless = INFO only | FIXED | R70 (1), `ste/noise_rule.py` |
| Route 1 (velocity), only where the scripts fail, "likely 4v3 plus a 2v1 control" | FIXED | R70 (5) |
| No owner GPU-h limit; per-job cap set by the lead from pilots, recorded "lead's cap, no owner limit (R71)"; hours above L1 + L2's 13 booked to this task and shown in every status | FIXED | R71 |
| Gates before runs; run 0 first, stop early if it does not learn; the spec carries the design note's §4 and §7 decisions before launch | FIXED | R71 |
| Design decision 1 (order: scripts, then route 1) | FIXED by R70's plan (L2.8 → L2.10 → L2.9 → training) | HG_TASK_PLAN |
| Design decision 2 (margin m below the best script) | **`M_MARGIN` = 0.03 (option B, R64's middle): lead's call under R71, owner to review (morning digest).** Options were A 0.02, B 0.03, C 0.05. Used at the control size only (§10). Chance that a perfect copy of the script still fails the no-drop gate (PROPOSED estimate from L2.9's 2v1 cells, §10): per seed about 0.11 / 0.035 / 0.001, per size (2 of 3) about 0.034 / 0.004 / < 0.001; 0.03 keeps the size's false fail under 1 % while still catching a 0.05 drop | design §4, §7; L2.9 cells |
| Design decision 3 (late-switch scripts) | **A: held out of training, scored only, not gated (INFO line, §12): lead's call under R71, owner to review (morning digest).** L2.9 row 3 did not fire at any R69 size (record, decision table), so no size puts them in its gated set | design §3; L2.9 record |
| Design decision 4 (budget) | FIXED by R71 (supersedes the 8.0 cap asked) | R71 |
| Design decision 5 (tier 2 cross-check) | **A: tier 2 before any trained result goes on a reader page (§13): lead's call under R71, owner to review (morning digest).** Run 0 and the main runs do not wait for it; the reader page does | design §5 |
| Design decision 6 (reward) | **A: win-only first: lead's call under R71, owner to review (morning digest).** A shaped arm only if run 0 fails, and then the owner rules (§14) | design §7 |
| `HELD_OUT_GATED` | **no: lead's call under R71, owner to review (morning digest).** The pool lacks late attackers by design (decision 3A), so gating them would test generalisation, not the trained skill | §4 |

**Where this spec departs from the design note (listed for the owner, R71: the spec carries §4 and §7 before launch).**

| Design note says | This spec | Why |
|---|---|---|
| §4 Stage T (ii): no drop below B(size) at **each** size | gated at the control size only; printed at a trained size | at a trained size the gated set's bar is below "defended" (L2.9 row 2: "not defended or cannot tell", i.e. ≤ 530 of 1,000; at 4v3 it is 128, "not defended", upper bound under 50 %), so gate (iii) "defended" (≥ 531) already implies no drop; true in every branch of §3 |
| §2: training judged on the held-out late-switch attackers | INFO line, not gated (`HELD_OUT_GATED` = no, lead's call under R71); L2.9 row 3 did not fire, so no size gates them (§3) | a control failure on an unseen attacker would be ambiguous, and 2v1's late cells are where tier 1 reads up to 0.38 below tier 2 (§4) |
| §4 K1: T114 replay game for game | K1-r: L2.9's best-script cells replayed within a band, counts only (§11) | the noise stream is drawn over the whole batch (`models/estimator_effect.py:124`, `:179-186`), so another batch shape draws other noise per game |
| §4 K2 (`_z` with vertical zeroed equals its parent) | not run | a check of the scripts, not of a trained team; L2.9 / L2.10 carry it for the scripts that set the bars |
| §4 K3 (stand-still Strike never reaches), K4 (reach fires) | not re-run per job; inherited | properties of the game file, whose sha256 K1-s pins: L2.9 runs both on this file (`ctl_stand_still_*`, `ctl_reach_fires_*`, `L2_9_SPEC.md` controls) and L2.10 ran both at 2v1, 3v2, 4v3 |
| §4 INFO robustness: Strike start +1 mm, +10 mm, ±0.3 m; slow-vertical bracket | not carried; only the σ brackets (§12) | the training driver has no start-offset groups (the sweep driver's `strike_start_dz_m`); a later INFO task if the owner wants it |
| §4 Defended over "the six Strike scripts" | over the size's gated set (§3) | L2.9 row 3 can put the late scripts in the gated set |

## 3. Sizes and arms
**Which sizes train: filled from L2.9's read** (L2.9 record, "The pre-registered decision table, applied"; reading 1,
Wilson lower bound; `L2_9_SPEC.md`, "What would change the decision"):

| Size | L2.9 reading 1 (best script, hardest Strike, hold of 1,000, Wilson 95 %) | Row | Here |
|---|---|---|---|
| 2v1 | guard_field_z v strike_late_low, 603 (57.2-63.3 %), defended | 1 | `CONTROL_SIZE` |
| 3v2 | guard_field_z v strike_late_low, 693 (66.4-72.1 %), defended | 1 | not trained |
| 4v3 | guard_mark_edge_z v strike_straight, 128 (10.9-15.0 %), not defended in readings 1, 2 and 3 | 2 | `TRAIN_SIZES` |

- **`TRAIN_SIZES` = [4v3]** (MEASURED word, L2.9 row 2: "not defended or cannot tell: the size goes on the training
  list"). Rows 3 to 6 do not fire at 4v3 (record): reading 2 (without the late scripts) and reading 3 (without the four
  vertical scripts) are both 128 of 1,000, not defended, so the failure is neither the late nor the vertical attackers
  alone, and no L2.10 tier 2 gap above 0.10 exists at 4v3. Label carried to every 4v3 result: tier 1 only for
  guard_mark_edge_z and the strike_sacrifice cells (L2.10 played only guard_field_z at 4v3, against five Strike scripts).
- **Gated set per size (FIXED by L2.9's rows):** row 2 alone fired at 4v3, so its gated set is the pool (§4) and the late
  scripts are held out (decision 3A); the control size is defended in reading 1, so its gated set is the pool too. The
  row-3 and row-4 branches of v1 (late scripts gated; owner first) did not occur and are kept only as the rule. At both
  sizes the best script's worst hold over the gated set is the reading 2 number (the pool is reading 2's set at 4v3, and
  at 2v1, where sacrifice and converge are not played): 4v3 128 of 1,000, "not defended", so gate (iii) "defended"
  implies no drop below it (§10).
- **`CONTROL_SIZE` = 2v1** (MEASURED word; the choice, and 3v2 not trained: lead's call under R71, owner to review
  (morning digest)): the smallest R69 size L2.9 reads "defended" (lower bound
  57.2 % in reading 1, 80.5 % on the pool). 3v2 is defended too (66.4 %) and not trained: one control size is enough to
  show the learner reaches a script's level, and 2v1 is the cheaper (L2.9's batches, `game_steps_per_s` of the cell
  files: 2v1 1.75 M game-steps/s against 3v2 1.19 M; 4v3 0.38 M).
- 1v1, 2v2, 3v3 and the other sizes are not R69 sizes and are not trained here (2v2 26.0 %, guard_field_z 260 of 1,000;
  3v3 4.3 %, guard_mirror_z 43; not defended: the ratio table only; `cells/r2v2__b00.json`, `r3v3__b00.json`; the 3v2
  row above from `r3v2__b00.json`).

| Arm | Size | Opponent in training | Seeds | Gated |
|---|---|---|---|---|
| R0a run 0 (K5, positive control) | 2v1 | strike_high, fixed | 1 (+1 follow-up, §8) | yes: §8 |
| R0b run 0 (K5, level blocking at 4v3) | 4v3 | strike_straight, fixed (of the six pool attackers, the one against which even the best script on it holds least: guard_field_z 394) | 1 (+1 follow-up, §8) | yes: §8 |
| R0c run 0 (K5, the sacrifice attack at 4v3) | 4v3 | strike_sacrifice, fixed (guard_field_z 0, guard_mirror_z 52; best on it guard_mark_edge_z 510) | 1 (+1 follow-up, §8) | yes: §8 |
| T-4v3 main | 4v3 | the 4v3 pool (§4) | 3 | yes: §10 |
| C-2v1 control | 2v1 | the 2v1 pool (§4) | 3 | yes: §10 |
| Shaped arm (decision 6 = B, R72) | 2v1 and 4v3: run 0 arms R0a, R0b, R0c re-run under B, then C-2v1 and T-4v3 under B if run 0 passes | the arm's script (run 0) or the pool, as above; Guard trained with `side_overrides.guard = { shaping_weight = 1.0 }` | run 0 R0a 170401, R0b 170402, R0c 170403 (+ follow-ups 170411-170413); main and control 1705xx | yes: §8 and §10 unchanged, holds scored win-only; files `configs/ste_hg/route1_{2v1,4v3}_shaped_gates.toml` (§22) |

One gate file per size (the format carries one `[run] size`, `configs/ste_l3/velocity_gates.toml` `[run]`).

## 4. Opponents
- **Pool (PROPOSED, R69):** at 4v3 strike_straight, strike_flank, strike_high, strike_low, strike_sacrifice,
  strike_converge; at 2v1 the first four (sacrifice and converge fly as straight at one Strike drone and are not played,
  as L2.9). One drawn per game, uniform, by `ste/pool.OpponentPool` (game identity draw, `ste/pool.py:57`).
- **The 4v3 pool and its two hard attackers (L2.9 cells, 4v3, hold of 1,000):**

  | Guard script | straight | flank | high | low | sacrifice | converge | worst |
  |---|---|---|---|---|---|---|---|
  | guard_mirror_z | 170 | 414 | 280 | 266 | 52 | 864 | 52 (sacrifice) |
  | guard_mark_edge_z | 128 | 516 | 288 | 280 | 510 | 885 | **128 (straight)** |
  | guard_field_z | 394 | 809 | 434 | 434 | 0 | 940 | 0 (sacrifice) |
  | best script per attacker | 394 (field_z) | 809 | 434 | 434 | 510 (mark_edge_z) | 940 | 394 |

  The scripts trade strike_straight against strike_sacrifice: the script that holds most against one holds least or
  little against the other. Both are in the pool, so the gate's worst cell (§10) reads both. The draw stays **uniform
  (PROPOSED)**, as L5.1's: a weighting toward the two hard attackers would be chosen from the same cells it is then
  scored on, and `ste/pool.py` has no weights (a build item for nothing run 0 needs). The two hard attackers each get
  their own run 0 (R0b, R0c, §8), so a learner that cannot learn either one alone is found before the pool runs. A
  weighted pool is the first lever named for a T-4v3 FAIL read "learned, not defended" with the worst cell in
  strike_straight or strike_sacrifice (a later arm, announced as a side-track addition; not in this spec).
- **Held out (decision 3A, lead's call under R71):** strike_late_low, strike_late_high: never in the pool, played in
  scoring only, at both sizes (L2.9 row 3 did not fire). Today the pool is every `[players]` Strike script but `random`
  (`ste/pool.py:84-86`) and the scoring batch is the same list (`scripts/ste_exploit_l012.py:752-756`): a held-out list
  is a build item (§18, B4).
- **Held-out scripts are not in any gate (`HELD_OUT_GATED` = no, lead's call under R71).** The control's hardest cell
  over all eight is strike_late_low (L2.9: guard_mirror_z 600 of 1,000, guard_field_z 603; L2.10 tier 1 620, tier 2
  997). Scoring the control on it would (i) make a control failure ambiguous (no copy of the script, or no
  generalisation to an attacker never seen?), and (ii) rest on a cell where L2.10 read tier 1 0.38 below tier 2 ("tier 1
  pessimistic"). So gates and bars are on the pool's scripts; the held-out cells are an INFO line beside them (§12), with
  the same script's held-out cells as their bar (`BAR_HELD_<size>`, §9).

## 5. Game, noise and observation
- **Game (FIXED):** `configs/ste_l2/blocking_1p15_noise.toml` (sha256 `6c784001020162d14172942ce5913b04662aa35d0ea719e2cce4792458893ecf`),
  L2.9's main game, for training and scoring alike: tag off, filter 1.10 m on every pair, 120 s, the commander and its
  filter read the noisy estimate (σ 0.0099 m / 0.022 m/s, EXPLORATORY). Gate files say `[run] position_noise = "on"`
  and list no noiseless file.
- **Observation (FIXED by the code; matched to the scripts on purpose).** The policy's observation is v0.1 (71 numbers,
  `core/observations.py:16`, `:19`), built from the true state (`core/game.py:218`, `build_obs(self.cfg, self.pos_m, ...)`);
  the estimate error enters the commander copy and the PX4 feedback only (`core/starling_layer.py:36-39`). The scripts
  read the same observation. So the trained team and its bar see exact positions and fly through the same noisy
  commander: on observation the comparison is matched, and both are optimistic about observation noise (§17). No
  observation noise is added to the policy: that would compare a handicapped learner with an unhandicapped script. Test
  T7 pins it (§18).
- **Decision rate (FIXED by the code; NOT matched).** The policy decides every 12 ticks (0.6 s) and its command is held
  in between (`ste/exploit.py:764-768`, `HeldPlayer(learner, hold_ticks)`); the scripts are closed loop every 0.05 s tick
  (`make_strategy`). Level blocking is what breaks under 1 cm of noise, so a held 0.6 s policy may be unable to reach a
  20 Hz script's level for this reason alone. A failure of gate (iv) at the control size, or of "defended" at 4v3, is
  then ambiguous between the learner and the decision rate. Read (§12), **before run 0 is read** (moved forward in
  review round 2: the run 0 marks come from 20 Hz scripts and an R0b or R0c FAIL is final): `BEST_<size>` held 12
  ticks against the gated set on the same starts, and each run 0 script in its own cell (2v1 guard_mirror_z v
  strike_high; 4v3 guard_field_z v strike_straight, guard_mark_edge_z v strike_sacrifice) (L4.1's held-command arm,
  `scripts/ste_l3_held_arm.py`, adapted: B12). In run 0 the held script against its mark decides how a FAIL is read
  (§8): at or above the mark, a FAIL is the learner's; below it, "learner or decision rate, not separated", sent to the
  owner as such. In the main runs, if the held script falls well below the closed-loop one, a trained failure is read
  "decision rate not excluded". Not changed in this spec: a faster decision rate is a different recipe from L5.1's.
- **Starts:** training, curve and run 0 read games use their own seeds (§7, §8); scoring uses L2.9's 1,000 starts of the size (T114's
  starts: game seed 110000, the size's draw), through a reference file made from L2.9's run (§9).

## 6. Reward (decision 6A)
Win-only: Guard +1 on a hold (the 120 s clock ends), −1 on a reach; `shaping_weight = 0` (FIXED by the code:
`core/rewards.py:17-20`, `RewardsCfg` `core/game_config.py:307-309`). Same as T114's scoring, so training and gate
measure one thing. Risk: one reward per 120 s game, 200 decisions of 0.6 s, γ 0.99 → a hold's reward is weighted
0.99^200 ≈ 0.13 at the start. In L5.1's tag game the same recipe gained over the best script (903 against 808 of 1,000,
pipeline record `:133`), but the tag game ends earlier. Run 0 is the check (§8).

**decision 6 = B (owner, R72, 2 Dec 2026); training and the gate now measure different things: holds are still scored win-only** (§22).

## 7. Network, learner and seeds
- **Recipe (FIXED, L5.1's, copied value for value into each gate file):** `configs/ste_l3/velocity_gates.toml`
  `[trainer]`, `[learner]` and `[controls]`. Copied, not named: a gate file is one self-contained TOML, and the R70 scan
  (`ste/noise_rule.py` `_scan_gate`) follows every file a gate file names and applies the naming file's rule to it, so
  naming the frozen `velocity_gates.toml` would reach its noiseless game and fail the scan. A test pins the copy (B10):
  the three sections equal `velocity_gates.toml`'s except `game_steps_per_run`, `side_overrides`, the game and the
  band-replay keys of B11. The recipe: skrl IPPO, one MLP [128, 128] per drone slot, a decision every 12 ticks (0.6 s), 16,384 games, 32 rollouts,
  5 epochs, 4 mini-batches, lr 3e-4, init log-std −1.6, yaw noise frozen, zero-mean start, γ 0.99, λ 0.95, entropy 0,
  value loss 2.5, clips 0.2 / 0.2 / 0.5, `mask_absent = true`; action `velocity` (vx, vy, vz, yaw rate; vz trained).
  Guard side `side_overrides.guard = {}` and `shaping_weight = 0`. The Strike side is not trained.
- **Step budget:** `GAME_STEPS` (OPEN, from the pilot, pinned before run 0; PROPOSED start point L5.1's 553,648,128 = 88 updates), one value
  for every arm and seed of a size; if the pilot shows a size cannot fit it, the lead sets it per size before any run 0.
- **Seeds (PROPOSED; block 170xxx is unused under `configs/`, `source/`, `scripts/`, checked by grep):** pool 170001;
  run 0 R0a 170301, R0b 170302, R0c 170303, their follow-up seeds (§8) R0a 170311, R0b 170312, R0c 170313; main seeds
  per size `1702<k><s>`, k = 1 (2v1), 2 (3v2, not used), 3 (4v3), s = 1..3: C-2v1 170211-170213, T-4v3 170231-170233;
  run 0 read starts 170320 (1,000 games, §8); curve 170900 (256 games); clips 170950. Never 110000 (the scoring
  starts). Today the preflight compares only the variants' `train_seed` and `run0_seed` and one `[run0] train_seed`
  with it (`scripts/ste_exploit_l012.py:231-234`, `:278-279`), and the loader's collision check covers the same keys
  (`ste/exploit.py:227-229`, `:256-257`, `_check_run0_seeds` `:264`): B3 extends both to every run 0 arm's seed, follow-up seed and the run 0
  read starts' seed, with a test (T3). 3 seeds per arm for a method claim, pass at ≥ 2 of 3 (VALIDATION_QC §0 rule 6).

## 8. Run 0 (K5) and its pass marks
**Amended by §21 (D1, D2, D3), 2 Dec 2026, before the FILL:** each arm's mark is min(closed-loop mark, held-12 share − 0.05); `GAME_STEPS` and `RUN0_READS` are fixed there.
Run 0 trains against one fixed opponent at a run's budget and cap, read at pre-listed checkpoints; PASS at the first
passing read (the run stops there), as L3.4 (`scripts/ste_exploit_l012.py:1083-1086`; L3.4 passed at update 10 of 88).
Today run 0 is Strike-only (`:277`, `:1089`) and one per gate file or one per variant (`[run0] per_variant`, `:270-274`):
a Guard run 0 with two run 0 arms in the 4v3 gate file (R0b, R0c) is build item B3.

**Mark rule (PROPOSED, changed from v1).** A run 0's script mark is the **best of L2.9's nine Guard scripts against
that one attacker** at the size (the highest hold in that cell), not `BEST_<size>`'s cell. v1 wrote "the best Guard
script's hold v strike_straight" when guard_field_z was expected to be both (L2.10: 377). At 4v3 L2.9 splits them:
`BEST_4V3` (guard_mark_edge_z) holds 128 against strike_straight, guard_field_z 394. A mark of 0.128 − 0.05 = 0.078
would test almost nothing beyond "learned"; run 0 asks whether the learner learns against one attacker as well as the
best script does against it. At 2v1 the rule gives the same script either way (guard_mirror_z is `BEST_2V1` and the
best against strike_high).

| | R0a (positive control) | R0b (level blocking at 4v3) | R0c (the sacrifice attack at 4v3) |
|---|---|---|---|
| Size, opponent | 2v1 v strike_high | 4v3 v strike_straight | 4v3 v strike_sacrifice |
| Script mark (L2.9 T123 cell, hold of 1,000, Wilson 95 %) | `R0A_SCRIPT` = guard_mirror_z v strike_high, **926** (90.8-94.1 %) | `R0B_SCRIPT` = guard_field_z v strike_straight, **394** (36.4-42.5 %) | `R0C_SCRIPT` = guard_mark_edge_z v strike_sacrifice, **510** (47.9-54.1 %) |
| PASS | a read with trained hold ≥ 0.926 − 0.05 = **0.876** (≥ 876 of 1,000; L0.12's rule shape) | a read with trained hold ≥ 0.394 − 0.05 = **0.344** (≥ 344) | a read with trained hold ≥ 0.510 − 0.05 = **0.460** (≥ 460) |
| Also | learned: trained Wilson lower bound above the untrained (zero) upper bound | the same; INFO: is the read "defended" against this one attacker? | the same; INFO as R0b |
| Seed result | seed PASS at the first read that passes; seed FAIL if the half-budget stop fires (below) or no read up to the final one passes | the same | the same |
| Stop early (R71) | at the half-budget read, "learned" fails → that seed stops, seed FAIL | the same | the same |
| Arm verdict | first seed PASS → arm PASS; first seed FAIL → arm INCONCLUSIVE and the follow-up seed 170311 runs (same reads, same marks, same starts); follow-up PASS → arm PASS (both seeds named), follow-up FAIL → arm FAIL (final) | the same, follow-up seed 170312 | the same, follow-up seed 170313 |
| Arm FAIL, and the held script (B12) holds ≥ the mark in this cell | **every** main and control run waits; owner asked decision 6 (shaped arm) | T-4v3 waits; owner asked decision 6; C-2v1 may still run | the same as R0b |
| Arm FAIL, and the held script holds < the mark in this cell | the same stop, but the FAIL is read "learner or decision rate, not separated" and goes to the owner as that (decision 6 and the decision rate together), not as a learner failure | the same | the same |

**Why two run 0 arms at 4v3 (PROPOSED).** v1 had R0b against strike_straight alone, L2.10's hardest cell. L2.9 played
three more attackers and found a second, different failure: strike_sacrifice takes guard_field_z to 0 of 1,000 and
guard_mirror_z to 52 (1,017 reaching drones against guard_field_z, 712 of them "around"; `ratio_readings.md`), while strike_straight takes
guard_mark_edge_z to 128. These are the pool's two hard attackers and the scripts trade one against the other (§4).
- R0b alone would pass on a learner that can learn level blocking and never show whether it can learn to stop the
  sacrifice attack; the main runs (3 seeds, the largest cost) would then be the first test of it.
- R0c alone would miss strike_straight, which is the hardest attacker for the best script on each attacker (394, the
  lowest of the six per-attacker bests).
- One run 0 against the pair (a two-script pool) was considered and not taken: its script mark is the pair's maximin,
  guard_mark_edge_z's 128 (lenient, as above); with per-cell marks of 394 and 510 together it would ask more than any
  script does (no script holds 344 and 460 at once), i.e. the main question at a lower bar, not "does it learn at all";
  and B3 would need a pool in run 0.
Two one-attacker arms keep run 0 a learner check with a meaningful mark each, add about 0.3-0.5 GPU-h (§15), and can run
beside R0a and R0b (siblings). What run 0 does not do: neither 4v3 mark is near "defended" (0.531); a PASS shows the
learner learns each attack as well as the best script does, not that the main gate is reachable.

**What run 0 shows (and does not).** The reads at several
checkpoints make the pass lenient on purpose (run 0 asks "does it learn at all"); the main gates (§10) read only the
final checkpoint, so a lenient run 0 cannot lift a main result. One seed can fail by learner variance alone, so a
failed first seed is INCONCLUSIVE with one pre-registered follow-up seed (VALIDATION_QC §0 rules 5 and 6): PASS if the
follow-up passes (the record names both seeds), FAIL (final) if it fails too. The L3.4 precedent was one seed, but it
stopped only a pipeline check; here a FAIL stops the whole task (R0a) or the 4v3 arm (R0b, R0c).

**Two meanings of INCONCLUSIVE, kept apart.** The driver's `run0_status` (`ste/exploit.py:990-995`) writes
INCONCLUSIVE for a seed stopped at the cap reserve before its budget. That is not a seed result here: the lead re-caps
and resumes the same seed (§14 rule 5) until it reads PASS or FAIL. The arm's INCONCLUSIVE above means only "first seed
FAIL, follow-up seed pending" (VALIDATION_QC §0 rules 5, 6). B3 writes the two in different fields (the seed's driver
status in its `learner_control.json`; the arm verdict in a separate per-arm file) and T3 tests both.

**What the half-budget stop catches (and does not).** "Learned" compares the trained hold with the untrained (zero)
Guard's in the same cell. The parked scripts hold 0 of 1,000 in every 2v1 and 4v3 cell of L2.9, so the zero Guard is
expected near 0 too; with 0 of 1,000 its Wilson upper bound is 0.38 %, and "learned" then needs only 8 holds of 1,000.
The stop therefore fires only for a learner that holds almost nothing at the half read: R71's "does not learn" in the
narrow sense, nothing more. A learner that learned a little and trails the mark runs on to the final read; the cost of
not stopping it is at most the rest of one run's cap (≤ 0.65 GPU-h at 4v3, §15). A stricter stop (for example "upper
bound below the mark at the half read") was not taken: a slow learner can still reach the mark by the final read, and a
stop that ends such a seed would turn a learner check into a speed check.

**Reads and starts (changed in review round 2).** `RUN0_READS` is an explicit list of update numbers (OPEN, from the
pilot via `GAME_STEPS`, pinned before run 0; PROPOSED 10, 22, 44, 66, final, the half read at 44 of 88), part of the gate
file and frozen with it (more reads give more chances to pass). The driver today reads every `curve_every_updates` plus
the last update (`run0_checkpoints`, `ste/exploit.py:984-987`) and has no list key: B3 adds `[run0] reads` and
`[run0] half_read`. Run 0 is read on **its own 1,000 starts of the size** (PROPOSED seed 170320, drawn as the curve's
starts are), not on L2.9's scoring starts: if a run 0 fails and the owner then rules decision 6 (a shaped arm, a new
budget), that choice must not be made on the starts the main gates score on. The mark is then compared unpaired (the
script's cell is on L2.9's starts): the difference of two independent 1,000-game draws near p = 0.4 has an SD of about
0.022, and the 0.05 margin is about 2.3 of those, which suits a check that asks only "does it learn". Run 0's own
controls (the script cell and the untrained Guard, `run0_controls`) stay on L2.9's starts, in band mode (B11). The
scoring starts are then played only by the controls and by the final checkpoints of the main runs. R0a, R0b and R0c may
run side by side (§15).

## 9. Bars (from L2.9's cells; never L2.10's draw)
Bars are computed by code (VALIDATION_QC §0 rule 3) from a reference file per size, made from L2.9's run folder by
`scripts/ste_l012_reference.py --t44 <L2.9 run> --variants r<n>v<x> --as-variant blocking --source "L2.9 ..."` (the
T70 precedent: it copies the group's starts and per-game cells, refusing a run whose job did not exit 0 or whose controls
are not all PASS). So the trained team is scored on exactly the starts the bars were played on (T114's starts). Pins:
reference sha256, start sha256, and L2.9's gate sha256 `5e06cce74acd107908e0ca28e3ee4bb7a54186a4d776d33e37e676045a35f254`.

Filled from L2.9's cells (MEASURED: `runs/2026-12-02_ste_l29_main/cells/r2v1__b00.json`, `r4v3__b00.json`, the
`holds` of each row, 1,000 games; the other sizes' figures in §3 from `r2v2`, `r3v2`, `r3v3__b00.json`; the pass labels
of §8 (1,017 reaching drones, 712 "around") from the run folder's `ratio_readings.md` / `.json`, 4v3; maximin with L2.9's tie rule, ties to the earlier script in list order; Wilson 95 %
recomputed and equal to the cell files' `ci_low`, `ci_high`; checked against the L2.9 record's tables). The code (B6)
recomputes each from the reference file and T6 checks it equals these; a difference stops the build, not the spec.

| Placeholder | Definition | 2v1 (`CONTROL_SIZE`) | 4v3 (`TRAIN_SIZES`) |
|---|---|---|---|
| gated set (§3) | the pool | straight, flank, high, low (4) | straight, flank, high, low, sacrifice, converge (6) |
| `BEST_<size>` | L2.9 r<size>'s best Guard script by maximin over the gated set (`sweep._maximin`, L2.9's tie rules) | **guard_mirror_z** (worst 830; next guard_field_z 738, guard_mark_edge_z 735) | **guard_mark_edge_z** (worst 128; next guard_mirror_z 52, guard_field_z 0) |
| `BEST_<size>`'s gated cells | for K1-r (§11) and the gain line | 1000, 1000, 926, 830 | 128, 516, 288, 280, 510, 885 |
| `BAR_<size>` | `BEST_<size>`'s worst hold over the gated set (the training pool; late scripts excluded), and that cell | **830 of 1,000 v strike_low, 83.0 % (80.5-85.2)**, defended | **128 of 1,000 v strike_straight, 12.8 % (10.9-15.0)**, not defended |
| `BAR_HELD_<size>` | `BEST_<size>`'s worst hold over strike_late_low and strike_late_high (INFO bar) | 600 v strike_late_low, 60.0 % (56.9-63.0) (late_high 777) | 273 v strike_late_low, 27.3 % (24.6-30.1) (late_high 290) |
| `BAR_ALL_<size>` | L2.9 reading 1's best script and worst hold over all eight (six at 2v1) Strike scripts (INFO) | guard_field_z, 603 v strike_late_low, 60.3 % (57.2-63.3), defended | guard_mark_edge_z, 128 v strike_straight, 12.8 % (10.9-15.0), not defended |
| per-attacker best (INFO) | the best of the nine scripts in each pool cell; its minimum is what a script chosen knowing the attacker would hold | 830 (all four by guard_mirror_z) | 394 (strike_straight, guard_field_z); sacrifice 510 (guard_mark_edge_z) |
| `R0A_SCRIPT`, `R0B_SCRIPT`, `R0C_SCRIPT` | §8 (best script against that one attacker) | 926 (guard_mirror_z v strike_high) | 394 (guard_field_z v strike_straight); 510 (guard_mark_edge_z v strike_sacrifice) |
| L2.9 start sha256 (the cell files' `start_sha256`; K1-s checks `REF_<size>_START_SHA` against the reference built from them) | MEASURED | `1767997e08ff6b7e5a44b5b0384345faf77c5b3be509f330856f7b92ec82c9e3` | `07642c5e52325bb348542f1663a1beed03df608f3a8d151ab334a2ec43b1dc45` |
| `REF_<size>_SHA`, `REF_<size>_START_SHA` | from the reference files (B6) | OPEN (code) | OPEN (code) |

At 2v1 the three `_z` scripts are within 6 games in reading 1 (600-603 against strike_late_low), so reading 1's best
script is not stable on one seed; on the pool, which is what the bar uses, guard_mirror_z leads by 92 games (830 against
738), so `BEST_2V1` is stable. At 4v3 "defended" (≥ 531 of 1,000 in the worst pool cell) is +403 games over `BAR_4V3`
and +137 over the per-attacker best (394): no script, and no choice of script per attacker, reaches it.

## 10. Gates per arm (written into the gate files before the pilot; never moved)
**Amended by §21 (D1), 2 Dec 2026, before the FILL:** gate (iv)'s line at 2v1 is min(0.800, the held-12 share − 0.03), the closed-loop 0.800 printed as INFO; nothing else here changes.
Per seed, on the final checkpoint (mean actions), 1,000 games a cell on L2.9's starts, Wilson 95 % (`core/metrics.py`):
`W` = the trained team's worst hold over the size's gated set (§3) (cell named).

| Arm | Seed passes when | Size passes when |
|---|---|---|
| T-4v3 (L2.9: not defended) | (i) every control PASS; (ii) learned (trained lower bound above the zero twin's upper bound, the cell of `W`); (iii) **defended**: lower bound of `W` ≥ 0.50 (≥ 531 of 1,000) | ≥ 2 of 3 seeds pass. "No drop below `BAR_<size>`" follows from (iii) (the bar is the gated set's and below "defended" in every branch of §3, i.e. ≤ 530 of 1,000: "not defended" (≤ 469, upper bound under 50 %) or "cannot tell" (470-530); here 128, "not defended") and is printed, not gated |
| C-2v1 (L2.9: defended) | (i), (ii) as above; (iii) defended; (iv) **no drop**: `W` ≥ `BAR_2V1` − `M_MARGIN` = 0.830 − 0.03 = **0.800** (≥ 800 of 1,000; point estimates; paired on starts, not on noise) | ≥ 2 of 3 seeds pass |

Verdict words (VALIDATION_QC §0 rule 5): no INCONCLUSIVE is registered for the main and control arms, so no follow-up
seeds. A size **PASS** (≥ 2 of 3 seeds pass) or **FAIL** (otherwise; final). The read of a FAIL names its reason per
seed: "did not learn" (gate (ii)), "learned, not defended" (iii), "drop" (iv); with 2 or more seeds "did not learn" the
FAIL goes to the owner with decision 6 (a learner problem, not an answer to the question). A failed control is no
verdict (§14).
**Which gates test something.** (ii) is implied by (iii) at both sizes (a lower bound ≥ 0.50 is far above a zero twin
near 0), and (iii) by (iv) at 2v1 (800 of 1,000 has a lower bound of 0.774). They stay in the table as the names of a
FAIL's reason ("did not learn" against "learned, not defended"), not as separate tests: the binding gate is (iii) at
4v3 and (iv) at 2v1.
**What a 4v3 PASS asks (for the owner, morning digest).** "Defended" at 4v3 needs ≥ 531 of 1,000 in all six pool cells
at once, strike_straight and strike_sacrifice included. No script reaches that (best by maximin 128; best per attacker
394 and 510, by two different scripts). A trained team at, say, 450 in its worst cell beats every script and still
FAILs, read "learned, not defended"; the gain over the bar (below) and the per-attacker line (§12) then show how far it
got. This is the owner's "defended" question as R70 point 5 asks it, not a softer one, and it is set before any run.
**Gain over the bar (INFO):** `W` − `BAR_<size>` with both intervals; "real" = intervals disjoint (the L5.1 rule).
Beside it (INFO), `BEST_<size>`'s own cells replayed in this job's batch (K1-r, §11): a no-gain-no-loss reference
through the same driver path and the same noise layout.

**How often gate (iv) fails a perfect copy (PROPOSED estimate, computed for this spec from L2.9's cells, not
MEASURED).** `BAR` and `W` are each a minimum over the gated cells of 1,000 games; their noise is drawn independently
(the stream is reseeded per batch). Monte Carlo, 400,000 pairs (seed 170001): `W` = a perfect copy of guard_mirror_z
with true holds equal to its L2.9 2v1 pool cells (1000, 1000, 926, 830); `BAR` = the maximin over fresh draws of the
three `_z` scripts' pool cells (guard_mirror_z as above, guard_mark_edge_z 996, 993, 840, 735, guard_field_z 998, 995,
840, 738), so the maximin pick of `BEST` is modelled this time (the six parent scripts hold 0 against strike_high at 2v1
and cannot be picked). Per-seed false fail about **0.111 at m = 0.02, 0.035 at 0.03, 0.001 at 0.05**; at 2 of 3 seeds
about **0.034, 0.004, < 0.001**. v1's figures (from L2.10's cells) were 0.12 / 0.04 / 0.002 and 0.04 / 0.005 / < 0.001.
Not modelled: the start pairing (it lowers the spread, so the rates are upper-side). The pick bias is small here: the
runner-up's worst pool hold (738) is 92 games below guard_mirror_z's. With `M_MARGIN` = 0.03 (lead's call under R71),
the no-drop gate fails a perfect copy at 2v1 in about 0.4 % of sizes; a true drop of 0.05 (a seed at 780 against 830)
fails it in most seeds.

## 11. Controls with known answers (run before training; a failure stops the stage, exit 6)

| ID | What | Known answer |
|---|---|---|
| K1-r (K1-style, band) | `BEST_<size>`'s cells against each script of the gated set, replayed in the controls batch on the size's L2.9 starts: 2v1 guard_mirror_z v straight, flank, high, low (4 cells: 1000, 1000, 926, 830); 4v3 guard_mark_edge_z v the six pool scripts (6 cells: 128, 516, 288, 280, 510, 885) | each hold count within `REPLAY_TOL` of L2.9's. `REPLAY_TOL`: OPEN, from test T8, pinned before run 0; PROPOSED formula max(⌈3.5 · √2 · √(1000 p (1−p))⌉, 10) games, p = L2.9's hold fraction in that cell; counts only, per-game outcomes not compared (B11). The formula on these cells (for scale, not the pinned value): 4v3 ± 53, 79, 71, 71, 79, 50; 2v1 ± 10, 10, 41, 59 (the floor: at p(1−p) = 0 the formula is 0, and a different noise draw can move a near-certain cell by a few games) |
| K1-s | starts sha256 = `REF_<size>_START_SHA`; game file sha = §5's; noise on (driver check, B2) | equal |
| K6 | the untrained Guard (zero-mean head) against the `zero` script in the same batch, counts within the K1-r band (the driver's existing control `ctl_untrained_is_still`, moved to band mode: the two cells sit in different batch rows and so draw different noise, B11); and at 2v1 v strike_high it holds ≤ 50 of 1,000 (PROPOSED: in L2.9's 2v1 cells, noise on, the six parent scripts, the two parked ones included, hold 0 of 1,000 against strike_high and strike_low, `cells/r2v1__b00.json`; in T114, noiseless, every Guard script's worst hold at 2v1 was 0.0 % against strike_high or strike_low, `records/2026-12-01_ste_ratio_test_record.md` "left column") | as stated; at 4v3 v strike_straight and v strike_sacrifice the zero hold is INFO |
| K5 | run 0 (§8) | PASS |
| driver set | paired starts, one-for-one, no non-finite action; curve and final batches repeat the controls (`scripts/ste_exploit_l012.py:484`) | PASS |

**Why a band, not a game-for-game replay (MEASURED by reading the code).** The estimate error draws one tensor
[N, M, 3] per stream from one generator over the whole batch (`models/estimator_effect.py:124`), reseeded from the game
seed (`:179-186`, called through `core/starling_layer.py:150-154`). A game's draw therefore depends on its row in the
batch and on the batch's size: a cell replayed in a batch of another shape, or in another slice of the same batch,
plays other noise. The driver's `replay_ok` (`ste/exploit.py:879-897`) wants every game equal on CPU, and on CUDA holds
within `replay_count_tol_cuda_games` (10) and at most `replay_differ_tol_cuda_games` (20) games of another outcome
(`configs/ste_l3/velocity_gates.toml:86-87`); under the noise both would fail on chance alone. B11 adds the band mode.
**Band width:** ± 3 SD of the difference of two independent 1,000-game draws is L2.9's K1 rule for one cell; here 4
(2v1) or 6 (4v3) cells per job each stop the job, so 3.5 SD: under a normal approximation each cell's false stop is
about 0.0005 and a job's at most about 0.003 (6 cells), against about 0.016 at 3 SD. The start pairing makes the true spread
smaller, so these are upper-side. What K1-r still catches: a wrong reference, a wrong cell mapping, a game or player
change that moves a count by more than the band; K1-s catches a wrong start set or game file exactly.

## 12. INFO reads (no gate)
- Held-out line (decision 3A, `HELD_OUT_GATED` = no): trained worst hold over the two late scripts, its word, and the
  paired difference to `BAR_HELD_<size>` (2v1 600, 4v3 273 of 1,000, §9). Printed beside the gate, never a gate.
- Decision-rate line (§5): `BEST_<size>` held 12 ticks against the gated set on the same starts, and the three run 0
  scripts in their cells, beside the closed-loop cells (CPU; B12; read before run 0 is read, since it decides how a
  run 0 FAIL is read, §8).
- `BAR_ALL_<size>` and L2.9 reading 1's word beside the gate (2v1 guard_field_z 603, defended; 4v3 guard_mark_edge_z
  128, not defended); the noiseless T114 number beside that (2v1 guard_mirror 100.0 %, 4v3 guard_field 64.9 %, both
  without strike_high and strike_low; T114 record).
- Per-attacker line at 4v3: the trained hold in each pool cell beside the best script on that attacker (§9: straight
  394 guard_field_z, sacrifice 510 guard_mark_edge_z, ...), so a reader sees whether the team covers both hard attackers
  at once, which no script does.
- Noise brackets: the best seed per size on `blocking_1p15_noise_true.toml` and `_3sigma.toml` against the pool, beside
  L2.9's INFO-arm cells of the `_z` script (same starts); flags as L2.9's ("leans on the commander's input": worst hold
  moves ≥ 0.10; "leans on σ": defended → not defended).
- Pass labels (over, under, around, clear; `ste/ratio.py`) and closest 3-D approach per cell; the Guard drones' height
  against the marked attacker's (does it match height, or only block level?).
- The learning curve (256 games every 10 updates, own starts); game length medians.

## 13. Tier 2 cross-check (decision 5A; required before any reader page)
Tier 1 carries a 0.148 s lumped delay that tier 2 does not (L2.10 "Main finding" 4); a policy trained on tier 1 may lean
on it. Before any trained result goes on a reader page: each trained size's best seed (by `W`), and `BEST_<size>` beside
it, on tier 2 (Isaac Lab, PX4 1.14 cascade copy, `params/starling_physics_v1_nominal.toml`, its own state error), against
the pool and held-out scripts, 1,000 games a cell on the tier 1 starts (as L2.10's tier 2 runs loaded `starts.npz`).
Reading in L2.6's words. Pre-registered (PROPOSED): if the trained team's tier 2 worst pool hold falls ≥ 0.10 below its
tier 1 `W`, or its tier 2 word is not "defended" where tier 1's is, the result is labelled "tier 1 only" and the owner
hears before any page. At 2v1 tier 2 holds 997-1,000 for the script (L2.10), so the control can show only "no drop"
there, never a gain. Whether L2.10's tier 2 driver can fly a trained velocity policy is UNVERIFIED (L0.3 flew a
trained Guard on tier 2, `ste/transfer.py`): build item B9. B9's sub-spec must also answer what the policy observes on
tier 2: on tier 1 it reads the true state (§5) and the error sits in the commander copy; on tier 2 the error sits
inside the PX4 cascade copy, and whether the observation built there is the true state, the estimate or something
between is UNVERIFIED. If it differs from tier 1's, the cross-check measures that difference too and says so.
Until B9 exists, no trained result goes on a reader page (decision 5A); the 0.10 "tier 1 only" rule extends the
design note's §8 high/low condition to every gated cell (PROPOSED).
**Seed pick bias (stated, not corrected).** The best seed is picked by `W` on the scoring starts, and `W` is a minimum
over cells, so the picked seed's tier 1 `W` is biased upward by the pick (winner's curse). Its tier 2 `W` and its noise
bracket reads (§12) are fresh draws, so the "falls ≥ 0.10 below tier 1" flags fire somewhat more often than they would
for an unpicked seed. Both are INFO; the record names the bias beside any flag, with the three seeds' tier 1 `W` side
by side so a reader sees the size of the pick.

## 14. Stop rules
1. A failed control (K1-r, K1-s, K6, driver set) stops that job, exit 6, terminal; nothing after it at that size runs.
2. R0a FAIL stops all main and control runs; R0b FAIL or R0c FAIL stops T-4v3 (C-2v1 may still run). Then the owner
   (decision 6; where the held script is below that arm's mark, the FAIL goes as "learner or decision rate, not
   separated", §8). One fix at a time (owner memory: sequential debugging).
3. A non-finite action, loss or weight stops the run (exit 5).
4. The noise rule refuses a gate file or a game before any game (exit 2).
5. A job reaching its cap stops (exit 3); the lead re-caps from the measured rate, records why ("lead's cap, no owner
   limit (R71)") and resumes; a cap is not a gate. Projected total above 11 GPU-h (twice the top of the estimate): the
   lead tells the owner before the next launch (PROPOSED; not a limit, a notice).
6. A change needed outside `svg_training/` stops and asks.

## 15. Pilot and per-job caps
- **Pilot** (`--pilot`, alone on the GPU): at 4v3 and 2v1, training game-steps/s at 8,192,
  16,384 and 32,768 games, peak memory, one timed evaluation batch (the driver's `[pilot]`). Expected ≤ 0.1 GPU-h each;
  cap 0.2.
- **Per-job cap** (the lead's, from the pilot, written in the run's `job.json` and the budget line, labelled "lead's cap,
  no owner limit (R71)"): `CAP_<size>` = (`GAME_STEPS` / pilot rate + 3 evaluation batches at the timed rate + 600 s
  final reserve + 120 s clip reserve) × 1.1, rounded up to 0.1 h. Run 0 takes its size's cap. Rates are solo; a job
  beside a sibling (`--allow-siblings`) asks `CAP_<size>` × 1.5 (unmeasured slowdown, as L2.9's rule).
- **Budget line: lead's call under R71, owner to review (morning digest).** A new section `[budget_hg]` (pattern of
  `[budget_ls]`, `configs/ste_learning.toml:105-114`) so hours above L1 + L2's 13 are booked here. What the loader
  (`ste/config.py`) needs and what goes in:
  - phase key `"HG"`, added to `TASK_IDS` (`ste/config.py:37`) with task IDs **HG.0 pilot, HG.1 run 0 (R0a, R0b, R0c and
    any follow-up seed), HG.2 main and control runs (T-4v3, C-2v1), HG.3 noise brackets and held-script line, HG.4 tier 2
    cross-check (B9), HG.5 3-D clips**; `phases = ["HG"]`, `closed = false`;
  - `task_cap_gpu_h`: the lead's per-job caps from the pilot, summed per task ("lead's cap, no owner limit (R71)");
  - `phase_cap_gpu_h`: a number the launcher needs, not a limit (R71 sets none): the sum of the task caps, so the
    loader's sum check holds; raised by the lead with the task caps, announced each time.
  The `[budget_ls]` precedent was an owner ruling (R39, R43). Under R71 ("as in no need for the cap limit , just train
  whatever") and the owner's standing rule that technical calls are delegated, the new key is the lead's call: the
  owner is told when it is added (a side-track addition line) and need not rule; it is listed for review in the
  morning digest. The change stays inside `svg_training/`.
- **Estimate (PROPOSED, scaled from MEASURED rates; UNVERIFIED until the pilot):** L5.1's Guard run 0.246 GPU-h at 3v3,
  553.6 M game-steps (pipeline record `:133`, `:375`). In L2.9's scripted batches (72 cells, RTX 5090) a tick cost 190.5
  ms at 4v3 and 30.9 ms at 2v1 (54 cells) against 72.3 ms at 3v3 (L2.9 record, speed table): 4v3 about 2.6 times 3v3, so
  about 0.55-0.65 GPU-h a 4v3 run; 2v1 about 0.1-0.15. T-4v3 3 seeds ≈ 1.7-2.0; C-2v1 3 seeds ≈ 0.3-0.45; run 0 R0a
  ≈ 0.1-0.15, R0b and R0c ≤ 0.55-0.65 each (less if a read passes early) (+ the same per follow-up seed, only if a first
  seed fails); held-script line 0 (CPU); pilot 0.1-0.3; noise brackets 0.1-0.2; 3-D clips 0.2-0.4; tier 2 0.3-0.5.
  **About 3.5-5.5 GPU-h**, all above L1 + L2's 13 booked to `[budget_hg]`.

## 16. Videos (STANDARDS §8; owner, 1 Dec 2026)
- **2-D, every run** (run 0 included): the driver's clips (`scripts/ste_exploit_l012.py:919-950`, `viz/replay`, height
  panel on by default, `viz/replay.py:231-236`), on the clip seed's own starts: per run the worst pool cell and the worst
  held-out cell, one hold and one reach each where they exist.
- **3-D, key games** (`scripts/ste_clips3d_picks.py`, pick file as L2.10's reader writes it): per trained size, the best
  seed's worst pool cell (lowest-index hold and reach on the scoring starts) and `BEST_<size>` on the same game indices
  (same start, script against policy); at 4v3 both hard attackers (strike_straight, strike_sacrifice) whichever is the
  worst; about 4-6 at 4v3, 2 at 2v1. Needs a pick-file writer for policy
  games and the pick checker to accept a policy name (B8; UNVERIFIED today).

## 17. What it cannot show
Real flight or flight readiness; the real vertical response (tier 1's is not fitted; tier 2's is the drone file, not a
flight fit); observation noise (policy and scripts see exact positions, so both are optimistic); attackers that adapt
(scripted pool only; no Strike exploiter of the trained team is run); attackers outside the pool beyond the two late
scripts; sizes, arenas, speeds, bands or filter options not trained; σ beyond the one EXPLORATORY value and its × 3
bracket; one start set per size; whether a policy deciding every 0.6 s could match or beat the 20 Hz scripts at a
faster decision rate (the policy holds its command 12 ticks, the scripts are closed loop every tick, §5); "the Guard
learned X" without a control (VALIDATION_QC §2 item 7); that the trained
team is the best possible. Tier 1 results before §13 are not for a reader page.

## 18. Build list (tests first; one Sonnet QC; `svg_training/` only)

Rows are in build order (the Step column). The B numbers are names, kept from v1 so review round 1's references hold;
they are not the order. **Run 0** = must exist before the first run 0 (the gate files are frozen before run 0 and the
loader refuses a key it does not know, so every key a gate file carries must load by then); **later** = may land after
run 0, by the step named. Test files are PROPOSED names (new unless marked existing); each new test file is written
first and fails before its change.

| Step | # | Change | Files | Tests | When |
|---|---|---|---|---|---|
| 1 | B1 | Allow the tag-off blocking game behind an explicit flag (PROPOSED `[run] game = "blocking"`, optional): today preflight refuses tag off (`scripts/ste_exploit_l012.py:309-311`) | `scripts/ste_exploit_l012.py` (preflight), `source/svg_training/ste/exploit.py` (`_SECTION_OPTIONAL`, `:93`) | T1 in `tests/test_ste_hg_driver.py`: a tag-off game refused without the flag, accepted with it; existing `tests/test_ste_l3_refuse.py`, `tests/test_ste_l3_driver.py` unchanged and green (every existing gate file loads and plays as before) | run 0 |
| 2 | B2 | R70 rule in the training driver (HG_TASK_PLAN L2.8a item 5): `[run] position_noise` optional; "on" refuses a noiseless game (exit 2); "noiseless" labels results "noiseless (R70): INFO only" | `source/svg_training/ste/exploit.py` (`_SECTION_OPTIONAL`), `scripts/ste_exploit_l012.py` | T2 in `tests/test_ste_hg_driver.py`: refusal and label; existing `tests/test_r70_noise_default.py` extended to scan `configs/ste_hg/*_gates.toml` | run 0 |
| 3 | B7 | Observation pin (no code change expected) | test only | T7 `tests/test_ste_hg_observation.py`: with the noise on, the policy's observation equals `build_obs` of the true state (no estimate in it), and the scripts get the same tensor | run 0 |
| 4 | B11 | Band-mode replay under the noise: `[controls] replay_mode = "band"` (optional; default today's exact / CUDA-tolerance mode), counts only, `REPLAY_TOL` as §11 (3.5 SD of the difference, floor 10 games), per-game outcomes not compared; used by `ctl_reference_replay` and `ctl_untrained_is_still` | `source/svg_training/ste/exploit.py` (`replay_ok`, `:879-897`), `scripts/ste_exploit_l012.py` (`:484-517`) | T8 and T11 in `tests/test_ste_hg_band_replay.py`. T8 first (confirms §11's read of the code): one noisy cell in a 1-cell and a 3-cell batch, same starts; per-game outcomes differ, counts within the band. T11: band arithmetic (p = 0, 1, 0.128, 0.83); a noisy cell replayed in another batch shape passes the band and fails the exact mode; a count shifted by band + 1 fails; default mode bit-identical (existing `tests/test_ste_l3_velocity_scoring_golden.py` green) | run 0 (T8 pins `REPLAY_TOL`) |
| 5 | B4 | Held-out list: `[pool] held_out` (empty allowed), excluded from `pool_members`, included in the scoring batch | `source/svg_training/ste/pool.py` (`:84-86`), `scripts/ste_exploit_l012.py` (`info_cells`, `:752-756`) | T4 in `tests/test_ste_hg_pool_held_out.py`: no draw ever picks a held-out script; the pool's draws equal `pool_draw` over the remaining K; an empty list equals today's pool (existing `tests/test_ste_l3_pool.py`, `tests/test_ste_l3_pool_draw.py` green) | run 0 (the gate file carries it) |
| 6 | B6 | References from L2.9, one per size (r2v1, r4v3), and their pins; `BEST_<size>` chosen over the gated set (§3), as its own gate key. The variant's `g_star` / `s_star` are not `BEST_<size>`: the preflight (`scripts/ste_exploit_l012.py:224-229`) recomputes them by maximin over **every** `[players]` script of the reference, late scripts included (B4 keeps them in the scoring batch, so in `[players]`), and refuses a mismatch unless the side names a `train_opponent`. So the gate file carries the reference's all-player pair (expected `g_star` guard_field_z at 2v1, reading 1's pick, and guard_mark_edge_z at 4v3; `s_star` from the same code; UNVERIFIED until B6 runs) and the Guard side's pool training does not depend on it | `configs/ste_hg/` (reference files written by the existing `scripts/ste_l012_reference.py`; pins in the gate files) | T6 `tests/test_ste_hg_reference.py`: bars and marks from the files equal §9 (`BAR_2V1` 830 v strike_low, `BAR_4V3` 128 v strike_straight, `BAR_HELD` 600 and 273, R0 marks 926, 394, 510); start sha256 equal §9's L2.9 values; the preflight's star check passes on both gate files with the all-player `g_star` / `s_star`, and `BEST_<size>` is read from its own key | run 0 |
| 7 | B3 | Guard-side run 0: `[run0] side` optional (default "strike", today's behaviour); named run 0 arms per gate file (2v1: R0a; 4v3: R0b, R0c), each with its script, seed and `follow_up_seed`; mark = the reference's best Guard script against that script (§8 rule) − 0.05; explicit `[run0] reads` (update list) and `[run0] half_read` (today only every `curve_every_updates` plus the last, `run0_checkpoints`); half-budget "learned" stop (seed FAIL); reads on run 0's own starts (`[run0] read_seed`, 170320, 1,000 games, §8), the controls on L2.9's; per-seed status (the driver's PASS / FAIL / cap INCONCLUSIVE) and the arm verdict (INCONCLUSIVE = first seed FAIL, follow-up pending) in separate fields; the preflight and loader seed checks (`:231-234`, `:278-279`; `ste/exploit.py:227-229`, `:256-257`, `_check_run0_seeds`) extended to every arm seed, follow-up seed and `read_seed` (none may be 110000 or another seed of the file). Model: the `per_variant` one-run-0-per-name pattern (`ste/exploit.py:89-94`, `:265-284`; driver `:270-274`); whether variants can carry the arms directly is UNVERIFIED | `scripts/ste_exploit_l012.py` (`:259-280`, `:1083-1089`, `run0_controls`), `source/svg_training/ste/exploit.py` (`[run0]` keys) | T3 `tests/test_ste_hg_run0.py`: CPU micro run 0 on 2v1 (a few updates) writes `learner_control.json`; two arms in one gate file each launch by name with their own seed; a failed first seed gives arm INCONCLUSIVE and names the follow-up seed, while a seed stopped at the cap stays the driver's INCONCLUSIVE and is not a seed FAIL; the reads happen exactly at `[run0] reads` and on `read_seed`'s starts; the half read stops a seed with 0 holds; a gate file whose arm seed, follow-up seed or `read_seed` equals 110000 (or another seed of the file) is refused; existing `tests/test_ste_l3_run0.py`, `tests/test_ste_l3_run0_ceiling.py` green (Strike default bit-identical) | run 0 |
| 8 | B10 | Gate files per size (`configs/ste_hg/route1_2v1_gates.toml`, `route1_4v3_gates.toml`) with L5.1's recipe copied (§7), the §10 gate keys (gated set, `M_MARGIN` 0.03 at 2v1, defended line) and the FILL keys; budget section `[budget_hg]`, phase "HG" and HG.0-HG.5 in `TASK_IDS` (§15) | `configs/ste_hg/`, `configs/ste_learning.toml`, `source/svg_training/ste/config.py` (`TASK_IDS`, `:37`), `source/svg_training/ste/exploit.py` (loader keys for §10) | existing `tests/test_ste_config.py` extended (phase HG, sum check); `tests/test_ste_hg_gates.py`: both gate files load; recipe pin (as `tests/test_ste_l3_pipeline_gates.py`): `[trainer]`, `[learner]`, `[controls]` equal `configs/ste_l3/velocity_gates.toml`'s except `game_steps_per_run`, `side_overrides`, the game and B11's keys; R70 scan (T2) passes | run 0 |
| 9 | — | CPU smoke | test only | T10 in `tests/test_ste_hg_driver.py`: a 2v1 training of 2 updates on the noise file through a B10 gate file, finite, checkpoint written and resumed; and a 4v3 micro run (a few games, 1-2 updates) through the 4v3 gate file, so the first 4-Guard-slot game with `mask_absent` (pads 5 + 3) and the six-script pool is played on CPU, not first on the GPU in R0b | run 0 |
| 10 | B12 | Held-script line (§5, §12): `scripts/ste_l3_held_arm.py` run on an HG gate file (tag off, noise on) for `BEST_<size>` against the gated set and for the three run 0 scripts in their cells (§5); its hold-1 control moves to band mode (B11), since the held arm's batch has another shape than L2.9's | `scripts/ste_l3_held_arm.py` | T12 in existing `tests/test_ste_l3_held_arm.py` (extended): hold-1 band control passes on a CPU micro cell; held 12 ticks differs from hold 1 on a noiseless cell (as L4.1) | run 0: built before run 0, read before any run 0 is read (it decides how a run 0 FAIL is read, §8; moved forward in review round 2). CPU; UNVERIFIED how long 4v3's cells take on CPU: if too long, the lead runs it on the GPU as a short job (HG.3) |
| 11 | B5 | HG verdict: `W` over the gated set's cells (§3), defended on the Wilson lower bound, no-drop by `M_MARGIN` at the control size, 2 of 3, PASS or FAIL with a reason per seed; held-out, decision-rate, per-attacker and gain INFO; bars by code from the reference | new `source/svg_training/ste/hg_verdict.py` + `verdict` subcommand in `scripts/ste_exploit_l012.py` | T5 `tests/test_ste_hg_verdict.py`: synthetic results through every branch (defended / not / cannot tell, drop at 2v1 (799 against bar 830 fails, 800 passes), 1-3 seeds, "did not learn" in 2 seeds → FAIL to the owner) | later: before the first main run is read (the main runs may launch before it; the verdict is CPU, after the runs) |
| 12 | B8 | Pick-file writer for policy games; pick checker accepts a policy label | `scripts/ste_exploit_l012.py`, `scripts/ste_clips3d_picks.py` | T9 in existing `tests/test_ste_clips3d_picks.py` (extended): a pick file from a CPU micro run passes `--plan-only` | later: before the 3-D clips |
| 13 | B9 | Tier 2 scoring of a trained velocity policy in the blocking game (L2.10's tier 2 path + L0.3's loader, `ste/transfer.py`); its sub-spec also answers what the policy observes on tier 2 (§13) | sub-spec first (written when B1-B6 land); files named there | its own smoke (C-1a as L2.10) and `tests/test_ste_hg_tier2.py` (named in the sub-spec) | later: after the main runs, before any reader page (decision 5A) |
| 14 | B13 | Score a trained checkpoint on a second game file: the noise brackets (`blocking_1p15_noise_true.toml`, `_3sigma.toml`) against the pool and the held-out scripts, beside L2.9's INFO-arm cells. `scripts/ste_score_matrix.py` already scores a trained player on named game files, but its script controls replay game for game (`exploit.replay_ok`'s exact rule), which the noise breaks (§11): its controls move to B11's band mode. Whether it loads an HG checkpoint unchanged is UNVERIFIED | `scripts/ste_score_matrix.py` | its existing tests (`grep -l ste_score_matrix tests/*.py`) green; a new case: band-mode controls on a CPU micro checkpoint on the noise and `_true` files; R70 scan passes (all three files carry the noise) | later: before the noise brackets (HG.3) |

Run 0 needs steps 1-10 (B1, B2, B7, B11, B4, B6, B3, B10, smoke, B12), the pilot, and the FILL of `GAME_STEPS`,
`RUN0_READS`, `CAP_<size>` and `REPLAY_TOL` (§19). B5, B8, B9 and B13 can land after run 0, each by the step named.

## 19. Order
**Amended by §21, 2 Dec 2026:** step 5's FILL also pins B12's held line (D1) and fills `GAME_STEPS` and `RUN0_READS` by D2 and D3; the calls freeze with the post-FILL sha (D4).
1. Done (this version): L2.9 read and record → `TRAIN_SIZES` [4v3], `CONTROL_SIZE` 2v1, gated sets (§3), bars and run 0
   marks (§8, §9), the no-drop false-fail rates of §10 from L2.9's cells; the lead's calls under R71 recorded (§2, §15).
2. Reviews of this version (one Sonnet reviewer, numbers against the L2.9 cells and record; the lead's review) → header
   "FROZEN for the build by the lead's review". The lead's calls go to the owner in the morning digest for review; a
   changed call is a spec edit before the gate files are frozen (step 5), never after.
3. Build steps 1-10 of §18 (B1, B2, B7, B11 with T8, B4, B6, B3, B10, smokes at 2v1 and 4v3, B12), tests first → one Sonnet QC → merge to
   `development`. B9's sub-spec in parallel (different files).
4. Gate files written with every value but the FILL keys; R70 scan; one Sonnet review; advisor read (an Opus agent,
   not the built-in tool).
5. Pilot (it runs on the step-4 file; the pilot reads no gate) and T8's band check → `GAME_STEPS`, `CAP_<size>`,
   `RUN0_READS`, `REPLAY_TOL` filled (the FILL step, as `velocity_gates.toml`'s header) → commit. **The frozen sha256 is
   the post-FILL file's**, recorded in the commit before the first run 0; from then on the file never changes.
   `RUN0_READS` is part of the gate (more reads, more chances to pass), so it is fixed here from `GAME_STEPS` by the rule
   of §8, not chosen after any run 0 read.
6. R0a, R0b, R0c (siblings allowed) and the held-script line (B12; it may run while they train) → the held-script
   line is read first, then the run 0 results (§8, with the held script against each mark) → stop (§14) or go. B5 lands meanwhile
   (§18 step 11).
7. T-4v3 and C-2v1 (3 seeds each; siblings allowed) → HG verdict (CPU) → noise brackets (B13) → 2-D clips.
8. B9 → tier 2 cross-check (§13) → B8 → 3-D clips → two Sonnet reviewers (numbers; completeness) → record, ledger,
   status.

## 20. OPEN list and filled values
**Amended by §21, 2 Dec 2026:** `GAME_STEPS` = 1,107,296,256 (D2), `RUN0_READS` = [20, 44, 88, 132, 176], half read 88 (D3), and the held line `[hg] held_line` (D1) are fixed there; the rows below are otherwise unchanged.

| Name | Status | Value or source |
|---|---|---|
| `TRAIN_SIZES` | MEASURED word, lead | **[4v3]**: L2.9 row 2 (reading 1 128 of 1,000, upper bound 15.0 %; readings 2 and 3 the same) |
| `CONTROL_SIZE` | MEASURED word; choice: lead's call under R71, owner to review (morning digest) | **2v1**: smallest R69 size L2.9 reads defended (lower bound 57.2 % reading 1, 80.5 % pool) |
| `BEST_<size>`, `BAR_<size>` | MEASURED (L2.9 cells; B6 recomputes) | 2v1 guard_mirror_z, 830 v strike_low (80.5-85.2 %); 4v3 guard_mark_edge_z, 128 v strike_straight (10.9-15.0 %) |
| `BAR_HELD_<size>` | MEASURED | 2v1 600 v strike_late_low (56.9-63.0 %); 4v3 273 v strike_late_low (24.6-30.1 %) |
| `BAR_ALL_<size>` | MEASURED | 2v1 guard_field_z 603 v strike_late_low (57.2-63.3 %); 4v3 guard_mark_edge_z 128 v strike_straight |
| `R0A_SCRIPT`, `R0B_SCRIPT`, `R0C_SCRIPT` | MEASURED cells, PROPOSED rule (§8) | 926 (guard_mirror_z v strike_high), 394 (guard_field_z v strike_straight), 510 (guard_mark_edge_z v strike_sacrifice); marks 0.876, 0.344, 0.460 |
| `M_MARGIN` | lead's call under R71, owner to review (morning digest) | 0.03 (no-drop line at 2v1: 0.800) |
| decision 3, `HELD_OUT_GATED` | lead's call under R71, owner to review (morning digest) | held out of training, scored only, not gated (INFO line) |
| decision 5 | lead's call under R71, owner to review (morning digest) | A: tier 2 before any reader page |
| decision 6 | lead's call under R71, owner to review (morning digest) | A: win-only first |
| `[budget_hg]`, phase "HG", HG.0-HG.5 | lead's call under R71, owner to review (morning digest) | §15; the owner is told when the key is added, no ruling needed |
| `CONTROL_SIZE` 2v1, and 3v2 not trained | lead's call under R71, owner to review (morning digest) | §3: one control is enough; 2v1 is the cheaper |
| R0c (a second 4v3 run 0, v strike_sacrifice) | lead's call under R71, owner to review (morning digest) | §8: the second, different 4v3 failure; about 0.3-0.5 GPU-h more |
| Run 0 mark rule (best script v that attacker) and its 0.05 margin; one follow-up seed per run 0 arm; run 0 read on its own starts | lead's call under R71, owner to review (morning digest) | §8 |
| Uniform pool (no weighting toward the two hard attackers) | lead's call under R71, owner to review (morning digest) | §4: a weighting would be chosen from the scoring cells |
| 0.6 s decision rate kept (L5.1's recipe), read beside the held-script line | lead's call under R71, owner to review (morning digest) | §5, §8, §12 |
| 11 GPU-h notice line (not a limit) | lead's call under R71, owner to review (morning digest) | §14 rule 5 |
| Tier 2 "tier 1 only" rule (≥ 0.10 below tier 1 `W`, or word lost) | lead's call under R71, owner to review (morning digest) | §13 |
| What a 4v3 PASS asks | for the owner's information (morning digest) | §10: ≥ 531 of 1,000 in all six pool cells at once, beyond every script (best 128; per attacker 394 and 510); a team that beats every script can still FAIL "learned, not defended" |
| `REF_<size>_SHA`, `REF_<size>_START_SHA` | OPEN, code | reference files (B6) |
| `GAME_STEPS`, `RUN0_READS`, `CAP_<size>` | OPEN, lead | from the pilot, pinned before run 0 ("lead's cap, no owner limit (R71)") |
| `REPLAY_TOL` | OPEN, code | from test T8 (§11's PROPOSED formula on L2.9's cell counts), pinned before run 0 |
| decision 6 = B (R72, 2 Dec 2026) | owner | §22: the shaped files below; the win-only files and their seeds stay frozen (D4) |
| `configs/ste_hg/route1_2v1_shaped_gates.toml` | FIXED at its commit (§22) | sha256 `cfdcd679dafbb9563a25aaf784d7c41eccd42e49ecfb75f83e65602b3d852007`; R0a 170401, follow-up 170411; C-2v1 Guard 170511-170513, Strike 170561-170563 |
| `configs/ste_hg/route1_4v3_shaped_gates.toml` | FIXED at its commit (§22) | sha256 `fcd3c19cf3a2668f2d9d5cbbb18e735af854dfa9a6b28458822688212bb4ea4f`; R0b 170402, R0c 170403, follow-ups 170412, 170413; T-4v3 Guard 170531-170533, Strike 170581-170583 |
| Seed blocks 1704xx, 1705xx | checked unused by grep (`tests/test_ste_hg_shaped_gates.py`) | run 0 under B 1704xx; main and control under B 1705xx |

## 21. Amendment before the FILL (2 Dec 2026)

The lead's decisions of 2 Dec 2026, made before any held-12 number of record exists, under R71 ("just train whatever",
which delegates them). Each answers a finding of the Opus advisor agent's gate-file read, 2 Dec (not the built-in advisor
tool). They are written into both gate files (`configs/ste_hg/route1_{2v1,4v3}_gates.toml`) before the FILL and freeze
with the post-FILL sha (D4).

| # | Decision | Reason |
|---|---|---|
| D1 | **Decision rate in the marks.** Each run 0 arm's mark = min(closed-loop mark as today, HELD12 share of the same mark script in the same cell − the arm's margin 0.05), where HELD12 is the B12 run of record (1,000 games on L2.9's starts of the size, script held 12 ticks, noise on). The C-2v1 no-drop line = min(`BAR_2V1`/1000 − 0.03, HELD12 share of `BEST_2V1` in its worst gated cell − 0.03). The closed-loop marks stay printed as INFO beside the result. Nothing else in §10 changes (T-4v3's absolute "defended" bar stays). Computed by code from a committed B12 result file pinned by sha256 in the gate file; never typed by hand. | Advisor finding 1: the learner decides every 12 ticks (0.6 s), the scripts react every tick. An informal probe (not of record) showed the best scripts held 12 ticks lose 0.25-0.29 at 2v1 height cells and about 0.13 at 4v3 against strike_sacrifice, so a mark set from closed-loop scripts can fail run 0 for the decision rate, not the learner. |
| D2 | **`GAME_STEPS` = 2 × L5.1's = 1,107,296,256 game steps = 176 updates**, one value for every arm and seed of both sizes. | Advisor finding 3: win-only reward, a 120 s horizon, and Guard learning in LS1.4 still climbing at 88 updates; the half-read stop ends non-learners early, so the longer budget costs little on a learner that does not learn. |
| D3 | **`RUN0_READS` rule:** reads at ceil(N × 0.11), ceil(N × 0.25), ceil(N × 0.5), ceil(N × 0.75) and N updates; `half_read` = the 0.5 read. With N = 176: **[20, 44, 88, 132, 176], half read 88**. | Advisor finding 5: the reads follow from `GAME_STEPS` by a rule fixed before any read, as §8 asks. |
| D4 | The §20 lead's calls are frozen with the post-FILL sha; any changed call after that means new runs on new seeds, never a re-read of old runs. | Advisor finding 4. |
| D5 | The 4v3 gate file header (line 26) named `CAP_2V1`; corrected to `CAP_4V3`. | Minor (a comment; no value changes). |

**How D1 is carried (code; B12 and the held line).**
- B12 (`scripts/ste_hg_held_line.py`, §18 row 10) plays `BEST_<size>` against the gated set and each run 0 mark script in
  its cell (2v1: guard_mirror_z v straight, flank, high, low, R0a's cell among them; 4v3: guard_mark_edge_z v the six pool
  scripts, R0c's among them, and guard_field_z v strike_straight, R0b's), held 12 ticks and at hold 1, on L2.9's 1,000
  starts, noise on, under the run contract. The hold-1 control is in band mode (B11's `band_tol` against the reference
  cell), since its batch shape differs from L2.9's; a count out of its band stops the job (exit 6).
- Its `results.json` of record is committed byte for byte as `configs/ste_hg/held12_<size>.json` and pinned in
  `[hg] held_line = { file, sha256 }` (a `FILL_` mark until then). The driver refuses run 0 and the main runs while the
  mark is unfilled (as `GAME_STEPS`); the pilot runs with it unfilled. A filled pin is checked in every mode: the file's
  sha256, its kind, every control PASS, this size, 12 ticks, 1,000 games, noise on, the reference's and the game's
  sha256, and every cell the line needs.
- `exploit.run0_mark` (with the held line) returns the lower of the two shares (exact fractions); `exploit.guard_read`
  compares in games and carries the closed-loop mark as INFO (`closed_loop_mark`) beside the mark used (`mark_source`).
  `exploit.hg_no_drop_line` gives the C-2v1 line (for B5); "its worst gated cell" is read as the lowest held-12 share of
  `BEST_2V1` over the gated set (ties to the earlier gated script), the same minimum `W` is taken over.

**The lead's two confirmations after B12's QC (2 Dec 2026, before B12's run of record).**
- D1's "worst gated cell" for the C-2v1 line is the lowest held-12 share of `BEST_2V1` over the gated set, as the code
  does: the held-12 counterpart of `BAR_2V1`, which is itself the lowest closed-loop share of `BEST_2V1` over that set.
- Under D1 the mark used is at most the held-12 share − 0.05, so §8's row "Arm FAIL, and the held script holds < the mark"
  is read against the closed-loop mark (INFO): a FAIL there is reported with the held and closed-loop shares beside it,
  never as "learner or decision rate, not separated" against the mark used.

## 22. Decision 6 = B (owner, R72, 2 Dec 2026)

The owner's ruling on decision 6 (R72, "go with B if they fail"), from the draft `ste_learning/drafts/HG_DECISION6.md`
("How run 0 would be re-run under B"). It applies to every run 0 arm whose follow-up seed (170311-170313, win-only) also
fails; an arm whose follow-up passes continues win-only on the frozen files.

- **What changes: training only.** Two new gate files, `configs/ste_hg/route1_{2v1,4v3}_shaped_gates.toml`, copies of
  the frozen files with `[trainer] side_overrides.guard = { shaping_weight = 1.0 }` (the base `shaping_weight` stays 0,
  as the preflight requires) and new seeds (run 0 1704xx, main and control 1705xx). A test pins every other key to the
  frozen file (`tests/test_ste_hg_shaped_gates.py`). The frozen win-only files stay byte for byte (D4).
- **What does not change:** the game, the pool, the marks (R0a 0.587, R0b 0.344, R0c 0.324 by `exploit.run0_mark`), the
  reads [20, 44, 88, 132, 176], the half read at 88 and its "learned" rule, the read starts (170320), the held line, §10's
  gates and the evaluation. Holds are still scored win-only: training and the gate now measure different things.
- **Bias (draft, appendix C):** the code's term is w × (φ' − φ), not w × (γφ' − φ). It pays about (1 − γ) × w × φ a
  decision for keeping the nearest attacker far: about 0.26 over a 120 s game at w = 1.0, about twice the hold's
  discounted +1 (0.13). Keeping attackers far for 120 s is a hold, so the lead accepts the risk. Only the nearest attacker
  counts: at 4v3 a decoy could hide a flanker. w = 1.0 is the Strike side's precedent, fixed before any shaped run.
- **B fails twice → A (pre-registered, R72):** an arm that fails B on both seeds (first and follow-up) goes to A (the
  scripts are the answer for that arm). No third reward.
- **One INFO line (no gate):** at each Guard run 0 read and in `learner_control.json`, the mean training game length of
  the last update (`num_games` × `rollouts` × `decision_ticks` / games ended, in s, from `train_log.jsonl`;
  `train_game_length_s`). The hold reads lag far behind it.
- **Launch:** as the frozen run 0 (`scripts/ste_job.py launch --task HG.1 ... --run0 --arm R0x --gates <shaped file>
  --expect-gates-sha256 <its sha256, §20>`), with the same pilot files: the shaping does not change the rates, and a
  Guard run 0 names its pilot without comparing the pilot's gate sha256 (as the frozen run 0 did).
- **Before the launch (lead):** the shaped files and the INFO line exist only on the branch `hg-shaped`; the GPU runs
  read the dev worktree, so `development` is fast-forwarded to `hg-shaped` first (`git merge --ff-only hg-shaped`), and
  only after the win-only follow-up seeds have ended: a run folder pins its code at the first launch (`code.json`), and
  a resume under other code is refused unless `--allow-code-change`. Budget: HG.1's used hours are the union of its
  jobs' GPU intervals (side by side count once, `ste/budget.py`), and the launch check is used + asked against 8.0, so
  a 1.8 GPU-h shaped launch is refused only once HG.1 has used more than 6.2 (1.65 used on 2 Dec with the follow-up
  seeds still running; each shaped launch checked dry then: passes). No cap change is needed for the shaped run 0.

## Review round 1 (2 Dec 2026; one reviewer; each finding checked against the code and records before acting)

| # | Finding | Answer | Where |
|---|---|---|---|
| 1 | K1-r cannot be evaluated; tolerance 0 at p = 0 or 1 | FIXED. Confirmed by the code: one generator per stream over the whole [N, M, 3] batch (`models/estimator_effect.py:124`, `:179-186`), and `replay_ok` wants exact games (CPU) or ≤ 10 / ≤ 20 (CUDA). K1-r is now counts only in a 3.5 SD band with a 10-game floor, on `BEST_<size>`'s gated cells only (4-8, not every script's); B11 builds the band mode; T8 only confirms. The same cause breaks K6's `ctl_untrained_is_still` (exploiter and zero script sit in different batch rows), not raised by the review: moved to the band too | §11, §18 B11, §20 |
| 2 | TRAIN_SIZES rule conflicts with L2.9 row 3; gate (iii) trivial there | FIXED. Confirmed (`L2_9_SPEC.md` row 3). Each size now has a gated set by L2.9's rows: at a row-3 size the late scripts join the pool and the gate; row 4 goes to the owner. The "no drop follows from (iii)" note now holds in every branch | §3, §4, §9, §10 |
| 3 | INCONCLUSIVE without follow-up seeds | FIXED. Confirmed (VALIDATION_QC §0 rules 5, 6). Main and control arms: PASS or FAIL only, the FAIL names its reason per seed. Run 0: INCONCLUSIVE with one pre-registered follow-up seed each (170311, 170312; unused, grep), see 8 | §8, §10 |
| 4 | Decision rate 0.6 s against 20 Hz scripts not named | FIXED. Confirmed (`ste/exploit.py:764-768`). Named as an unmatched condition, an INFO line of `BEST_<size>` held 12 ticks (L4.1's existing held arm, `scripts/ste_l3_held_arm.py`, adapted: B12), and a limit. The review's "not built" refers to `HeldPlayer`'s docstring; the held arm was built and run for L4.1 (T88) | §5, §12, §17, §18 B12 |
| 5 | No power analysis for gate (iv) | FIXED in part. Rates added beside the options. The review's figures (about 15 % per seed at 0.03, 30 % at 0.02) are not supported by a Monte Carlo on L2.10's 2v1 cells: about 4 % and 12 % per seed, about 0.5 % and 4 % per size at 2 of 3 (the gate is per size, which the review's figure leaves out). The no-gain-no-loss reference is K1-r's in-batch replay of `BEST_<size>`, printed beside the gain | §2, §10 |
| 6 | Design §4 and §2 items dropped without a deviation list | FIXED. Deviations table added (no-drop per size, held-out gating, K1 band, K2 not applicable, K3 / K4 inherited from L2.9 and L2.10 on the same game file, start-offset robustness not carried) | §2 |
| 7 | "By reference" impossible in a gate file; copy not pinned | FIXED. Confirmed (`ste/noise_rule.py` `_scan_gate` follows named files under the naming file's rule). Values are copied; B10 adds the recipe-pin test | §7, §18 B10 |
| 8 | R0b overclaims; run 0 single seed with a final FAIL | FIXED. R0b relabelled "learns level blocking at 4v3", not feasibility of 0.531; the lenient multi-read pass explained (main gates read only the final checkpoint); one follow-up seed pre-registered | §3, §8 |
| 9 | Decision 5A rests on unverified B9; tier 2 observation unasked | FIXED. B9's sub-spec must say what the policy observes on tier 2; "no reader page until B9" stated | §13, §18 |
| 10 | Gate file pinned at step 4, edited at step 5 | FIXED. The frozen sha is the post-FILL file's, recorded before the first run 0; `RUN0_READS` is part of the gate | §8, §19 |
| 11 | Budget section underspecified | FIXED. `[budget_hg]`, phase key, task IDs and what goes in each number stated; whether a new key needs the owner's word is OPEN, owner | §15, §20 |
| 12 | Evidence wording looser than the records | FIXED. 4v3's 377-409 named as five Strike scripts; `BAR_4V3`'s expectation says the same; K6 cites T114's left column (every Guard script 0.0 % v high and low at 2v1) | plain words, §9, §11 |
| 13 | Citations checked | No change needed | — |

## v2: L2.9 fill (2 Dec 2026)

Sources: L2.9 record `records/2026-12-02_ste_l29_ratio_noise_record.md` (reviewed by two reviewers); the run folder
`runs/2026-12-02_ste_l29_main` on the RTX 5090 (`ratio_readings.json`, `cells/r2v1__b00.json`, `cells/r4v3__b00.json`;
exit 0, every control PASS, gate sha256 `5e06cce7…` as pinned in §9); L2.10 record; DISCUSSION R70, R71.

| Change | Why | Where |
|---|---|---|
| `TRAIN_SIZES` [4v3], `CONTROL_SIZE` 2v1; rows 3-6 did not fire, so both gated sets are the pool and the row-3 / row-4 branches stay only as the rule | L2.9 decision table, as applied in its record | §3 |
| Bars, held and all-script bars, start sha256 filled from the cell files | §9's definitions; values recomputed from the `holds` of each row and checked against the record | §9 |
| Run 0 mark rule changed: the best of the nine scripts against that one attacker, not `BEST_<size>`'s cell | at 4v3 `BEST_4V3` holds 128 v strike_straight, guard_field_z 394; a 0.078 mark tests nothing beyond "learned"; v1's intent ("about 0.33") was the best script against strike_straight | §8 |
| R0c added (4v3 v strike_sacrifice, mark 0.460, seeds 170303 / 170313) | strike_sacrifice is the second, different 4v3 failure (guard_field_z 0, guard_mirror_z 52); R0b alone would leave it untested until the 3-seed main runs | §3, §7, §8, §14 |
| Pool stays uniform; the 4v3 cell table and the trade-off between the two hard attackers added; a weighted pool named as the first lever after a "learned, not defended" FAIL | a weighting chosen from the scoring cells would tune training to the test; no weights in `ste/pool.py` | §4 |
| §10's false-fail rates recomputed from L2.9's 2v1 cells, maximin pick modelled | §19 step 1 of v1 | §2, §10 |
| `M_MARGIN` 0.03, decisions 3A, 5A, 6A, `HELD_OUT_GATED` no, `[budget_hg]` (HG, HG.0-HG.5): lead's calls under R71, owner to review (morning digest) | R71: "as in no need for the cap limit , just train whatever"; the owner delegates technical calls | §2, §15, §20 |
| Estimate 3.5-5.5 GPU-h (was 3-5): 4v3 ticks cost about 2.6 times 3v3's in L2.9's batches; 3v2 not trained | L2.9 speed table | §15 |
| Build list in build order with files, tests and run 0 / later | lead's request | §18 |
| §11 table repaired (K5 and driver-set rows sat after the band paragraph) | formatting | §11 |

## Review round 2 (2 Dec 2026; two reviewers on v2: R1 numbers and sources, R2 completeness; each finding checked against the cells, the records and the code before acting)

| # | Finding | Answer | Where |
|---|---|---|---|
| R1-1 | 2v1 throughput compared with "1.19 M" as if 4v3 | FIXED. Confirmed: the cell files' `game_steps_per_s` are 2v1 1,745,948, 3v2 1,186,075, 4v3 377,939. The comparison meant 3v2 (the other control candidate); now says so and gives 4v3's 0.38 M | §3 |
| R1-2 | Provenance narrower than the data used | FIXED. Confirmed and recomputed: 2v2 guard_field_z 260, 3v3 guard_mirror_z 43, 3v2 guard_field_z 693 (late_low) from `r2v2`, `r3v3`, `r3v2__b00.json`; "1,017 reaching, 712 around" from `ratio_readings.md` (4v3, guard_field_z v strike_sacrifice). Sources named | §3, §8, §9 |
| R1-3 | T114 "every Guard script 0.0 % v strike_high and strike_low" and T121-T124 unchecked | FIXED in wording; no contradiction. T114's left column says each script's worst hold (against high **or** low) is 0.0 %, not both; K6 now rests first on L2.9's 2v1 noisy cells (the six parent scripts hold 0 v strike_high and v strike_low, checked) and quotes T114 as written. T121-T124 checked: `records/LEDGER.md` rows T121 K1 job, T122 pilot, T123 main run, T124 reader | §11 |
| R2-1 | Run 0 read on the scoring starts; seed guard misses the new arm seeds | FIXED. Confirmed: run 0 reads play `ref.meta["seed"]`'s starts (`scripts/ste_exploit_l012.py` `run_run0`); the preflight and loader check only `train_seed`, `run0_seed` and one `[run0] train_seed`. Run 0 now reads on its own 1,000 starts (seed 170320, unused, grep), the mark compared unpaired (SD of the difference about 0.022 against the 0.05 margin); its controls stay on L2.9's starts in band mode. B3 extends both seed checks to every arm, follow-up and read seed, with T3 cases | §5, §7, §8, §18 B3 |
| R2-2 | 0.6 s against 20 Hz can make a run 0 FAIL meaningless; the held-script check came after run 0 | FIXED. B12 moved before run 0 (step 10) and extended to the three run 0 scripts in their cells; a run 0 arm FAIL where the held script is below that arm's mark is read "learner or decision rate, not separated" and goes to the owner as that. CPU cost at 4v3 UNVERIFIED; GPU fallback named | §5, §8, §12, §14, §18, §19 |
| R2-3 | Run 0 verdict logic ambiguous; driver mismatch; reads not expressible; half stop weak | FIXED (a)-(c), (d) stated. (a) seed result and arm verdict now separate rows: a half-budget stop is a seed FAIL; first seed FAIL → arm INCONCLUSIVE → follow-up. (b) confirmed `run0_status` (`ste/exploit.py:990-995`) uses INCONCLUSIVE for the cap reserve: that is re-capped and resumed, not a seed result; B3 writes the two in separate fields. (c) confirmed `run0_checkpoints` (`:984-987`) reads every `curve_every_updates`: B3 adds `[run0] reads` and `half_read`. (d) confirmed: with the zero Guard at 0 of 1,000 (upper bound 0.38 %), "learned" needs 8 holds. Kept as R71's narrow "does not learn" stop, with what it does not catch and why a stricter stop was not taken (it would make run 0 a speed check); the cost of not stopping is at most one run's cap | §8, §18 B3 |
| R2-4 | Star check for the Guard variant; no 4v3 CPU smoke; no second-game scoring item | FIXED. (a) confirmed (`scripts/ste_exploit_l012.py:224-229`): the check is a maximin over every `[players]` script, late ones included, so `g_star` / `s_star` carry the reference's all-player pair (expected guard_field_z at 2v1, not `BEST_2V1`), `BEST_<size>` is its own key, T6 checks the preflight passes. (b) T10 adds a 4v3 CPU micro run. (c) B13 added (later, before HG.3): `scripts/ste_score_matrix.py` scores a player on named game files but its script controls are exact replays, which the noise breaks; they move to band mode. Held-out cells need no item (B4 keeps them in the scoring batch) | §18 B6, B13, T10; §19 |
| R2-5 | 4v3 gate far above the evidence; implied gates; "≤ 530 = not defended" wrong | FIXED. A "what a 4v3 PASS asks" paragraph and a §20 row for the morning digest; (ii) and (iii)-at-2v1 named as implied labels for a FAIL's reason, the binding gates named; the wording now "below defended: not defended (≤ 469) or cannot tell (470-530); here 128". Gate unchanged: it is the owner's "defended" question | §2, §10, §20 |
| R2-6 | Several lead's calls not in the digest list | FIXED. §20 rows added: `CONTROL_SIZE` 2v1 and 3v2 not trained, R0c, the run 0 mark rule and 0.05, one follow-up seed, own run 0 starts, uniform pool, 0.6 s decision rate, 11 GPU-h notice, tier 2 0.10 rule | §3, §20 |
| R2-7 | Best-seed pick on the scoring starts biases the 0.10 flags | FIXED. Stated in §13 (winner's curse; INFO only; the three seeds' `W` shown side by side) | §13 |
| R2-8 | Scope, bars, Wilson cut, noise rule checked | No change needed | — |
