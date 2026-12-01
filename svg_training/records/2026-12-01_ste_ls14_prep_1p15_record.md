Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); the two ceilings on the CPU, the two pilots on the GPU (RTX 5090 workstation). Observed in the training simulator; not a flight result.

# 2026-12-01 LS1.4 at the 1.15 m tag: preparation (ceilings, pilots, gate files) (record)

****Reviewed** (one reviewer, 1 Dec 2026: numbers checked against the run folders; the pilots' overlap wording and the hours note corrected).** Written by the STE technical writer from the run folders (`runs/2026-12-01_ste_ls14_*`, 5090 only, not in git), the plan `ste_learning/drafts/LS14_1P15_PLAN.md` (sections 1 to 3, 5, "Gate files of record") and rulings R58 and R64 in `ste_learning/DISCUSSION_2026-11-19_20.md`. Task LS1.4 (head training at 1.15 m, route 3 against route 2, two seeds per arm; cap 5.5 GPU-h, R57). This record covers the preparation only: no head training run of record has started. Pipeline check, not for flight.

## Jobs

| Job | What | Run folder | Device | Launched to ended (+08:00, 1 Dec) | Exit |
|---|---|---|---|---|---|
| 0b | Route 2 (scripts) run 0 ceiling and oracle check, before the fill | `2026-12-01_ste_ls14_ceiling_r2_1p15` | CPU | 09:12:18 to 09:16:09 (231 s) | 0 |
| 1 | Route 2 pilot at 1.15 m | `2026-12-01_ste_ls14_pilot_r2_1p15` | GPU | 09:12:18 to 09:19:40 (442 s) | 0 |
| 2 | Network (route 3) run 0 ceiling and oracle check, before the fill | `2026-12-01_ste_ls14_ceiling_r3_1p15` | CPU | 09:16:32 to 09:24:28 (476 s) | 0 |
| 3 | Three gate files filled and hashed | commit `0ec1282c` (09:26:59) | - | - | - |
| LS1.4-P | Route 3 pilot, the timing check | `2026-12-01_ste_ls14_pilot_r3_1p15` | GPU | 09:27:11 to 09:34:38 (447 s) | 0 |

Times are the `launches.jsonl` launch and end events of each folder. Jobs 0b and 1 started in the same second and jobs 1 and 2 overlapped for about 3 minutes: route 2's pilot ran on the GPU while the two CPU ceilings ran. Route 3's pilot ran on the GPU while the lead's full test suite ran on the CPU (8 workers; not a ledger job, so no run folder shows it). No other GPU job ran beside either pilot; the effect of the CPU load on the rates was not measured.

## Gate files of record (job 3)

Commit `0ec1282c` (`LS1.4 1.15 m gate files filled and hashed`), after jobs 0b, 1 and 2. The files read from the working tree match the plan's table:

| File | sha256 |
|---|---|
| `configs/ste_ls1/skills_seed1_gates_1p15.toml` (route 2, seed 1) | `2a59bb759d9074148f2ea924a373114ea6e9c3efbdbf4d66650006c448884d32` |
| `configs/ste_ls1/skills_seed2_gates_1p15.toml` (route 2, seed 2) | `3a9d4b8a0101721ca08a1e01f109b33887b4ac5e75008f952f3654900dfa90aa` |
| `configs/ste_ls1/heads_gates_1p15.toml` (route 3, both seeds) | `84756670b83999ead23508a577e6fde7dc9f528fc3a3225db37eebe3670c2759` |

Fills: `[trainer] side_overrides.strike` = `{}` and `game_steps_per_run` = 550,000,000 (from the route 2 pilot, job 1); `[run0] skills_reach_min` = 0.916 (route 2: R58; route 3: the network ceiling, job 2); `[reading]` margins `margin_pooled` 0.03 and `margin_cell` 0.02 (owner ruling R64, option B). The route 3 pilot's `gates.sha256` equals the heads file's value above, and its launch command carries `--expect-gates-sha256 84756670…`.

## Run 0 ceilings: jobs 0b and 2 (INFO; marks set by the pre-registered rule)

`scripts/ste_l3_run0_ceiling.py`, 66 constant Strike choices against `guard_parked_ring` (R58), 1,000 games each on T44's starts, held every 12-tick decision, CPU, of record. Mark rule: (best constant choice's reaches − 0.05 × 1,000) / 1,000, required above the untrained team's Wilson 95 % upper bound.

