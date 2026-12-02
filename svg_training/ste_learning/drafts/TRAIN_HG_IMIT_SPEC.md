INTERNAL · spec of ruling R73 option 1 (the Guard team first copies the height scripts, then trains further), written before any of its runs · DRAFT by the architect (Opus 5.5), CPU reading only, 2 Dec 2026; not reviewed · links: [TRAIN_HG_SPEC.md](TRAIN_HG_SPEC.md) (§3-§22, reused here), [HG_DECISION6.md](HG_DECISION6.md), [record HG run 0](../../records/2026-12-02_ste_hg_run0_record.md), [record L2.9](../../records/2026-12-02_ste_l29_ratio_noise_record.md), [record LS1.1/LS1.2](../../records/2026-11-26_ste_ls1_distil_read_record.md), [record LS1-R](../../records/2026-11-30_ste_ls1r_build_1p15_record.md), [LS1_REDESIGN.md](LS1_REDESIGN.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R70-R73

# Route 1 height guard, imitation then fine-tune (R73 option 1): spec

**Status: DRAFT v1, 2 Dec 2026.** Written on branch `hg-imit` (from `development` `2ad0d4b6`). Nothing built, launched
or run. Needs, before any build: one review round (two Sonnet reviewers: numbers and sources; completeness), the lead's
review, and the advisor's read (an Opus agent briefed with the full context, not the built-in tool, R70 session rules).
Labels: FIXED (a ruling or the code), MEASURED (a record or a committed file), PROPOSED (with a reason), OPEN (the
lead's or the owner's, named), UNVERIFIED (not checked). Paths are from `svg_training/`. Training simulator, tier 1
(fast engine, Starling layer on, position noise on), the blocking game, unless said; observed in the training simulator
only; nothing here is flown.

## Plain summary (for the owner)
1. Run 0 failed because the trained Guard team never once saw a hold in training (0 of 15.4 million ended games), so it
   never learned what a hold looks like. This plan starts it from a copy of the hand-written height scripts instead,
   which already hold many games, so holds happen in training from the first update.
2. Step I (copy): the Guard network learns to give the script's command at each 0.6 s decision. It must play as well as
   the script does at that 0.6 s rate before anything else runs (2v1: 637 and 545 of 1,000 in the two hard cells).
3. Step F (practise): normal training from the copy, with three guards against the copy being wrecked early (the
   critic is trained first, the learning rate ramps up, and a pull back toward the script that fades out by mid-run).
4. 2v1 is the control (the scripts already defend there); 4v3 is the question: does practice lift the copy to
   "defended" (at least 531 of 1,000 against every attacker), where no script gets (best 122 at 0.6 s)?
5. Estimate about 15-20 GPU-h (no owner limit, R71); every 3-D clip also gets the full game as a real-time MP4 (R73).

## 1. Question and scope
**Question.** At 4v3 (the training size, `TRAIN_SIZES`, TRAIN_HG_SPEC §3) does a route 1 Guard team (velocity
commands, IPPO, one network per Guard slot, a decision every 12 ticks = 0.6 s) that **starts as a copy of the best
height scripts played at the learner's 0.6 s rate** and then trains further by RL **(a) keep the copy's level, (b)
improve on it, and (c) defend** (TRAIN_HG_SPEC §10: worst hold over the gated pool, Wilson 95 % lower bound ≥ 0.50, at
2 of 3 seeds)? At 2v1 (`CONTROL_SIZE`) the same recipe must copy the script and not drop below its held-12 line.

**Scope (FIXED unless marked).**
- Tier 1, position noise on (R70 (1); game `configs/ste_l2/blocking_1p15_noise.toml`, sha256 `6c784001…`, TRAIN_HG_SPEC
  §5), the blocking game, tag off (R68, R69), 120 s clock.
- Observation v0.1 (71 numbers, true state; `core/observations.py:16-18`; TRAIN_HG_SPEC §5 and test T7): the copy and the
  teacher read the same tensor. Decision rate 0.6 s (`ste/exploit.py:936` `HeldPlayer`, hold 12), as run 0.
- Opponents: the gated pool of TRAIN_HG_SPEC §4 (2v1 straight, flank, high, low; 4v3 those plus sacrifice, converge),
  uniform; strike_late_low and strike_late_high held out of data and training, scored as an INFO line (decision 3A).
- Scored as T114 and run 0 are: win-only, holds of 1,000 a cell, mean actions.
- Not in scope: a faster decision rate, new observation inputs, Strike training, any other size, tier 2 training,
  anything flown. The tier 2 cross-check (TRAIN_HG_SPEC §13) is required before any reader page, not before the runs.

**Why this can work where run 0 did not (MEASURED, run 0 record).** Every run 0 seed ended with 0 holds among all ended
training games; the only +1 is at 120 s and was never seen. The held-12 scripts hold 637 and 545 of 1,000 (2v1 hard
cells) and 122 to 883 (4v3, guard_mark_edge_z), `configs/ste_hg/held12_*.json`. A learner that starts there sees holds
in a share of its training games from update 0, so the win-only reward carries information from the start.

## 2. Teacher
**Candidates (PROPOSED): the three height scripts** guard_mirror_z, guard_mark_edge_z, guard_field_z
(`opponents/height_scripts.py:62-101`). In L2.9 the best of the nine scripts is one of them in every gated cell checked
(TRAIN_HG_SPEC §9 "per-attacker best": 2v1 all four by guard_mirror_z; 4v3 straight guard_field_z 394, sacrifice
guard_mark_edge_z 510; the 4v3 flank, high, low and converge bests among all nine are UNVERIFIED, so B12x below adds any
parent script that is the closed-loop best or within 50 games of it in a gated L2.9 cell, a rule computed by code from
the L2.9 cell files).

**The held-12 matrix first (build B12x, a short GPU job, HG-I.0).** Today the held-12 line exists for guard_mirror_z
at 2v1 (4 cells) and guard_mark_edge_z at 4v3 (6 cells) plus guard_field_z v strike_straight (MEASURED,
`configs/ste_hg/held12_{2v1,4v3}.json`). Choosing a teacher at the learner's rate needs every candidate in every gated
cell: `scripts/ste_hg_held_line.py` (B12) gains a matrix mode, L2.9's 1,000 starts per cell, held 12 ticks and the
hold-1 band control (B11's band, as B12), committed byte for byte as `configs/ste_hg_imit/held12_matrix_<size>.json` and
pinned by sha256 in the gate files. Its numbers are bars (scripts on the scoring starts, as B12 and L2.9), never
training data.

**Teacher rule (PROPOSED; computed by code from the matrix, never typed):**

| Arm | Size | Teacher | Expected (UNVERIFIED until B12x) | Why |
|---|---|---|---|---|
| **C** (control) | 2v1 | **S rule:** the one candidate with the highest worst held-12 hold over the gated set (maximin, L2.9's tie rule `sweep._maximin`, earlier script in list order) | guard_mirror_z (held-12 1000, 1000, 637, 545; worst 545 v strike_low) | one script, one function of the observation: clean labels and a clean positive control |
| **S** (single teacher) | 4v3 | S rule | guard_mark_edge_z (held-12 122, 514, 251, 215, 374, 883; worst 122 v strike_straight) | as C; the cleanest test of "copy then improve" at the training size |
| **M** (mixture by opponent) | 4v3 | per gated cell, the candidate with the highest held-12 hold in that cell; the label of a game is its cell's teacher (the pool's draw is known to the data collector and the trainer, `ste/pool.py:57`) | guard_field_z in 5 cells (straight held-12 404), guard_mark_edge_z v strike_sacrifice (374) | the per-attacker best starts far higher in the hard cells (straight 404 against 122); "defended" needs ≥ 531 in every cell at once, which only a start near the per-attacker best can plausibly reach |

- **One BEST is not enough at 4v3, and the mixture has a known catch.** The observation does not name the attacker. The
  copy (a memoryless MLP) can tell attackers apart only from what it sees: the Strike drones' relative positions and
  velocities (slot fields 0-5, `core/observations.py:17`) and the time left. strike_sacrifice differs from
  strike_straight from the first tick (Strike 0 flies at a Guard drone, the others circle, `opponents/scripted.py:382`);
  strike_high and strike_low differ by height. Where two attackers look alike to the copy, the M labels conflict and a
  squared-error fit learns their average, which may fly neither. M's gate I (§3) reads exactly this, per cell; S has
  no such conflict. Both arms run: S answers the question cleanly, M is the better start. If the M rule gives the S
  teacher in every cell, M is S and does not run (the record says so).
- **No mixture at 2v1:** the control's job is to show the pipeline copies and keeps a script where scripts defend.
- **Labels (FIXED by the design):** at each of the learner's decision ticks (tick % 12 == 0 from each game's start, the
  rule of `HeldPlayer`), the teacher script's command `act(obs)` on the true-state observation of that tick, per live
  Guard slot, 4 numbers (vx, vy, vz, yaw rate) in [-1, 1]. The teacher played held 12 ticks is exactly "decide at the
  decision tick, hold 12 ticks" (B12's held player), so the copy imitates the held-12 policy whose holds set the line.
  Height scripts give yaw rate 0 and zeros for an out drone (`height_scripts.py:38-42`, `:75-84`); absent-slot rows are dropped.
- **Observations (FIXED):** exactly the learner's (§1): no zeroed inputs (LS1 zeroed yaw, time left and team flag,
  `distil_gates.toml`; here the copy is the RL actor, which needs its full input).

