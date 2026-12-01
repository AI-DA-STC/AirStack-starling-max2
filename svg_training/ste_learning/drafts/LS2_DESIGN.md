INTERNAL · design note for LS2 (route 3: the skills fine-tuned by the game reward, the heads trained again in turns), brought to the owner before any build or run (R67): what trains, the tie to the scripts, the learner and its build, the pass marks, the jobs and GPU-hours, and the owner's decisions · links: [LEARNED_SKILLS_ROUTE.md](../LEARNED_SKILLS_ROUTE.md), [LS_EXECUTION_WORKFLOW.md](LS_EXECUTION_WORKFLOW.md) §7, [LEARNED_SKILLS_BRIDGE_PLAN.md](LEARNED_SKILLS_BRIDGE_PLAN.md) (LS2 section), [LS14_1P15_PLAN.md](LS14_1P15_PLAN.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R37–R67

# LS2 design note: fine-tune the skills, heads in turns (1.15 m tag)

**Status: DRAFT, lead's, 1 Dec 2026.** Written by the architect (Opus 5.5, read-only role; no advisor, owner rule on this
account); not yet reviewed. Training simulator, tier 1 (fast engine, Starling layer on). Nothing here is built, run or
flown. Labels: FIXED (a ruling), MEASURED (a record, a run file or a named probe), PROPOSED (the lead's, with a reason),
OPEN (the owner's), UNVERIFIED. Run folders (`runs/…`) are on the RTX 5090 only, not in git. Paths below are from
`svg_training/`; `ste/` means `source/svg_training/ste/`.

## In plain words

- Each drone flies small learned "skills" (copies of the hand-written scripts) and a learned "head" picks which skill
  to fly. So far only the heads learned; the skills were frozen copies. LS2 lets the skills learn too.
- Why now: in LS1.4 the heads could not do better than the best fixed choice of scripts, because the scripts themselves
  are the limit. Against the field Guard script, every fixed choice of Strike scripts reaches the zone in 355 to 371
  games of 1,000; the trained Strike teams reached 365 or 366.
- How: turns. The heads stay fixed while the skills practise, then the skills stay fixed while the heads practise, four
  times. A "tie" pulls each skill back towards its script; the tie is loosened a little each round.
- Pass mark (proposed): the team must beat the best fixed choice of scripts against each opponent, and every skill
  must still be close to its own script and clearly closer to it than to any other.
- Cost (estimate): about 6 GPU-hours of runs, a cap of 9 asked; about 3 to 5 days to build a new skill learner.
- Seven decisions for the owner are in section 7. Self-play follows LS2 (R67).

## 1. What LS2 trains, and why now

**Plainly.** LS1 copied the 11 scripts into 11 small networks (DISTILLED both teams, T102). LS1.4 trained the heads
on these copies and matched the heads trained on the scripts (NO DROP, T112). LS2 changes the copies themselves by the
game's reward, so a skill can fly a movement no script contains, while staying recognisable.

**Why the skills are today's ceiling (MEASURED).**

| Evidence | Value | Source |
|---|---|---|
| Strike: every constant choice of Strike scripts against `guard_field` | best 371/1,000 (`free:low+low+straight`), `strike_straight` ×3 355 | `runs/2026-11-28_ste_l3_run0_ceiling_1p15_field/results.md`; `status/LOG.md:14247` |
| Strike: the same against `guard_mark_edge`, `guard_mirror`, `guard_parked_ring` | best 643, 638, 966; straight ×3 578, 575, 873 | the three sibling folders; `LOG.md:14247` |
| Strike runs of record, both arms, both pairs | 365–366 v `guard_field`, untrained 355; driver word "did not learn" | LS1.4 record `:58-61` |
| Guard runs of record | 662–679 v `strike_straight`, best script 645; "real (intervals disjoint)" False | LS1.4 record `:54-57`, `:63` |
| Guard heads | curve flat at 161/256 for updates 10 to 70 in all four runs | LS1.4 record `:94-103` |
| Codes the heads use (route 3, pair s1, final batch) | Strike: straight 0.28–0.34, low 0.61–0.65, high 0.02–0.07; Guard: field 0.74–0.82, mark the edge 0.18–0.26 | `records/evidence/2026-12-01_ste_ls14_heads_1p15/read.json` `info.choice_shares` |

The heads already sit near the best constant choice; the menu of scripts leaves 16 games of room against `guard_field`.
A switching policy could in principle beat every constant choice, but two seeds per arm did not find one. The route page
expected this: "a new strategy is not expected before LS2" (`LEARNED_SKILLS_ROUTE.md:121`; R40,
`DISCUSSION:755`).

**What changes in the network (PROPOSED unless marked).** The skill network is SkillNet v2: one MLP per skill held as
stacked weights (`ste/skill_net.py:78-93`, `:204-214`), a fixed normaliser (`:197-201`), per-skill features and input
mask, an output mask that zeroes channels exactly (`:266-268`), the alive flag (`:269`).

| Part | In LS2 | Why |
|---|---|---|
| Hidden and output layers of a code's own MLP | **train**, only from rows where that code flies; a code with no rows in an update ends it bit-identical | per-skill stacks share no trunk, so one code cannot bleed into another |
| Normaliser (`in_mean`, `in_std`, `feat_*`), features, input mask | frozen | the tie at full strength must give back LS1's network exactly |
| Output mask (channel set) | frozen (OPEN, decision 5) | keeps exact zeros: `guard_parked_centre` has no active channel and cannot change; only `strike_high` and `strike_low` can change height (probe below) |
| R3 inputs of sacrifice and converge | used as inputs; their thresholds may move (R53, `DISCUSSION:768`) | — |
| New: a noise scale per code and active channel; a critic | train | the skill learner's exploration and value estimate |
| Heads (`TwoLevelPolicy`, value nets, scalers) | frozen in the skills turn, trained in the heads turn | turns (R67 scope, `DISCUSSION:782`) |

The exported graph keeps its shape (`obs [B,71]`, `slot`, `z` in, `command [B,4]` out): only the weights and the
sha256 in `interface.toml` change. Loading today makes the network evaluation-only (`skill_net.py:447`) and flies it
under `no_grad` (`:290-291`, `:303-304`); the fit already trains it unclipped (`ste/distil.py:970`).

**Turns, not joint (PROPOSED).** Four rounds; each a skills turn then a heads turn, starting from the LS1.4 route 3
runs' final heads (pair s1 for seed 1, pair s2 for seed 2) and the LS1 networks. The heads turn is today's
`TwoLevelIPPO` unchanged (`ste/two_level.py:111-120`, pinned to skrl 2.1.0) on a `NetTwoLevelDispatch` whose network is
the in-memory fine-tuned one, flown by its mean. Joint training needs one log-probability over a 0.6 s choice and 12
tick commands; it is a later option, not this note.

## 2. The tie to the scripts

**Form (PROPOSED).** In the skills turn, a squared-error term on the rows where code k flies (its own states, from the
rollout itself): `w_k · mean_rows Σ_active (μ_k(obs, slot) − script_k(obs))² / n_active`. With a Gaussian policy of
fixed width σ this is the KL to a Gaussian centred on the script, divided by 2σ². The anchor is the **script**, not the
LS1 network: recognisability is measured against the scripts; the dispatch already builds every script
(`ste/skills.py:360`, `:192`, `:203-205`); the LS1 network sits 0.000 to 0.021 from them, so the tie starts near zero.

**Schedule, "weakened step by step" (PROPOSED).** The tie is set as an allowed distance, not a raw weight: round r has a
target RMSE ρ_r = ρ × (0.2, 0.4, 0.6, 0.6), ρ the recognisability limit (OPEN, decision 4). After each skills update,
per code: if the measured RMSE on its own rows exceeds 1.5 ρ_r, w_k doubles; under ρ_r / 1.5, it halves; clamped to
bounds set in the pilot (the adaptive KL penalty of PPO's paper, Schulman et al. 2017). The last step stays at 0.6 ρ so
that the rule's ×1.5 overshoot (0.9 ρ) stays under the gate. The tie never reaches zero.

**What keeps a code recognisable.** The tie; the frozen output mask; separate per-skill stacks; the frozen normaliser;
untouched unflown codes. **Measured** per update (own-row RMSE per code, logged), per turn (on a fixed probe set) and at
the end by gate G2 (section 4).

**How far apart the scripts are (MEASURED, scratch CPU probe by the architect, 1 Dec 2026, not of record; 512 games ×
600 ticks a team, scripts flying, opponent pool, `distil.collect` with `distil_gates_1p15.toml`'s data mix; about 0.81
M rows a team).** RMSE over a code's active channels, on the states where that code flies:

| Code | Active | LS1 net to own script | Nearest other script, distance |
|---|---|---|---|
| guard_parked_centre | none | 0 (exact) | — |
| guard_parked_ring | xy | 0.0066 | parked_centre 0.284 |
| guard_mark_edge | xy | 0.0015 | mirror 0.314 |
| guard_mirror | xy | 0.0060 | mark_edge 0.375 |
| guard_field | xy | 0.0093 | parked_centre 0.706 |
| strike_straight / flank | xy | <0.0001 / 0.0214 | flank 0.544 / straight 0.533 |
| strike_high / low | xy, vz | 0.0005 / 0.0007 | straight 0.505 / straight 0.537 |
| strike_sacrifice / converge | xy | 0.0150 / 0.0154 | straight 0.630 / high 0.577 |

So there is room: the closest pair of codes is 0.28 apart, the copies 0.02 or less from their scripts. For scale, the
LS1 calibration's smallest switch moves that changed games past the limit had RMSE 0.102 (flank 0.9 m) and 0.117 (field
1.5 m), at 1.6 m (T91, `DISCUSSION:763`).

## 3. The learner

**What exists (MEASURED, read in the code).** `DecisionEnv` holds the heads' choice for 12 ticks and flies the chosen
skill each tick (`ste/exploit_train.py:114`, `:156`); the rollout runs under `no_grad` (`:309`); memory holds one row
per decision (`:266`); the heads learn by `TwoLevelIPPO` (per-slot networks, one optimiser each). Nothing samples a
skill's command, stores a tick, or sends a gradient into a skill network.

**What must be new (learner v2, R37).** R37 left LS2 "proposed on learner v2 and not ruled" (`DISCUSSION:752`).
Learner v2 (observation v0.3, attention encoder, shared actor, team critic, league) is not started
(`LOG.md:13200`); observation v0.3 would change the network inputs and force a new distillation. **PROPOSED (decision
1):** build only the piece LS2 needs, a tick-level skill learner with a shared actor (the skill network is already
shared by a team's drones), and keep today's heads learner.

| Piece | PROPOSED design | Reason |
|---|---|---|
| Actor | mean = the flown code's unclipped output (`all_codes_flat(clip=False)` gathered); the game clamps the command (`core/game.py:268`); log σ per code and active channel, learnable, clamped to [σ0/4, σ0], entropy scale 0 | as the fit (`distil.py:970`) and the velocity route's recipe |
| Noise | Gaussian per tick, white (ρ_n = 0) or AR(1) (ρ_n = 0.9, about 0.5 s): a_t = μ(o_t) + ρ_n (a_{t−1} − μ(o_{t−1})) + √(1−ρ_n²) σ ξ_t, whose log-probability is exact given the previous tick | white noise at 20 Hz is smoothed away by the drone (review A, `LS_DESIGN_REVIEW_A.md:37`); the pilot picks |
| σ0 | from the pilot's rule: the largest of {0.05, 0.1, 0.2} whose noise-only play stays within the LS1.4 margins (0.03 Guard pooled, 0.02 Strike cell) of the noiseless team | review A: σ 0.2 is 4× the copy limit (`:125`) |
| Critic | new MLP 2×256 on the scaled observation, slot one-hot, code one-hot and ticks left in the hold; warmed up for 2 updates with the actor's learning rate 0 | a fresh critic must not move the copy in its first updates |
| Advantage | GAE per tick, γ = 0.99^(1/12), λ = 0.95^(1/12) (the heads' 0.99 / 0.95 per decision, `heads_gates_1p15.toml:91-92`) | same horizon as the heads |
| Storage | 3 of each decision's 12 ticks per drone, drawn at random, stored (values at every tick for GAE); dead drones out | an unbiased sample of the tick terms at a quarter of the memory |
| Update | PPO, 5 epochs, 4 minibatches, ratio clip 0.2, gradient clip 0.5, learning rate 3e-5 (heads 3e-4), early stop at KL 0.02; then restore the slices of codes with no rows | gentle steps on a pretrained network |
| Heads in the skills turn | sample (as in their training), no update | the skills train on the states the heads' turn will see |
| Budget per run | 2 × LS1.4's 553.6 M game-steps: 4 rounds × (22 skills + 22 heads updates) | LS1.4 heads at 88 updates were flat; the pilot confirms |

**Build list (estimate, PROPOSED).** Two merges, about 2,000 to 2,800 lines of code and 1,000 to 1,400 of tests; about
3 to 5 days of agent work (the workflow's estimate for LS2, `LS_EXECUTION_WORKFLOW.md:24`). Tests on the CPU.

| Merge | File | New or changed | Tests (each pins the default path bit for bit) |
|---|---|---|---|
| M7a | `ste/skill_ppo.py` | new: actor, noise (white, AR(1)), critic, tick buffer with sampling, tick GAE, PPO with the tie and the adaptive w, slice restore, finite checks | log-probability against a reference; gradients only into flown codes; unflown codes and masked channels exactly unchanged; σ = 0 and learning rate 0 give LS1's commands; shapes batched (STANDARDS §6.1) |
| M7a | `ste/exploit_train.py`, `ste/skills.py` | changed: a skills-turn tick hook in `DecisionEnv`, a training path on `NetTwoLevelDispatch` | default path identical; existing `test_ste_l3_*`, `test_ste_ls1_*` |
| M7b | `scripts/ste_ls2_train.py` | new driver (run contract: resume, cap, exit codes); turns; both learners checkpointed; starts from a named LS1.4 run (`agent_final.pt` sha256 pinned); controls; curve reads; final batch on the reference starts against every pool opponent; saves the fine-tuned network (`save_skill_net`, LS2 provenance) and heads; 2-D clips; the post-run 3-D hook | `tests/test_ste_ls2_driver.py` |
| M7b | `scripts/ste_l3_run0_ceiling.py` (or a sibling) | changed: Guard side and every pool opponent (today Strike only, `:111-146`) | the scripts' cells equal T44's |
| M7b | `scripts/ste_ls2_read.py` | new: gates G1, G2, the INFO reads | known-answer inputs |
| M7b | `configs/ste_ls2/ls2_gates_1p15.toml`, `ste/config.py:52`, `configs/ste_learning.toml:111-118`, `tests/test_ste_config.py` | new and changed: the gate file (copy of `heads_gates_1p15.toml` plus `[ls2]` and `[reading]`); task IDs LS2.0 to LS2.6 and caps | file test; budget test |
| — | `ste/export.py` | expected unchanged (route 3 teams export today, LS1.4-X); a test exports and reloads an LS2 network | `tests/test_ste_ls2_export.py` |

**Risks, and the check that exposes each.**

| Risk | Check |
|---|---|
| Per-tick noise too small to change outcomes: no learning signal | the pilot's noise probes; the repair control (section 4) |
| The fresh critic or the first steps break the copy | control K1 at update 0; first curve read after round 1 against LS1.4 (stop rule) |
| Strike-side memory: 21.62 GiB at 16,384 games today (prep record `:60`) plus the tick store, about 1.6 GB at a quarter share (6.4 GB for every tick, estimate) | the pilot's peak; fallback 8,192 games |
| The tie binds so hard nothing moves, or so little that codes merge | per-code RMSE trace; the no-tie arm (INFO) |
| Heads and skills chase each other between turns | the curve per turn; choice shares per turn |
| Skills learn quirks of tier 1 (filter, fitted PX4 response) | filter share and tick-to-tick command change beside LS1.4's (STANDARDS §7.4 smoothness), clips |

## 4. Pass marks (pre-registered; hashed with the gate file before the pilot of record)

Scored per team and seed on the final batch: 1,000 games per pool opponent on T44's starts (Strike: 5 Guard scripts;
Guard: 6 Strike scripts), the mean policy, every control PASS first.

**G1, above the best fixed mix of scripts.** B_c = the best constant choice of scripts against opponent c on the same
starts (job LS2.0: Strike 66 choices × 5 opponents, Guard 29 × 6; CPU). Chosen on the same starts, B_c is slightly
high, so the bar is conservative. Δ = mean over cells of (S_c − B_c), paired start by start, interval as LS1.4's read
(normal, per-start standard error).

| Word | Rule |
|---|---|
| ABOVE THE BEST FIXED MIX | every seed's Δ lower 95 % bound > 0, the mean of the seeds' Δ ≥ m_gain, and no cell with S_c < B_c − m_cell (point) |
| NOT ABOVE | every seed's Δ upper bound < m_gain |
| INCONCLUSIVE | otherwise; a third seed per team is announced (about 1 GPU-h) |

**G2, each code still recognisable.** On a fixed probe set (scripts flying, its own seed; LS2.0r) and per code with an
active channel: (a) RMSE to its own script ≤ ρ; (b) RMSE to its own script ≤ ½ × RMSE to the nearest other script.
RECOGNISABLE when every code passes both on every seed, else NOT RECOGNISABLE (codes named). Its own known answers: the
LS1 networks PASS (0.021 at most, probe above); a stand-in perturbed above ρ, sized with ρ, FAILS.

**LS2 PASS for a team** = ABOVE and RECOGNISABLE, every control PASS. ABOVE without RECOGNISABLE is reported as "learned
but lost its codes", not a pass.

**Controls with known answers (gated, exit 6).** K1: before the first skill step the team plays the LS1.4 final
team's final batch game for game (0 games differ, same device). K2: unflown codes bit-identical and masked channels
exactly 0 after every update. K3, the repair control (one job per team): one used code damaged by a rotation of its
xy output in its last layer (size set on the CPU so the damaged cell is at least 100 games below the script), heads
fixed, tie off; PASS when the code recovers to at least the script's count less 0.05 × 1,000 (run 0's rule). It
replaces run 0 for the skill learner and gates both seeds of that team. K4: LS1.4's existing controls (reference
replay, paired starts, tags one for one, no non-finite action, untrained is the first skill on the net twin,
`scripts/ste_exploit_l012.py:1055-1059`). **INFO:** the no-tie arm (expected, not certain, to fail G2); the gain over
the LS1.4 team, paired; choice shares; filter share; command change per tick; the LS1.2 equivalence read on the LS2
networks (optional, about 0.44 GPU-h as LS1.2: it counts changed games, which LS2 means to change, so it is not a gate).

**Whose numbers.** The owner's (R38, R64 style): the bar's definition, m_gain, m_cell, ρ. The lead's: the schedule's
fractions of ρ, σ0 rule, learning rates, budget, repair size, seeds.

## 5. Opponents and the 1.15 m game

- **Pool (FIXED as LS1.4):** every script of the other team except random, one per game, pool seed 140001
  (`heads_gates_1p15.toml:157-161`); the even split filter; landing off; 3v3; `tag_1p15.toml`. The networks pin this game
  file's sha256, so another game file is refused (`skill_net.py:395-396`).
- **Filter option B (P2):** the R65 screen found that option B changes the outcome of 836 of 30,000 scripted games and
  leaves the filter unconverged in 149 (`records/2026-12-01_ste_optb_screen_1p15_record.md:87`). Switching would need a
  new game file, so new networks. PROPOSED: LS2 keeps the even split (decision 6).
- **The Strike problem against `guard_field`:** LS2 addresses it directly: the codes the Strike heads use (straight,
  low, high) may change. It shows as the `guard_field` cell above 371 with its interval, and the Strike driver's word
  "learned" for the first time. Straight cannot change height (its vz channel is masked); low and high can.
- **The flat Guard heads:** not addressed by design; the heads turn is LS1.4's learner. If the heads stay flat, any gain
  must come from field and mark the edge, and shows as G1 with choice shares unchanged. Choice entropy per turn is INFO.

## 6. Jobs, order and GPU-hours

Rates from LS1.4 (MEASURED, record `:150-159`): route 3 Strike alone about 500,000 game-steps/s; Guard beside a Strike
job about 408,000; walls 0.28–0.43 h for 553.6 M game-steps; side by side at 0.82–0.84 of the alone rate; 3-D clip
jobs 49–64 s. The skills turn is assumed at half the heads rate (UNVERIFIED; the pilot measures it). One run ≈ 1,107 s
(heads) + 2,214 s (skills) + about 150 s of reads ≈ 0.96 h alone. Ask per run = (training / 0.82 + 600 s) × 1.15,
rounded up: 1.5 h.

| # | Job | Where | Asked GPU-h | Expected | Needs | Gives |
|---|---|---|---|---|---|---|
| 1 | LS2.0 ceilings, both teams, every pool opponent | CPU | 0 | 0 (about 40 min) | M7b | B_c for G1 |
| 2 | LS2.0r probe set and the LS1 networks' G2 values | CPU | 0 | 0 | M7a | G2's baseline (of record) |
| 3 | Smoke, both teams (256 games, 1 round of 2 + 2 updates) | GPU (R62) | 0.1 | 0.05 | M7b | plumbing, `--min-s` |
| 4 | Pilot: rates and peaks at 8,192 and 16,384 games; noise probes; critic warm-up | GPU | 0.4 | 0.3 | 3 | σ0, ρ_n, w bounds, game-steps; fills the gate file, then the hash |
| 5 | Repair control K3, Strike then Guard | GPU | 0.6 each | 0.35 each | 4, hash | PASS gates that team's runs |
| 6 | Strike seed 1, then seed 2, each alone | GPU | 1.5 each | 1.0 each | 5 | two Strike teams |
| 7 | Guard seeds 1 and 2, side by side | GPU | 1.5 each | union about 1.2 | 5 | two Guard teams |
| 8 | No-tie arm, one per team (INFO; decision 7) | GPU | 1.5 each | about 1.85 | 5 | whether the tie matters |
| 9 | 3-D clips by the post-run hook (6 runs); 2-D clips in each run | GPU | 0.1 each | 0.1 | each run | STANDARDS §8 videos; plus each moved code beside its script on one start (`scripts/ste_ls1_clips.py`) |
| 10 | Reads (G1, G2, INFO), exports and reload (`ste_l6_export.py`), record, ledger, two reviewers | CPU | 0 | 0 | 6–9 | the words for the owner |

**Total (estimate):** about 6.2 GPU-h expected with the no-tie arms (4.4 without). **PROPOSED cap for the LS2 task
group: 9.0 GPU-h** (OPEN, decision 7), re-asked after the pilot if its projection passes it (R57, R66 rule). Route 3 so
far: about 5.1 GPU-h (the ledger's task sums, LS1.0 to LS1.6, read 1 Dec) of the 200 written (R43). No single job is
above 5 GPU-h.

**Memory, side by side (PROPOSED; pilot checks).** Strike-side LS2 jobs run alone (21.62 GiB today plus the tick
store). Guard jobs (8.28 GiB today, prep record `:61`, plus about 1.6 GB) run two side by side.

**Order:** owner's decisions → M7a, M7b (QC, full suite each) → jobs 1, 2 (CPU, beside the build) → 3 → 4 → margins
written, gate file hashed → 5 → 6 and 7 → 8 → 9, 10 → status to the owner. Self-play's design note starts after the
read (R67).

## 7. Decisions for the owner

| # | Question | Options | Recommendation, in plain words |
|---|---|---|---|
| 1 | Which learner (R37 left LS2 on learner v2, not ruled) | A: today's heads learner plus a new skill learner; B: wait for learner v2 | **A.** Learner v2 changes what the drones see, so the copies would have to be made again; A builds only what LS2 needs and reuses the heads learner that worked in LS1.4 |
| 2 | What "the best fixed mix" means | A: the best fixed choice against each opponent separately; B: one fixed choice for the whole pool; C: just beat LS1.4 | **A.** The hardest of the three and the one the route page means; C is reported beside it |
| 3 | Margins m_gain (pooled) and m_cell (worst opponent) | m_gain 0.01 / 0.02 / 0.03; m_cell 0.02 / 0.03 / 0.05 | **0.02 and 0.03.** 0.02 is 20 games in 1,000, about 5 standard errors of LS1.4's paired read (0.0028); 0.03 lets one opponent dip slightly while the mean rises |
| 4 | How far a skill may move (ρ) | 0.05 (LS1's limit: almost no change) / 0.10 / 0.15 | **0.10**, with the "closer to its own script" rule: about a third of the closest pair's distance, the size of moving a script's switch point by about a metre |
| 5 | May a skill use a channel its script never uses (for example straight changing height) | A: no, channel set fixed; B: yes | **A.** A skill that does something new in a new channel is a new skill: that is LS3 |
| 6 | Filter option B in LS2 (P2, R65 evidence) | A: keep the even split; B: switch | **A.** Option B leaves the filter unconverged in some games and would mean copying the scripts again |
| 7 | LS2 GPU cap, and the no-tie arm | 9.0 with the arm / 7.0 without / 12.0 | **9.0 with the arm**, asked again after the pilot if the projection passes it |

## 8. What it cannot show, stop rules, fix round

**Cannot show:** play against opponents never trained against (the pool is the scripts; self-play and held-out scripts
come next); tier 2, the AirStack simulator or flight; team sizes other than 3v3; a population from two seeds; whether a
changed skill is still "the same behaviour" to a person (command distance is a proxy; the clips show it); whether a
switching policy over the scripts alone could have reached the same score.

**Stop rules (written into the gate file):**

- A control fails: INCONCLUSIVE for that job; cause found and fixed on the CPU; one announced re-run (R34 style).
- The repair control fails on a team: no runs of record on that team; back to the owner (the learner does not learn).
- The pilot finds no σ0 inside the rule: stop, back to the owner (the exploration design).
- After round 1 a run's curve is below LS1.4's by more than twice the LS1.4 margin: that run stops (ABORTED record).
- G1 NOT ABOVE or G2 NOT RECOGNISABLE on a team: LS2 stops on that team; no margin moves.
- The cap is reached, or a projection passes it: stop and ask.

**One fix round (PROPOSED, announced with its cost):** after a NOT ABOVE with every control PASS, one of: AR(1) noise if
white was used (or the reverse), double the budget, or the last layer only with a larger learning rate; chosen from the
run's own traces before launch. Limits and margins do not change.

**UNVERIFIED in this note:** the skills turn's rate and memory; the build size; the ceilings' CPU time for the Guard
side; that per-tick sampling of 3 of 12 ticks keeps the update stable; that `ste/export.py` needs no change for an LS2
network (it reloads LS1.4's route 3 teams today, LS1.4 record `:113-131`); the probe in section 2 is the architect's
scratch read, repeated of record by job 2.