| | Job 0b (scripts) | Job 2 (skill networks) |
|---|---|---|
| Gate file, sha256 at the run | `skills_seed1_gates_1p15.toml`, `4cad98b8…` (before the fill) | `heads_gates_1p15.toml`, `35ad1dee…` (before the fill; mark then `FILL_NET_CEILING_JOB2`) |
| Best constant choice | `free:strike_low` × 3, 966 of 1,000 (0.953 to 0.976) | same, 966 of 1,000 (0.953 to 0.976) |
| Untrained team (`strike_straight` × 3) | 873 of 1,000, upper bound 0.8922 | 873 of 1,000, upper bound 0.8922 |
| Mark | (966 − 50) / 1,000 = **0.916**, MARK_SET | **0.916**, MARK_SET |
| Oracle check (best and top 3 through the dispatch against the hold-1 oracle, 1,000 games each) | **PASS**: 966, 964, 963 reaches, 0 games differ, k replay = k oracle = k ceiling | **PASS**: same three, 0 games differ |
| Equivalence inputs | none | LS1.2 read folders `2026-11-30_ste_ls12r_read_1p15_guard` (net `36308888…`, DISTILLED) and `…_strike` (net `959fb42f…`, DISTILLED) |

Sources: each folder's `results.md`, `results.json`, `controls.json`, `oracle_check.json`.

- Job 0b reproduces 966 of 1,000 reaches and the mark 0.916 of the 28 Nov scratch ceiling (plan section 2: the figure had no oracle check or ledger row until now). The six one-script choices equal T44's cells game for game (0 of 1,000 games differ in each).
- The two ceilings give the same best choice, the same count and the same mark. The networks' flown choices are not game-for-game equal to the scripts (job 2, `ctl_one_script_choices_are_reference`, INFO under a skill network): `strike_sacrifice` 134 of 1,000 games differ (19 in outcome), `strike_converge` 608 (8), `strike_flank` 232 (0), `strike_low` 8 (0), `strike_high` 4 (0), `strike_straight` 0 (0). Reaches stay within 5 of the scripts' (sacrifice 708 v 711, converge 304 v 308; equal elsewhere). The scripts' equivalence is LS1.2's gate (T102).
- Controls, job 0b: `ctl_one_script_choices_are_reference`, `ctl_choice_log_is_the_fixed_choice` (66 choices), `ctl_paired_starts`, `tags_one_for_one` (0 of 22,000 not one for one, three times), `no_nonfinite_actions` all PASS. Job 2: the same four PASS, with the first control INFO as above.
- Read as a plumbing check that the learner improves on the untrained team, not a strong learner control (R58): the best constant choice leaves 93 games above the untrained team's 873.
- Commit: these two folders hold no `code.json`; the working tree most likely stood at `f23c4d8a` (committed 09:12:00, 18 s before the first launch), not recorded.

## Pilots at 1.15 m: jobs 1 and LS1.4-P

`scripts/ste_exploit_l012.py --pilot`, each on its own gate file (route 2: `skills_seed1_gates_1p15.toml`, pre-fill, `4cad98b8…`; route 3: `heads_gates_1p15.toml`, filled and hashed, `84756670…`), each the only GPU job (CPU load beside both: see Jobs), cap 0.15 and 0.2 GPU-h. Commit in each `code.json`: route 2 `f23c4d8a`, route 3 `867e18ad`; both no changes (empty diff, sha256 `e3b0c442…`).

**Rate and peak memory at 16,384 games** (`pilot.md`, `pilot.json`):

| Side | Route 2 game-steps/s | Route 2 peak reserved (GiB) | Route 3 game-steps/s | Route 3 peak reserved (GiB) | Route 3 / route 2 rate |
|---|---|---|---|---|---|
| Strike | 476,062 | 18.07 | 453,738 | **21.62** | 0.95 |
| Guard | 410,895 | 8.52 | 497,900 | 8.28 | 1.21 |

