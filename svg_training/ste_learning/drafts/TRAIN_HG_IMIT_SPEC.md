INTERNAL · spec of ruling R73 option 1 (the Guard team first copies the height scripts, then trains further), written before any of its runs · DRAFT by the architect (Opus 5.5), CPU reading only, 2 Dec 2026; review rounds 1 and 2 applied (tables at the end), the lead's decisions of 2 Dec 2026 written in, not frozen · links: [TRAIN_HG_SPEC.md](TRAIN_HG_SPEC.md) (§3-§22, reused here), [HG_DECISION6.md](HG_DECISION6.md), [record HG run 0](../../records/2026-12-02_ste_hg_run0_record.md), [record L2.9](../../records/2026-12-02_ste_l29_ratio_noise_record.md), [record LS1.1/LS1.2](../../records/2026-11-26_ste_ls1_distil_read_record.md), [record LS1-R](../../records/2026-11-30_ste_ls1r_build_1p15_record.md), [LS1_REDESIGN.md](LS1_REDESIGN.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R70-R73

# Route 1 height guard, imitation then fine-tune (R73 option 1): spec

**Status: FROZEN for the build by the lead's review, 2 Dec 2026 (v3 + the lead's freeze notes below).** Gate values not yet filled stay FILL keys with the rules fixed here; the gate files freeze at their own FILL commits.

**Lead's freeze notes (2 Dec 2026).** (a) Confirmed: PARTIAL launches the main runs; C runs with no follow-up seed. (b) HG-I.7 re-renders the **four** 3-D clips R73 (b) names (L2.10: 2v1 hold guard_mirror_z v strike_late_low g0, 4v3 hold guard_field_z v strike_straight g1; L2.9: 4v3 hold and reach guard_mark_edge_z v strike_straight g7 and g0), not all 12 games; every new 3-D clip gets its real-time MP4 by the merged tool. It is already running on `development` (`e43c8dfe`). (c) The branch is rebased on `development` before the build. (d) B9's sub-spec is written before the tier 2 step, not before the build.

~~Status: DRAFT v3, for the lead's freeze, 2 Dec 2026.~~ Written on branch `hg-imit` (from `development` `2ad0d4b6`).
Nothing of this spec launched or run; B-V1 (the real-time 3-D MP4s) is built and merged on `development` (`e43c8dfe`,
§6, §7). Review round 1: the advisor's read (an Opus agent briefed with the full context, not the built-in tool, R70
session rules; verdict GO WITH CHANGES) and one Sonnet review. Review round 2 (decision-changing spec, so two
reviewers, R22 "scaled"; lead's decision 3): a numbers/sources review and a completeness review of v2. The lead's
decisions of 2 Dec 2026 (C's deciding gate, MP4s in git, caps, the F guards, the video end hold) are written in. Every
point is answered in the two review tables at the end. Next: the lead's freeze, then the build. Labels: FIXED (a
ruling or the code), MEASURED (a record or a committed file), PROPOSED (with a reason), OPEN (the lead's or the
owner's, named), UNVERIFIED (not checked). Paths are from `svg_training/`. Training simulator, tier 1 (fast engine,
Starling layer on, position noise on), the blocking game, unless said; observed in the training simulator only;
nothing here is flown. "Defended" in quotes is the name of TRAIN_HG_SPEC §10's gate (iii) (lower bound of the worst
hold ≥ 0.50); in prose this spec says "hold the zone" (STANDARDS §2).

## Plain summary (for the owner)
1. Run 0 failed because the trained Guard team never once saw a hold in training (0 holds in 56.9 million ended
   training games over all 11 logged jobs), so it never learned what a hold looks like. This plan starts it from a copy
   of the hand-written height scripts instead, which already hold many games, so holds happen in training from the
   seventh update on (every training game starts at the same moment and a hold takes the full 120 s; at 4v3 about
   6,400 holds over the pool in the first 120 s of games, all arriving in update 7, then in bursts).
2. Step I (copy): the Guard network learns to give the script's command at each 0.6 s decision. It must play as well as
   the script does at that 0.6 s rate before anything else runs (2v1: 637 and 545 of 1,000 in the two hard cells).
   This step is run and read first, before the practice step is even built.
3. Step F (practise): normal training from the copy, with guards against the copy being wrecked early (the critic is
   trained first, the learning rate ramps up, the copy's input scaling and action noise stay fixed, and a pull back
   toward the script fades out by a quarter of the run).
4. 2v1 is the control (the scripts already hold the zone there; the control asks "no drop"); 4v3 is the question: does
   practice lift the copy to "defended" (at least 531 of 1,000 against every Strike script at once), where no script
   gets (best measured 122 at 0.6 s)?
5. Plainly: "defended" at 4v3 is unlikely. The likeliest results are "the copy keeps the script's level, practice adds
   nothing" (KEEP-ONLY) or "practice helped, short of 'defended'" (PARTIAL at the first test run, then "helped" at
   three seeds); the plan reads each as a result, with its next step, written down now.
6. Estimate about 18 GPU-h, about 21-22 with every follow-up seed (no owner limit, R71); every 3-D clip also gets the
   full game as a real-time MP4 (committed to git, the last frame held 2 s so the result can be read), and the 3-D
   clips of 2 Dec are re-rendered that way (R73).

## 1. Question and scope
**Question.** At 4v3 (the training size, `TRAIN_SIZES`, TRAIN_HG_SPEC §3) does a route 1 Guard team (velocity
commands, IPPO, one network per Guard slot, a decision every 12 ticks = 0.6 s) that **starts as a copy of the best
height scripts played at the learner's 0.6 s rate** and then trains further by RL **(a) keep the copy's level, (b)
improve on it and on its teacher, and (c) reach "defended"** (TRAIN_HG_SPEC §10: worst hold over the gated pool,
Wilson 95 % lower bound ≥ 0.50, at 2 of 3 seeds)? At 2v1 (`CONTROL_SIZE`) the same recipe must copy the script and not
drop below its held-12 no-drop line.

**Scope (FIXED unless marked).**
- Tier 1, position noise on (R70 (1); game `configs/ste_l2/blocking_1p15_noise.toml`, sha256 `6c784001…`, TRAIN_HG_SPEC
  §5), the blocking game, tag off (R68, R69), 120 s clock.
- Observation v0.1 (71 numbers, true state; `core/observations.py:18-19`; TRAIN_HG_SPEC §5 and test T7): the copy and the
  teacher read the same tensor. Decision rate 0.6 s (`ste/exploit.py:936` `HeldPlayer`, hold 12), as run 0.
- Opponents: the gated pool of TRAIN_HG_SPEC §4 (2v1 straight, flank, high, low; 4v3 those plus sacrifice, converge),
  uniform; strike_late_low and strike_late_high held out of data and training, scored as an INFO line (decision 3A).
- Scored as T114 and run 0 are: win-only, holds of 1,000 a cell, mean actions.
- Not in scope: a faster decision rate, new observation inputs, Strike training, any other size, tier 2 training,
  anything flown. The tier 2 cross-check (TRAIN_HG_SPEC §13) is required before any reader page, not before the runs.

**Why this can work where run 0 did not (MEASURED, run 0 record and its evidence).** Every run 0 job ended with 0
holds among all its ended training games: `records/evidence/2026-12-02_ste_hg_run0/games_ended_per_update.csv` has
reaches = games ended in every row, 56.9 M ended games over the 11 logged jobs (15.4 M in the three first-seed win-only
runs R0a-R0c). The only +1 is at 120 s and was never seen. The held-12 scripts hold 637 and 545 of 1,000 (2v1 hard
cells) and 122 to 883 (4v3, guard_mark_edge_z), `configs/ste_hg/held12_*.json`. A learner that starts there sees holds
in a share of its training games, so the win-only reward carries information. **When the first hold can occur
(FIXED by the code):** every training game starts at tick 0 together and `DecisionEnv` restarts only games that have
ended, with no stagger (`ste/exploit_train.py:70-150`); an update is 32 decisions × 12 ticks = 384 ticks, so no hold
can end before update 7 (2,400 / 384 = 6.25 updates). **How many (PROPOSED arithmetic, not MEASURED; the F pilot logs
it):** at the held-12 shares with mean actions, S's weakest cell (strike_straight, 1/6 of 16,384 games, share 0.122)
gives about 16,384 / 6 × 0.122 ≈ 330 holds per game length (6.25 updates), and the whole 4v3 pool (shares 0.122, 0.514,
0.251, 0.215, 0.374, 0.883, sum 2.359) about 6,400. They arrive in bursts, not spread evenly: the first game length's
holds all end in update 7 (the games started together); later bursts spread as games that ended early (reaches)
restart at their own ticks. Averaged, about 53 holds an update in strike_straight and about 1,000 over the pool. Sampled
actions at σ_F lower these (§4's σ rule bounds by how much).

## 2. Teacher
**Candidates (PROPOSED; one candidate set for every arm).** The three height scripts guard_mirror_z, guard_mark_edge_z,
guard_field_z (`opponents/height_scripts.py:62-101`), plus any parent script admitted by the inclusion rule below.
**Closed loop (20 Hz), MEASURED (L2.9 record, "Every cell" tables, 2v1 rows and 4v3 rows of all nine scripts):** the
best of the nine scripts in every gated cell is a `_z` script. 2v1: guard_mirror_z in all four (1000, 1000, 926, 830).
4v3: guard_field_z in five (straight 394, flank 809, high 434, low 434, converge 940) and guard_mark_edge_z against
strike_sacrifice (510; there guard_field_z holds 0 and guard_mirror_z 52). Per cell (straight, flank, high, low,
sacrifice, converge): guard_field_z 394, 809, 434, 434, 0, 940; guard_mark_edge_z 128, 516, 288, 280, 510, 885. The six
parent scripts hold at most 32 of 1,000 in any 4v3 cell; at 2v1 three parents are within 50 games of the best against
strike_flank (guard_mark_edge 998, guard_field 990, guard_mirror 987) and hold 0 against strike_high. **Inclusion
rule (computed by code from the L2.9 cell files):** a parent script that is the closed-loop best or within 50 games of
it in any gated cell of a size is a candidate at that size. It admits the three 2v1 parents above (they cannot win the
maximin, 0 against strike_high, and M does not run at 2v1) and no 4v3 parent. Candidate order (for ties): the three
`_z` scripts in the order above, then admitted parents in `height_scripts` / `scripted` list order.

**The held-12 matrix first (build B12x, a short GPU job, HG-I.0).** Today the held-12 line is MEASURED for
guard_mirror_z at 2v1 (4 cells), guard_mark_edge_z at 4v3 (6 cells) and guard_field_z v strike_straight (404)
(`configs/ste_hg/held12_{2v1,4v3}.json`); every other held-12 cell is UNVERIFIED. Choosing a teacher at the learner's
rate needs every candidate in every gated cell: `scripts/ste_hg_held_line.py` (B12) gains a matrix mode, L2.9's 1,000
starts per cell, held 12 ticks and the hold-1 band control (B11's band, as B12), committed byte for byte as
`configs/ste_hg_imit/held12_matrix_<size>.json` and pinned by sha256 in the gate files. Its numbers are bars (scripts on
the scoring starts, as B12 and L2.9), never training data.

**Teacher rule (PROPOSED; computed by code from the matrix, never typed):**

| Arm | Size | Teacher | Expected (held 12; UNVERIFIED until B12x except where marked) | Why |
|---|---|---|---|---|
| **C** (control) | 2v1 | **S rule:** the candidate with the highest worst held-12 hold over the gated set (maximin; L2.9's tie rule `sweep._maximin`, `ste/sweep.py:918`: the higher worst Wilson lower bound, then candidate order) | guard_mirror_z (MEASURED held-12 1000, 1000, 637, 545; worst 545 v strike_low) | one script, one function of the observation: clean labels and a clean positive control |
| **S** (single teacher) | 4v3 | S rule | guard_mark_edge_z (MEASURED held-12 122, 514, 251, 215, 374, 883; worst 122 v strike_straight). Expected to win the maximin because in closed loop guard_field_z holds 0 and guard_mirror_z 52 against strike_sacrifice; their held-12 worst cells are not measured | as C; the cleanest test of "copy then improve" at the training size |
| **M** (mixture by opponent) | 4v3 | per gated cell, the candidate with the highest held-12 hold in that cell (ties: candidate order); the label of a game is its cell's teacher (the pool's draw, `info["opponent_draw"]`, `ste/exploit_train.py`; the lookup from draw index to teacher is new code, B-F1) | guard_field_z in straight (MEASURED held-12 404), flank, high, low and converge (closed-loop best there, MEASURED; held-12 UNVERIFIED); guard_mark_edge_z v strike_sacrifice (MEASURED held-12 374) | the per-cell best starts far higher in the hard cells (straight 404 against 122); "defended" needs ≥ 531 in every cell at once, which only a start near the per-cell best can plausibly reach |

- **One BEST is not enough at 4v3, and the mixture has a known catch.** The observation does not name the Strike
  script. The copy (a memoryless MLP) can tell Strike scripts apart only from what it sees: the Strike drones' relative
  positions and velocities (slot fields 0-5, `core/observations.py:18`) and the time left. strike_sacrifice differs
  from strike_straight from the first tick (Strike 0 flies at a Guard drone, the others circle,
  `opponents/scripted.py:382`); strike_high and strike_low differ by height. Where two Strike scripts look alike to the
  copy, the M labels conflict and a squared-error fit learns their average, weighted by the label shares: sacrifice is
  1/6 of the games, so a copy that cannot tell it apart flies close to guard_field_z there, which holds 0 against
  strike_sacrifice in closed loop. M's gate I (§3) reads exactly this, per cell; S has no such conflict. Both arms run:
  S answers the question cleanly, M is the better start. If the M rule gives the S teacher in every cell, M is S and
  does not run (the record says so).
- **No mixture at 2v1:** the control's job is to show the pipeline copies and keeps a script where scripts hold the
  zone.
- **Labels (FIXED by the design):** at each of the learner's decision ticks (tick % 12 == 0 from each game's start, the
  rule of `HeldPlayer`), the teacher script's command `act(obs)` on the true-state observation of that tick, per live
  Guard slot, 4 numbers (vx, vy, vz, yaw rate) in [-1, 1]. The teacher played held 12 ticks is exactly "decide at the
  decision tick, hold 12 ticks" (B12's held player), so the copy imitates the held-12 policy whose holds set the line,
  not the 20 Hz script: at 2v1 the 12-tick version is strictly worse (MEASURED, B12: 926 → 637 and 830 → 545), and only
  the fine-tune can win that back. Height scripts give yaw rate 0 and zeros for an out drone (`height_scripts.py:38-42`,
  `:75-84`); absent-slot rows are dropped.
- **Observations (FIXED):** exactly the learner's (§1): no zeroed inputs (LS1 zeroed yaw, time left and team flag,
  `distil_gates.toml`; here the copy is the RL actor, which needs its full input).

