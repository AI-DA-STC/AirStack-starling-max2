INTERNAL · draft of decision 6 (the Guard team's training reward) for the owner, after run 0's first seeds of the route 1 height-guard training failed at the half read · DRAFT by the architect (Opus 5.5), CPU reading only, 2 Dec 2026; numbers checked by one Sonnet reviewer, its corrections applied by the lead · links: `ste_learning/drafts/TRAIN_HG_SPEC.md` §6, §8, §14, §21; `configs/ste_hg/route1_{2v1,4v3}_gates.toml`; run folders `runs/2026-12-02_ste_hg_r0{a,b,c}` (RTX 5090, not in git)

# Decision 6: how the Guard team is rewarded, after run 0

## Plain summary (three lines)
1. The trained Guard team is learning, but too slowly to hold. It makes the attackers take longer to reach the zone (2v1: 3.9 s to 10.7 s), but a hold needs 120 s. In 15.4 million training games it never held once.
2. Nothing looks broken. The reward is the problem: the only +1 comes at 120 s, and the learner has never seen it. In the tag game that learned (L5.1), more than half of all games ended with a +1 within about 5 s.
3. Recommended: one more run 0 with a distance reward the code already has (`shaping_weight = 1.0` on the Guard side; config only, new seeds, same pass marks). If that fails too, stop and report the scripts as the answer.

## When this decision applies
- The three follow-up seeds (R0a 170311, R0b 170312, R0c 170313) are training now on the same win-only recipe. The spec lets them decide each arm (§8). This draft did not read them.
- Decision 6 is asked only for an arm whose follow-up seed also fails (§14 rule 2). From the first seeds' trends (appendix A), R0b and R0c are very likely to fail again. R0a is the one that might pass later in a full run, but the half-read stop ends it at update 88 with the same rule.

## What run 0 showed
- **All three first seeds FAIL at the half read (update 88).** Holds of 1,000 on run 0's own starts at updates 20 / 44 / 88: R0a 0 / 0 / 2, R0b 0 / 0 / 0, R0c 0 / 0 / 0. "Learned" needs about 8 holds (above the untrained Guard's upper bound 0.38 %).
- **The learner is moving.** Mean training game length (time until a reach) from update 1 to 88: R0a 3.9 s to 10.7 s and still speeding up; R0c 4.8 s to 11.0 s, levelling off; R0b 3.7 s to 5.1 s, flat since about update 60.
- **Projected to 176 updates (appendix A):** R0a could reach its mark (between update about 134 and never, depending on which trend holds). R0b and R0c will not: they would need hundreds to thousands more updates.
- **The decision rate is not the cause.** The scripts held 12 ticks (the learner's 0.6 s) still hold 637, 404 and 374 of 1,000 in these cells. So a 0.6 s team can hold here.
- **Nothing is broken that the logs can show** (appendix B): no non-finite values, all controls that ran PASS (6 for R0a, 5 for R0b and R0c: 4v3 has no K6), the reward sign is right (games get longer), the value loss rises while games lengthen and stays finite, the action spread shrinks slowly (0.20 to 0.16) and does not collapse.

## Why the tag game learned and this one does not
- Both games end fast at first: about 4 to 5 s for an untrained Guard team.
- **Tag game (L5.1):** a Guard win came by tagging. At update 1, 53 % of ended games were Guard wins. Over the run, 5.1 million of 6.4 million ended games were +1. The learner was told "good" every few seconds.
- **Blocking game (this task):** there is no tag. The only +1 is a hold at 120 s (200 decisions). 0 of 15.4 million ended training games were holds. The learner is only told "bad, but later is less bad" (the discount turns −1 at decision T into −0.99^T).
- So the win-only reward already gives a "survive longer" signal through the discount. That is why games get longer. It does not tell the learner which positions stop the attacker for good. The learner found a way to delay and stays there. The safety filter now changes 56 to 64 % of drone-ticks in all three arms (2v1 included), which suggests the Guards crowd close; that is an inference, not checked in the clips.

## The options

| | Option | How it works | Main risks | GPU-h (run 0, first seeds; follow-ups up to the same again) | Spec / gate change |
|---|---|---|---|---|---|
| **A** | **Stop; the scripts are the answer** | Report: at 2v1 the scripts defend; at 4v3 no script defends, and win-only training did not learn to hold in run 0 | Leaves open whether a trained team can defend 4v3. The answer is about this recipe, not about learning in general | 0 | Record only; §14 rule 2 as written |
| **B** (recommended) | **Distance reward, already in the code** | Each tick the Guard team gets w × (change in the nearest attacker's distance to the zone edge, over half the arena side). Pushing an attacker back pays; letting it close in costs. w = 1.0, the value the Strike side already trained with. Win/loss unchanged | Training no longer measures exactly what the gate scores (decision 6A's point). Bias that can outweigh the win: the code's form (φ'−φ, not γφ'−φ) pays about (1−γ)·w·φ every decision for keeping the nearest attacker far; summed over a 120 s game that is about 0.26 at w = 1.0, about twice the hold's discounted +1 (0.13). So keeping attackers far can pay more than holding (checked by the Sonnet number check). Only the nearest attacker counts: a decoy could hide a flanker in 4v3. Can still learn to delay, not hold | about 1.7 solo, up to about 3.4 side by side (rates measured with three jobs sharing the GPU) (176 updates each; less if the half read stops it) | New gate files, `side_overrides.guard = { shaping_weight = 1.0 }`, new seeds; marks, reads, half read and held line unchanged; no code change |
| **C** | **Longer horizon, still win-only** | Raise the Guard's discount from 0.99 to 0.998 (also already in the code). The hold's weight at the start rises from 0.13 to 0.67, so lasting 120 s counts more | Does not help until holds actually happen in training, and today none do. Noisier learning; departs from L5.1's recipe | same as B | New gate files, `side_overrides.guard = { discount_factor = 0.998 }`, new seeds; no code change |
| **D** | **Curriculum: a shorter game first** | Train on a 30 to 60 s clock so holds happen, then score (or continue) on 120 s | The purest form of "learns to delay, not to hold": a 30 s hold is not a 120 s hold. Needs a new game file and a resume across game files (not built) | same as B, plus a build (resume across game files; size not estimated) | New game file under the noise rule, new gate files, a build item and tests |

Not proposed:
- **A survival reward per decision.** The discount already gives this signal. A survival reward only makes a reach cost more against a hold. It is the strongest "delay, not hold" incentive, and it needs new code.
- **A reward for blocking geometry** (for example, standing between attacker and zone). New code; the highest risk of reward hacking; and it steers the learner toward the scripts' own geometry, which is close to tuning to the test.
- **The same win-only run without the half-read stop.** R0a might make it by update 176. But the stop is R71's rule, and changing it after seeing the data needs the owner's word. It would not help R0b or R0c, which have levelled off.

## Recommendation: B, one change only, with A pre-registered as the next step
- B is the one change that adds what is missing: credit, tick by tick, for pushing an attacker back. The code already supports it, and the Strike side has trained with it at the same weight (1.0). That is precedent for the plumbing only: the L5.1 Strike result with it was weak (230 of 1,000 against the script's 192).
- It cannot be farmed by moving back and forth: the reward adds up to the attacker's net change in distance over a game (appendix C).
- w = 1.0 is fixed now, from the Strike precedent, before any shaped run. It is not tuned on any read. This keeps it from being tuned to the test.
- One fix at a time: B alone, not B with C.
- Pre-registered next step: **if B's run 0 fails in an arm (both seeds), that arm goes to A.** No third reward.
- C is the fallback only if the owner prefers to keep win-only. D is not recommended now.

## How run 0 would be re-run under B (D4: the frozen gate files stay as they are)
- **New gate files** (PROPOSED names): `configs/ste_hg/route1_2v1_shaped_gates.toml`, `route1_4v3_shaped_gates.toml`. They are copies of the frozen files with one change: `[trainer] side_overrides.guard = { shaping_weight = 1.0 }`. New seeds. Their own sha256, frozen before the first shaped run. The base `shaping_weight` stays 0.0, which the preflight requires (`scripts/ste_exploit_l012.py:331-332`).
- **Unchanged:** the game file, the pool, the marks (R0a 0.587 held-12, R0b 0.344 closed loop, R0c 0.324 held-12), the reads [20, 44, 88, 132, 176], the half read at 88 with its "learned" rule, the read starts (seed 170320, never the scoring starts), the held line, and the main gates (§10). Holds are still scored win-only. Only training changes.
- **Seeds (PROPOSED; the 1704xx block is unused under `configs/`, `source/`, `scripts/`, `tests/`, checked by grep):** run 0 R0a 170401, R0b 170402, R0c 170403; follow-ups 170411 to 170413; main and control seeds in a new block (for example 1705xx), filled before the main runs.
- **Which arms re-run:** only arms whose follow-up seed failed. If R0a's follow-up passes, R0a is not re-run. If R0b and R0c fail but R0a passes, the 2v1 control may go ahead under §14 rule 2. The 2v1 shaped file still exists so that a shaped T-4v3 has a shaped C-2v1 control on the same recipe.
- **Tests:** a copy of the B10 recipe-pin test for the shaped files, pinning `side_overrides.guard == {"shaping_weight": 1.0}` and everything else equal to the frozen files.
- **Spec text:** §6 gets "decision 6 = B (owner, date)" and a line that training and the gate now measure different things. §3's "shaped arm" row gets filled. §20 gets the new files and seeds.
- **One INFO line added (no gate):** mean training game length at each read, from `train_log.jsonl`. The half-read test counts holds, which lag far behind. R0a's first seed was learning (2.8 times longer games) while the hold test read "not learned".
- **Cost if B passes run 0:** the main runs as §15, re-scaled to 176 updates at the measured rates: T-4v3 3 seeds about 2.1 to 5.0 GPU-h, C-2v1 3 seeds about 0.9 to 1.8 GPU-h. That is above §15's 3.5 to 5.5 estimate (made at 88 updates), so the 11 GPU-h notice of §14 rule 5 may fire.

## Owner decision (R72, 2 Dec 2026)
- "go with B if they fail": B for every arm whose follow-up seed fails; A after B fails both seeds in an arm.

## Owner decision needed (as asked)
- Decision 6: A, B (recommended), C or D, for the arms whose follow-up seeds fail.
- If B: confirm w = 1.0, and that A follows a B failure with no third reward.

---

## Technical appendix

### A. Per-arm trends (`train_log.jsonl`, 16,384 games, 32 decisions × 12 ticks = 384 ticks a game per update)
Mean game length L = 16,384 × 384 / games ended in the update, in ticks of 0.05 s. Every ended training game was a reach (`games_ended == reaches` in every update of all three arms).

| Arm | upd 1: ended, L (s) | upd 20 | upd 44 | upd 60 | upd 80 | upd 88 | filter share 1 → 88 | std 1 → 88 (guard_0) | value loss guard_0 / guard_1, upd 5 → 88 |
|---|---|---|---|---|---|---|---|---|---|
| R0a 2v1 v strike_high | 81,752, 3.85 | 73,421, 4.28 | 61,306, 5.13 | 56,278, 5.59 | 40,646, 7.74 | 29,312, 10.73 | 0.054 → 0.562 | 0.2017 → 0.1593 | 0.003 / 0.004 → 0.60 / 1.07 |
| R0b 4v3 v strike_straight | 85,255, 3.69 | 85,158, 3.69 | 68,964, 4.56 | 64,667, 4.86 | 62,534, 5.03 | 61,971, 5.08 | 0.405 → 0.642 | 0.2018 → 0.1588 | 0.009 / 0.009 → 0.11 / 0.17 |
| R0c 4v3 v strike_sacrifice | 64,920, 4.85 | 46,712, 6.73 | 36,077, 8.72 | 31,590, 9.96 | 29,325, 10.73 | 28,604, 11.00 | 0.364 → 0.603 | 0.2018 → 0.1594 | 0.011 / 0.015 → 0.28 / 0.23 |

**A necessary condition for the mark.** A hold adds 2,400 ticks, so the hold share is at most L / 2,400. At update 88: R0a ≤ 0.089, R0b ≤ 0.042, R0c ≤ 0.092. Each mark needs L ≥ mark × 2,400: R0a ≥ 1,409 ticks (70 s; ended ≤ 4,466 an update), R0b ≥ 826 (41 s; ended ≤ 7,620), R0c ≥ 778 (39 s; ended ≤ 8,091). Measured at 88: 29,312, 61,971, 28,604.

**Extrapolation** (log-linear fit of ended games over the last w updates; the trend, not a forecast):

| Arm | rate, last 8 / 20 / 40 updates (% fewer ends an update) | L at 176 (s), by those three fits | update at which L reaches the mark's minimum |
|---|---|---|---|
| R0a | 4.09 / 2.86 / 1.80, speeding up | 391 / 133 / 52 | about 134 / 154 / 193 (linear fits in L: 248, 343) |
| R0b | 0.11 / 0.13 / 0.21, flat | 5.6 / 5.7 / 6.1 | about 1,940 / 1,760 / 1,100 |
| R0c | 0.31 / 0.29 / 0.49, slowing | 14.5 / 14.2 / 16.9 | about 490 / 520 / 350 |

Reading: R0a is a slow learner whose speed is still rising. Whether it reaches 0.587 by 176 is open. R0b has been on a plateau since about update 60. R0c is slowing at about 11 s. Neither 4v3 arm is on course for its mark within 176 updates. A mean of L above the mark's minimum is necessary, not sufficient: the hold share also depends on the spread of game lengths, which the log does not keep.

### B. Plumbing checks (what the logs can show)
- Non-finite actions: 0 in all 88 updates of each arm. Controls at launch (`job.log`): reference replay, untrained still, untrained holds at most, paired starts, tags one-for-one, no non-finite actions: all PASS.
- Reward sign: Guard reward −1 on a reach, +1 on a hold (`core/rewards.py:19-20`). Games grow longer under it, so the sign is right.
- Hold reward reachable in training: games persist across updates (`env.reset()` once, `ste/exploit_train.py:287`; restart only on an ended game, `:135`). A hold is a terminal Guard win at the clock (`core/game.py:317`), not a truncation (`time_limit_bootstrap` false). The +1 is reachable; it was never reached.
- Value loss: values pass through a running standard scaler (`ste/exploit_train.py:196`, `:201`), so the loss is in scaled units. It falls from about 4.3 to 4.5 at update 1 to about 0.003 to 0.015 by update 5, then rises with game length (more spread in returns). It stays finite. Not a blow-up; guard_1's 1.07 in R0a is the highest and worth watching in the follow-up.
- Policy std: starts at exp(−1.6) = 0.202 and falls steadily to 0.159 (entropy scale 0). No collapse; at 176 updates it would be near 0.12 by the same slope, which limits exploration late in a run.
- Stale tick share 2.3 to 6.5 % (ticks after an end inside a decision, not trained on). Normal.
- Decision rate: held-12 scripts hold 637 (2v1 guard_mirror_z v strike_high), 404 (4v3 guard_field_z v strike_straight), 374 (4v3 guard_mark_edge_z v strike_sacrifice) of 1,000 (`configs/ste_hg/held12_*.json`). The marks used: 0.587 (held-12), 0.344 (closed loop, the lower), 0.324 (held-12).
- Not checked here (UNVERIFIED): the eval reads' distribution of reach times (only counts are stored); the follow-up seeds' logs (not read).

### C. What `shaping_weight` does (FIXED by the code)
- Term: Guard reward per tick += w × (φ_now − φ_prev); φ = the nearest live Strike drone's horizontal distance to the zone edge, clamped at 0, over the arena half-side (`core/rewards.py:19-20`; `core/game.py:172-177`, `:336-344`). A reach is also horizontal (`core/game.py:315-316`), so φ is 0 exactly when the nearest attacker reaches.
- Per decision the 12 ticks add up to φ at the decision's end minus φ at its start (`ste/exploit_train.py:114-133`); the discount is per decision. Over a game it adds up to w × (φ_end − φ_start): oscillating cannot farm it. At a reach φ_end = 0, so a reach game adds about −w × φ_start. With the strike ring at 2.75 m, the zone radius 1.6 m and the half-side 3.25 m (game file), φ_start is about 0.35 (UNVERIFIED: that `strike_ring_m` is the distance from the zone centre).
- Not exactly potential-based in Ng's form (which uses γφ' − φ). The code's φ' − φ equals that plus (1 − γ) × w × φ' per decision: a small reward for keeping the nearest attacker far, about 0.01 × w × φ a decision. Over a long game this is of the order of the hold's own discounted weight (0.13), so it can change what is optimal a little, in the direction of holding attackers off.
- Already used: the Strike side's shaped recipe `strike_fallback = { shaping_weight = 1.0 }`, picked by the pilot rule and trained in L5.1's Strike run (`runs/2026-11-25_ste_l5_velocity_strike/gates.toml:77`). Per-side switch: `side_overrides.<side>.shaping_weight`, also `discount_factor` and `init_log_std` (`ste/exploit.py:172`); the driver writes the side's weight into the training game only (`scripts/ste_exploit_l012.py:629-632`). Scoring is unchanged.
- Not in the code: a per-decision survival reward, a geometry reward, a curriculum switch inside one run. A shorter training game is possible through the variant key `train_game` (`ste/exploit.py:160-163`), with a new game file.

### D. The tag game that learned (L5.1 velocity Guard, `runs/2026-11-25_ste_l5_velocity_guard/train_log.jsonl`)
| | upd 1 | upd 10 | upd 44 | upd 88 |
|---|---|---|---|---|
| games ended | 63,958 | 68,664 | 73,835 | 77,549 |
| of which Guard wins | 34,140 (53 %) | 41,462 (60 %) | 59,437 (80 %) | 73,526 (95 %) |
| mean game length L (s) | 4.92 | 4.58 | 4.26 | 4.06 |

Whole run: 6,448,926 games ended, 5,110,904 Guard wins, 1,338,022 reaches. Same recipe, same 120 s clock (2,400 ticks), 3v3, 1.6 m tag; final 903 of 1,000 against strike_straight (pipeline record, L5.1 row). Terminal rewards per game per decision: 0.122 at update 1 (over half of them +1). Run 0 here: 0.156 / 0.163 / 0.124 at update 1, all −1, and 0 Guard wins in 5,411,634 (R0a), 6,443,174 (R0b) and 3,507,493 (R0c) ended games.

### E. GPU-hours (MEASURED from `learner_control.json`, run 0 first seeds side by side)
- Effective seconds to update 88: R0a 1,211 (0.34 h), R0b 3,301 (0.92 h), R0c 2,333 (0.65 h); together 1.9 h. Seconds an update: 12.0, 34.3, 23.9 (three jobs side by side). Pilot solo rates (gate file comment): 5.9 s (2v1), 14.6 s (4v3).
- A 176-update run 0: R0a 0.29 h solo / 0.59 h side by side; R0b and R0c 0.71 h solo each / 1.68 h and 1.17 h side by side; controls 0.02 to 0.07 h each. Three arms about 1.7 h solo, about 3.4 h side by side; follow-up seeds up to the same again.
