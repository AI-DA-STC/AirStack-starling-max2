INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-02 14:15 (+08:00) (event: HG run 0 done: FAIL in every arm (win-only and B); the task ends at A (R72))** · GPU 0 % / 28 W / 1.0 GB of 32 GB · 0 training processes (0 paused) · RTX 5090

**Main track:** height guards (R69/R70): run 0 (HG.1) DONE, FAIL in every arm under win-only and under B; by R72 the HG task ends at A for this recipe; no main or control run (spec §14 rule 2) · **Side track:** none

## Run 0 result

**Plain summary.**
- **What was tested:** whether a Guard team that learns by trial and error (one recipe, three set-ups: 2 Guards v 1 attacker, 4 v 3 against a straight attacker, 4 v 3 against a sacrifice attacker) can learn to keep the attackers out of the zone for the full 120 s, first with a win-only reward and then with a reward that also pays for staying close to the attackers (decision 6 = B).
- **What happened:** in all 12 runs, none held the zone: 0 or 2 holds of 1,000 where 324 to 587 were needed. Games got longer, but never to 120 s. The rule fixed in advance (R72) says an arm that fails B on both seeds goes to A: the scripts are the answer for this recipe.
- **Why it matters:** at 2v1 the scripts already defend the zone; at 4v3 nothing defends it yet. This is not evidence that no training method can hold: it is this recipe, these two rewards, this budget.

**Watch.**
- [R0b, 4v3 v straight, shaped reward, seed 170402: the attackers still reach the zone](../../records/evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0b_blocking_s1_guard_game0_reach.gif)
- [R0c, 4v3 v sacrifice, shaped reward, follow-up 170413: a longer game, still a reach](../../records/evidence/2026-12-02_ste_hg_run0/ste_hg_b_r0c_fu_blocking_s1_guard_game1_reach.gif)
- [R0a, 2v1 v high, win-only reward, seed 170301: a reach at 32.6 s](../../records/evidence/2026-12-02_ste_hg_run0/ste_hg_r0a_blocking_s1_guard_game0_reach.gif)
- [4v3, Isaac Lab, a height-matching script team holding (L2.10), for comparison](../../records/evidence/2026-12-02_ste_l210/clips3d/4v3_hold_guard_field_z_v_strike_straight_g1_3d.gif)
- [4v3, fast simulator, a script team holding one game of L2.9](../../records/evidence/2026-12-02_ste_l29/clips3d/4v3_hold_guard_mark_edge_z_v_strike_straight_g7_3d.gif)

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED | JAX (NUS), PyTorch | NUS 2-D game; tier 1; tier 2 | unchanged |
| L0–L3, L4–L6 | DONE | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | unchanged |
| Route 3 LS1 (tag game, 1.15 m) | DONE (T102, T104, T112) | PyTorch | tier 1 fast engine | stands as recorded |
| L2.7 Blocking game ratio test (noise off) | DONE (T113–T114, INFO) | PyTorch | tier 1 fast engine | superseded for decisions by L2.9 (noise on, R70) |
| ▶ Height guards (R69, R70, R71) | run 0 DONE, FAIL; waiting on the owner's next step | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | L2.8, L2.10, L2.9 and run 0 done; main runs not started (spec §14 rule 2) |
| LS2, self-play | PAUSED by R68/R69 | PyTorch | tier 1 fast engine | |
| L7–L9 | NOT STARTED | none | AirStack simulator; real flight | owner's gate |

## Height guards, task by task

| ID | Plain name | Status | Simulator | Result |
|---|---|---|---|---|
| L2.10 | Height scripts on tier 1 v tier 2 | INFO, DONE | tier 1 fast engine; tier 2 Isaac Lab | every control PASS; 2v1, 3v2 defended on both tiers, 4v3 not (T115–T120) |
| L2.9 | Ratio test with position noise | INFO, DONE | tier 1 fast engine | 2 Guards hold 1 attacker, 3 hold 2, none up to 5 hold 3 (4v3 best 12.8 %) (T121–T124) |
| HG build | Run-0 code: tag-off, noise rule, held-out pool, Guard run 0, references, gate files | DONE | none | merged on `development` (QC and the full suite before the pilot) |
| HG.0 pilot | Rates, memory, evaluation batch | DONE | tier 1 fast engine | 1,706 s (0.47 h); the first 4v3 pilot stopped at its cap and was re-run (T125) |
| HG.3 B12 | Held-script line (command held 0.6 s) | DONE | tier 1 fast engine | 550 s (0.15 h); set the marks (T126) |
| Freeze | Gate files and marks frozen (`9bf98c15`) | DONE | none | marks (holds of 1,000) R0a 587, R0b 344, R0c 324, from the held-script line |
| HG.1 run 0, win-only | R0a, R0b, R0c, two seeds each | FAIL x3 | tier 1 fast engine | holds 0 or 2 of 1,000 at the half read; every control PASS; 13,936 s (3.87 h) (T127) |
| Decision 6 | R72: how the Guard team is rewarded | DONE | none | B chosen (distance reward, shaped gate files `206419f6`) |
| HG.1 run 0, B | R0a, R0b, R0c, two seeds each | FAIL x3 | tier 1 fast engine | 0 / 0 / 0 holds of 1,000 at updates 20 / 44 / 88 in every run; every control PASS; 12,445 s (3.46 h) (T128) |
| Record | Run 0 record | DONE, not yet reviewed | none | `records/2026-12-02_ste_hg_run0_record.md`, T125–T128 |

**GPU-hours.**
- Today about 8.0 GPU-h effective: HG.0 0.47, HG.3 0.15, HG.1 7.33 (win-only 13,936 s + B 12,445 s = 26,381 s).
- HG.1 is under its cap of 16.0; the HG phase cap is 25.5 (the lead's, no owner limit, R71).
- L1 + L2 used 7.17 of 13.0 (unchanged).

**Reviews.**
- Run-0 record: none yet.
- Before launch: the Opus advisor agent read the gate files; two rounds of two Sonnet reviewers read the spec; one QC of the shaped-reward launch rules.

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| L1.3 / NEAR-962 | Vertical flight logs for the drone-model fit | WAITING on the owner's flight |
| — | User name in 10 older records | NOT STARTED: clean-up to propose |

**Usage.** Agents for builds, records and reviews (Opus builders, Sonnet reviewers); full suites on 8 workers on the CPU; GPU about 8.0 h effective today (run 0 and its pilots), idle now.

**Next.** Owner's choice of next step. The lead's proposal, not decided:
1. Accept the scripts and move on: 2v1 is defended by scripts, 4v3 stays open.
2. A different learner set-up for the Guard team, for example start from the scripts by imitation, then fine-tune, as the pipeline did for the Strike side in LS1.
3. An easier curriculum (a shorter game first, then 120 s); this needs a build.
4. Revisit the game itself: a 4v3 with 3 attackers may simply be undefendable at these speeds and sizes.

The lead recommends (2), imitation then fine-tune: it starts from a team that already holds 37 to 64 % with its command held 0.6 s (B12, T126: 374 to 637 of 1,000 in the run 0 cells).

**Waiting on you.** The choice of next step (above); it blocks every further HG task.

**Ready to push.** 41 commits on `development` ahead of `origin/development` (this one not included); mirror updated. Push from GitHub Desktop.