**Data (PROPOSED; sizes checked by the I pilot).**
- Fresh starts only: each data round draws its own starts from its own seed (§5 seeds); never L2.9's scoring starts
  (seed 110000), never the gate-I read starts, never the F read starts. The opponent is drawn per game, uniform over the
  gated set, by `ste/pool.OpponentPool` (late scripts never).
- Per round: 8,192 games played for 2,400 ticks (games restart on end, as training), rows at decision ticks only:
  about 8,192 × 200 = 1.64 M rows per Guard slot per round (fewer where drones are out); 4 rounds about 6.5 M rows per
  slot. Game-steps per round 19.7 M: about 46 s at 4v3 and 18 s at 2v1 at the HG.0 pilot's training rates (431,556 and
  1,065,012 game-steps/s, run 0 record, pilot table), an upper side since no PPO update runs.
- DAgger (decided: yes, §3): rounds r = 0..3 with teacher share β = 1.0, 0.5, 0.25, 0.0 (LS1's `[dagger]
  script_share`, `configs/ste_ls1/distil_gates_1p15.toml:86`): a share β of the games is flown by the teacher held 12
  ticks, the rest by the round r−1 copy (mean actions, held 12); labels are always the teacher's. Rows aggregate over
  rounds.

## 3. Imitation stage (I)
**Network (FIXED by the design: the RL actor itself).** Per Guard slot, `opponents/learned.StandinPolicy`
(`opponents/learned.py:49-66`): MLP [128, 128], ELU, linear, Tanh inside `net` (the mean action), one log-std per axis;
the observation scaler is skrl's `RunningStandardScaler` (`ste/exploit_train.py:191-204`). Separate networks per slot
(IPPO, `make_models`, `learned.py:80-83`), so slot-dependent teachers (guard_mark_edge_z marks Strike drone i mod
S_live by slot, `height_scripts.py:45-51`) are learnable. The copy is written in the learner's own module layout, so
the fine-tune starts from it with no conversion.

**Fit (PROPOSED).** Per slot: the scaler's mean, variance and count set from that slot's rows; a fresh `net` from the
fit seed each round (LS1's refit, `ste/distil.py:916`); squared error between `net(scaled obs)` (the Tanh mean) and
the label, the four axes equally weighted, live rows only; Adam, lr 1e-3 with a linear warm-up over 5 % of the steps
then a cosine to 1e-5 (`distil.lr_at`, `ste/distil.py:894`; LS1-R's "slow finish", which removed the steady lean that
changed games in LS1, LS1_REDESIGN §0); batch 8,192; 20 epochs per round (PROPOSED; the I pilot measures the seconds and
the last-epoch loss, and the lead fills the number before the I runs of record). Labels at ±1 (saturated steering, a
clamped vz) are left as they are: the loss is on the Tanh output, so no inverse-Tanh blows up; the copy approaches
them from inside. The log-std is not fitted (set at the fine-tune, §4).

**Value warm-up: not in stage I (decided; it is phase W of the fine-tune, §4).** The critic of PPO estimates the value
of the policy that collects the data, here the copy flying with exploration noise σ_F. A critic fitted to the
teacher's returns would fit another policy (the teacher, deterministic, without the copy's errors); its error is
largest exactly where gate I allows tolerance. So the critic is trained on the copy's own rollouts with the actor
frozen (§4, phase W). The known issue (literature, from memory, UNVERIFIED citations): a behaviour-cloned actor
fine-tuned by an actor-critic method with a fresh critic loses much of its start in the first updates, because the
advantages from an untrained critic are noise and the actor follows them (PIRLNav, Ramrakhya et al., CVPR 2023: a
critic-only phase, then the actor's learning rate ramped up; the same drop is reported by AWAC, Nair et al. 2020, and
for Jump-Start RL, Uchendu et al. 2023).

**DAgger: yes (decided).** Reasons: (1) the teacher is free to query (the scripts are batched tensor functions of the
same observation, `height_scripts.py:75-84`), so relabelling costs only the collection; (2) level blocking under 1 cm
noise is fragile, so a copy's small errors lead it to states the teacher never visits, where a plain behaviour clone
has no labels (the compounding error DAgger removes, Ross, Gordon and Bagnell 2011); (3) LS1 used the same four-round
schedule and its error on the next round's states fell each round (Guard 0.0955, 0.0783, 0.0639, LS1.1 record "LS1.1
fit"). Not done: noise injection into the teacher's games (DART); a fix-round option (below).

**Gate I (a positive control; written now; a gate before any fine-tune).**
- Read: the copy of record (round 3's fit), mean actions, held 12 ticks (`HeldPlayer(LearnerTeam, 12)`), against each
  gated script, 1,000 games a cell on **the gate-I read starts** (own seed, §5), and **the teacher held 12 ticks in the
  same batch on the same starts** (for M, each cell's own teacher). Counts only, per-game outcomes not compared (the
  noise draw depends on the batch row, TRAIN_HG_SPEC §11).
- **PASS** when every control passes (§6) and in **every gated cell**: copy holds ≥ teacher holds − `TOL`, with
  `TOL` = max(50, ⌈3 · √2 · √(1000 · p(1 − p))⌉) games, p = the in-batch teacher's hold share in that cell (3 SD of the
  difference of two independent 1,000-game draws; floor 0.05, run 0's margin). For scale (p from the committed held-12
  lines): 2v1 50, 50, 65, 67; 4v3 S 50, 68, 59, 56, 65, 50. A perfect copy fails a cell with probability about 0.0013
  or less (normal approximation, one-sided), an arm of 6 cells about 0.008 or less. One-sided: a copy above its
  teacher passes.
- INFO beside it: the committed held-12 line of the same script (B12 / B12x, L2.9's starts), the copy's worst cell, the
  command error per axis against the teacher on the read's own decision states, and per cell the share of decisions
  whose command differs by more than 0.05 (LS1's lesson: errors near 0.05 already change games, LS1.1 record; so the
  gate is on games, the error is INFO).
- **FAIL → stop that arm (imitation failed); cause before fix.** First the diagnosis read (which cells, which axes,
  where in the game the copy's command leaves the teacher's, by the stored decision states), then **one announced fix
  round** (the LS1 rule, R47): it may change the data sizes, the rounds and β, the epochs and learning rates, and the
  network's hidden sizes (then the fine-tune's hidden sizes change with it, both sizes, announced: a recipe change
  from L5.1's); it may not change the inputs, the labels, the teacher, `TOL` or the read starts. A second FAIL is final
  for that arm. C (2v1) FAIL final → every arm stops (the pipeline cannot copy even where the scripts defend) and the
  owner hears.

## 4. Fine-tune stage (F)
**Start (PROPOSED).** The learner (`ste/exploit_train.Learner`, the velocity route, `exploit_train.py:213-237`) is
built with `zero_mean_init = false`, each slot's `policy` and observation scaler loaded from the copy of record (the
same seed's I job; its gate I PASS checked by code from its `results.json`, its sha256 pinned at launch), a fresh value
network from the F seed, and log-std = ln σ_F on every axis (yaw frozen there, as the recipe freezes it,
`exploit_train.py:228-232`). A test pins that the loaded learner's mean actions equal the copy's on stored observations
(within 1e-6) before update 1. The scaler carries its count from the data (millions of rows), so its running update
moves the copy's inputs slowly (UNVERIFIED how skrl 2.1.0 updates it during rollouts: B-F1's test reads it).

**Exploration noise σ_F (PROPOSED rule, filled from the F pilot).** Training rollouts sample the Gaussian; scoring uses
mean actions. A copy that holds only with mean actions would again see no holds in training. Rule: of σ ∈ {0.20 (the
recipe's ln σ = −1.6), 0.10, 0.05}, the largest whose stochastic copy (the pilot copy, sampled, held 12) keeps its
worst gated cell within `TOL` of the mean-action copy's on the pilot starts. Filled before any F run.

**Phase W: critic warm-up (PROPOSED).** `U_W` PPO updates with the actor frozen (actor learning rate 0, log-std
frozen; value loss, value scaler and GAE as the recipe), on the training pool and the F seed's starts. A control
checks the actor's parameters are bit-identical before and after W. `U_W` from the F pilot by a rule fixed now: run W
for 40 updates; `U_W` = the first update after which the 5-update moving mean of the value loss stays within 10 % of
its value at update 40, rounded up to a multiple of 5, at least 5. Filled before any F run.

**Phase A: the actor's learning rate ramps** linearly from 0 to the recipe's 3e-4 over 10 updates after W
(PIRLNav's ramp; PROPOSED length), then stays at 3e-4 (L5.1's recipe, `configs/ste_l3/velocity_gates.toml`).

**Guard against forgetting: a pull toward the teacher that fades (chosen).** The PPO loss gains
λ_u · mean over live decision rows of ‖μ_θ(s) − a_teacher(s)‖², with a_teacher(s) the arm's teacher's command on the
rollout's own decision states (computed in the environment at each decision and stored with the rollout), λ_u = λ0 ·
max(0, 1 − u / U_λ) over actor updates u, U_λ = half the actor budget (88 of 176). λ0 by a rule fixed now, filled from
the F pilot: at the first actor update of the pilot, the RMS gradient of the PPO surrogate with respect to the mean
action, g; λ0 = g / (2 × 0.05), one significant figure (the pull's gradient then equals the surrogate's at a drift of
0.05, the error scale that changed games in LS1).
- Why this and not a KL to the frozen copy: the teacher's label on the states the learner now visits keeps correcting
  the copy's own errors (DAgger continued); a KL anchors to the copy, errors included. Both cost one extra forward per
  row; the teacher's label is a batched script call (DAPG, Rajeswaran et al. 2018, adds a decaying imitation term in
  this way; citation from memory, UNVERIFIED).
- Why not a small learning rate alone: run 0 showed this learner at 3e-4 changes game length materially within 20
  updates (R0a 3.85 s to 4.28 s mean training game length, run 0 record), so a smaller rate slows the improvement the
  question asks for by the same factor as the forgetting; and it does nothing about the first updates' bad advantages,
  which W and the ramp handle.
- Why it fades to 0: "defended" at 4v3 is far above every teacher (≥ 531 against held-12 worst 122 for S), so the
  learner must be free to leave the teacher; by update 88 only the reward drives it.

**Reward: win-only (decided; B not kept).** +1 hold, −1 reach, `shaping_weight` 0 on both sides (`core/rewards.py:17-20`).
- B failed in every run 0 arm on both seeds and made training games shorter than win-only in R0a and R0c (6.1 s against
  9.5 to 10.7 s at update 88; 9.0 to 9.2 s against 11.0 s; run 0 record): no evidence it helps here.
- B is biased: the code's term is w(φ' − φ), not w(γφ' − φ); at w = 1 it pays about 0.26 over a 120 s game for keeping
  the nearest attacker far, about twice a hold's discounted +1 (0.99^200 ≈ 0.134), and counts only the nearest attacker
  (TRAIN_HG_SPEC §22). Starting from a copy that already holds, that bias can pull the copy away from holding.
- Run 0's failure was the absence of any +1 in training (0 holds in 15.4 M ended games). From the copy, holds occur
  from update 0 (the held-12 teacher's shares, §1), so the win-only signal is no longer empty, and training and gate
  measure one thing again (decision 6A's argument, TRAIN_HG_SPEC §6).
- The discount stays 0.99 (the recipe). A longer discount (decision 6 option C) is the named lever if F keeps but does
  not gain (§8), not a change now (one change at a time).

**Opponents (FIXED by TRAIN_HG_SPEC §4).** The gated pool, uniform, one draw per game; late scripts never in training.
For M the teacher label follows each game's draw.

**Budget (PROPOSED; filled from the F pilot before any F run).** `GAME_STEPS` = 176 actor updates (1,107,296,256
game-steps, TRAIN_HG_SPEC §21 D2) after W; W's updates are extra and recorded. Pilot rates (MEASURED, run 0 record):
4v3 14.6 s an update, 2v1 5.9 s, at 16,384 games. 4v3: (30 + 176) × 14.6 ≈ 3,010 s training, plus reads (§5) about
1,160 s and the final scoring about 540 s: about 1.3 GPU-h a run. 2v1: about 1,215 + 130 + 60 s: about 0.4 GPU-h a run.
Every other trainer key is L5.1's recipe as copied into `configs/ste_hg/route1_<size>_gates.toml` (16,384 games, 32
rollouts, 5 epochs, 4 mini-batches, γ 0.99, λ 0.95, entropy 0, value loss 2.5, clips 0.2 / 0.2 / 0.5, `mask_absent`).

## 5. Gates (written now; frozen with the post-FILL sha256 before the first run of record; never moved)
**Seeds (PROPOSED; the block 171xxx is unused under `configs/`, `source/`, `scripts/`, `tests/`, `ste_learning/` and
`records/`, checked by grep 2 Dec 2026).** Arm digit a: 1 = C (2v1), 2 = S (4v3), 3 = M (4v3). Seed digit s: 0 = the
F run 0 seed, 9 = its follow-up, 1-3 = the main seeds. Each F seed starts from its own copy (its own I job), so a seed
replicates the whole method.

| Use | Seed |
|---|---|
| I data (starts, schedule, β draw) | `1711as` (e.g. C run 0 171110, follow-up 171119, main 171111-171113) |
| I fit | `1712as` |
| F training (network init, action noise) | `1713as` |
| F pool draw | `1714as` |
| Gate I read starts (1,000 games a cell, one set per size) | 171501 |
| F run 0 read starts (1,000 games a cell, one set per size) | 171502 |
| Pilots (I pilot copy, σ check, W curve, λ0) | 171601-171609 |
| Curve (256 games every 10 updates) | 171901 |
| Clips | 171951 |
| Scoring | L2.9's starts (seed 110000, reference files `configs/ste_hg/l29_r<size>_reference.npz`), main runs and controls only |

A test (as `tests/test_ste_hg_shaped_gates.py` for 1704xx) checks the block stays unused elsewhere and that no seed of
the files equals another or 110000.

**F run 0, per arm (C, S, M): does F keep the copy and beat it?** One seed per arm (s = 0), from its copy; reads at
actor updates [10, 44, 88, 132, 176] (the first read after the ramp; then TRAIN_HG_SPEC §21 D3's 0.25, 0.5, 0.75, 1),
half read at 88, on the F run 0 read starts; each read plays the checkpoint (mean actions, held 12) **and the same
seed's copy in the same batch**, every gated cell, 1,000 games a cell. `W_F`, `W_I` = the worst gated-cell hold of each
in that read; `TOL` as gate I with p = the copy's share in `W_I`'s cell.

| Seed result | Rule |
|---|---|
| FORGOT (stop) | at any read, `W_F` < `W_I` − `TOL` |
| PASS (stop: run 0 asks only "does it learn") | at the first read with `W_F` ≥ `W_I` + `TOL` (a gain beyond the band) and no FORGOT before |
| KEEP-ONLY (stop) | at the half read, `W_F` ≤ `W_I` (no gain at all, point estimates); or the final read reached with neither PASS nor FORGOT |

Arm verdict: first seed PASS → arm PASS; otherwise arm INCONCLUSIVE and the follow-up seed (s = 9, its own copy) runs
on the same rules; its result is the arm's (TRAIN_HG_SPEC §8 pattern, VALIDATION_QC §0 rules 5 and 6). The driver's
cap-reserve INCONCLUSIVE is not a seed result (re-cap and resume, TRAIN_HG_SPEC §8).

**Main gates (reusing TRAIN_HG_SPEC §10, §21 D1; per seed, final checkpoint, mean actions, 1,000 games a cell on L2.9's
starts; Wilson 95 %, `core/metrics.py`).** `W` = the trained team's worst hold over the gated set.

| Arm | Seed passes when | Size passes when |
|---|---|---|
| T-4v3, arm S and arm M, each read alone | (i) every control PASS; (ii) learned (lower bound above the zero twin's upper bound, `W`'s cell); (iii) **defended: lower bound of `W` ≥ 0.50 (≥ 531 of 1,000)** | ≥ 2 of 3 seeds |
| C-2v1 | (i), (ii), (iii) as above; (iv) **no drop**: `W` ≥ the held-12 line of `exploit.hg_no_drop_line` (`ste/exploit.py:1593`) from the pinned `held12_2v1.json` = 545 − 30 = **515 of 1,000** (closed-loop 800 printed, INFO) | ≥ 2 of 3 seeds |

- At 2v1 the binding gate is now (iii), not (iv): 531 > 515. A perfect copy of the held-12 teacher (true share 0.545)
  fails (iii) in about 0.18 of seeds and about 0.084 of sizes at 2 of 3 (binomial, computed for this spec): the control
  passes reliably only if F at least keeps the teacher's level with some margin. Stated, not changed (TRAIN_HG_SPEC's
  gate, reused as the task asks).
- **Two 4v3 arms.** The 4v3 question reads "PASS" if arm S or arm M passes; the record names the arm. Two chances double
  a false pass at most; "defended" is an absolute bar (lower bound ≥ 0.50 in all six cells), far above both starts, so
  a false pass from noise is negligible next to that.

**"Fine-tune helped" (a pre-registered word per arm; read in the main scoring batch).** Each main job also scores its
own copy (mean actions, held 12) on the same L2.9 starts and cells. Per seed: **helped** when `W_F` − `W_I` ≥ 0.05 and
the 95 % interval of the difference of the two worst-cell shares (Newcombe's hybrid score interval for two independent
proportions, unpaired: the noise is not paired across batch rows) has its lower bound above 0. The arm: helped at ≥ 2 of
3 seeds. (The two worst cells may differ; each is its own minimum, so the word reads "the weakest point rose", which is
what "defended" needs.) "Hurt": the upper bound below 0 at ≥ 2 of 3 seeds. Otherwise "no change shown".

**Stop rules (written now).**
1. A failed control stops its job (exit 6, terminal); nothing after it at that size runs on that file.
2. Gate I FAIL final in C → everything stops; in S or M → that arm stops.
3. F run 0 C FORGOT (arm verdict) → every F stops (the guards against forgetting failed where the scripts defend);
   cause before fix; one fix at a time (the candidates in order: σ_F, `U_W`, λ0; each a new seed block and an
   announced side-track addition).
4. F run 0 S or M FORGOT → that arm stops, cause before fix as rule 3.
5. F run 0 S or M KEEP-ONLY → that arm's main runs do not launch; the record reads "the copy keeps the teacher's level;
   RL adds nothing at this budget" and the owner chooses (§8). C KEEP-ONLY does not stop the C main runs (the control
   asks "no drop", not "gain").
6. A non-finite action, loss or weight stops the run (exit 5). The R70 noise rule refuses a gate file or a game before
   any game (exit 2).
7. A job reaching its cap stops (exit 3); the lead re-caps from the measured rate ("lead's cap, no owner limit (R71)")
   and resumes the same seed; a cap is not a gate. Projected total above 25 GPU-h: the lead tells the owner before the
   next launch (a notice, not a limit).
8. Any change needed outside `svg_training/` stops and asks.

## 6. Controls, noise rule, tier 2, videos
**Controls (known answers; a failure stops the job, exit 6).**

| ID | Where | What | Known answer |
|---|---|---|---|
| K1-r | every F job; gate I job | `BEST_<size>`'s closed-loop cells replayed in band mode (TRAIN_HG_SPEC §11, B11) | within `REPLAY_TOL` of L2.9's counts |
| K1-h | every gate I job and main F job | the teacher held 12 ticks on L2.9's starts in this job's batch | within the B11 band of the committed held-12 counts (B12 / B12x): pins that the held player here is B12's |
| K1-s | every job | start sha256 = the reference's; game file sha = §1's; noise on | equal |
| K6 | 2v1 jobs | the untrained (zero-mean) Guard v zero script; v strike_high ≤ 50 holds of 1,000 | as TRAIN_HG_SPEC §11 |
| I-oracle | gate I job (and a CPU test) | the teacher put in the copy's place (a "copy" whose `act` is the script, held 12) passes gate I; on CPU, noiseless and noise-on with identical batch rows, it equals the teacher game for game | PASS; equal |
| I-zero | gate I job | the untrained zero-mean copy fails gate I in every cell where the teacher holds more than `TOL` | FAIL as stated (a known-bad copy is caught) |
| I-labels | every I round | labels recomputed from the stored observations equal the stored labels (LS1's `ctl_labels_are_the_scripts`, `scripts/ste_ls1_distil.py:381`) | 0 rows differ |
| I-reproduces | gate I (the gate itself) | the copy reproduces the teacher held 12 in every cell within `TOL` | §3 |
| F-start | every F job, before update 1 | loaded mean actions = the copy's (≤ 1e-6) on stored decision states | equal |
| F-W | every F job, after W | actor parameters bit-identical before and after W | equal |
| driver set | every job | paired starts, one-for-one, no non-finite action, loss or weight (reads included) | PASS |

**R70 noise rule (FIXED).** Every gate file says `[run] position_noise = "on"` and names only noise-on games;
`ste/noise_rule.py` scans it (the B10 copy rule: values copied, not named files, TRAIN_HG_SPEC §7). Any noiseless play is
INFO only and labelled; unit tests stay noiseless.

**Tier 2 (FIXED by decision 5A, TRAIN_HG_SPEC §13).** Before any trained or copied result goes on a reader page: per
size the best seed by `W`, its copy and `BEST_<size>` on tier 2 against the pool and held-out scripts, 1,000 games a
cell on the tier 1 starts; ≥ 0.10 below tier 1 `W`, or the word lost, labels the result "tier 1 only". Needs B9 (not
built; its sub-spec also answers what the policy observes on tier 2). The runs do not wait for it; the page does.

**Videos (STANDARDS §8; R73 (b)).**
- **2-D, every run** (I and F; `viz/replay`, height panel on): I job: in the copy's worst cell and in each hard cell
  (2v1 strike_high, strike_low; 4v3 strike_straight, strike_sacrifice), the teacher held 12 and the copy on the same game
  index, one hold and one reach each where they exist (clip seed's starts). F jobs: as TRAIN_HG_SPEC §16, plus the copy
  on the same index.
- **3-D, key games of each result** (`scripts/ste_clips3d_picks.py`, `scripts/make_ste_3d.py`): per size, the best
  seed's worst gated cell (lowest-index hold and reach on L2.9's starts) for the F team, its copy and the teacher held
  12 on the same game indices (3 players × 2 outcomes; at 4v3 both strike_straight and strike_sacrifice when either is
  the worst): about 12 at 4v3, 6 at 2v1; for a FAIL result the same picks from the copy and the teacher. Two cameras
  (top, 3-D). Each as a GIF (may be sped up to play on GitHub, its speed in the caption) **and the full game as an MP4 at
  real time** (1x, every 0.05 s tick drawn = 20 frames/s, from the first tick to the game's end, no time compression),
  committed beside the GIF (R73 (b)). The renderer already writes raw 20 frames/s MP4s (`make_ste_3d.py:280`); the
  encoder's speed and size cap (`:371`, `:398`) need a real-time mode (B-V1). Size: a 120 s game at 20 frames/s is 2,400
  frames per camera; the MP4 sizes are measured on the first one and reported before committing the rest (git size).

## 7. Build list, order, GPU-hours, reuse
Tests first, each new test written and failing before its change; one Sonnet QC per build step; everything inside
`svg_training/`. Frozen files untouched: `configs/ste_hg/*` (the gate files, `held12_*.json`, the references),
`opponents/scripted.py` (byte-identical: the LS1 pins), `records/` and the LEDGER until a run's record.

| Step | # | Change | Files (PROPOSED) | Tests (PROPOSED names) |
|---|---|---|---|---|
| 1 | B12x | held-12 matrix mode: candidates × gated set, held 12 and hold-1 band, committed JSON, the parent-inclusion rule (§2) | `scripts/ste_hg_held_line.py` (extend) | `tests/test_ste_hg_held_matrix.py`: CPU micro matrix; rule picks (S maximin, M per cell, ties by list order) on synthetic matrices; a parent within 50 games is added |
| 2 | B-I1 | teacher, collection and fit: S / M teacher from the matrix file; decision-tick rows (HeldPlayer phase), β-mixed flying with held-12 teacher and copy, live rows only, labels; per-slot fit into `StandinPolicy.net` with the scaler from the rows; the copy file in the learner's module layout with provenance (teacher, matrix sha, data sha256, gate sha) | new `source/svg_training/ste/imitate.py` | `tests/test_ste_hg_imit_collect.py` (rows only at tick % 12 == 0 from each game's start; labels = the teacher on the stored obs bit for bit; M labels follow the draw; no held-out script ever drawn; absent rows dropped); `tests/test_ste_hg_imit_fit.py` (a fit on a tiny synthetic linear teacher reaches near-zero loss; scaler from rows; the copy loads into `make_models`' policy) |
| 3 | B-I2 | the I driver under the run contract: rounds × (collect, fit) checkpointed (step = 2r + phase), atomic data files and sha256, resume, I-labels control, then the gate I read with I-oracle, I-zero, K1-r, K1-h, K1-s, K6, and the 2-D clips; `results.json` with the verdict | new `scripts/ste_hg_imit.py` | `tests/test_ste_hg_imit_driver.py`: CPU micro run at 2v1 and a 4v3 micro run (4 slots, `mask_absent`); resume mid-round equals an unbroken run; gate I arithmetic (`TOL` at p = 0, 1, 0.122, 0.545; a count at teacher − `TOL` passes, − `TOL` − 1 fails); the oracle passes, the zero copy fails |
| 4 | B-F1 | learner start from a copy: `[imit] clone` (file and sha256 at launch), `zero_mean_init = false` required, log-std = ln σ_F; phase W (actor frozen), phase A (ramp), the fading teacher pull in the PPO step (teacher label stored per decision row from the environment) | `source/svg_training/ste/exploit_train.py` (`Learner`, `DecisionEnv`), new `source/svg_training/ste/imit_ippo.py` (a `MaskedIPPO` subclass, `ste/masked_ippo.py:122`, `:130`) | `tests/test_ste_hg_imit_learner.py`: F-start equality; F-W bit-identical actor; ramp values; λ_u schedule; with λ = 0 and no clone the update is bit-identical to `MaskedIPPO`'s (existing `tests/test_ste_l3_*` green); a refused clone without gate I PASS |
| 5 | B-F2 | F driver: `[imit]` keys, the F run 0 reads with the copy in batch (FORGOT, PASS, KEEP-ONLY, follow-up seed), the main scoring batch with the copy, K1-h | `scripts/ste_exploit_l012.py`, `source/svg_training/ste/exploit.py` (loader keys) | `tests/test_ste_hg_imit_run0.py`: CPU micro run; each seed word from synthetic reads; arm verdict and follow-up; seed checks (block 171xxx, never 110000, no duplicate) |
| 6 | B-G | gate files `configs/ste_hg_imit/imit_{2v1,4v3}_gates.toml` (FILL keys: σ_F, `U_W`, λ0, I epochs, caps); recipe-pin test against `configs/ste_hg/route1_<size>_gates.toml` (equal except the `[imit]` section, `zero_mean_init`, `init_log_std`, seeds); R70 scan; `[budget_hg]` task IDs HG-I.0 to HG-I.6 (lead's call under R71) | `configs/ste_hg_imit/`, `configs/ste_learning.toml`, `source/svg_training/ste/config.py` | `tests/test_ste_hg_imit_gates.py`, existing `tests/test_ste_config.py` extended, `tests/test_r70_noise_default.py` scans the new folder |
| 7 | B-V | verdict: gate I, F run 0 words, main gates (reusing B5 if built, else built here), "helped" with Newcombe's interval | new `source/svg_training/ste/hg_imit_verdict.py` | `tests/test_ste_hg_imit_verdict.py`: synthetic results through every branch, including 2v1 at 530 / 531 and 514 / 515 |
| 8 | B-V1 | 3-D real-time MP4 mode (1x, every tick, whole game) beside the GIF | `scripts/make_ste_3d.py` (encode step) | existing 3-D tests extended (`tests/test_ste_l5_clips3d.py`, `test_ste_post_clips3d.py`): the real-time MP4 has 20 frames/s and one frame per tick of the game (a CPU check on stored frames, no Isaac) |
| later | B9, B8, B13 | tier 2 scoring, policy pick files, second-game scoring (TRAIN_HG_SPEC §18) | as there | as there |

**Order.**
1. This draft → two reviewers → the lead's review → the advisor's read (Opus agent) → FROZEN for the build.
2. B12x (build, QC) → HG-I.0 matrix job (GPU, short) → the teachers fixed by code, the matrix files committed.
3. B-I1, B-I2 → QC → HG-I.P pilot (I at full size on pilot seeds: timing, the pilot copy) → I epochs filled.
4. B-F1, B-F2, B-G, B-V → QC → HG-I.P pilot F (σ check, 40-update W curve, λ0) → FILL, frozen sha256 committed.
5. I runs of record for the run 0 seeds (C, S, M side by side) → gate I read → stop or go (§5 rule 2).
6. F run 0 (C, S, M; siblings allowed) → arm words → stop or go (§5 rules 3-5).
7. I and F main seeds (3 per arm that went on) → main gates, "helped" → noise brackets (B13) → 2-D clips.
8. B9 → tier 2 → B8, B-V1 → 3-D clips with real-time MP4s → two reviewers → record, ledger, status.

**GPU-hours (PROPOSED, from MEASURED rates: HG.0 pilot 14.6 s / 5.9 s an update; B12 467 s for 14 cell plays at 4v3,
83 s for 8 at 2v1; pilot evaluation batch 309.5 s for 16 cells at 4v3, 47.5 s for 15 at 2v1; solo; UNVERIFIED until
the pilots).**

| Task | What | GPU-h |
|---|---|---|
| HG-I.0 | B12x matrix (2v1 24 cell plays, 4v3 36) | about 0.4 |
| HG-I.P | I pilot both sizes; F pilot (σ check, 40 W updates, λ0) both sizes | about 0.6 |
| HG-I.1 | I jobs: C 4 × 0.1, S 4 × 0.25, M 4 × 0.25 (run 0 seed + 3 main seeds each) | about 2.4 |
| HG-I.2 | F run 0: C 0.4, S 1.3, M 1.3 (up to the same again for follow-ups) | about 3.0 (up to 6.0) |
| HG-I.3 | F main: C 3 × 0.4, S 3 × 1.3, M 3 × 1.3 | about 9.0 |
| HG-I.4 | noise brackets | about 0.3 |
| HG-I.5 | tier 2 cross-check | about 0.5 |
| HG-I.6 | 3-D clips with real-time MP4s (about 18 games, two cameras) | about 0.5-1.0 (UNVERIFIED: real-time renders of 120 s games not timed yet) |
| | **Total** | **about 15-20 GPU-h; up to about 25 with every follow-up seed** |

Fewer if an arm stops (§5). No owner limit (R71); per-job caps by the lead from the pilots, "lead's cap, no owner
limit (R71)".

**Reused from LS1's distillation code (and what is not).**
- Reused: the round / phase checkpoint pattern and resume (`scripts/ste_ls1_distil.py:471` `run`), seeds per round and
  purpose (`ste/distil.py:448` `round_seed`), the β schedule (`[dagger] script_share`), the chunked copy of rows to the
  host (`distil.py:443` `HOST_COPY_TICKS`), the learning-rate schedule with warm-up and slow finish (`distil.py:894`
  `lr_at`), the label control (`ste_ls1_distil.py:381`), the atomic data files with sha256, the clip and `results.md`
  patterns, the run contract and job plumbing (`ste_job.py`, `RunGuard`).
- Not reused: the skill network and its codes (`ste/skill_net.py`, `CodeSchedule`, `TwoLevelDispatch`): the copy here is
  the RL actor; the own-point-of-view features (`ste/skill_features.py`): they would change the learner's input
  (an interface change, not in scope); the error-weighted row keep (`distil.py:695` `_weighted`): every decision row is
  kept, the sizes are small; LS1.2's equivalence read (paired games changed, Newcombe paired): LS1 was noiseless, and
  under the noise games cannot be paired row for row (TRAIN_HG_SPEC §11), so gate I compares counts in a band.
- What went wrong in LS1, and what this spec does about it:

| LS1 finding (records) | Here |
|---|---|
| Errors near 0.05 per axis and a steady lean of 0.005-0.02 changed many games (T94; LS1_REDESIGN §0) | gate I on game counts, not on the error; the slow finish (`lr_at` to 1e-5) LS1-R used |
| guard_field's copy error was twice the limit (0.097-0.099); switching moves were hardest (T94) | guard_field_z is M's teacher in five cells, with switches (the nearest Strike drone changes; a mark moves when a drone is lost): M may fail gate I where S passes; both arms are read alone |
| LS1-R passed only after per-skill networks and new input features (LS1-R record "DISTILLED") | not available here (the actor is the learner's, v0.1 input); the fix round may enlarge the network, not add inputs (R47's rule) |
| LS1.2 ran with an unrecorded working-tree diff (T94 "Commit") | every job launches on a clean tree (empty diff in `code.json`), as run 0 did |

## 8. Risks and the decision table
**Risks (each with the check that exposes it).**

| Risk | Check |
|---|---|
| The 4v3 teachers are far below "defended" at 0.6 s (S worst 122; M's start near the per-attacker best, held-12 straight 404, sacrifice 374): even a large gain may stop short | "helped" and the per-cell line (TRAIN_HG_SPEC §12) show how far it got; the decision table reads "helped, not defended" as its own outcome |
| M's labels conflict where the copy cannot tell attackers apart (memoryless input) | M's gate I per cell; INFO: copy error by cell and by game time |
| Copy too coarse for level blocking under noise (LS1's lesson) | gate I; I-oracle and I-zero show the read can tell good from bad copies |
| The fresh critic wrecks the copy in the first updates | phase W, the ramp; F run 0's first read (update 10) checks FORGOT |
| Exploration noise σ_F removes the holds in training | the σ rule (§4); INFO: training holds per update in `train_log.jsonl` |
| The teacher pull holds the learner at the teacher | it fades to 0 at update 88; reads at 132 and 176 run with no pull |
| Forgetting after the pull fades | FORGOT is checked at every read, not only the first |
| The scaler drifts the copy's inputs | F-start equality; INFO: the scaler's mean shift per read (UNVERIFIED how skrl updates it) |
| 2v1 control false fail (gate (iii) binds at 531, the teacher sits at 545) | stated: about 0.084 a size for a perfect copy (§5) |
| Selection over two 4v3 arms and the best seed for tier 2 | stated (§5; TRAIN_HG_SPEC §13 winner's curse, the three seeds' `W` side by side) |
| Tier 1 lean (the 0.148 s lumped delay) | tier 2 before any reader page |
| Real-time 3-D MP4s grow the repository | the first MP4's size is reported before the rest are committed |

**Decision table (pre-registered; what each outcome means).**

| Outcome | Reading | Next (whose call) |
|---|---|---|
| Gate I FAIL final in C (2v1) | the learner's actor cannot copy the 2v1 script at 0.6 s with this input | stop; owner: a bigger change (new inputs, a faster decision rate) or option 2 of R73 (accept the scripts) |
| Gate I PASS in C, FAIL in S and M | the 4v3 scripts do not copy into this actor | 4v3 stops; owner as above |
| Gate I PASS, F run 0 FORGOT (arm) | fine-tuning destroys the copy despite W, ramp and pull | cause before fix (σ_F, `U_W`, λ0, one at a time; lead, announced) |
| F run 0 KEEP-ONLY at 4v3 (S and M) | the copy keeps the held-12 teacher's level; RL adds nothing at this budget; the scripts (closed loop, 20 Hz) remain the 4v3 answer | owner: stop (A), a longer discount (C of decision 6) from the copy, a longer budget, or a faster decision rate |
| F run 0 PASS, T-4v3 FAIL "learned, not defended", helped | RL improves on the copy, short of defended | owner: report the gain; a weighted pool or more updates as a later arm |
| F run 0 PASS, T-4v3 FAIL, not helped on the scoring starts | the run 0 gain did not hold at 3 seeds on the scoring starts | report; owner |
| T-4v3 PASS (S or M), C-2v1 PASS | a fine-tuned copy defends 4v3 in the training simulator, tier 1 | tier 2 cross-check, then the reader page (two reviewers) |
| T-4v3 PASS, C-2v1 FAIL | the control failed: the 4v3 result is not read as a method result | owner, with the per-seed reasons (drop or not defended; the 0.084 false-fail rate beside it) |
| Tier 2 ≥ 0.10 below tier 1 or word lost | "tier 1 only" | owner before any page |

## 9. OPEN list
| Name | Status | Value or source |
|---|---|---|
| Teachers (C, S, M) | OPEN, code | from the B12x matrix by §2's rule |
| I epochs, data sizes | PROPOSED, filled from HG-I.P | 20 epochs, 8,192 games × 2,400 ticks, 4 rounds |
| σ_F, `U_W`, λ0 | OPEN, filled from HG-I.P by §4's rules | before any F run |
| `GAME_STEPS` | PROPOSED | 176 actor updates after W |
| Caps per job | OPEN, lead | from the pilots ("lead's cap, no owner limit (R71)") |
| 2v1 gate (iii) binding at 531 | for the owner's information | §5 |
| Two 4v3 arms (S and M) | lead's call under R71, owner to review | §2 |
| Win-only in F, the fading teacher pull, critic-only W | lead's calls under R71, owner to review | §4 |
| 25 GPU-h notice line | lead's call under R71 | §5 rule 7 |
