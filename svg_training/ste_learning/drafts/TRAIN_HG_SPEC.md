INTERNAL · spec of the R70 point 5 training (route 1, velocity policy, Guard team, trained only where the height scripts fail), written before any of its runs; every number that rests on L2.9's read is OPEN with a named placeholder · links: [HEIGHT_GUARD_DESIGN.md](HEIGHT_GUARD_DESIGN.md) §2-§8, [HG_TASK_PLAN.md](HG_TASK_PLAN.md), [L2_9_SPEC.md](L2_9_SPEC.md) (decision table, lead's review), [record L2.10](../../records/2026-12-02_ste_l210_height_tier12_record.md), [L3_L6_PIPELINE_SPEC.md](L3_L6_PIPELINE_SPEC.md), [pipeline record](../../records/2026-11-25_ste_l3_l6_pipeline_record.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R68-R71

# Route 1 height-guard training (R70 point 5): spec

**Status: DRAFT, 2 Dec 2026; one review round applied (findings and answers in "Review round 1", end).** Written by the
architect (Opus 5.5) on branch `train-hg-spec`, CPU reading only:
nothing built, launched or run. L2.9 is running; its read fills the placeholders (§3, §9) in a later commit, before any
gate file is written. Paths from `svg_training/`. Labels: FIXED (a ruling or the code), MEASURED (a record or file),
PROPOSED (with a reason), OPEN (the owner's or the lead's, named), UNVERIFIED (not checked). Training simulator, tier 1
(fast engine, Starling layer on, position noise on) unless said; observed in the training simulator only.

## In plain words
- The height-matching scripts defend 2v1 and 3v2 but not 4v3 (L2.10, other starts; L2.9 gives the numbers of record).
  This training asks whether a trained Guard team defends where no script does.
- 4v3 is not a height problem: the best `_z` script holds about 38-41 % against each of the five Strike scripts L2.10
  played (straight, high, low, late_low, late_high; flank, sacrifice and converge were not played with the `_z`
  scripts), hardest strike_straight (L2.10 tier 1: 377-409 of 1,000). It is level blocking that breaks under 1 cm of
  position noise. So
  the pass mark at 4v3 is "defended" itself (at least 50 % on the Wilson lower bound, about +0.15 over the script), not
  "within m of the script", which a copy of the script would meet.
- A small size the scripts already defend (expected 2v1) is trained too, as a control: the learner must reach the
  script's level there, else its 4v3 result means nothing.
- Order: two short "run 0" checks first (2v1 against strike_high, 4v3 against strike_straight); if the learner does not
  learn there (after one follow-up seed), stop. Then 3 seeds per size, scored on L2.9's own starts against L2.9's own script cells.
- Win-only reward (+1 hold, -1 reach), no shaping, as T114 is scored. Late-switch attackers never seen in training,
  only in scoring, unless L2.9 shows they are what fails at a size (then they are trained on and gated there, §3).
  The policy decides every 0.6 s, the scripts every 0.05 s: a known handicap, read beside the result (§5).
  Before any trained result goes on a reader page: a tier 2 (Isaac Lab) check.
- No owner limit on GPU-hours (R71); each job still carries a cap the lead sets from the pilot. Estimate 3-5 GPU-h.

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
| Design decision 2 (margin m below the best script) | **OPEN, owner** (`M_MARGIN`): A 0.02, B 0.03 (recommended, R64's middle), C 0.05. Used at the control size only (§10). Chance that a perfect copy of the script still fails the no-drop gate (PROPOSED estimate, §10): per seed about 0.12 / 0.04 / 0.002, per size (2 of 3) about 0.04 / 0.005 / < 0.001 | design §4, §7 |
| Design decision 3 (late-switch scripts) | **OPEN, owner**; this spec assumes A: held out of training, scored only | design §3 |
| Design decision 4 (budget) | FIXED by R71 (supersedes the 8.0 cap asked) | R71 |
| Design decision 5 (tier 2 cross-check) | **OPEN, owner**; this spec assumes A: before any trained result goes on a reader page (§12) | design §5 |
| Design decision 6 (reward) | **OPEN, owner**; this spec assumes A: win-only first, a shaped arm only if run 0 fails and the owner rules | design §7 |

**Where this spec departs from the design note (listed for the owner, R71: the spec carries §4 and §7 before launch).**

| Design note says | This spec | Why |
|---|---|---|
| §4 Stage T (ii): no drop below B(size) at **each** size | gated at the control size only; printed at a trained size | at a trained size the gated set's bar is "not defended" (≤ 530 of 1,000), so gate (iii) "defended" (≥ 531) already implies no drop; true in every branch of §3 |
| §2: training judged on the held-out late-switch attackers | INFO line, not gated (`HELD_OUT_GATED`, owner); at a size where L2.9 row 3 fires the late scripts are trained on and gated (§3) | a control failure on an unseen attacker would be ambiguous, and 2v1's late cells are where tier 1 reads up to 0.38 below tier 2 (§4) |
| §4 K1: T114 replay game for game | K1-r: L2.9's best-script cells replayed within a band, counts only (§11) | the noise stream is drawn over the whole batch (`models/estimator_effect.py:124`, `:179-186`), so another batch shape draws other noise per game |
| §4 K2 (`_z` with vertical zeroed equals its parent) | not run | a check of the scripts, not of a trained team; L2.9 / L2.10 carry it for the scripts that set the bars |
| §4 K3 (stand-still Strike never reaches), K4 (reach fires) | not re-run per job; inherited | properties of the game file, whose sha256 K1-s pins: L2.9 runs both on this file (`ctl_stand_still_*`, `ctl_reach_fires_*`, `L2_9_SPEC.md` controls) and L2.10 ran both at 2v1, 3v2, 4v3 |
| §4 INFO robustness: Strike start +1 mm, +10 mm, ±0.3 m; slow-vertical bracket | not carried; only the σ brackets (§12) | the training driver has no start-offset groups (the sweep driver's `strike_start_dz_m`); a later INFO task if the owner wants it |
| §4 Defended over "the six Strike scripts" | over the size's gated set (§3) | L2.9 row 3 can put the late scripts in the gated set |

## 3. Sizes and arms
**Which sizes train: OPEN until L2.9's read**, by L2.9's pre-registered decision table (`L2_9_SPEC.md`, "What would
change the decision"; reading 1, Wilson lower bound), applied to 2v1, 3v2, 4v3:
- `TRAIN_SIZES` = the sizes L2.9 reads "not defended" or "cannot tell" (expected: 4v3 only). A size failing only
  through cells marked "tier 1 pessimistic" or "tier 1 only" goes to the owner first (L2.9 rows 5-6).
- **Gated set per size (FIXED by L2.9's pre-registered rows; they bind over decision 3A at the size they name):**
  - reading 2 also fails (L2.9 row 2 alone; expected at 4v3, where every L2.10 cell is 365-444 of 1,000 on both tiers):
    the gated set is the pool (§4); the late scripts are held out (decision 3A).
  - reading 1 fails and reading 2 is defended (L2.9 row 3: "the training opponent pool must hold both late scripts"):
    strike_late_low and strike_late_high join that size's training pool and its gated set; nothing is held out at that
    size, and its held-out line (§12) is empty. Without this a copy of the best script would pass gate (iii), since its
    pool-only worst hold is then defended, and the gate would never read the cells that failed.
  - reading 2 fails and reading 3 is defended (L2.9 row 4): to the owner before any run at that size (as L2.9).
  - the control size: defended in reading 1, so in reading 2 too; the gated set is the pool, late scripts held out.
  At a trained size the best script's worst hold over the gated set is therefore "not defended" (≤ 530 of 1,000) in
  every branch: the gated set is the set on which L2.9 read the failure (reading 2's set is the pool; reading 1's is
  pool plus late).
- `CONTROL_SIZE` = the smallest R69 size L2.9 reads "defended" (expected: 2v1). PROPOSED: one control size only; 3v2
  joins only if it is on `TRAIN_SIZES`.
- If L2.9 reads 4v3 "defended", nothing trains under this spec and the lead returns to the owner (no 4v3 question left).

| Arm | Size | Opponent in training | Seeds | Gated |
|---|---|---|---|---|
| R0a run 0 (K5, positive control) | 2v1 | strike_high, fixed | 1 (+1 follow-up, §8) | yes: §8 |
| R0b run 0 (K5, learns level blocking at 4v3) | 4v3 | strike_straight, fixed (L2.10's hardest cell) | 1 (+1 follow-up, §8) | yes: §8 |
| T-<size> main | each of `TRAIN_SIZES` | the size's pool (§3, §4) | 3 | yes: §10 |
| C-<size> control | `CONTROL_SIZE` | the pool (§4) | 3 | yes: §10 |
| Shaped arm | — | — | — | not in this spec: only if a run 0 fails and the owner rules decision 6 |

One gate file per size (the format carries one `[run] size`, `configs/ste_l3/velocity_gates.toml` `[run]`).

## 4. Opponents
- **Pool (PROPOSED, R69):** at 3v2 and 4v3 strike_straight, strike_flank, strike_high, strike_low, strike_sacrifice,
  strike_converge; at 2v1 the first four (sacrifice and converge fly as straight at one Strike drone and are not played,
  as L2.9). One drawn per game, uniform, by `ste/pool.OpponentPool` (game identity draw, `ste/pool.py:57`).
- **Held out (decision 3A; not at a size where L2.9 row 3 fires, §3):** strike_late_low, strike_late_high: never in the
  pool, played in scoring only. Today the
  pool is every `[players]` Strike script but `random` (`ste/pool.py:84-86`) and the scoring batch is the same list
  (`scripts/ste_exploit_l012.py:752-756`): a held-out list is a build item (§18, B4).
- **Held-out scripts are not in any gate (decided on purpose, PROPOSED).** The control's hardest cell is expected to be
  strike_late_low (L2.10 tier 1: guard_mirror_z 620 of 1,000, its worst; tier 2 997). Scoring the control on it would
  (i) make a control failure ambiguous (no copy of the script, or no generalisation to an attacker never seen?), and (ii)
  rest on a cell where tier 1 reads 0.38 below tier 2 (L2.10 "tier 1 pessimistic"). So gates and bars are on the pool's
  scripts; the held-out cells are an INFO line beside them (§12), with the same script's held-out cells as their bar.
  Whether a trained size must also be defended on the held-out pair is **OPEN, owner** (`HELD_OUT_GATED`; recommended
  no for this first training: the pool lacks late attackers by design).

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
  then ambiguous between the learner and the decision rate. INFO read (§12): `BEST_<size>` held 12 ticks against the
  gated set on the same starts (L4.1's held-command arm, `scripts/ste_l3_held_arm.py`, adapted: B12). If the held
  script falls well below the closed-loop one, a trained failure is read as "decision rate not excluded". Not changed
  in this spec: a faster decision rate is a different recipe from L5.1's.
- **Starts:** training and curve games use their own seeds (§7); scoring uses L2.9's 1,000 starts of the size (T114's
  starts: game seed 110000, the size's draw), through a reference file made from L2.9's run (§9).

## 6. Reward (decision 6A)
Win-only: Guard +1 on a hold (the 120 s clock ends), −1 on a reach; `shaping_weight = 0` (FIXED by the code:
`core/rewards.py:17-20`, `RewardsCfg` `core/game_config.py:307-309`). Same as T114's scoring, so training and gate
measure one thing. Risk: one reward per 120 s game, 200 decisions of 0.6 s, γ 0.99 → a hold's reward is weighted
0.99^200 ≈ 0.13 at the start. In L5.1's tag game the same recipe gained over the best script (903 against 808 of 1,000,
pipeline record `:133`), but the tag game ends earlier. Run 0 is the check (§8).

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
- **Step budget:** `GAME_STEPS` (OPEN, from the pilot; PROPOSED start point L5.1's 553,648,128 = 88 updates), one value
  for every arm and seed of a size; if the pilot shows a size cannot fit it, the lead sets it per size before any run 0.
- **Seeds (PROPOSED; block 170xxx is unused under `configs/`, `source/`, `scripts/`, checked by grep):** pool 170001;
  run 0 R0a 170301, R0b 170302, their follow-up seeds (§8) R0a 170311, R0b 170312; main seeds per size `1702<k><s>`, k = 1 (2v1), 2 (3v2), 3 (4v3), s = 1..3 (e.g.
  170231-170233 at 4v3); curve 170900 (256 games); clips 170950. Never 110000 (the scoring starts; preflight refuses it,
  `scripts/ste_exploit_l012.py:231-234`). 3 seeds per arm for a method claim, pass at ≥ 2 of 3 (VALIDATION_QC §0 rule 6).

## 8. Run 0 (K5) and its pass marks
Run 0 trains against one fixed opponent at a run's budget and cap, read at pre-listed checkpoints; PASS at the first
passing read (the run stops there), as L3.4 (`scripts/ste_exploit_l012.py:1083-1086`; L3.4 passed at update 10 of 88).
Today run 0 is Strike-only (`:277`, `:1089`): a Guard run 0 is build item B3.

| | R0a (positive control) | R0b (does the learner learn level blocking at 4v3?) |
|---|---|---|
| Size, opponent | 2v1 v strike_high | 4v3 v strike_straight |
| Script mark | `R0A_SCRIPT` = L2.9 r2v1's best Guard script (reading 1 maximin) hold v strike_high | `R0B_SCRIPT` = L2.9 r4v3's best Guard script hold v strike_straight |
| PASS | a read with trained hold ≥ `R0A_SCRIPT` − 0.05 (L0.12's rule shape) | a read with trained hold ≥ `R0B_SCRIPT` − 0.05 |
| Also | learned: trained Wilson lower bound above the untrained (zero) upper bound | the same; INFO: is the read "defended" against this one attacker? |
| Stop early (R71) | at the half-budget read, "learned" fails → FAIL, run stops | the same |
| First seed fails | INCONCLUSIVE: the follow-up seed 170311 runs (same reads, same marks) | INCONCLUSIVE: follow-up seed 170312 |
| On FAIL (both seeds fail; final) | **every** main and control run waits; owner asked decision 6 (shaped arm) | 4v3 (and every `TRAIN_SIZES` size with x ≥ 2) waits; owner asked decision 6; the control may still run |

**What run 0 shows (and does not).** R0b's mark (the 4v3 script's hold − 0.05, about 0.33 if L2.9 reads as L2.10) is
far below "defended" (0.531): a PASS shows the learner learns level blocking against one attacker as well as the
script, not that 0.531 is reachable at 4v3; R0b is not read as feasibility of the main gate. The reads at several
checkpoints make the pass lenient on purpose (run 0 asks "does it learn at all"); the main gates (§10) read only the
final checkpoint, so a lenient run 0 cannot lift a main result. One seed can fail by learner variance alone, so a
failed first seed is INCONCLUSIVE with one pre-registered follow-up seed (VALIDATION_QC §0 rules 5 and 6): PASS if the
follow-up passes (the record names both seeds), FAIL (final) if it fails too. The L3.4 precedent was one seed, but it
stopped only a pipeline check; here a FAIL stops the whole task.

`RUN0_READS` (update numbers, OPEN from `GAME_STEPS`; PROPOSED 10, 22, 44, 66, final, the half read at 44 of 88);
part of the gate file and frozen with it (more reads give more chances to pass). Scored on 1,000 of L2.9's starts of
the size. R0a and R0b may run side by side (§15).

## 9. Bars (from L2.9's cells; never L2.10's draw)
Bars are computed by code (VALIDATION_QC §0 rule 3) from a reference file per size, made from L2.9's run folder by
`scripts/ste_l012_reference.py --t44 <L2.9 run> --variants r<n>v<x> --as-variant blocking --source "L2.9 ..."` (the
T70 precedent: it copies the group's starts and per-game cells, refusing a run whose job did not exit 0 or whose controls
are not all PASS). So the trained team is scored on exactly the starts the bars were played on (T114's starts). Pins:
reference sha256, start sha256, and L2.9's gate sha256 `5e06cce74acd107908e0ca28e3ee4bb7a54186a4d776d33e37e676045a35f254`.

| Placeholder | Definition (OPEN until L2.9's read) |
|---|---|
| `BEST_<size>` | L2.9 r<size>'s best Guard script by maximin over the size's **gated set** (§3; the pool unless L2.9 row 3 fires) (`sweep._maximin`, L2.9's tie rules) |
| `BAR_<size>` | `BEST_<size>`'s worst hold over the gated set, and that cell (e.g. `BAR_4V3` = L2.9 r4v3 best script's worst pool hold; expected near 0.37, strike_straight, from L2.10's five played Strike scripts only: flank, sacrifice and converge were not played with `_z` scripts there) |
| `BAR_HELD_<size>` | `BEST_<size>`'s worst hold over strike_late_low and strike_late_high (INFO bar; none at a row-3 size) |
| `BAR_ALL_<size>` | L2.9 reading 1's best script and worst hold over all Strike scripts (beside it, INFO) |
| `R0A_SCRIPT`, `R0B_SCRIPT` | §8 |
| `REF_<size>_SHA`, `REF_<size>_START_SHA` | from the reference files |

## 10. Gates per arm (written into the gate files before the pilot; never moved)
Per seed, on the final checkpoint (mean actions), 1,000 games a cell on L2.9's starts, Wilson 95 % (`core/metrics.py`):
`W` = the trained team's worst hold over the size's gated set (§3) (cell named).

| Arm | Seed passes when | Size passes when |
|---|---|---|
| T-<size> (L2.9: not defended / cannot tell) | (i) every control PASS; (ii) learned (trained lower bound above the zero twin's upper bound, the cell of `W`); (iii) **defended**: lower bound of `W` ≥ 0.50 (≥ 531 of 1,000) | ≥ 2 of 3 seeds pass. "No drop below `BAR_<size>`" follows from (iii) (the bar is the gated set's, read "not defended", so ≤ 530 of 1,000 in every branch of §3) and is printed, not gated |
| C-<size> (L2.9: defended) | (i), (ii) as above; (iii) defended; (iv) **no drop**: `W` ≥ `BAR_<size>` − `M_MARGIN` (point estimates; paired on starts, not on noise) | ≥ 2 of 3 seeds pass |

Verdict words (VALIDATION_QC §0 rule 5): no INCONCLUSIVE is registered for the main and control arms, so no follow-up
seeds. A size **PASS** (≥ 2 of 3 seeds pass) or **FAIL** (otherwise; final). The read of a FAIL names its reason per
seed: "did not learn" (gate (ii)), "learned, not defended" (iii), "drop" (iv); with 2 or more seeds "did not learn" the
FAIL goes to the owner with decision 6 (a learner problem, not an answer to the question). A failed control is no
verdict (§14).
**Gain over the bar (INFO):** `W` − `BAR_<size>` with both intervals; "real" = intervals disjoint (the L5.1 rule).
Beside it (INFO), `BEST_<size>`'s own cells replayed in this job's batch (K1-r, §11): a no-gain-no-loss reference
through the same driver path and the same noise layout.

**How often gate (iv) fails a perfect copy (PROPOSED estimate, computed for this spec, not MEASURED).** `BAR` and `W`
are each a minimum over the gated cells of 1,000 games; their noise is drawn independently (the stream is reseeded per
batch). A Monte Carlo of 400,000 pairs, with the true holds of a copy set to L2.10's 2v1 tier 1 `_z` cells (straight
1.000, high 0.907, low 0.812; flank, not played there, set to 1.000), gives a per-seed false fail of about 0.12 at
m = 0.02, 0.04 at 0.03, 0.002 at 0.05; at 2 of 3 seeds, about 0.04, 0.005, < 0.001. Not modelled: the start pairing
(it lowers the spread, so the rates are upper-side) and the maximin pick of `BEST` (it biases `BAR` up when two
scripts' worst holds are close; at 2v1 L2.10's parent script's worst is 0 of 1,000, so small there). Re-computed from
L2.9's cells when its placeholders are filled (§19 step 1), before the owner rules decision 2, and printed beside the
options.

## 11. Controls with known answers (run before training; a failure stops the stage, exit 6)

| ID | What | Known answer |
|---|---|---|
| K1-r (K1-style, band) | `BEST_<size>`'s cells against each script of the gated set (4 to 8 cells), replayed in the controls batch on the size's L2.9 starts | each hold count within `REPLAY_TOL` of L2.9's: max(⌈3.5 · √2 · √(1000 p (1−p))⌉, 10) games, p = L2.9's hold fraction in that cell; counts only, per-game outcomes not compared (B11). Examples: p = 0.37 → ± 76; p = 0.812 → ± 62; p = 0 or 1 → ± 10 (the floor: at p(1−p) = 0 the formula is 0, and a different noise draw can move a near-certain cell by a few games) |
| K1-s | starts sha256 = `REF_<size>_START_SHA`; game file sha = §5's; noise on (driver check, B2) | equal |
| K6 | the untrained Guard (zero-mean head) against the `zero` script in the same batch, counts within the K1-r band (the driver's existing control `ctl_untrained_is_still`, moved to band mode: the two cells sit in different batch rows and so draw different noise, B11); and at 2v1 v strike_high it holds ≤ 50 of 1,000 (PROPOSED: in T114, noiseless, every Guard script, guard_parked_centre included, held 0.0 % against strike_high and strike_low at 2v1, `records/2026-12-01_ste_ratio_test_record.md` "left column"; the noise only lowers Guard holds) | as stated; at 4v3 v strike_straight the zero hold is INFO |

**Why a band, not a game-for-game replay (MEASURED by reading the code).** The estimate error draws one tensor
[N, M, 3] per stream from one generator over the whole batch (`models/estimator_effect.py:124`), reseeded from the game
seed (`:179-186`, called through `core/starling_layer.py:150-154`). A game's draw therefore depends on its row in the
batch and on the batch's size: a cell replayed in a batch of another shape, or in another slice of the same batch,
plays other noise. The driver's `replay_ok` (`ste/exploit.py:879-897`) wants every game equal on CPU, and on CUDA holds
within `replay_count_tol_cuda_games` (10) and at most `replay_differ_tol_cuda_games` (20) games of another outcome
(`configs/ste_l3/velocity_gates.toml:86-87`); under the noise both would fail on chance alone. B11 adds the band mode.
**Band width:** ± 3 SD of the difference of two independent 1,000-game draws is L2.9's K1 rule for one cell; here up
to 8 cells per job each stop the job, so 3.5 SD: under a normal approximation each cell's false stop is about 0.0005
and a job's at most about 0.004 (8 cells), against about 0.02 at 3 SD. The start pairing makes the true spread
smaller, so these are upper-side. What K1-r still catches: a wrong reference, a wrong cell mapping, a game or player
change that moves a count by more than the band; K1-s catches a wrong start set or game file exactly.
| K5 | run 0 (§8) | PASS |
| driver set | paired starts, one-for-one, no non-finite action; curve and final batches repeat the controls (`scripts/ste_exploit_l012.py:484`) | PASS |

## 12. INFO reads (no gate)
- Held-out line: trained worst hold over the two late scripts, its word, and the paired difference to `BAR_HELD_<size>`
  (empty at a size where L2.9 row 3 fires: the late scripts are gated there, §3).
- Decision-rate line (§5): `BEST_<size>` held 12 ticks against the gated set on the same starts, beside its
  closed-loop cells (CPU; B12).
- `BAR_ALL_<size>` and L2.9 reading 1's word beside the gate; the noiseless T114 number beside that.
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

## 14. Stop rules
1. A failed control (K1-r, K1-s, K6, driver set) stops that job, exit 6, terminal; nothing after it at that size runs.
2. R0a FAIL stops all main and control runs; R0b FAIL stops 4v3 (and other x ≥ 2 sizes on `TRAIN_SIZES`). Then the owner
   (decision 6). One fix at a time (owner memory: sequential debugging).
3. A non-finite action, loss or weight stops the run (exit 5).
4. The noise rule refuses a gate file or a game before any game (exit 2).
5. A job reaching its cap stops (exit 3); the lead re-caps from the measured rate, records why ("lead's cap, no owner
   limit (R71)") and resumes; a cap is not a gate. Projected total above 10 GPU-h (twice the estimate): the lead tells
   the owner before the next launch (PROPOSED; not a limit, a notice).
6. A change needed outside `svg_training/` stops and asks.

## 15. Pilot and per-job caps
- **Pilot** (`--pilot`, alone on the GPU): at each trained size and the control size, training game-steps/s at 8,192,
  16,384 and 32,768 games, peak memory, one timed evaluation batch (the driver's `[pilot]`). Expected ≤ 0.1 GPU-h each;
  cap 0.2.
- **Per-job cap** (the lead's, from the pilot, written in the run's `job.json` and the budget line, labelled "lead's cap,
  no owner limit (R71)"): `CAP_<size>` = (`GAME_STEPS` / pilot rate + 3 evaluation batches at the timed rate + 600 s
  final reserve + 120 s clip reserve) × 1.1, rounded up to 0.1 h. Run 0 takes its size's cap. Rates are solo; a job
  beside a sibling (`--allow-siblings`) asks `CAP_<size>` × 1.5 (unmeasured slowdown, as L2.9's rule).
- **Budget line (PROPOSED, the lead's; one item for the owner):** a new section `[budget_hg]` (pattern of `[budget_ls]`,
  `configs/ste_learning.toml:105-114`) so hours above L1 + L2's 13 are booked here. What the loader (`ste/config.py`)
  needs and what goes in:
  - a phase key, PROPOSED `"HG"`, added to `TASK_IDS` with its task IDs (PROPOSED: HG.0 pilot, HG.1 run 0, HG.2 main and
    control runs, HG.3 noise brackets and held-script line, HG.4 tier 2 cross-check, HG.5 3-D clips; final IDs at B10);
    `phases = ["HG"]`, `closed = false`;
  - `task_cap_gpu_h`: the lead's per-job caps from the pilot, summed per task ("lead's cap, no owner limit (R71)");
  - `phase_cap_gpu_h`: a number the launcher needs, not a limit (R71 sets none): PROPOSED the sum of the task caps, so
    the loader's sum check holds; raised by the lead with the task caps, announced each time.
  The `[budget_ls]` precedent was an owner ruling (R39, R43). Whether a new phase key needs the owner's word under R71
  is **OPEN, owner** (recommended: the owner is told when it is added, as a side-track addition, and need not rule).
  The change stays inside `svg_training/`.
- **Estimate (PROPOSED, from MEASURED rates):** L5.1's Guard run 0.246 GPU-h at 3v3, 553.6 M game-steps (pipeline record
  `:133`, `:375`); 4v3 has one drone more and longer games once it holds: 0.3-0.5 a run. 2 sizes × 3 seeds ≈ 2-3; run 0
  × 2 ≈ 0.3-0.8 (+ 0.15-0.4 per follow-up seed, only if a first seed fails); held-script line 0 (CPU); pilot 0.1-0.2; noise brackets 0.1; 3-D clips 0.2-0.4; tier 2 0.3-0.5. **About 3-5 GPU-h**; + about 1.5
  if 3v2 trains.

## 16. Videos (STANDARDS §8; owner, 1 Dec 2026)
- **2-D, every run** (run 0 included): the driver's clips (`scripts/ste_exploit_l012.py:919-950`, `viz/replay`, height
  panel on by default, `viz/replay.py:231-236`), on the clip seed's own starts: per run the worst pool cell and the worst
  held-out cell, one hold and one reach each where they exist.
- **3-D, key games** (`scripts/ste_clips3d_picks.py`, pick file as L2.10's reader writes it): per trained size, the best
  seed's worst pool cell (lowest-index hold and reach on the scoring starts) and `BEST_<size>` on the same game indices
  (same start, script against policy), about 4 per size, 2 at the control size. Needs a pick-file writer for policy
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

| # | Change | Where | Test |
|---|---|---|---|
| B1 | Allow the tag-off blocking game behind an explicit flag (PROPOSED `[run] game = "blocking"`, optional): today preflight refuses tag off (`scripts/ste_exploit_l012.py:309-311`) | driver preflight | T1: a tag-off game refused without the flag, accepted with it; every existing gate file loads and plays as before |
| B2 | R70 rule in the training driver (HG_TASK_PLAN L2.8a item 5): `[run] position_noise` optional in `ste/exploit.py` `_SECTION_OPTIONAL` (`:93`); "on" refuses a noiseless game (exit 2); "noiseless" labels results "noiseless (R70): INFO only" | `ste/exploit.py`, driver | T2: refusal and label; `tests/test_r70_noise_default.py` scans the new gate files |
| B3 | Guard-side run 0: `[run0] side` optional (default "strike", today's behaviour), mark from the reference cell of `[run0] script`, half-budget "learned" stop, `[run0] follow_up_seed` (INCONCLUSIVE → one follow-up seed, §8) | driver `:277`, `:1089`, `run0_controls` | T3: CPU micro run 0 on 2v1 (a few updates) writes `learner_control.json`; a failed first seed reads INCONCLUSIVE and names the follow-up seed; Strike default bit-identical |
| B4 | Held-out list: `[pool] held_out` (empty allowed: a size where L2.9 row 3 fires), excluded from `pool_members`, included in the scoring batch | `ste/pool.py:84`, driver `info_cells` | T4: no draw ever picks a held-out script; the pool's draws equal `pool_draw` over the remaining K; an empty list equals today's pool |
| B5 | HG verdict: `W` over the gated set's cells (§3), defended on the Wilson lower bound, no-drop by `M_MARGIN` at a control size, 2 of 3, PASS or FAIL with a reason per seed, held-out, decision-rate and gain INFO, bars by code from the reference | new `ste/hg_verdict.py` + `verdict` subcommand | T5: synthetic results through every branch (defended / not / cannot tell, drop, 1-3 seeds, "did not learn" in 2 seeds → FAIL to the owner, a row-3 size with late scripts gated) |
| B6 | References from L2.9 (one per size) and their pins; s* chosen over the size's gated set (§3) | `configs/ste_hg/` | T6: bars from the file equal L2.9's reader numbers |
| B7 | Observation pin | test only | T7: with the noise on, the policy's observation equals `build_obs` of the true state (no estimate in it), and the scripts get the same tensor |
| B8 | Pick-file writer for policy games; pick checker accepts a policy label | driver, `scripts/ste_clips3d_picks.py` | T9: a pick file from a CPU micro run passes `--plan-only` |
| B9 | Tier 2 scoring of a trained velocity policy in the blocking game (L2.10's tier 2 path + L0.3's loader) | sub-spec when B1-B6 land | its own smoke (C-1a as L2.10) |
| B10 | Budget section `[budget_hg]`, `TASK_IDS` (§15), gate files per size (`configs/ste_hg/route1_<size>_gates.toml`) with L5.1's recipe copied (§7) | `configs/`, `ste/config.py` | `tests/test_ste_config.py`; a gate-file load test; a recipe pin (as `tests/test_ste_l3_pipeline_gates.py`): each gate file's `[trainer]`, `[learner]`, `[controls]` equal `configs/ste_l3/velocity_gates.toml`'s except `game_steps_per_run`, `side_overrides`, the game and B11's keys |
| B11 | Band-mode replay under the noise: `[controls] replay_mode = "band"` (optional; default today's exact / CUDA-tolerance mode), counts only, `REPLAY_TOL` as §11 (3.5 SD of the difference, floor 10 games), per-game outcomes not compared; used by `ctl_reference_replay` and `ctl_untrained_is_still` | `ste/exploit.py` `replay_ok`, driver `:484-517` | T11: band arithmetic (p = 0, 1, 0.37, 0.812); a noisy cell replayed in another batch shape passes the band and fails the exact mode; a count shifted by band + 1 fails; default mode bit-identical |
| B12 | Held-script line (§5, §12): `scripts/ste_l3_held_arm.py` run on an HG gate file (tag off, noise on) for `BEST_<size>` against the gated set; its hold-1 control moves to band mode (B11), since the held arm's batch has another shape than L2.9's | `scripts/ste_l3_held_arm.py` | T12: hold-1 band control passes on a CPU micro cell; held 12 ticks differs from hold 1 on a noiseless cell (as L4.1) |
| — | T8: confirm the batch-shape dependence read from the code (§11) | test only | CPU: one noisy cell in a 1-cell and a 3-cell batch, same starts; expected: per-game outcomes differ, counts within the band |

Also a CPU smoke (T10): a 2v1 training of 2 updates on the noise file, finite, checkpoint written and resumed.
B9's sub-spec also answers what the policy observes on tier 2 (§13).

## 19. Order
1. L2.9 read and record → this spec's placeholders filled in one commit (`TRAIN_SIZES`, `CONTROL_SIZE`, each size's
   gated set by L2.9's rows (§3), bars, `R0*`, the no-drop false-fail rates of §10 from L2.9's cells).
2. Owner rules decisions 2, 3, 5, 6, `HELD_OUT_GATED`, and reads the deviations table (§2) and the budget-key item (§15).
3. Build B1-B8, B10-B12, tests first → one Sonnet QC → merge to `development`; B9's sub-spec.
4. Gate files written with every value but the FILL keys; R70 scan; one Sonnet review; advisor read (an Opus agent,
   not the built-in tool).
5. Pilot (it runs on the step-4 file; the pilot reads no gate) → `GAME_STEPS`, `CAP_*`, `RUN0_READS` filled (the FILL
   step, as `velocity_gates.toml`'s header) → commit. **The frozen sha256 is the post-FILL file's**, recorded in the
   commit before the first run 0; from then on the file never changes. `RUN0_READS` is part of the gate (more reads,
   more chances to pass), so it is fixed here from `GAME_STEPS` by the rule of §8, not chosen after any run 0 read.
6. R0a and R0b → read → stop (§14) or go.
7. Main and control runs (3 seeds each; siblings allowed) → HG verdict (CPU) → noise brackets → 2-D clips.
8. Tier 2 cross-check (§13) → 3-D clips → two Sonnet reviewers (numbers; completeness) → record, ledger, status.

## 20. OPEN list
| Name | Who | Filled from |
|---|---|---|
| `TRAIN_SIZES`, `CONTROL_SIZE` | lead | L2.9 decision table (reading 1, Wilson lower bound; rows 5-6 to the owner) |
| `BEST_<size>`, `BAR_<size>`, `BAR_HELD_<size>`, `BAR_ALL_<size>` | code | L2.9 reference per size |
| `R0A_SCRIPT`, `R0B_SCRIPT` | code | L2.9 r2v1 v strike_high; r4v3 v strike_straight |
| `REF_<size>_SHA`, `REF_<size>_START_SHA` | code | reference files |
| `REPLAY_TOL` | code | §11's formula from L2.9's cell counts (T8 only confirms the batch-shape dependence) |
| `M_MARGIN` | owner | decision 2 (recommended 0.03) |
| decision 3 (held out), `HELD_OUT_GATED` | owner | recommended: held out; not gated |
| decision 5 (tier 2 before pages) | owner | recommended A |
| decision 6 (win-only first) | owner | recommended A |
| `GAME_STEPS`, `RUN0_READS`, `CAP_<size>` | lead | pilot ("lead's cap, no owner limit (R71)") |
| `TASK_ID`s, `[budget_hg]` | lead | B10, §15 |
| a new budget phase key under R71: owner's word or only told? | owner | §15 (recommended: told, no ruling) |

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

