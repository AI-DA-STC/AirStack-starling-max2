INTERNAL · spec of the R70 point 5 training (route 1, velocity policy, Guard team, trained only where the height scripts fail), written before any of its runs; every number that rests on L2.9's read is OPEN with a named placeholder · links: [HEIGHT_GUARD_DESIGN.md](HEIGHT_GUARD_DESIGN.md) §2-§8, [HG_TASK_PLAN.md](HG_TASK_PLAN.md), [L2_9_SPEC.md](L2_9_SPEC.md) (decision table, lead's review), [record L2.10](../../records/2026-12-02_ste_l210_height_tier12_record.md), [L3_L6_PIPELINE_SPEC.md](L3_L6_PIPELINE_SPEC.md), [pipeline record](../../records/2026-11-25_ste_l3_l6_pipeline_record.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R68-R71

# Route 1 height-guard training (R70 point 5): spec

**Status: DRAFT, 2 Dec 2026, unreviewed.** Written by the architect (Opus 5.5) on branch `train-hg-spec`, CPU reading only:
nothing built, launched or run. L2.9 is running; its read fills the placeholders (§3, §9) in a later commit, before any
gate file is written. Paths from `svg_training/`. Labels: FIXED (a ruling or the code), MEASURED (a record or file),
PROPOSED (with a reason), OPEN (the owner's or the lead's, named), UNVERIFIED (not checked). Training simulator, tier 1
(fast engine, Starling layer on, position noise on) unless said; observed in the training simulator only.

## In plain words
- The height-matching scripts defend 2v1 and 3v2 but not 4v3 (L2.10, other starts; L2.9 gives the numbers of record).
  This training asks whether a trained Guard team defends where no script does.
- 4v3 is not a height problem: the best `_z` script holds about 38-41 % against every Strike script alike, hardest
  strike_straight (L2.10 tier 1: 377-409 of 1,000). It is level blocking that breaks under 1 cm of position noise. So
  the pass mark at 4v3 is "defended" itself (at least 50 % on the Wilson lower bound, about +0.15 over the script), not
  "within m of the script", which a copy of the script would meet.
- A small size the scripts already defend (expected 2v1) is trained too, as a control: the learner must reach the
  script's level there, else its 4v3 result means nothing.
- Order: two short "run 0" checks first (2v1 against strike_high, 4v3 against strike_straight); if the learner does not
  learn there, stop. Then 3 seeds per size, scored on L2.9's own starts against L2.9's own script cells.
- Win-only reward (+1 hold, -1 reach), no shaping, as T114 is scored. Late-switch attackers never seen in training,
  only in scoring. Before any trained result goes on a reader page: a tier 2 (Isaac Lab) check.
- No owner limit on GPU-hours (R71); each job still carries a cap the lead sets from the pilot. Estimate 3-5 GPU-h.

## 1. Question
At each size on the training list (§3), does a route 1 Guard team (velocity commands, IPPO), trained by win-only reward
against a pool of scripted Strike teams, **defend** (worst hold over the pool's Strike scripts, Wilson 95 % lower bound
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
| Design decision 2 (margin m below the best script) | **OPEN, owner** (`M_MARGIN`): A 0.02, B 0.03 (recommended, R64's middle), C 0.05. Used at the control size only (§10) | design §4, §7 |
| Design decision 3 (late-switch scripts) | **OPEN, owner**; this spec assumes A: held out of training, scored only | design §3 |
| Design decision 4 (budget) | FIXED by R71 (supersedes the 8.0 cap asked) | R71 |
| Design decision 5 (tier 2 cross-check) | **OPEN, owner**; this spec assumes A: before any trained result goes on a reader page (§12) | design §5 |
| Design decision 6 (reward) | **OPEN, owner**; this spec assumes A: win-only first, a shaped arm only if run 0 fails and the owner rules | design §7 |

## 3. Sizes and arms
**Which sizes train: OPEN until L2.9's read**, by L2.9's pre-registered decision table (`L2_9_SPEC.md`, "What would
change the decision"; reading 1, Wilson lower bound), applied to 2v1, 3v2, 4v3:
- `TRAIN_SIZES` = the sizes L2.9 reads "not defended" or "cannot tell" (expected: 4v3 only). A size failing only
  through cells marked "tier 1 pessimistic" or "tier 1 only" goes to the owner first (L2.9 rows 5-6).
- `CONTROL_SIZE` = the smallest R69 size L2.9 reads "defended" (expected: 2v1). PROPOSED: one control size only; 3v2
  joins only if it is on `TRAIN_SIZES`.
- If L2.9 reads 4v3 "defended", nothing trains under this spec and the lead returns to the owner (no 4v3 question left).

| Arm | Size | Opponent in training | Seeds | Gated |
|---|---|---|---|---|
| R0a run 0 (K5, positive control) | 2v1 | strike_high, fixed | 1 | yes: §8 |
| R0b run 0 (K5, feasibility) | 4v3 | strike_straight, fixed (L2.10's hardest cell) | 1 | yes: §8 |
| T-<size> main | each of `TRAIN_SIZES` | the pool (§4) | 3 | yes: §10 |
| C-<size> control | `CONTROL_SIZE` | the pool (§4) | 3 | yes: §10 |
| Shaped arm | — | — | — | not in this spec: only if a run 0 fails and the owner rules decision 6 |

One gate file per size (the format carries one `[run] size`, `configs/ste_l3/velocity_gates.toml` `[run]`).

## 4. Opponents
- **Pool (PROPOSED, R69):** at 3v2 and 4v3 strike_straight, strike_flank, strike_high, strike_low, strike_sacrifice,
  strike_converge; at 2v1 the first four (sacrifice and converge fly as straight at one Strike drone and are not played,
  as L2.9). One drawn per game, uniform, by `ste/pool.OpponentPool` (game identity draw, `ste/pool.py:57`).
- **Held out (decision 3A):** strike_late_low, strike_late_high: never in the pool, played in scoring only. Today the
  pool is every `[players]` Strike script but `random` (`ste/pool.py:84-86`) and the scoring batch is the same list
  (`scripts/ste_exploit_l012.py:752-756`): a held-out list is a build item (§15, B4).
- **Held-out scripts are not in any gate (decided on purpose, PROPOSED).** The control's hardest cell is expected to be
  strike_late_low (L2.10 tier 1: guard_mirror_z 620 of 1,000, its worst; tier 2 997). Scoring the control on it would
  (i) make a control failure ambiguous (no copy of the script, or no generalisation to an attacker never seen?), and (ii)
  rest on a cell where tier 1 reads 0.38 below tier 2 (L2.10 "tier 1 pessimistic"). So gates and bars are on the pool's
  scripts; the held-out cells are an INFO line beside them (§11), with the same script's held-out cells as their bar.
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
  commander: the comparison is fair, and both are optimistic about observation noise (§14). No observation noise is
  added to the policy: that would compare a handicapped learner with an unhandicapped script. Test T7 pins it (§15).
- **Starts:** training and curve games use their own seeds (§7); scoring uses L2.9's 1,000 starts of the size (T114's
  starts: game seed 110000, the size's draw), through a reference file made from L2.9's run (§9).

## 6. Reward (decision 6A)
Win-only: Guard +1 on a hold (the 120 s clock ends), −1 on a reach; `shaping_weight = 0` (FIXED by the code:
`core/rewards.py:17-20`, `RewardsCfg` `core/game_config.py:307-309`). Same as T114's scoring, so training and gate
measure one thing. Risk: one reward per 120 s game, 200 decisions of 0.6 s, γ 0.99 → a hold's reward is weighted
0.99^200 ≈ 0.13 at the start. In L5.1's tag game the same recipe gained over the best script (903 against 808 of 1,000,
pipeline record `:133`), but the tag game ends earlier. Run 0 is the check (§8).

## 7. Network, learner and seeds
- **Recipe (FIXED by reference, unchanged):** `configs/ste_l3/velocity_gates.toml` `[trainer]` and `[learner]`
  (L5.1's): skrl IPPO, one MLP [128, 128] per drone slot, a decision every 12 ticks (0.6 s), 16,384 games, 32 rollouts,
  5 epochs, 4 mini-batches, lr 3e-4, init log-std −1.6, yaw noise frozen, zero-mean start, γ 0.99, λ 0.95, entropy 0,
  value loss 2.5, clips 0.2 / 0.2 / 0.5, `mask_absent = true`; action `velocity` (vx, vy, vz, yaw rate; vz trained).
  Guard side `side_overrides.guard = {}` and `shaping_weight = 0`. The Strike side is not trained.
- **Step budget:** `GAME_STEPS` (OPEN, from the pilot; PROPOSED start point L5.1's 553,648,128 = 88 updates), one value
  for every arm and seed of a size; if the pilot shows a size cannot fit it, the lead sets it per size before any run 0.
- **Seeds (PROPOSED; block 170xxx is unused under `configs/`, `source/`, `scripts/`, checked by grep):** pool 170001;
  run 0 R0a 170301, R0b 170302; main seeds per size `1702<k><s>`, k = 1 (2v1), 2 (3v2), 3 (4v3), s = 1..3 (e.g.
  170231-170233 at 4v3); curve 170900 (256 games); clips 170950. Never 110000 (the scoring starts; preflight refuses it,
  `scripts/ste_exploit_l012.py:231-234`). 3 seeds per arm for a method claim, pass at ≥ 2 of 3 (VALIDATION_QC §0 rule 6).

## 8. Run 0 (K5) and its pass marks
Run 0 trains against one fixed opponent at a run's budget and cap, read at pre-listed checkpoints; PASS at the first
passing read (the run stops there), as L3.4 (`scripts/ste_exploit_l012.py:1083-1086`; L3.4 passed at update 10 of 88).
Today run 0 is Strike-only (`:277`, `:1089`): a Guard run 0 is build item B3.

| | R0a (positive control) | R0b (feasibility at the gap) |
|---|---|---|
| Size, opponent | 2v1 v strike_high | 4v3 v strike_straight |
| Script mark | `R0A_SCRIPT` = L2.9 r2v1's best Guard script (reading 1 maximin) hold v strike_high | `R0B_SCRIPT` = L2.9 r4v3's best Guard script hold v strike_straight |
| PASS | a read with trained hold ≥ `R0A_SCRIPT` − 0.05 (L0.12's rule shape) | a read with trained hold ≥ `R0B_SCRIPT` − 0.05 |
| Also | learned: trained Wilson lower bound above the untrained (zero) upper bound | the same; INFO: is the read "defended" against this one attacker? |
| Stop early (R71) | at the half-budget read, "learned" fails → FAIL, run stops | the same |
| On FAIL | **every** main and control run waits; owner asked decision 6 (shaped arm) | 4v3 (and every `TRAIN_SIZES` size with x ≥ 2) waits; owner asked decision 6; the control may still run |

`RUN0_READS` (update numbers, OPEN from `GAME_STEPS`; PROPOSED 10, 22, 44, 66, final, the half read at 44 of 88).
Scored on 1,000 of L2.9's starts of the size. R0a and R0b may run side by side (§13).

## 9. Bars (from L2.9's cells; never L2.10's draw)
Bars are computed by code (VALIDATION_QC §0 rule 3) from a reference file per size, made from L2.9's run folder by
`scripts/ste_l012_reference.py --t44 <L2.9 run> --variants r<n>v<x> --as-variant blocking --source "L2.9 ..."` (the
T70 precedent: it copies the group's starts and per-game cells, refusing a run whose job did not exit 0 or whose controls
are not all PASS). So the trained team is scored on exactly the starts the bars were played on (T114's starts). Pins:
reference sha256, start sha256, and L2.9's gate sha256 `5e06cce74acd107908e0ca28e3ee4bb7a54186a4d776d33e37e676045a35f254`.

| Placeholder | Definition (OPEN until L2.9's read) |
|---|---|
| `BEST_<size>` | L2.9 r<size>'s best Guard script by maximin over the **pool** scripts (`sweep._maximin`, L2.9's tie rules) |
| `BAR_<size>` | `BEST_<size>`'s worst hold over the pool scripts, and that cell (e.g. `BAR_4V3` = L2.9 r4v3 best script's worst pool hold; expected near 0.37, strike_straight) |
| `BAR_HELD_<size>` | `BEST_<size>`'s worst hold over strike_late_low and strike_late_high (INFO bar) |
| `BAR_ALL_<size>` | L2.9 reading 1's best script and worst hold over all Strike scripts (beside it, INFO) |
| `R0A_SCRIPT`, `R0B_SCRIPT` | §8 |
| `REF_<size>_SHA`, `REF_<size>_START_SHA` | from the reference files |

## 10. Gates per arm (written into the gate files before the pilot; never moved)
Per seed, on the final checkpoint (mean actions), 1,000 games a cell on L2.9's starts, Wilson 95 % (`core/metrics.py`):
`W` = the trained team's worst hold over the pool's Strike scripts (cell named).

| Arm | Seed passes when | Size passes when |
|---|---|---|
| T-<size> (L2.9: not defended / cannot tell) | (i) every control PASS; (ii) learned (trained lower bound above the zero twin's upper bound, the cell of `W`); (iii) **defended**: lower bound of `W` ≥ 0.50 (≥ 531 of 1,000) | ≥ 2 of 3 seeds pass. "No drop below `BAR_<size>`" follows from (iii) (a bar not defended is ≤ 0.531) and is printed, not gated |
| C-<size> (L2.9: defended) | (i), (ii) as above; (iii) defended; (iv) **no drop**: `W` ≥ `BAR_<size>` − `M_MARGIN` (point estimates; paired on starts) | ≥ 2 of 3 seeds pass |

Verdict words (VALIDATION_QC §0 rule 5, order FAIL → INCONCLUSIVE → PASS): a size **PASS** (≥ 2 of 3), **FAIL**
(≤ 1 of 3, every seed's controls PASS and learned), **INCONCLUSIVE** (fewer than 2 seeds learned: a learner problem, not
an answer; no follow-up seeds pre-registered, so it goes to the owner). A failed control is no verdict (§13).
**Gain over the bar (INFO):** `W` − `BAR_<size>` with both intervals; "real" = intervals disjoint (the L5.1 rule).

## 11. Controls with known answers (run before training; a failure stops the stage, exit 6)

| ID | What | Known answer |
|---|---|---|
| K1-r (K1-style) | every Guard script's cell against the run's evaluation opponent, replayed in the controls batch on the size's L2.9 starts | each count within `REPLAY_TOL_<size>` of L2.9's count. **The noise makes an exact replay unlikely**: the estimate error is one stream per batch seeded by the game seed (`core/starling_layer.py:150-154`), so a batch of another shape draws other noise per game (UNVERIFIED; test T8). If T8 shows per-game draws depend on the batch, the tolerance is a band of ± 3 SD of the difference of two 1,000-game draws (√2 · √(1000 p(1−p)), as L2.9's K1); if not, the driver's 10 games |
| K1-s | starts sha256 = `REF_<size>_START_SHA`; game file sha = §5's; noise on (driver check, B2) | equal |
| K6 | the untrained Guard (zero-mean head) = the `zero` script game for game (the driver's existing control), and at 2v1 v strike_high it holds ≤ 50 of 1,000 (PROPOSED: guard_mirror, which also stays at 1.2 m against a high attacker, holds 0 of 1,000 there in T114 and L2.10) | as stated; at 4v3 v strike_straight the zero hold is INFO |
| K5 | run 0 (§8) | PASS |
| driver set | paired starts, one-for-one, no non-finite action; curve and final batches repeat the controls (`scripts/ste_exploit_l012.py:484`) | PASS |

## 12. INFO reads (no gate)
- Held-out line: trained worst hold over the two late scripts, its word, and the paired difference to `BAR_HELD_<size>`.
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
trained Guard on tier 2, `ste/transfer.py`): build item B9.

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
- **Budget line (PROPOSED, the lead's):** a new section like `[budget_ls]` (`configs/ste_learning.toml:105-114`, route 3's
  "no cap on the route" precedent) with its own phase key and task IDs (`TASK_ID`, OPEN), so hours above L1 + L2's 13
  are booked here and the loader's sum check (`ste/config.py`) still holds.
- **Estimate (PROPOSED, from MEASURED rates):** L5.1's Guard run 0.246 GPU-h at 3v3, 553.6 M game-steps (pipeline record
  `:133`, `:375`); 4v3 has one drone more and longer games once it holds: 0.3-0.5 a run. 2 sizes × 3 seeds ≈ 2-3; run 0
  × 2 ≈ 0.3-0.8; pilot 0.1-0.2; noise brackets 0.1; 3-D clips 0.2-0.4; tier 2 0.3-0.5. **About 3-5 GPU-h**; + about 1.5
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
bracket; one start set per size; "the Guard learned X" without a control (VALIDATION_QC §2 item 7); that the trained
team is the best possible. Tier 1 results before §13 are not for a reader page.

## 18. Build list (tests first; one Sonnet QC; `svg_training/` only)

| # | Change | Where | Test |
|---|---|---|---|
| B1 | Allow the tag-off blocking game behind an explicit flag (PROPOSED `[run] game = "blocking"`, optional): today preflight refuses tag off (`scripts/ste_exploit_l012.py:309-311`) | driver preflight | T1: a tag-off game refused without the flag, accepted with it; every existing gate file loads and plays as before |
| B2 | R70 rule in the training driver (HG_TASK_PLAN L2.8a item 5): `[run] position_noise` optional in `ste/exploit.py` `_SECTION_OPTIONAL` (`:93`); "on" refuses a noiseless game (exit 2); "noiseless" labels results "noiseless (R70): INFO only" | `ste/exploit.py`, driver | T2: refusal and label; `tests/test_r70_noise_default.py` scans the new gate files |
| B3 | Guard-side run 0: `[run0] side` optional (default "strike", today's behaviour), mark from the reference cell of `[run0] script`, half-budget "learned" stop | driver `:277`, `:1089`, `run0_controls` | T3: CPU micro run 0 on 2v1 (a few updates) writes `learner_control.json`; Strike default bit-identical |
| B4 | Held-out list: `[pool] held_out`, excluded from `pool_members`, included in the scoring batch | `ste/pool.py:84`, driver `info_cells` | T4: no draw ever picks a held-out script; the pool's draws equal `pool_draw` over the remaining K |
| B5 | HG verdict: `W` over the pool cells, defended on the Wilson lower bound, no-drop by `M_MARGIN` at a control size, 2 of 3, held-out and gain INFO, bars by code from the reference | new `ste/hg_verdict.py` + `verdict` subcommand | T5: synthetic results through every branch (defended / not / cannot tell, drop, 1-3 seeds, INCONCLUSIVE) |
| B6 | References from L2.9 (one per size) and their pins; s* chosen over the pool only | `configs/ste_hg/` | T6: bars from the file equal L2.9's reader numbers |
| B7 | Observation pin | test only | T7: with the noise on, the policy's observation equals `build_obs` of the true state (no estimate in it), and the scripts get the same tensor |
| B8 | Pick-file writer for policy games; pick checker accepts a policy label | driver, `scripts/ste_clips3d_picks.py` | T9: a pick file from a CPU micro run passes `--plan-only` |
| B9 | Tier 2 scoring of a trained velocity policy in the blocking game (L2.10's tier 2 path + L0.3's loader) | sub-spec when B1-B6 land | its own smoke (C-1a as L2.10) |
| B10 | Budget section, `TASK_IDS`, gate files per size (`configs/ste_hg/route1_<size>_gates.toml`) | `configs/`, `ste/config.py` | `tests/test_ste_config.py`; a gate-file load test |
| — | T8: does a per-game estimate-error draw depend on the batch's shape? (sets K1-r's tolerance) | test only | CPU: one cell in a 1-cell and a 3-cell batch, same starts |

Also a CPU smoke (T10): a 2v1 training of 2 updates on the noise file, finite, checkpoint written and resumed.

## 19. Order
1. L2.9 read and record → this spec's placeholders filled in one commit (`TRAIN_SIZES`, `CONTROL_SIZE`, bars, `R0*`).
2. Owner rules decisions 2, 3, 5, 6 and `HELD_OUT_GATED`.
3. Build B1-B8, B10, tests first → one Sonnet QC → merge to `development`; B9's sub-spec.
4. Gate files written and pinned; R70 scan; one Sonnet review; advisor read (an Opus agent, not the built-in tool).
5. Pilot → `GAME_STEPS`, `CAP_*`, `RUN0_READS` filled (the FILL step, as `velocity_gates.toml`'s header) → commit.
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
| `REPLAY_TOL_<size>` | lead | test T8 |
| `M_MARGIN` | owner | decision 2 (recommended 0.03) |
| decision 3 (held out), `HELD_OUT_GATED` | owner | recommended: held out; not gated |
| decision 5 (tier 2 before pages) | owner | recommended A |
| decision 6 (win-only first) | owner | recommended A |
| `GAME_STEPS`, `RUN0_READS`, `CAP_<size>` | lead | pilot ("lead's cap, no owner limit (R71)") |
| `TASK_ID`, budget section | lead | B10 |