At the other sizes (rate in game-steps/s, peak in GiB): Strike 8,192 games route 2 252,884 and 4.78, route 3 260,220 and 4.46; Strike 32,768 route 2 821,856 and 29.59, route 3 688,402 and 29.50; Guard 8,192 route 2 265,261 and 5.52, route 3 281,704 and 5.20; Guard 32,768 route 2 695,051 and 29.55, route 3 812,321 and 29.59. The Guard route 3 rate being above route 2's at 16,384 is not explained; the overlap with other jobs noted above may contribute (likely, not tested). The jump of the Strike peak between 8,192 and 16,384 games is as measured, no cause checked.

**Recipe picked** (pre-registered rule, probes against g* = `guard_field`): **T41 recipe** in both pilots, `side_overrides_strike` `{}`, `by_default` false. Bare against fallback reaches over the three probe updates: route 2 55,818 v 56,399, route 3 55,757 v 56,338. Route 2's pick is the one route 3's pilot is required to match (`net_pilot_problem`); it does (same recipe, exit 0).

**Budget fit.** At 16,384 games and a 0.75 h run cap the pilots list game-steps run 0 fits for Strike: 943,718,400 (route 2) and 905,969,664 (route 3), both above the 550 M of `game_steps_per_run`. Training game-steps in 2,029 s (route 2) and 2,030 s (route 3) at 16,384 games: Strike 965,809,322 and 921,135,496. Final-phase reserve needed: route 2 393 s, route 3 384 s against the rule's 600 s.

**Controls** (`pilot.md`; INFO in a pilot, gated in every run; all PASS in both):

| Control | Route 2 | Route 3 |
|---|---|---|
| Strike `ctl_reference_replay` (`guard_field` v 6 Strike scripts against T44) | PASS, 0 of 1,000 games differ in each of 6 cells | PASS, same |
| Strike `ctl_untrained_is_first_skill` | PASS: holds 645, reaches 355, equal to T44, 0 of 1,000 differ (scripts) | PASS: same counts with the network flying the skill (`net twin:strike_straight`) |
| Guard `ctl_reference_replay` (5 Guard scripts v `strike_straight`) | PASS, 0 of 1,000 differ in each of 5 cells | PASS, same |
| Guard `ctl_untrained_is_first_skill` | PASS: holds 101, reaches 899, equal to T44 | PASS: same with `net twin:guard_parked_centre` |
| `ctl_paired_starts`, `tags_one_for_one`, `no_nonfinite_actions` (both sides) | PASS | PASS |

**Hours.** Each pilot's own figure ("Pilot (h, this job)"): 0.1223 (route 2) and 0.1238 (route 3). The budget ledger (`budget.task_gpu_h('LS1.4')` run on 1 Dec after both pilots) gives **0.2469 GPU-h** used of the 5.5 cap: the two jobs' wall times (889 s), which the launcher counts; the pilots' own figures sum to 0.2461. The two CPU ceilings and the gate-file job used 0 GPU-h.

**Videos.** The pilots and the ceilings play no recorded game clips: none of the five run folders holds a video, GIF or clip file. The clips of LS1.4 belong to its runs of record (not started).

## Projection for LS1.4 (lead, PROPOSED)

The lead projects LS1.4 at about 5.6 GPU-h against the 5.5 cap (this figure is the lead's; the arithmetic is not in the run folders and was not recomputed here). The reason: route 3's Strike jobs peak at 21.62 GiB reserved at 16,384 games (`pilot.md` above), so two cannot share the card's 32 GB and they run alone, where route 2's pairs share it (Strike 18.07 plus Guard 8.52 GiB in the route 2 pilot). Plan section 5 counts used hours as a union (jobs side by side count once), so jobs run alone count in full. Per the R57 re-ask rule (a launch above the 5.5 cap is asked of the owner first), **the owner has been asked; the answer is pending** and no training-length LS1.4 job is launched before it.

## What it supports, and what it does not

- Supports: both run 0 marks are 0.916, set by the pre-registered rule, each with its oracle check PASS (CPU, 1,000 games); route 2's pilot picks the T41 recipe at 1.15 m and confirms 550 M game-steps; route 3's pilot picks the same recipe, so route 3 may launch; the three gate files are hashed and pinned before any run of record; the rates and peaks above are the inputs of the projection.
- Not: any result of head training, route 3 against route 2, or the margins (R64) applied to data; a strong learner control (R58); a result for tier 2, the AirStack simulator or flight. Rates were measured with CPU load beside both pilots (see Jobs). The ceilings' code commit is not recorded.