**Data (PROPOSED; sizes checked by the I pilot).**
- Fresh starts only: each data round draws its own starts from its own seed (§5 seeds); never L2.9's scoring starts
  (seed 110000), never the gate-I read starts, never the F read starts, never the pilot read starts. The opponent is
  drawn per game, uniform over the gated set, by `ste/pool.OpponentPool` (late scripts never).
- Per round: 8,192 games played for 2,400 ticks (games restart on end, as training), rows at decision ticks only:
  about 8,192 × 200 = 1.64 M rows per Guard slot per round (fewer where drones are out); 4 rounds about 6.5 M rows per
  slot. Game-steps per round 19.7 M: about 46 s at 4v3 and 18 s at 2v1 at the HG.0 pilot's training rates (431,556 and
  1,065,012 game-steps/s, run 0 record, pilot table), an upper side since no PPO update runs.
- **Validation rows:** 5 % of each round's games (by game index, fixed by the round's seed) are kept out of the fit;
  their rows give the validation error per axis (INFO, and the epoch rule, §3).
- DAgger (decided: yes, §3): rounds r = 0..3 with teacher share β = 1.0, 0.5, 0.25, 0.0 (LS1's `[dagger]
  script_share`, `configs/ste_ls1/distil_gates_1p15.toml:86`): a share β of the games is flown by the teacher held 12
  ticks, the rest by the round r−1 copy held 12; labels are always the teacher's. **The copy-flown games are split
  evenly between mean actions and sampled actions at σ = 0.10** (log-std fixed there, not fitted), so the rows cover
  the states the fine-tune's noisy rollouts visit (σ_F is chosen later from {0.20, 0.10, 0.05, 0.02}, §4; 0.10 is the
  middle of that set). Rows aggregate over rounds.

## 3. Imitation stage (I)
**Network (FIXED by the design: the RL actor itself; the hidden sizes by the I pilot's rule below).** Per Guard slot,
`opponents/learned.StandinPolicy` (`opponents/learned.py:49-66`): MLP [128, 128] (L5.1's recipe) or [256, 256], ELU,
linear, Tanh inside `net` (the mean action), one log-std per axis; the observation scaler is skrl's
`RunningStandardScaler` (`ste/exploit_train.py:191-204`). Separate networks per slot (IPPO, `make_models`,
`learned.py:80-83`), so slot-dependent teachers (guard_mark_edge_z marks Strike drone i mod S_live by slot,
`height_scripts.py:45-51`) are learnable. The copy is written in the learner's own module layout, so the fine-tune
starts from it with no conversion; the fine-tune's policy and value networks take the copy's hidden sizes.

**Fit (PROPOSED).** Per slot: the scaler's mean, variance and count set from that slot's fit rows; a fresh `net` from
the fit seed each round (LS1 refits each round, `ste/distil.py:916` `fit`); squared error between `net(scaled obs)` (the
Tanh mean) and the label, the four axes equally weighted, live rows only; Adam, lr 1e-3 with a linear warm-up over 5 %
of the steps then a cosine to 1e-5 (`distil.lr_at`, `ste/distil.py:894`; LS1-R's "slow finish", which removed the
steady lean that changed games in LS1, LS1_REDESIGN §0); batch 8,192. Labels at ±1 (saturated steering, a clamped vz)
are left as they are: the loss is on the Tanh output, so no inverse-Tanh blows up; the copy approaches them from
inside. The log-std is not fitted (set at the fine-tune, §4).

**Two FILL rules, fixed now, computed by code in the I pilot (HG-I.P-I; per arm, pilot seeds §5):**
- **Epochs per round:** the I pilot fits round 3's aggregated rows with 10, 20 and 40 epochs; E = the smallest whose
  validation RMSE (mean of the four axes) is within 5 % of the 40-epoch fit's. 40 is the stop (no larger value).
- **Hidden sizes:** the I pilot runs the full DAgger schedule at [128, 128]; a [256, 256] copy is fitted on the same
  aggregated rows (no DAgger of its own; a bias toward [128, 128], stated). Both copies and the teacher held 12 are
  read as gate I reads (1,000 games a cell, the pilot read starts 171603). Rule: [128, 128] if it passes gate I's cell
  rule in every cell; else [256, 256] if it does; else the size with the larger worst-cell margin (copy − teacher +
  `TOL`), and the I runs of record go ahead with it (gate I of record decides). [256, 256] is a recipe change from L5.1
  (both networks, both sizes of game for that arm), announced.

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
fit"). Noise in the copy's own games: yes (half its games sampled at σ = 0.10, §2). Not done: noise injection into the
teacher's games (DART).

**Gate I (written now; a gate before any fine-tune is built).**
- Read: the copy of record (round 3's fit), loaded through the fine-tune's own loader (control I-load, §6), mean
  actions, held 12 ticks (`HeldPlayer(LearnerTeam, 12)`), against each gated script, 1,000 games a cell on **the gate-I
  read starts** (own seed, §5), and **the teacher held 12 ticks in the same batch on the same starts** (for M, each
  cell's own teacher). Counts only, per-game outcomes not compared (the noise draw depends on the batch row,
  TRAIN_HG_SPEC §11).
- **PASS** when every control passes (§6) and in **every gated cell**: copy holds ≥ teacher holds − `TOL`, with
  `TOL` = max(50, ⌈3 · √2 · √(1000 · p(1 − p))⌉) games, p = the in-batch teacher's hold share in that cell (3 SD of the
  difference of two independent 1,000-game draws; floor 0.05, run 0's margin). For scale (p from the committed held-12
  lines): 2v1 50, 50, 65, 67; 4v3 S 50, 68, 59, 56, 65, 50. A perfect copy fails a cell with probability about 0.0013
  or less (normal approximation, one-sided), an arm of 6 cells about 0.008 or less. One-sided: a copy above its
  teacher passes. **Why 3 SD here and 3.5 SD in TRAIN_HG_SPEC §11:** §11's 3.5 SD is the band of a job-stopping
  control (K1-r, K6: a failure is terminal for the job and a narrow band buys nothing); gate I is a gate with one
  announced fix round, where a wider band would let a worse copy through (at 3.5 SD S's band against strike_flank
  would be 79 games, not 68). The cost, 0.008 a 6-cell arm, is accepted and stated. **C only, in addition
  (lead's decision, 2 Dec 2026):** the copy's worst gated cell ≥ the C no-drop line, 515 of 1,000 (§5: the control's
  deciding gate, computed by code, `exploit.hg_no_drop_line`; a perfect copy at 0.545 fails this about 0.027 of the
  time, binomial, computed for this spec).
- What the band allows, stated: with the 50-game floor, S's copy may hold 72 against strike_straight where its teacher
  holds 122 and still pass. The fine-tune is therefore compared with the better of the copy and the teacher (§5), so a
  weak copy cannot make an imitation-only gain look like RL.
- INFO beside it: the committed held-12 line of the same script (B12 / B12x, L2.9's starts), the copy's worst cell, the
  command error per axis against the teacher on the read's own decision states and on the validation rows, and per
  cell the share of decisions whose command differs by more than 0.05 (LS1's lesson: errors near 0.05 already change
  games, LS1.1 record; so the gate is on games, the error is INFO).
- **FAIL → stop that arm (imitation failed); cause before fix.** First the diagnosis read (which cells, which axes,
  where in the game the copy's command leaves the teacher's, by the stored decision states), then **one announced fix
  round** (the LS1 rule, R47): it may change the data sizes, the rounds and β, the epochs and learning rates, and the
  network's hidden sizes (then the fine-tune's hidden sizes change with it, announced: a recipe change from L5.1's); it
  may not change the inputs, the labels, the teacher, `TOL` or the gate. A changed recipe value is a new version of the
  arm's I gate file (FILL values changed, new sha256, committed and announced before the second read); every later
  seed of that arm uses that version. The second read plays **fresh starts, 171606** (pre-registered here): the
  diagnosis looked at the first read's games on 171501, so a re-read on those starts would lean toward passing. A
  second FAIL is final for that arm. C (2v1) FAIL final → every arm stops (the pipeline cannot copy even where the
  scripts hold the zone) and the owner hears.
- **Gate I is read per seed; the fix round is the run 0 seed's only.** Every F seed starts from its own copy (§5), so
  each seed's I job ends in its own gate I read (on 171501, the arm's I gate file of record). The run 0 seed (s = 0)
  sets the recipe: its FAIL leads to the diagnosis and the one fix round above. Seeds 9 and 1-3 reuse the frozen I file
  and recipe with no fix round: a seed whose copy fails gate I is a seed FAIL "copy failed"; its F job does not run;
  at a main seed (1-3) it counts as a failing seed in the 2 of 3 (§5); at the follow-up seed (9) the arm word is
  "copy failed at the follow-up" and the arm stops (§5, reported as rule 2's arm stop).

## 4. Fine-tune stage (F)
**Start (PROPOSED).** The learner (`ste/exploit_train.Learner`, the velocity route, `exploit_train.py:213-237`) is
built with `zero_mean_init = false`, each slot's `policy` and observation scaler loaded from the copy of record (the
same seed's I job; its gate I PASS checked by code from its `results.json`, its sha256 pinned at launch), a fresh value
network from the F seed, and log-std = ln σ_F on every axis. A test pins that the loaded learner's mean actions equal
the copy's on stored observations (within 1e-6) before update 1.

**Two things stay frozen for the whole fine-tune (W, A and after; confirmed by the lead, 2 Dec 2026):**
- **The log-std, at ln σ_F on all four axes** (`frozen_log_std_axes` = all four; the recipe freezes yaw only,
  `exploit_train.py:229-232`, with entropy 0). If σ grew, training holds would thin out and run 0's situation return.
- **The observation scaler.** `MaskedIPPO` updates it on its live rows in epoch 0 of every update
  (`ste/masked_ippo.py:113-116`): about 16,384 × 32 = 0.52 M rows per slot per update against about 6.5 M from
  imitation, so the fine-tune's rows would equal the copy's within about 12 updates and move the copy's inputs; LS1
  showed a lean of 0.005-0.02 changes games. A gate key switches that update off; the value scaler keeps the recipe's
  update (it scales returns, not the actor's input).

**Exploration noise σ_F (PROPOSED rule, filled per arm from the F pilot).** Training rollouts sample the Gaussian;
scoring uses mean actions. A copy that holds only with mean actions would again see no holds in training. Rule: of
σ ∈ {0.20 (the recipe's ln σ = −1.6), 0.10, 0.05}, the largest whose stochastic copy (the arm's pilot copy, sampled,
held 12, 1,000 games a cell on the pilot read starts 171603) holds, **in every gated cell**, at least the mean-action
copy's count in the same batch minus `TOL` (gate I's cell rule; `TOL` with p = the mean-action copy's share in that
cell). **Fallback:** if none does, σ = 0.02 under the same test; if that fails too, the arm stops before F, read "the
copy holds only with mean actions" (decision table). Filled before any F run. **Limit, stated:** σ_F is set on the
pilot copy and applied to every seed's own copy. Per seed, INFO and no extra games: during W (actor frozen, sampled at
σ_F) each F job logs the training hold share per gated cell and flags any cell more than `TOL` (per 1,000) below its
copy's gate I count; a flag is read beside FORGOT, it stops nothing. Risk stated: a small σ_F and PPO's ratio clip
limit how far the mean can move per update, so KEEP-ONLY (§5) is a real outcome.

**Optimizer (FIXED by skrl, so B-F1 changes it).** skrl 2.1.0 IPPO builds one Adam over the policy and value
parameters together (`skrl/multi_agents/torch/ippo/ippo.py:139-147`) and clips the gradient norm (0.5) over both at
once (`:484-487`); `MaskedIPPO.update` keeps that (`ste/masked_ippo.py:185-204`). B-F1 gives the optimizer two
parameter groups (policy, value) so the actor's learning rate can be 0 and ramp on its own, and in phase W leaves the
policy loss out of the backward pass, so the shared clip does not slow the critic and Adam's moments of the actor stay
untouched. From phase A on, the backward and the clip are the recipe's.

**Phase W: critic warm-up (PROPOSED).** `U_W` PPO updates with the actor frozen (actor learning rate 0, policy loss out
of the backward, log-std and observation scaler frozen as above; value loss, value scaler and GAE as the recipe), on the
training pool and the F seed's starts. Control F-W checks the actor's parameters, log-std and observation scaler state
(mean, variance, count) are bit-identical before and after W, and its mean actions on stored states unchanged. `U_W`
from the F pilot by a rule fixed now: run W for 60 updates; `U_W` = the first update u ≥ 13 from which the 5-update
moving mean of the value loss stays within 10 % of its mean over updates 56-60, rounded up to a multiple of 5 (so at
least 15). **Floor 13** because no hold can end before update 7 (§1): 13 updates are about two game lengths, so W has
seen holds before the actor moves. **Cap 40:** if the rule gives more than 40, `U_W` = 40 and the pilot is flagged
"critic not flat at 40" (INFO in the record; the lead says so before F run 0). INFO each F job: the critic's explained
variance at the end of W.

**Phase A: the actor's learning rate ramps** linearly from 0 to the recipe's 3e-4 over 10 updates after W
(PIRLNav's ramp; PROPOSED length), then stays at 3e-4 (L5.1's recipe, `configs/ste_l3/velocity_gates.toml`). The ramp
is inside the 176 actor updates (actor updates u = 1..176 are counted after W; the ramp is u = 1..10).

**Guard against forgetting: a pull toward the teacher that fades (chosen; U_λ = 44 confirmed by the lead, 2 Dec 2026).** The PPO loss gains
λ_u · mean over live decision rows of ‖μ_θ(s) − a_teacher(s)‖², with a_teacher(s) the arm's teacher's command on the
rollout's own decision states (computed in the environment at each decision and stored with the rollout; for M the
teacher follows each game's pool draw), λ_u = λ0 · max(0, 1 − u / U_λ) over actor updates u, **U_λ = 44** (a quarter
of the actor budget), so the KEEP-ONLY read at update 88 (§5) comes 44 updates after the pull reached 0. λ0 by a rule
fixed now, filled per arm from the F pilot: at the pilot's first actor update (pull off), per slot and for each of the
first 8 minibatches, G = the RMS over live rows and the four axes of n_live · ∂L_surr/∂μ, where L_surr is the clipped
surrogate as `MaskedIPPO` computes it (averaged over the minibatch's live rows) and μ the mean action; g = the median of
G over slots and minibatches; λ0 = g / (2 × 0.05), one significant figure. The pull's per-row gradient on an axis is
2λ(μ − a), so at a drift of 0.05 per axis (the error scale that changed games in LS1) it equals the surrogate's
typical per-row gradient.
- Why this and not a KL to the frozen copy: the teacher's label on the states the learner now visits keeps correcting
  the copy's own errors (DAgger continued); a KL anchors to the copy, errors included. Both cost one extra forward per
  row; the teacher's label is a batched script call (DAPG, Rajeswaran et al. 2018, adds a decaying imitation term in
  this way; citation from memory, UNVERIFIED).
- Why not a small learning rate alone: run 0 showed this learner at 3e-4 changes game length materially within 20
  updates (R0a 3.85 s to 4.28 s mean training game length, run 0 record), so a smaller rate slows the improvement the
  question asks for by the same factor as the forgetting; and it does nothing about the first updates' bad advantages,
  which W and the ramp handle.
- Why it fades to 0, and by update 44: "defended" at 4v3 is far above every teacher (≥ 531 against held-12 worst 122
  for S), so the learner must be free to leave the teacher; from update 44 only the reward drives it, and the half read
  sees 44 free updates. The pull can also close the gap between a copy and its teacher by imitation alone; that is
  why F is compared with the better of the two (§5), and the F pilot's pull-only arm (§7) measures that part.

**Reward: win-only (decided; B not kept).** +1 hold, −1 reach, `shaping_weight` 0 on both sides (`core/rewards.py:17-20`).
- B failed in every run 0 arm on both seeds and made training games shorter than win-only in R0a and R0c (6.1 s against
  9.5 to 10.7 s at update 88; 9.0 to 9.2 s against 11.0 s; run 0 record): no evidence it helps here.
- B is biased: the code's term is w(φ' − φ), not w(γφ' − φ); at w = 1 it pays about 0.26 over a 120 s game for keeping
  the nearest Strike drone far, about twice a hold's discounted +1 (0.99^200 ≈ 0.134), and counts only the nearest
  Strike drone (TRAIN_HG_SPEC §22). Starting from a copy that already holds, that bias can pull the copy away from
  holding.
- Run 0's failure was the absence of any +1 in training (0 holds in 56.9 M ended games, §1). From the copy, holds occur
  from about update 7 on (the held-12 teacher's shares, §1), so the win-only signal is no longer empty, and training and
  gate measure one thing again (decision 6A's argument, TRAIN_HG_SPEC §6).
- The discount stays 0.99 (the recipe). A longer discount (decision 6 option C) is the named lever if F keeps but does
  not gain (§8), not a change now (one change at a time).

**Opponents (FIXED by TRAIN_HG_SPEC §4).** The gated pool, uniform, one draw per game; late scripts never in training.
For M the teacher label follows each game's draw.

**Budget (PROPOSED; filled from the F pilot before any F run).** `GAME_STEPS` = 176 actor updates (1,107,296,256
game-steps, TRAIN_HG_SPEC §21 D2) after W, the ramp inside them; W's updates (15 to 40) are extra and recorded. Pilot
rates (MEASURED, run 0 record): 4v3 14.6 s an update, 2v1 5.9 s, at 16,384 games; a read cell about 19.3 s at 4v3
(309.5 s for 16) and 3.2 s at 2v1 (47.5 s for 15). 4v3, costed at W = 40: (40 + 176) × 14.6 ≈ 3,150 s training. F
run 0 adds its reads (5 reads × 3 players × 6 cells ≈ 1,740 s) and the final scoring about 540 s: about 1.5 GPU-h a
run; a main run (no F run 0 reads; the copy twin, §5, about 120 s): about 1.1 GPU-h. 2v1: (40 + 176) × 5.9 ≈ 1,275 s,
plus reads about 190 s and scoring about 60 s: about 0.4 GPU-h a run (main about 0.4). Every other trainer key is
L5.1's recipe as copied into `configs/ste_hg/route1_<size>_gates.toml` (16,384 games, 32 rollouts, 5 epochs, 4
mini-batches, γ 0.99, λ 0.95, entropy 0, value loss 2.5, clips 0.2 / 0.2 / 0.5, `mask_absent`).

## 5. Gates (written now; frozen with the post-FILL sha256 before the first run of record they gate; never moved)
**Two gate files per arm** (review round 2: the FILL values are per arm, so the files are too): the I file
`configs/ste_hg_imit/imit_<arm>_gates.toml` (gate I, frozen before the arm's I runs of record) and the F file
`configs/ste_hg_imit/finetune_<arm>_gates.toml` (F run 0 and the main gates, frozen before F run 0), `<arm>` ∈ {`c2v1`,
`s4v3`, `m4v3`}; each file has its own sha256, pinned in its runs. S and M share the 4v3 rules and the 4v3 matrix file,
not the FILL values (σ_F, `U_W`, λ0, epochs, hidden sizes, the "helped required" flag). If M is S (§2), no M files are
written. Every rule below is written now; only the FILL values wait for the pilots.

**Every job class reads a gate file the R70 scan covers** (R70 point 1: noise on in every run with a gate file;
`ste/noise_rule.scan_gate_files` scans every `*gates*.toml` under `configs/`, so the new folder is scanned with no new
code; B-G1's test pins that it is). HG-I.0 (the B12x matrix) reads the frozen `configs/ste_hg/route1_<size>_gates.toml`
as B12 did; the I pilot, the DAgger collection games and the I runs read the arm's I file; the F pilot (its σ check, W
curve, λ0 reading and its naive and pull-only arms) and the F runs read the arm's F file (a pilot runs on the pre-FILL
file under its `[pilot]` keys, as run 0's pilot did); tier 2 per B9. The 3-D clip and re-render jobs play no game (they
draw stored trajectories of noise-on games). Every game of every job is noise-on; any noiseless play is INFO only and
labelled; unit tests stay noiseless.

**Seeds (PROPOSED; the block 171xxx is unused under `configs/`, `source/`, `scripts/`, `tests/`, `ste_learning/` and
`records/`, checked by a word-bounded grep 2 Dec 2026).** Arm digit a: 1 = C (2v1), 2 = S (4v3), 3 = M (4v3). Seed
digit s: 0 = the F run 0 seed, 9 = its follow-up (S and M only, below), 1-3 = the main seeds. Each F seed starts from
its own copy (its own I job and gate I read, §3), so a seed replicates the whole method.

| Use | Seed |
|---|---|
| I data (starts, schedule, β draw, validation split, sampled-action noise) | `1711as` (e.g. S run 0 171120, follow-up 171129, main 171121-171123) |
| I fit | `1712as` |
| F training (network init, action noise) | `1713as` |
| F pool draw | `1714as` |
| Strike side of the gate format (`train_seed.strike`; never trained, as `configs/ste_hg/route1_*_gates.toml`'s 1707xx) | `1717as` |
| Gate I read starts (1,000 games a cell, one set per size) | 171501 |
| F run 0 read starts (1,000 games a cell, one set per size) | 171502 |
| I pilot data / I pilot fit | 171601 / 171602 |
| Pilot read starts (size choice, pilot gate I, σ check, pilot arm reads) | 171603 |
| F pilot training (init, action noise; the same for its three arms, so they are paired on init) / F pilot pool draw | 171604 / 171605 |
| Gate I second read after the fix round (§3; one set per size) | 171606 |
| Spare (announced if used) | 171607-171609 |
| Curve (256 games every 10 updates) | 171901 |
| Clips | 171951 |
| Scoring | L2.9's starts (seed 110000, reference files `configs/ste_hg/l29_r<size>_reference.npz`), main runs and controls only |

A new test in B-G1 (`tests/test_ste_hg_imit_gates.py`; the pattern of `tests/test_ste_hg_shaped_gates.py` for 1704xx)
checks that the block stays unused outside the spec and the new files, that no seed of the files equals another or
110000, and that the start files of the I data, the gate I reads (171501, 171606), the F run 0 reads (171502), the
pilot reads (171603) and L2.9's scoring starts all have different sha256.

**F run 0, per arm (C, S, M): does F keep the copy and beat both the copy and its teacher?** One seed per arm (s = 0),
from its copy; reads at actor updates [10, 44, 88, 132, 176] (the first read after the ramp; then TRAIN_HG_SPEC §21
D3's 0.25, 0.5, 0.75, 1), half read at 88, on the F run 0 read starts; each read plays the checkpoint (mean actions,
held 12), **the same seed's copy and the arm's teacher held 12** in the same batch, every gated cell, 1,000 games a
cell. `W_F`, `W_I`, `W_T` = the worst gated-cell hold of each in that read (for M, `W_T` is the worst over cells of each
cell's own teacher); `B` = max(`W_I`, `W_T`). `TOL` as gate I with p = the share in the cell of the player compared
(`W_I`'s for FORGOT, `B`'s for PASS).

**Seed words** (one per F run 0 seed; checked in this order at each read):

| Seed word | Rule |
|---|---|
| FORGOT (stop) | at any read, `W_F` < `W_I` − `TOL` |
| PASS (stop: run 0 asks only "does it learn") | at the first read with `W_F` ≥ `B` + `TOL` (a gain beyond the band over the better of copy and teacher) and no FORGOT before |
| KEEP-ONLY at the half read (stop) | at read 88 (44 updates after the pull reached 0), `W_F` ≤ `B` (no gain at all, point estimates) |
| PARTIAL (at the final read) | read 176 reached with no PASS or FORGOT, and the 95 % Newcombe interval (hybrid score, unpaired) of `W_F`'s share − `B`'s share has its lower bound above 0: a gain shown, short of the PASS band |
| KEEP-ONLY at the final read | read 176 reached with no PASS, PARTIAL or FORGOT: no gain shown |

KEEP-ONLY means "no gain shown" in both places; a shown gain short of `B` + `TOL` is PARTIAL. **Limit, stated:** the
half-read test is on point estimates of two minima, so it can stop a seed whose true gain is small but real (smaller
than about one SD of the difference, about 15 games at S's worst cell, share about 0.12); such a gain is far below
what PASS or "defended" need. **Repeated looks, stated (in the record too):** F run 0 reads up to five times on one start set
(171502) and stops at the first PASS. For a seed with no true gain, one read passes with probability at most about
0.0013 (3 SD, one-sided; `W_F` a minimum and `B` a maximum both push against a false PASS), five reads at most about
0.007 (union bound). The gate I second read is on fresh starts (§3).

**Arm words** (TRAIN_HG_SPEC §8 pattern; VALIDATION_QC §0 rules 5 and 6: FAIL before INCONCLUSIVE before PASS, a FAIL
is final, INCONCLUSIVE only with its pre-registered follow-up seed):
- **S and M:** seed 0 FORGOT → arm FORGOT, final for this recipe, no follow-up (a fix is a new recipe: a new seed block,
  rules 3-4). Seed 0 PASS → arm PASS. Seed 0 PARTIAL or KEEP-ONLY → arm INCONCLUSIVE; the follow-up seed (s = 9, its own
  I job and gate I read, no fix round) launches at once on the same rules (pre-registered: no reviewer read is needed to
  launch it) and its seed word is the arm word (PASS, PARTIAL, KEEP-ONLY or FORGOT; or "copy failed at the follow-up",
  §3).
- **C (the control):** no INCONCLUSIVE and no follow-up seed. C's run 0 asks only "is the copy kept": seed 0 FORGOT →
  arm FORGOT (rule 3); any other seed word → the C main runs launch, and the word (PASS, PARTIAL, KEEP-ONLY) is printed
  as INFO.
- The driver's cap-reserve INCONCLUSIVE is not a seed word (re-cap and resume, TRAIN_HG_SPEC §8). No positive control
  for F exists (no fine-tune with a known gain is available; C asks "no drop" by design): accepted and stated in the
  record.
- **The F pilot's naive arm (§7).** If it does not drop beyond `TOL`, the record says the guards are not shown to be
  needed; rules 3-4 read F run 0 FORGOT exactly as written all the same (the guards stay: one change at a time).

**Main gates (reusing TRAIN_HG_SPEC §10, §21 D1; per seed, final checkpoint, mean actions, 1,000 games a cell on L2.9's
starts; Wilson 95 %, `core/metrics.py`).** `W` = the trained team's worst hold over the gated set. A main seed whose copy
failed gate I (§3) is a failing seed here ("copy failed").

| Arm | Seed passes when | Size passes when |
|---|---|---|
| T-4v3, arm S and arm M, each read alone | (i) every control PASS; (ii) learned (lower bound above the zero twin's upper bound, `W`'s cell; the zero twin = the `zero` script against that cell's Strike script in the same batch, K6); (iii) **"defended": lower bound of `W` ≥ 0.50 (≥ 531 of 1,000)** | ≥ 2 of 3 seeds |
| C-2v1 | (i), (ii) as above; (iv) **no drop** (deciding gate, lead's decision 2 Dec 2026): `W` ≥ the held-12 line of `exploit.hg_no_drop_line` (`ste/exploit.py:1593`) from the pinned `held12_2v1.json` = 545 − 30 = **515 of 1,000** (closed-loop 800 printed, INFO); (iii) "defended" printed only, not gated | ≥ 2 of 3 seeds |

- **C's deciding gate is (iv), as TRAIN_HG_SPEC §10 meant it** ("the binding gate is … (iv) at 2v1"; there (iii)
  followed from (iv) at 800). After §21 D1 lowered (iv) to 515, (iii) at 531 would bind against a teacher at 545: a
  perfect copy of the held-12 teacher fails (iii) in about 0.18 of seeds and 0.084 of sizes (binomial, computed for this
  spec), and a copy at a true 0.53 about half the time. With (iv) deciding, a perfect copy fails a seed about 0.027 of
  the time and the size about 0.002 (binomial). **Decided by the lead, 2 Dec 2026** (C-2v1: (iv) decides, (iii)
  printed only; C's gate I also needs its worst cell ≥ 515). This changes TRAIN_HG_SPEC §10's C row for this spec's runs
  only: this spec's gate files are new (`configs/ste_hg_imit/`); the frozen HG gate files are not touched.
- **The 515 line is computed by code, not typed.** The C files' `[hg]` keys pin the frozen `held12_2v1.json` by sha256,
  and `exploit.hg_no_drop_line` computes min(closed-loop line, held-12 line) for `BEST_2V1` (guard_mirror_z, L2.9's
  maximin best), as for run 0. The line is "no drop below the best 2v1 script at the learner's rate"; it does not
  depend on which candidate B12x makes the C teacher. If the C teacher is not guard_mirror_z, or its B12x worst cell is
  below 545, the gate verdict code prints that worst cell beside the line and the record restates the false-fail rate
  from it before the C I file is frozen (INFO; the line does not move).
- **What each arm's PASS shows.** (ii) is vacuous for a copy start (the copy is already above the zero twin); it stays as
  the name of a FAIL's reason. **C tests "no drop" only: an unchanged copy passes, so C PASS is no evidence that F added
  anything.** At 4v3 (iii) alone shows a gain only if 531 is above every teacher's level: the gate verdict code checks,
  from the B12x matrix, that the arm's teacher's worst held-12 cell + `TOL` < 531 (expected: S 122, M about 374); if not,
  "helped" (below) becomes a required part of that arm's PASS, written into that arm's F file before F run 0.
- **Two 4v3 arms.** The 4v3 question reads "PASS" if arm S or arm M passes; the record names the arm. Two chances double
  a false pass at most; "defended" is an absolute bar (lower bound ≥ 0.50 in all six cells), far above both starts, so
  a false pass from noise is negligible next to that.

**"Fine-tune helped" (a pre-registered word per arm; read in the main scoring batch).** Each main job also scores its
own copy (mean actions, held 12) on the same L2.9 starts and cells; the teacher held 12 is already in that batch
(K1-h). `W_I`, `W_T`, `B` as in F run 0. Per seed: **helped** when `W_F` − `B` ≥ 0.05 and the 95 % interval of the
difference between `W_F`'s share and `B`'s share (Newcombe's hybrid score interval for two independent proportions,
unpaired: the noise is not paired across batch rows) has its lower bound above 0. The arm: helped at ≥ 2 of 3 seeds.
(The worst cells may differ; each is its own minimum, so the word reads "the weakest point rose above both the copy's
and the teacher's", which is what "defended" needs.) "Hurt": the interval of `W_F` − `W_I` below 0 at ≥ 2 of 3 seeds.
Otherwise "no change shown". **Copy twin (INFO, the null check):** each main job scores its copy a second time in other
batch rows of the same batch (fresh noise); the copy-v-copy difference and its Newcombe interval are printed beside
"helped" (expected inside the `TOL` band, interval containing 0; a two-sided 95 % interval excludes 0 in about 5 % of
twins by chance, about 2.5 % on each side). INFO, not a control: a 5 % false stop rate is too high for a job-stopping
control.

**Stop rules (written now).**
1. A failed control stops its job (exit 6, terminal); nothing after it at that size runs on that file.
2. Gate I FAIL final at the run 0 seed (§3): in C → everything stops; in S or M → that arm stops. A copy that fails at
   a later seed stops that seed only ("copy failed", §3), or the arm at the follow-up seed.
3. C arm word FORGOT → every F stops (the guards against forgetting failed where the scripts hold the zone); cause before
   fix; one fix at a time (the candidates in order: σ_F, `U_W`, λ0; each a new seed block and an announced side-track
   addition).
4. S or M arm word FORGOT → that arm stops, cause before fix as rule 3.
5. S or M arm word KEEP-ONLY → that arm's main runs do not launch; the record reads "the copy keeps the teacher's level;
   RL adds nothing at this budget" and the owner chooses (§8). Arm word PASS or PARTIAL → that arm's main runs launch
   (the main gates and "helped" at three seeds read it). C: rule 3 only (above).
6. Rules 3-5 are decision-changing results: the job stops at once (compute), but the arm word and what follows from it
   are read by **two reviewers** (a numbers/source check and a completeness check, given the sources) before it is
   reported to the owner or acted on beyond the stop. Order: a seed 0 FORGOT is read at once (it is the arm word); a
   seed 0 PARTIAL or KEEP-ONLY at S or M first launches the follow-up seed (pre-registered), and the reviewers read the
   arm word when the follow-up has given it. A fix (rules 3-4) comes only after the reviewers' read and the cause.
7. The σ_F rule finding no σ (§4) → that arm does not start F; read "the copy holds only with mean actions"; owner.
8. A non-finite action, loss or weight stops the run (exit 5). The R70 noise rule refuses a gate file or a game before
   any game (exit 2); so does a gate file whose pinned matrix, copy or held-12 file has another sha256.
9. A job reaching its cap stops (exit 3); the lead re-caps from the measured rate ("lead's cap, no owner limit (R71)")
   and resumes the same seed; a cap is not a gate. Projected total above 25 GPU-h: the lead tells the owner before the
   next launch (a notice, not a limit).
10. Any change needed outside `svg_training/` stops and asks.

## 6. Controls, noise rule, tier 2, videos
**Controls (known answers; a failure stops the job, exit 6).**

| ID | Where | What | Known answer | Unit test |
|---|---|---|---|---|
| K1-r | every F job; gate I job | `BEST_<size>`'s closed-loop cells replayed in band mode (TRAIN_HG_SPEC §11, B11) | within `REPLAY_TOL` of L2.9's counts | existing B11 tests, plus the I and F drivers' micro runs calling it |
| K1-h | every gate I job and main F job; F run 0 reads (teacher in batch) | the teacher held 12 ticks on L2.9's starts in this job's batch | within the B11 band of the committed held-12 counts (B12 / B12x): pins that the held player here is B12's | `test_ste_hg_imit_driver.py` (band arithmetic on synthetic counts; the held player is `HeldPlayer(.., 12)`) |
| K1-s | every job | start sha256 = the reference's; game file sha = §1's; noise on | equal | existing |
| K6 | every gate I and F job, both sizes (the main scoring batch carries the `zero` script in every gated cell: gate (ii)'s zero twin at 2v1 and 4v3) | the untrained (zero-mean) Guard v the `zero` script, counts within the band; at 2v1 v strike_high ≤ 50 holds of 1,000 | as TRAIN_HG_SPEC §11 (at 4v3 the zero holds are INFO there; the twin's counts feed (ii)) | existing |
| I-oracle | gate I job (and a CPU test) | the teacher put in the copy's place (a "copy" whose `act` is the script, held 12) passes gate I; on CPU, noiseless and noise-on with identical batch rows, it equals the teacher game for game | PASS; equal | `test_ste_hg_imit_driver.py` |
| I-zero | gate I job | the untrained zero-mean copy read as a copy | gate I verdict FAIL overall (a known-bad copy is caught); per cell only where a committed count gives the answer: at 2v1 v strike_high (K6: zero ≤ 50, teacher's held-12 637 − `TOL` 65 = 572); other cells INFO | `test_ste_hg_imit_driver.py` (micro run) |
| I-load | gate I job | the copy file loaded through the fine-tune's loader (`Learner` module layout, observation scaler) gives the fit's mean actions on stored states (≤ 1e-6): the copy pipeline, not only the read | equal | `test_ste_hg_imit_fit.py` |
| I-labels | every I round | labels recomputed from the stored observations equal the stored labels (LS1's `ctl_labels_are_the_scripts`, `scripts/ste_ls1_distil.py:381`) | 0 rows differ | `test_ste_hg_imit_collect.py` |
| I-reproduces | gate I (the gate itself) | the copy reproduces the teacher held 12 in every cell within `TOL` (C: and worst cell ≥ 515) | §3 | `test_ste_hg_imit_driver.py` |
| F-start | every F job, before update 1 | loaded mean actions = the copy's (≤ 1e-6) on stored decision states | equal | `test_ste_hg_imit_learner.py` |
| F-W | every F job, after W | actor parameters, log-std and observation scaler state (mean, variance, count) bit-identical before and after W; mean actions on stored states unchanged | equal | `test_ste_hg_imit_learner.py` |
| driver set | every job | paired starts, one-for-one, no non-finite action, loss or weight (reads included) | PASS | existing |
| V-rerender | HG-I.7, before any re-rendered clip is committed | per game, the re-render's `clips3d_picks.json` against the committed 2 Dec one (`records/evidence/2026-12-02_ste_{l210,l29}/clips3d/clips3d_picks.json`): same stem, outcome, end tick and result line; each real-time MP4 has end tick + 1 game frames (2,401 for a hold) plus the 40 end-hold frames at 20 frames/s | equal; else that clip is not committed and the record says why | B-V2's test (§7); the picks tool already refuses an outcome mismatch before Isaac (`ste_clips3d_picks.py:137-138` at `e43c8dfe`) and `encode_realtime` writes no file unless exactly the game's ticks were encoded (`ste_l5_clips3d.py:597-618` at `e43c8dfe`) |

The I-oracle checks the read; I-load and F-start check the copy pipeline into the learner; V-rerender checks the
re-rendered clips against their record. F has no positive control (§5).

**R70 noise rule (FIXED).** Every gate file says `[run] position_noise = "on"` and names only noise-on games;
`ste/noise_rule.py` scans it (the B10 copy rule: values copied, not named files, TRAIN_HG_SPEC §7). Every job class
reads a scanned gate file (§5: the matrix job, the pilots, the DAgger collection games, the I and F runs); the clip and
re-render jobs play no game. Any noiseless play is INFO only and labelled; unit tests stay noiseless.

**Tier 2 (FIXED by decision 5A, TRAIN_HG_SPEC §13).** Before any trained or copied result goes on a reader page, and
before a gain or "defended" is reported to the owner as a result (decision table rows marked "tier 2 first"; a stop
is reported at once, without it): per size the best seed by `W`, its
copy, its teacher held 12 and `BEST_<size>` on tier 2 against the pool and held-out scripts, 1,000 games a cell on the
tier 1 starts. "Tier 1 only" when the tier 2 worst pool hold is ≥ 0.10 below tier 1 `W`, or the word is lost. **The
word** is the result's tier 1 word for that player under the same rule, read again on tier 2: "defended" (iii), "helped"
(against the copy's and teacher's tier 2 holds), "learned, not 'defended'"; for a copy-only result (an arm stopped at
F, or KEEP-ONLY) the word is gate I's cell rule (copy within `TOL` of its teacher in every cell); a FAIL claims no
gain, so only the 0.10 test applies. Both tests are on point estimates, as TRAIN_HG_SPEC §13 (reused, not changed;
its seed pick bias stated there). Needs B9 (not built; its sub-spec, unwritten, answers what the policy observes on
tier 2: OPEN, §9). The runs do not wait for it; the page and the owner's result report do.

**Videos (STANDARDS §8; R73 (b)).**
- **2-D, every run** (I and F; `viz/replay`, height panel on): I job: in the copy's worst cell and in each hard cell
  (2v1 strike_high, strike_low; 4v3 strike_straight, strike_sacrifice), the teacher held 12 and the copy on the same game
  index, one hold and one reach each where they exist (clip seed's starts). F jobs: as TRAIN_HG_SPEC §16, plus the copy
  on the same index. **Checkpoints with videos (STANDARDS §8 "its final and its best"):** final = the last checkpoint
  (update 176, or the read at which an F run 0 seed stopped); best = the checkpoint with the highest worst-cell hold on
  the curve (171901, 256 games every 10 updates; ties to the later), for F run 0 the read with the highest `W_F`.
  **Pilots:** the I pilot as an I job (both pilot copies and the teacher); the F pilot at each of its reads, per pilot
  arm (the arm's checkpoint and the pilot copy on the same game index, worst cell). **HG-I.0** (the B12x matrix) is a
  scripts-only measurement, not a training run: no clips, and its record says so. A job that ends without its videos
  says so in its record and why.
- **3-D, key games of each result** (`scripts/ste_clips3d_picks.py`, drawing with `scripts/make_ste_3d.py`'s renderer):
  per size, the best seed's worst gated cell (lowest-index hold and reach on L2.9's starts) for the F team, its copy and
  the teacher held 12 on the same game indices (3 players × 2 outcomes; at 4v3 both strike_straight and
  strike_sacrifice when either is the worst): about 12 games at 4v3, 6 at 2v1; for a FAIL result the same picks from the
  copy and the teacher. Two cameras (top, 3-D): about 24 MP4s at 4v3 and 12 at 2v1. Each as a GIF (may be sped up to
  play on GitHub, its speed in the caption) **and the full game as an MP4 at real time, committed to git beside the
  GIF** (R73 (b); lead's decision, 2 Dec 2026).
- **What "real time" means (B-V1: BUILT and merged on `development`, `a6060d01` and the QC fixes `e43c8dfe`;
  `configs/ste_video.toml [realtime]`, lines 58-72 at `e43c8dfe`).** Every 3-D clip tool (`ste_clips3d_picks.py`,
  `ste_l5_clips3d.py`, `ste_ls1_clips.py`, `make_ste_3d.py --encode`) also writes `<stem>_<camera>_realtime.mp4`: every
  0.05 s tick drawn (stride 1) from tick 0 to the game's end, 20 frames/s (speed 1x; a hold is 2,401 game frames), then
  **the last frame (the result banner) held `end_hold_s` = 2.0 s (40 frames) after the game, stated in the caption**
  ("…, last frame held 2 s"; lead's decision, 2 Dec 2026: this replaces v2's "no trailing hold frames", since the
  banner is drawn on the last tick only). Frame count = the game's ticks + 40. The size path raises the crf only (23,
  then +4 while over `[realtime] max_mb` = 45, to 51; `stream_mp4`, `ste_l5_clips3d.py:510` at `e43c8dfe`) and never
  drops a frame or changes the rate; if crf 51 is still over the cap, `encode_realtime` (`:597`) leaves no file, the
  clip is listed with its `realtime_error`, and the record says so. Size: about 7 MB per 120 s game per camera (6.5-7.4
  MB, MEASURED on a CPU re-encode of the L2.10 4v3 renders, the `[realtime]` comment), under the 45 MB cap; the first
  re-render (HG-I.7) measures it on the real files and its record states it (lead's decision 2). Today's 2x MP4 and
  GIF are unchanged (`[playback]` `speed_x` 0.5, `hold_s` 2 s, `mp4_max_mb` 10, `configs/ste_video.toml:49`, `:51`,
  `:53`).
- **The 3-D clips of 2 Dec (L2.10, L2.9) are re-rendered this way (R73 (b)).** Their holds were drawn every 4th tick, so
  this is a new Isaac render (stride 1), not a re-encode: a GPU job of its own (HG-I.7), independent of the fine-tune.
  The pick files are committed (`records/evidence/2026-12-02_ste_l210/read/pick3d.json`,
  `records/evidence/2026-12-02_ste_l29/clips2d_extra/pick3d.json`); the trajectories they name are in `runs/` on the
  RTX 5090 only (not in git), so HG-I.7 runs there. Count: R73 (b) says "the four 3-D clips"; the committed records
  list 6 games each (12 games: 6 holds, 6 reaches; 24 real-time MP4s with two cameras). Control V-rerender (above)
  before any file is committed.

## 7. Build list, order, GPU-hours, reuse
Tests first, each new test written and failing before its change; one Sonnet QC per build step; everything inside
`svg_training/`. Frozen files untouched: `configs/ste_hg/*` (the gate files, `held12_*.json`, the references),
`opponents/scripted.py` (byte-identical: the LS1 pins), `records/` and the LEDGER until a run's record.

| Step | # | Change | Files (PROPOSED) | Tests (PROPOSED names) |
|---|---|---|---|---|
| 1 | B12x | held-12 matrix mode: candidates × gated set, held 12 and hold-1 band, committed JSON, the inclusion rule (§2), one candidate set and order for every arm | `scripts/ste_hg_held_line.py` (extend) | `tests/test_ste_hg_held_matrix.py`: CPU micro matrix; rule picks (S maximin with `_maximin`'s ties, M per cell with ties by candidate order) on synthetic matrices; a parent within 50 games is added, one at 51 is not |
| 2 | B-V1 | **DONE: BUILT, QC'd and merged on `development` (`a6060d01`, `e43c8dfe`)**: real-time 3-D MP4s (§6: stride 1, 20 frames/s, the last frame held `end_hold_s` 2.0 s and said in the caption, crf-only size path under `[realtime] max_mb` 45, no file when the cap cannot be met) beside the unchanged MP4 and GIF, in all four 3-D tools | `configs/ste_video.toml`, `scripts/ste_clips3d_picks.py`, `scripts/ste_l5_clips3d.py`, `scripts/ste_ls1_clips.py`, `scripts/make_ste_3d.py`, `scripts/ste_l29_clips.py`, `viz/replay3d.py`, `viz/starling_look.py` (as merged) | as merged: `tests/test_ste_clips3d_picks.py`, `test_ste_l5_clips3d.py`, `test_make_ste_3d.py`, `test_ste_ls1_clips.py`, `test_ste_replay3d.py`, `test_starling_look.py` (every tick fed once and in order; the held result in the decoded file; the oversize clean-up). `hg-imit` was cut at `2ad0d4b6` and does not hold these commits yet: it takes `development` before HG-I.7 |
| 2b | B-V2 | the V-rerender check (§6): compares a re-render's `clips3d_picks.json` with the committed 2 Dec one, game by game (stem, outcome, end tick, result; real-time game frames = end tick + 1, end-hold frames = 40); a mismatch → that clip is not committed | new `scripts/ste_clips3d_rerender_check.py` (CPU) | `tests/test_ste_clips3d_rerender_check.py`: equal records pass; each field changed alone fails; a missing real-time file fails |
| 3 | B-I1 | teacher, collection and fit: S / M teacher from the matrix file; decision-tick rows (HeldPlayer phase), β-mixed flying with held-12 teacher and copy (copy games half mean, half σ = 0.10), live rows only, labels, the validation split; per-slot fit into `StandinPolicy.net` with the scaler from the rows; the epoch and hidden-size rules (§3) computed by code; the copy file in the learner's module layout with provenance (teacher, matrix sha, data sha256, gate sha) | new `source/svg_training/ste/imitate.py` | `tests/test_ste_hg_imit_collect.py` (rows only at tick % 12 == 0 from each game's start; labels = the teacher on the stored obs bit for bit; M labels follow the draw; no held-out script ever drawn; absent rows dropped; the validation games never in the fit; the sampled share at σ = 0.10); `tests/test_ste_hg_imit_fit.py` (a fit on a tiny synthetic linear teacher reaches near-zero loss; scaler from rows; I-load: the copy loads into `make_models`' policy and the `Learner` with equal mean actions; the epoch and size rules on synthetic curves and margins, ties included) |
| 4 | B-I2 | the I driver under the run contract: rounds × (collect, fit) checkpointed (step = 2r + phase), atomic data files and sha256, resume, I-labels control, then the gate I read with I-oracle, I-zero, I-load, K1-r, K1-h, K1-s, K6, and the 2-D clips; `results.json` with the verdict; the I pilot mode (both sizes of network, the pilot read) | new `scripts/ste_hg_imit.py` | `tests/test_ste_hg_imit_driver.py`: CPU micro run at 2v1 and a 4v3 micro run (4 slots, `mask_absent`); resume mid-round equals an unbroken run; gate I arithmetic (`TOL` at p = 0, 1, 0.122, 0.545; a count at teacher − `TOL` passes, − `TOL` − 1 fails; C's 515 line at 514 / 515, computed by `hg_no_drop_line` from the pinned file); the oracle passes, the zero copy fails overall (and at 2v1 v strike_high); K1-h band on synthetic counts; the fix round's second read refuses 171501 and plays 171606; a seed ≥ 1 or 9 has no fix round and writes "copy failed"; the I pilot mode (both network sizes, the pilot read on 171603, the epoch and size rules filled into the pilot's output, not into a gate file); the 2-D clips pair copy and teacher on the same game index |
| 5 | B-G1 | the I gate files, one per arm, `configs/ste_hg_imit/imit_{c2v1,s4v3,m4v3}_gates.toml` (FILL keys: I epochs, hidden sizes, I caps; the C file's `[hg]` keys pin `held12_2v1.json`); R70 scan; `[budget_hg]` task IDs HG-I.0 to HG-I.7 (lead's call under R71) | `configs/ste_hg_imit/`, `configs/ste_learning.toml`, `source/svg_training/ste/config.py` | `tests/test_ste_hg_imit_gates.py` (a pin that every file under `configs/ste_hg/` keeps its sha256 and its resolved config; the seed test of §5: block 171xxx unused elsewhere, incl. 1717xx, no seed equal to another or 110000, the start files' sha256 all different, 171606 only for the second gate I read); existing `tests/test_ste_config.py` extended; `tests/test_r70_noise_default.py` finds the new files (its glob) and they pass |
| 6 | B-V (I part) | gate I verdict | new `source/svg_training/ste/hg_imit_verdict.py` | `tests/test_ste_hg_imit_verdict.py`: synthetic gate I results through every branch (per seed: PASS, FAIL → fix round at s = 0, "copy failed" at s ≥ 1 and at 9) |
| 7 | B-F1 | learner start from a copy: `[imit] clone` (file and sha256 at launch), `zero_mean_init = false` required, log-std = ln σ_F frozen on all axes, observation scaler frozen (key); two optimizer parameter groups; phase W (actor lr 0, policy loss out of the backward); phase A (ramp); the fading teacher pull in the PPO step (teacher label stored per decision row from the environment; M: draw → teacher lookup); the σ_F, `U_W` and λ0 rules computed by code | `source/svg_training/ste/exploit_train.py` (`Learner`, `DecisionEnv`), new `source/svg_training/ste/imit_ippo.py` (a `MaskedIPPO` subclass, `ste/masked_ippo.py:122`, `:130`) | `tests/test_ste_hg_imit_learner.py`: F-start equality; F-W (actor, log-std, scaler bit-identical; the actor's Adam moments untouched in W); ramp values; λ_u schedule (0 from u = 44); with λ = 0, no clone, one parameter group's settings and scaler update on, the update is bit-identical to `MaskedIPPO`'s (existing `tests/test_ste_l3_*` green); the pull's gradient on μ is 2λ(μ − a) per row and axis at a known drift; teacher labels stored for live rows only, absent slots masked, M's label following the draw; the σ_F (incl. the 0.02 fallback and the stop), `U_W` (incl. "not flat at 40" and the floor) and λ0 rules on synthetic inputs; a refused clone without gate I PASS |
| 8 | B-F2 | F driver: `[imit]` keys, the F run 0 reads with copy and teacher in batch (seed words FORGOT, PASS against `B`, KEEP-ONLY, PARTIAL; arm words; the S / M follow-up seed; C without one), the main scoring batch with the copy, the copy twin and the `zero` twin in every gated cell, K1-h; the F pilot mode (W curve to 60, λ0 reading, σ check in every cell, the naive and pull-only arms); the W-phase hold-share flag (§4) | `scripts/ste_exploit_l012.py`, `source/svg_training/ste/exploit.py` (loader keys) | `tests/test_ste_hg_imit_run0.py`: CPU micro run; each seed word from synthetic reads (PASS needs `B` + `TOL`, not `W_I` + `TOL`; PARTIAL needs the Newcombe lower bound above 0 at read 176 only); arm words: S / M seed 0 FORGOT final with no follow-up, PARTIAL or KEEP-ONLY launches s = 9 whose word is the arm's, C never launches s = 9; controls K1-r, K1-h, K1-s, K6 and F-start before update 1; exit codes 2 (R70 refusal; a pinned matrix, copy or held-12 sha256 mismatch), 3 (cap), 5 (non-finite), 6 (control); rule 7 (no σ: the arm's F refuses to start); the pilot modes: naive (no W, no ramp, no pull) and pull-only (surrogate off) built from the F file with only those keys changed; the 2-D clips pair the F team, copy and teacher on the same game index; existing run 0 tests green and the frozen HG gate files' resolved config unchanged |
| 9 | B-G2 | the F gate files, one per arm, `configs/ste_hg_imit/finetune_{c2v1,s4v3,m4v3}_gates.toml` (FILL keys: σ_F, `U_W`, λ0, F caps; "helped" required per arm if §5's check says so); recipe-pin test against `configs/ste_hg/route1_<size>_gates.toml` (equal except the `[imit]` section, `zero_mean_init`, `init_log_std`, `frozen_log_std_axes`, the scaler key, `hidden` if the I pilot chose [256, 256], seeds) | `configs/ste_hg_imit/` | `tests/test_ste_hg_imit_gates.py` extended |
| 10 | B-V (F part) | F run 0 seed and arm words, main gates (C deciding (iv); reusing B5 if built, else built here; a "copy failed" seed counted as failing), "helped" / "hurt" against `B` with Newcombe's interval, the copy twin, the 4v3 "(iii) shows a gain" check | `source/svg_training/ste/hg_imit_verdict.py` | `tests/test_ste_hg_imit_verdict.py`: synthetic results through every branch, including 2v1 at 514 / 515 (deciding) and 530 / 531 (printed); the "(iii) shows a gain" check with the teacher's worst cell + `TOL` = 530 (helped not required) and = 531 (helped required, written into the F file) |
| later | B9, B8, B13 | tier 2 scoring, policy pick files, second-game scoring (TRAIN_HG_SPEC §18) | as there | as there |

**Order (the imitation stage is read before the fine-tune is built).**
1. This draft → review round 1 (done) → review round 2 (done) → the lead's freeze → FROZEN for the build.
2. B12x (build, QC) → HG-I.0 matrix job (GPU, short) → the teachers fixed by code, the matrix files committed.
   In parallel (different files): B-V1 (done, `e43c8dfe`) and B-V2 (build, QC) → HG-I.7 re-render of the 2 Dec clips
   (Isaac, on the RTX 5090, where the trajectories are) → V-rerender → committed with their sizes in the record.
3. B-I1, B-I2, B-G1, B-V (I part) → QC → HG-I.P-I (I pilot per arm: timing, the epoch rule, the hidden-size rule) →
   FILL, the I gate files frozen (sha256 committed).
4. I runs of record for the run 0 seeds (C, S, M side by side) → gate I → stop or go (§5 rule 2). If every arm stops
   here, B-F1 onward is never built.
5. B-F1, B-F2, B-G2, B-V (F part) → QC → HG-I.P-F (F pilot per arm: σ check, 60-update W curve, λ0; at 4v3 arm S also
   the naive and pull-only arms below) → FILL, the F gate files frozen.
6. F run 0 (C, S, M; siblings allowed) → arm words (two reviewers for rules 3-5) → stop or go (§5 rules 3-7).
7. I and F main seeds (3 per arm that went on) → main gates, "helped" → noise brackets (B13) → 2-D clips.
8. B9 → tier 2 → B8 → 3-D clips with real-time MP4s → two reviewers → record, ledger, status.

**Records (STANDARDS §8).** Every GPU job gets a record and a ledger row when it ends, whatever its end: the matrix
job, the pilots, each I and F job, a stopped run (its seed word), a failed control and an ABORTED job (with why); the
3-D clip jobs log their GPU-hours through the launcher and their files, sizes and the V-rerender result go into the
record of the step they serve. Step 8 writes the arm's summary record over them.

**The F pilot's two extra arms (INFO, not gates; 4v3, arm S, from the pilot copy; seeds 171604/171605; 44 actor
updates; reads at 10 and 44 of the F checkpoint only, 1,000 games a cell on the pilot read starts, compared with the
pilot copy's and the teacher's pilot reads on the same starts).**
- **Naive fine-tune** (no W, no ramp, no pull; σ_F, frozen log-std and scaler as F): the known-bad case for the FORGOT
  detector, expected to drop beyond `TOL` by read 10 or 44. If it does not, the record says the guards are not shown to
  be needed (they stay: one change at a time).
- **Pull-only** (W and ramp as F, the PPO surrogate off, the pull fading as F): what imitation alone adds over the copy,
  so a later F gain can be read against it.

**GPU-hours (PROPOSED, from MEASURED rates: HG.0 pilot 14.6 s / 5.9 s an update; B12 467 s for 14 cell plays at 4v3,
83 s for 8 at 2v1; pilot evaluation batch 309.5 s for 16 cells at 4v3, 47.5 s for 15 at 2v1; solo; UNVERIFIED until
the pilots).**

| Task | What | GPU-h |
|---|---|---|
| HG-I.0 | B12x matrix (2v1: 6 candidates, the 3 `_z` scripts and the 3 admitted parents, × 4 cells × 2 phases (held 12, hold 1) = 48 cell plays at about 10.4 s; 4v3: 3 × 6 × 2 = 36 at about 33.4 s) | about 0.5 |
| HG-I.P-I | I pilot per arm: DAgger at [128, 128], a [256, 256] fit, the pilot read (teacher and two copies) | about 0.7 |
| HG-I.P-F | F pilot per arm: σ check (up to 4 σ), 60 W updates, one actor update for λ0 (C about 0.1, S and M about 0.4 each); naive and pull-only arms at 4v3 S (about 0.55) | about 1.45 |
| HG-I.1 | I jobs: C 0.1, S 0.25, M 0.25 per seed; run 0 seeds 0.6, main seeds 1.8 (follow-up seeds, S and M only, up to 0.5 more) | about 2.4 (up to 2.9) |
| HG-I.2 | F run 0: C 0.4, S 1.5, M 1.5 (follow-ups, S and M only, up to 3.0 more) | about 3.4 (up to 6.4) |
| HG-I.3 | F main: C 3 × 0.4, S 3 × 1.1, M 3 × 1.1 (the `zero` twin cells add about 2 min a 4v3 job, inside the rounding) | about 7.8 |
| HG-I.4 | noise brackets | about 0.3 |
| HG-I.5 | tier 2 cross-check | about 0.5 |
| HG-I.6 | 3-D clips of the results with real-time MP4s (about 18 games, two cameras, holds drawn at every tick) | about 0.5-1.0 (UNVERIFIED: real-time renders of 120 s games not timed yet) |
| HG-I.7 | re-render of the 3-D clips of 2 Dec at real time (12 games, Isaac, stride 1, RTX 5090) | about 0.1-0.2 (UNVERIFIED) |
| | **Total** | **about 17.7-18.3 GPU-h; about 21.2-21.8 with every follow-up seed (I + F, S and M)** |

Fewer if an arm stops (§5), and much fewer if gate I stops every arm at step 4 of the order. No owner limit (R71);
per-job caps by the lead from the pilots, "lead's cap, no owner limit (R71)" (the one value without a rule, §9).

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
| Errors near 0.05 per axis and a steady lean of 0.005-0.02 changed many games (T94; LS1_REDESIGN §0) | gate I on game counts, not on the error; the slow finish (`lr_at` to 1e-5) LS1-R used; the observation scaler frozen in F |
| guard_field's copy error was twice the limit (0.097-0.099) with a [256, 256, 256] network and the skill code as an input, noiseless; switching moves were hardest (T94) | guard_field_z is M's expected teacher in five 4v3 cells (closed-loop best there, MEASURED; held 12 UNVERIFIED until B12x), with switches (the nearest Strike drone changes; a mark moves when a drone is lost), and here the input has no opponent identity: M may fail gate I where S passes; both arms are read alone; the I pilot tries [256, 256] |
| LS1-R passed only after per-skill networks and new input features (LS1-R record "DISTILLED") | not available here (the actor is the learner's, v0.1 input); the fix round may enlarge the network, not add inputs (R47's rule) |
| LS1.2 ran with an unrecorded working-tree diff (T94 "Commit") | every job launches on a clean tree (empty diff in `code.json`), as run 0 did |

## 8. Risks and the decision table
**Risks (each with the check that exposes it).**

| Risk | Check |
|---|---|
| The 4v3 teachers are far below "defended" at 0.6 s (S worst 122, where the 0.6 s rate costs nothing: closed loop 128; M's sacrifice cell at most 510 even with the whole rate cost won back): "defended" is unlikely; KEEP-ONLY or "helped, not 'defended'" are the likely results | "helped" and the per-cell line (TRAIN_HG_SPEC §12) show how far it got; the decision table reads both as outcomes; the owner is told this before the runs (plain summary 5) |
| M's labels conflict where the copy cannot tell Strike scripts apart (memoryless input); a mixed-up copy flies guard_field_z, which holds 0 against strike_sacrifice | M's gate I per cell; INFO: copy error by cell and by game time |
| Copy too coarse for level blocking under noise (LS1's lesson) | gate I; I-oracle, I-zero and I-load show the read and the load can tell good from bad copies; the I pilot's size rule |
| The fresh critic wrecks the copy in the first updates | phase W (≥ 13 updates, so it has seen holds), the ramp, separate parameter groups; F run 0's first read (update 10) checks FORGOT; the naive pilot arm shows whether the guards are needed |
| Exploration noise σ_F removes the holds in training | the σ rule (§4) with its fallback and stop; σ frozen; INFO: training holds per update in `train_log.jsonl` |
| A small σ_F and the ratio clip leave the mean near the copy (KEEP-ONLY) | the KEEP-ONLY word and the decision table; a longer discount or budget is the named next lever |
| The teacher pull lifts the copy to its teacher by imitation and looks like RL | PASS and "helped" against `B` = max(copy, teacher); the pull-only pilot arm |
| The teacher pull holds the learner at the teacher | it fades to 0 at update 44; reads at 88, 132 and 176 run with no pull |
| Forgetting after the pull fades | FORGOT is checked at every read, not only the first |
| The scaler drifts the copy's inputs | the observation scaler frozen in F; F-W checks its state |
| 2v1 control false fail | (iv) deciding at 515: about 0.027 a seed and 0.002 a size for a perfect copy (§5) |
| Selection over two 4v3 arms and the best seed for tier 2 | stated (§5; TRAIN_HG_SPEC §13 winner's curse, the three seeds' `W` side by side) |
| Repeated reads of F run 0 on one start set | stated with its bound (at most about 0.007 false PASS over five reads, §5); the gate I second read on fresh starts (§3) |
| Tier 1 lean (the 0.148 s lumped delay) | tier 2 before any reader page and before a gain is reported (§6) |
| Real-time 3-D MP4s grow the repository (about 36 real-time MP4s of the results plus 24 re-rendered; about 7 MB for a 120 s hold per camera, less for a reach) | committed to git (lead's decision, 2 Dec 2026); each file capped at 45 MB by the code, no file past the cap; the first re-render's sizes stated in its record |

**Decision table (pre-registered; what each outcome means).** Rows on an arm read that arm's word (§5); S and M are
read one at a time, and an arm that stops leaves the other arm going on.

| Outcome | Reading | Next (whose call) |
|---|---|---|
| Gate I FAIL final in C (2v1, run 0 seed) | the learner's actor cannot copy the 2v1 script at 0.6 s with this input | stop; owner: a bigger change (new inputs, a faster decision rate) or option 2 of R73 (accept the scripts) |
| Gate I PASS in C, FAIL final in S and in M | the 4v3 scripts do not copy into this actor | 4v3 stops; owner as above |
| Gate I FAIL final in one of S and M, PASS in the other | that arm's teacher(s) do not copy (for M, likely the label conflict, §2) | the failed arm stops; the other goes on alone and answers the 4v3 question; the record names the stopped arm and its cells (lead) |
| The M rule gives the S teacher in every cell | M is S | M does not run; the S rows apply; the record says so (code) |
| σ_F rule finds no σ for an arm (even 0.02 drops a cell beyond `TOL`) | the copy holds only with mean actions; RL from it would see no holds again | that arm stops before F; owner (as the first row) |
| C arm word FORGOT | fine-tuning destroys the copy where the scripts hold the zone, despite W, ramp, frozen scaler and σ, and pull | every F stops; two reviewers; cause before fix (σ_F, `U_W`, λ0, one at a time; lead, announced) |
| S or M arm word FORGOT | fine-tuning destroys that arm's copy | that arm stops, the other goes on; two reviewers; cause before fix as above |
| S or M seed 0 PARTIAL or KEEP-ONLY | arm INCONCLUSIVE | the follow-up seed 9 launches at once (pre-registered); the rows below read its word |
| S or M arm word KEEP-ONLY | the copy keeps the held-12 teacher's level; RL adds nothing at this budget for that arm | two reviewers; that arm's main runs do not launch. When no 4v3 arm goes on: the scripts (closed loop, 20 Hz) remain the 4v3 answer; owner: stop (A), a longer discount (C of decision 6) from the copy, a longer budget, or a faster decision rate |
| S or M arm word PARTIAL | a gain shown at run 0, short of the PASS band | that arm's main runs launch; the main gates and "helped" read it (lead) |
| S or M follow-up seed "copy failed" | the copy recipe does not repeat at a second seed | that arm stops; two reviewers; owner as the KEEP-ONLY row |
| C arm word PASS, PARTIAL or KEEP-ONLY | the copy is kept at 2v1 (C asks "no drop") | the C main runs launch; the word is INFO (lead) |
| Arm PASS or PARTIAL, then T-4v3 FAIL "learned, not 'defended'", helped | RL improves on the copy and its teacher, short of "defended" | **tier 2 first**; then owner: report the gain; a weighted pool or more updates as a later arm |
| Arm PASS or PARTIAL, then T-4v3 FAIL, "no change shown" | the run 0 gain did not hold at 3 seeds on the scoring starts | report the stop (no gain claimed, so no tier 2 needed); owner |
| "Hurt" at an arm (main seeds) | the fine-tune lowered the weakest cell below the copy's at ≥ 2 of 3 seeds, though run 0 showed no FORGOT | two reviewers; owner; cause before any further F run of that arm |
| A main seed "copy failed" | the copy did not repeat at that seed | counted as a failing seed; if it decides the size verdict, the record says the copy, not F, decided it (lead) |
| T-4v3 PASS (S or M), C-2v1 PASS | a fine-tuned copy holds the zone at the "defended" line at 4v3 in the training simulator, tier 1 | **tier 2 first**, then the reader page (two reviewers) |
| T-4v3 PASS, C-2v1 FAIL | the control failed: the 4v3 result is not read as a method result | owner, with the per-seed reasons (drop below 515; the 0.002 false-fail rate beside it) |
| T-4v3 FAIL, C-2v1 FAIL | the control failed too: the 4v3 FAIL is not read as a method result either (a pipeline fault is not ruled out) | owner, with both sizes' per-seed reasons; cause before any new run |
| Tier 2 ≥ 0.10 below tier 1, or the word lost (§6) | "tier 1 only" | owner before any page |

## 9. OPEN list
| Name | Status | Value or source |
|---|---|---|
| Teachers (C, S, M) | OPEN, code | from the B12x matrix by §2's rule |
| I epochs, hidden sizes | rule fixed (§3), filled per arm from HG-I.P-I by code | E ∈ {10, 20, 40}; [128, 128] or [256, 256] |
| I data sizes | PROPOSED | 8,192 games × 2,400 ticks, 4 rounds, 5 % validation, copy games half sampled at σ = 0.10 |
| σ_F, `U_W`, λ0 | rules fixed (§4), filled per arm from HG-I.P-F by code | before any F run |
| `GAME_STEPS` | PROPOSED | 176 actor updates after W, ramp inside |
| Caps per job | DECIDED (lead, 2 Dec 2026): from the pilots' measured rates by the R71 rule, "lead's cap, no owner limit (R71)"; the one value without a formula | filled at each launch |
| C-2v1 deciding gate (iv) at 515, (iii) printed only; C's gate I worst cell ≥ 515 | DECIDED (lead, 2 Dec 2026) | §5, §3 |
| Real-time MP4s in git | DECIDED (lead, 2 Dec 2026): committed; the code caps each file at `[realtime] max_mb` 45; the size is measured on the first re-render (HG-I.7) and stated in its record | §6 |
| Video end hold | DECIDED (lead, 2 Dec 2026): the last frame held `end_hold_s` 2.0 s after the game, said in the caption (B-V1 as merged, `e43c8dfe`) | §6 |
| Two 4v3 arms (S and M) | DECIDED (lead, 2 Dec 2026, R71), owner to review | §2 |
| Win-only in F, the fading teacher pull (U_λ = 44), critic-only W, frozen σ and scaler | DECIDED (lead, 2 Dec 2026, R71), owner to review | §4 |
| PARTIAL (a new seed word: run 0 gain shown, short of PASS) launches the arm's main runs; C without a follow-up seed (its only stopping word is FORGOT) | PROPOSED in review round 2; the lead confirms at the freeze | §5 |
| Tier 2: what the copy and the F team observe there | OPEN: B9's sub-spec (not written) | §6, TRAIN_HG_SPEC §13 |
| Which 2 Dec 3-D clips R73 (b) means by "the four" | OPEN, lead: this spec re-renders all 12 games of the two committed clip records | §6 |
| `hg-imit` takes `development` (B-V1, `e43c8dfe`) | OPEN, lead: before HG-I.7 and before the build | §7 |
| 25 GPU-h notice line | lead's call under R71 | §5 rule 9 |

## Review round 1 (2 Dec 2026)
Sources: the advisor's read (an Opus agent briefed with the full context; the built-in advisor tool was not used;
verdict GO WITH CHANGES) and one Sonnet review (numbers and sources, then completeness). Each point was checked against
the files before it was applied or answered. "A" = advisor change or answer number, "R" = reviewer finding number.

| # | Finding | Answer | Where |
|---|---|---|---|
| A-Q1, A2 | Training games all start at tick 0 together; no hold can end before update 7; "holds from update 0" is wrong and the `U_W` floor of 5 can end W before any +1 | Applied. Checked: `DecisionEnv.step` restarts only ended games, no stagger (`exploit_train.py:70-150`); 2,400 / 384 = 6.25. Floor 13, cap 40, explained variance INFO | §1, §4 phase W, plain summary 1 |
| A-Q2 | "Defended" at 4v3 is unlikely; KEEP-ONLY is a real risk; tell the owner plainly | Applied | plain summary 5, §4 σ_F, §8 risks |
| A1, A-Q3 | M's teachers are MEASURED in closed loop (L2.9 lines 166-168, 296), not UNVERIFIED; guard_field_z holds 0 v sacrifice | Applied, with the split the reviewer's R2 asks for: closed-loop per-cell bests MEASURED (checked: the L2.9 4v3 table lists all nine scripts), held-12 values UNVERIFIED until B12x except the three measured lines | §2 |
| A3 | σ_F rule needs a fallback | Applied: 0.02, then stop "the copy holds only with mean actions" | §4, §5 rule 7, §8 |
| A4 | Freeze the log-std (all axes) and the observation scaler during F | Applied. Checked: recipe freezes yaw only (`route1_4v3_gates.toml:96`, `exploit_train.py:229-232`); `MaskedIPPO._mask_inputs` updates the scaler in epoch 0 (`masked_ippo.py:113-116`); 16,384 × 32 = 0.52 M rows an update | §4 |
| A5 | skrl uses one Adam and one gradient clip over policy and value; λ0 from one gradient reading is noisy | Applied. Checked: `ippo.py:139-147`, `:484-487`; `masked_ippo.py:185-204` the same. Two parameter groups, policy loss out of W's backward, λ0 the median over 8 minibatches and the slots | §4 optimizer, λ0 |
| A6, R1 | KEEP-ONLY at the half read coincides with the pull reaching 0 | Applied the advisor's first option: the pull fades by update 44 (U_λ = 44); KEEP-ONLY stays at read 88, 44 free updates later | §4 pull, §5 |
| A7 | Compare F with the teacher, not only the copy (gate I lets the copy sit 50-68 below; the pull could close that by imitation) | Applied: `B` = max(`W_I`, `W_T`) for PASS, KEEP-ONLY and "helped"; teacher held 12 in every F run 0 read; FORGOT stays against the copy | §5, §4 budget |
| A8, R6 | C-2v1: (iii) at 531 binds against a teacher at 545 since D1; (ii) vacuous; C PASS shows nothing about F | Applied: (iv) binding for C, (iii) printed, as TRAIN_HG_SPEC §10 states its intent ("the binding gate is … (iv) at 2v1"); C's gate I adds worst cell ≥ 515; "C tests no drop only" stated; at 4v3 a code check that 531 is above the teacher + `TOL`, else "helped" required. Rates recomputed (binomial): 0.027 a seed, 0.002 a size. Lead to confirm (§9) | §3 gate I, §5, §8 |
| A9 | Run gate I of record before building F; add naive and pull-only pilot arms | Applied: order step 4 before step 5; two INFO arms at 4v3 S | §7 order, extra arms |
| A10 | DAgger copy games with sampled actions | Applied: half the copy-flown games at σ = 0.10 | §2 data, §3 |
| A11 | Choose the network size in the pilot, not in the fix round | Applied, with a rule computed by code ([128, 128] unless it fails the pilot gate I read) | §3 |
| A12, R11 | R73 (b) also re-renders the four 3-D clips of 2 Dec; define "one frame per tick" against the trailing hold and the size cap | Applied. Checked further than both: the picks path draws holds every 4th tick at 0.5x per drawn tick (`ste_clips3d_picks.py:23-26`, `configs/ste_video.toml:49-53`), so the re-render is an Isaac job, not a re-encode (HG-I.7). Rejected in part: the MP4 size path never drops frames or changes the rate; it raises the crf only (`bench/overlay.py:225-246`, `ste_l5_clips3d.py:495`); the test still asserts both. MP4 count stated | §6 videos, §7 B-V1, HG-I.7 |
| A-Q7 | I-oracle checks the read, not the copy pipeline; S's copy may sit at 72 v 122; F has no positive control | Applied: control I-load; the band's allowance stated; "no positive control for F" stated | §3, §5, §6 |
| A-Q4, A-Q6 | 0.6 s cannot copy the 20 Hz script; gate arithmetic and seed block verified | No change needed beyond stating the B12 costs in §2 labels | §2 |
| R2 | "guard_field_z in 5 cells" and the 4v3 bests are UNVERIFIED | Rejected in part: the closed-loop 4v3 bests of all nine scripts are MEASURED (L2.9 record 4v3 table, lines 158-168); the spec's old line saying they were UNVERIFIED was wrong and is fixed. Accepted for held 12: the M and S "Expected" columns now say which held-12 values are MEASURED and which wait for B12x | §2, §7 LS1 table |
| R3 | "15.4 M" is not in the record; cite the CSV, give the all-jobs total | Applied. Checked: the CSV sums to 5.41 + 6.44 + 3.51 = 15.4 M for R0a-R0c and 56,878,850 over 11 jobs, reaches = games ended in every row | plain summary 1, §1, §4 reward |
| R4 | FILL rules not fixed: I epochs, `U_W` trivially ≤ 40, λ0 undefined, caps, σ_F pilot starts | Applied: epoch rule (validation RMSE within 5 % of 40 epochs, stop 40); `U_W` on a 60-update curve with floor 13, cap 40 and a "not flat" flag; λ0 formula and aggregation; caps listed as the one exception; pilot seeds mapped | §3, §4, §5 seeds, §9 |
| R5 | F-W bit-identical actor does not pin the function while the scaler updates | Applied: scaler frozen in F; F-W checks scaler state and mean actions; test named | §4, §6 |
| R7 | No null control for "helped" / FORGOT; no positive control for F | Applied as INFO, not as a control: the copy twin in the main batch (a chance exclusion would make a stopping control fail too often; the rate is 5 %, two-sided, corrected in round 2, R2-RT1); no F positive control stated as accepted | §5 |
| R8 | Rules 3-5 need two reviewers | Applied: new rule 6; decision table rows | §5, §8 |
| R9 | GPU-hours do not sum; follow-ups need their own I jobs; W costed at 30 | Applied: restated at W = 40, ramp inside 176, F run 0 reads with three players, follow-up I jobs counted; pilots grew with the new arms | §4 budget, §7 table |
| R10 | No Strike-side seed block for the gate format | Applied: 1717as, in the seed test | §5 seeds |
| R12 | Second read after the fix round reuses 171501; S's copy at 72 passes; no held-out validation rows | Applied: the repeated look stated; F compares against `B`; 5 % validation games | §2, §3 |
| R13 | M lacks a tie rule; is the parent-inclusion set used by S, C and M? | Applied: one candidate set and order for every arm; M ties by candidate order; S ties by `_maximin` (`sweep.py:918`). The rule admits three 2v1 parents (within 50 v strike_flank), none at 4v3 | §2 |
| R14 | Build-list tests missing for FILL rules, stored teacher labels, the pull, K1-h / K1-r / I-zero, and the frozen HG files | Applied: tests named per step; the HG gate files' sha256 and resolved config pinned | §6 table, §7 |
| R15 | "attacker" and "defend / defended" are on the STANDARDS §2 avoid list | Applied: "Strike script" / "Strike drone"; "defended" kept only as the quoted gate name, "hold the zone" in prose | throughout |
| R16 | Line nits (`distil.py:916` is `fit`; `pool.py:57` gives the index, the label lookup is new) | Applied | §3, §2 table |

## Review round 2 (2 Dec 2026)
Sources: two Sonnet reviewers on v2 (R22 "scaled": a decision-changing spec gets two; lead's decision 3): reviewer 1
numbers and sources ("R1-"), reviewer 2 completeness ("R2-"), both read-only, no GPU, no built-in advisor tool. Each
finding was checked against the files before it was applied or rejected. Written in first, the lead's decisions of
2 Dec 2026 ("L"):

| # | Lead's decision | Where |
|---|---|---|
| L1 | C-2v1 deciding gate = (iv) no drop below 515 (the held-12 line); (iii) printed only; C's gate I also needs worst cell ≥ 515 | §3, §5, §9 |
| L2 | Real-time MP4s committed to git; size measured on the first re-render; the code caps each file at `max_mb` | §6, §8 risks, §9 |
| L3 | This is review round 2, two reviewers | status, this section |
| L4 | Per-job GPU-h caps from the pilots by the R71 rule (lead's cap, no owner limit) | §9 |
| L5 | Confirmed: the pull fades by update 44 (U_λ 44); log-std and observation scaler frozen in F; both 4v3 arms S and M | §4, §9 |
| L6 | Video: the merged tool (`e43c8dfe`, `configs/ste_video.toml [realtime]`) holds the last frame 2 s after the game (`end_hold_s` 2.0, in the caption); "no trailing hold frames" changed to match; B-V1 built and merged, marked done | §6, §7 |

| # | Finding | Answer | Where |
|---|---|---|---|
| R1-1 | "about 150-270 holds an update" is not derivable; per cycle about 330 in strike_straight, about 6,400 over the pool, in bursts | Applied. Checked: 16,384 / 6 × 0.122 = 333; × 2.359 = 6,442; the first cycle's holds all end in update 7 (`exploit_train.py:70-150`, no stagger). The range is dropped; per cycle, bursts and averages (about 53 and 1,000 an update) stated | §1, plain summary 1 |
| R1-2 | HG-I.0's 2v1 count is 48 cell plays (6 candidates × 4 × 2), not 24; about 0.5 GPU-h | Applied. Checked: §2 admits 3 parents at 2v1, so 6 candidates; 48 × 10.4 s + 36 × 33.4 s ≈ 0.47 h. Totals recomputed with the other round 2 changes: 17.7-18.3; 21.2-21.8 with follow-ups (the C follow-up removed, R2-2) | §7 GPU-h, plain summary 6 |
| R1-3 | `core/observations.py:16-18` and `:17` are off | Applied. Checked: `SLOT = 7` is line 18, `OBS_DIM = 71` line 19 | §1, §2 |
| R1-4 | The 1704xx seed test is a precedent only | No change needed; the new seed test is now a named B-G1 item (R2-B) | §5, §7 |
| R1-nit | "best 122" is the best measured | Applied: "best measured 122" | plain summary 4 |
| R2-1 | The likeliest outcome (gain short of `TOL`) had no word; KEEP-ONLY meant two things | Applied: new seed word PARTIAL (final read, no PASS or FORGOT, Newcombe lower bound of `W_F` − `B` above 0); KEEP-ONLY = "no gain shown" in both places; PARTIAL launches the main runs (rule 5; PROPOSED, the lead confirms at the freeze, §9); decision-table row. The half read's point-estimate limit stated (a true gain under about 15 games at S can stop there) rather than changed | §5, §8, §9 |
| R2-2 | Seed words and arm words mixed; follow-up after FORGOT; reviewer order; C INCONCLUSIVE; the naive pilot arm | Applied. Seed words and arm words defined apart. S / M: seed 0 FORGOT is the arm word and final (VALIDATION_QC §0 rule 5: a FAIL is final), no follow-up; PARTIAL or KEEP-ONLY → INCONCLUSIVE → seed 9 launches at once and its word is the arm's. Two reviewers read the arm word; a fix only after them. C: no INCONCLUSIVE and no follow-up (C asks only "is the copy kept"; FORGOT stops all F, any other word launches the C main runs), which also saves about 0.5 GPU-h. A naive arm that does not drop changes no rule | §5, §7 GPU-h |
| R2-3 | Gate I defined only for the run 0 seeds | Applied: gate I per seed; the fix round at s = 0 only; seeds 1-3 and 9 reuse the frozen I file, no fix round; a failing copy is "copy failed" (counted in the 2 of 3 at a main seed; the arm stops at seed 9); a fix-round change is a new I file version with a new sha256 | §3, §5 rule 2, §8 |
| R2-4 | Gate files per size, FILL values per arm | Applied: one I file and one F file per arm (`imit_` / `finetune_{c2v1,s4v3,m4v3}_gates.toml`), each its own sha256 | §5, §7 B-G1, B-G2 |
| R2-5 | R70: pilots, the matrix job, data collection and video jobs not covered | Applied. Checked: `noise_rule.scan_gate_files` scans every `*gates*.toml` under `configs/` (`GATE_GLOB`), so new files are scanned with no new code. Every job class now names the gate file it reads (the matrix job the frozen `route1_<size>_gates.toml`, as B12; pilots and collection the arm's files); clip and re-render jobs play no game | §5, §6 |
| R2-6 | I-zero's per-cell known answer is not known | Applied: known answer = gate I FAIL overall; per cell only at 2v1 v strike_high (K6's ≤ 50 against 637 − 65 = 572); other cells INFO | §6, §7 B-I2 |
| R2-7 | 515 is hard-wired to guard_mirror_z; the 4v3 zero twin is missing | Rejected in part: the line is computed by code (`exploit.hg_no_drop_line`, `ste/exploit.py:1593`) from the pinned `held12_2v1.json` for `BEST_2V1`, so it means "no drop below the best 2v1 script at 0.6 s" whichever candidate B12x makes the C teacher; it stays at 515 (L1). Added: if the C teacher is another script or its B12x worst cell is below 545, the false-fail rate is restated before the C I file is frozen (INFO). Applied: K6 was wrongly "2v1 jobs"; it runs in every job (TRAIN_HG_SPEC §11), and the main batch carries the `zero` script in every gated cell at both sizes, the zero twin of (ii) | §5, §6, §7 B-F2 |
| R2-8 | No known-answer control for the re-render; trajectories committed or not; no MP4 size fallback | Applied. Checked: the pick files are committed (`records/evidence/2026-12-02_ste_{l210/read,l29/clips2d_extra}/pick3d.json`), the trajectories are in `runs/` on the RTX 5090 only, so HG-I.7 runs there. New control V-rerender (outcome, end tick, result and frame counts against the committed `clips3d_picks.json`) and build step B-V2. The picks tool already refuses an outcome mismatch (`ste_clips3d_picks.py:137-138`, `e43c8dfe`) and `encode_realtime` refuses a wrong frame count. Size rule from the merged code: crf 23 +4 to 51 under 45 MB, else no file and a `realtime_error`; never a dropped frame or a rate change (L2) | §6, §7 |
| R2-9 | Videos for pilots and the matrix job; "final and best" for F; a record per job | Applied: pilot clips named; HG-I.0 is scripts-only (no clips, said in its record); final and best defined; a record and ledger row for every GPU job, stopped and ABORTED included | §6, §7 |
| R2-10 | Tier 2 before a page: B9's sub-spec unwritten; "word lost" undefined for non-PASS; point estimates; owner rows | Applied: "tier 2 first" on the gain and PASS rows and before a gain is reported to the owner (a stop is reported at once); "the word" defined per result, a copy-only result read by gate I's cell rule, a FAIL by the 0.10 test only; point estimates stated as TRAIN_HG_SPEC §13; B9's sub-spec listed OPEN | §6, §8, §9 |
| R2-11 | Decision-table gaps; rows 4-5 ambiguous | Applied: rows per arm (S, M read one at a time; an arm that stops leaves the other going on); new rows for one 4v3 arm failing gate I, M = S, seed 0 INCONCLUSIVE, PARTIAL, a follow-up "copy failed", C's non-FORGOT words, "hurt", a main seed "copy failed", T-4v3 FAIL with C FAIL | §8 |
| R2-12 | Repeated looks in F run 0; 3 SD here against 3.5 SD in TRAIN_HG §11 | Applied: the five reads' false-PASS bound stated (at most about 0.0013 a read, about 0.007 over five, union bound) and to be stated in the record; why gate I keeps 3 SD (a gate with a fix round, where a wider band admits worse copies: 68 → 79 against strike_flank) while §11's job-stopping controls use 3.5 SD | §3, §5 |
| R2-13 | σ_F rule tests the worst cell only; set on the pilot copy | Applied: every cell at gate I's rule; the limit stated, with a per-seed INFO flag from W's training holds (no extra games) | §4, §7 B-F2 |
| R2-B | Build-list tests without an item (seed and start disjointness, pilot modes, driver stop rules and exit codes, follow-up order, a refused gate file on a mismatched sha, 2-D clip pairing, K1-r / K1-h before training, the "(iii) shows a gain" boundary) | Applied: each named in B-G1, B-I2, B-F2 or B-V (F part); the boundary test at teacher worst + `TOL` = 530 and 531 | §7 |
| R2-RT1 | Round 1 R7: a two-sided 95 % interval excludes 0 about 5 % of the time, not 2.5 % | Applied: §5 reads 5 % (2.5 % each side); the round 1 row notes the correction | §5, round 1 R7 |
| R2-RT2 | Round 1 A8 rests on the lead's confirmation, still OPEN | Closed by L1: decided by the lead, 2 Dec 2026; §5 says it changes TRAIN_HG_SPEC §10's C row for this spec's files only | §5, §9 |
| R2-RT3 | Round 1 R12: re-reading gate I on 171501 after a diagnosis on those games biases it toward passing | Applied: the second read plays fresh starts 171606 (taken from the spare block, pre-registered); the seed test pins it | §3, §5 seeds |
