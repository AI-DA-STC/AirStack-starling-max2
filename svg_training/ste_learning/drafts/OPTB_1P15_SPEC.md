INTERNAL · spec of the filter option B screen at the 1.15 m tag (owner ruling R65), written before any of its runs; DRAFT until the lead's review freezes it · [../README.md](../README.md); the ruling: [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R31, R51, R65; plan: [LS14_1P15_PLAN.md](LS14_1P15_PLAN.md) section 4

Written 1 Dec 2026 by the screen's builder, before any run of the screen. Run by the builder: a CPU timing probe (a
scratch script in the builder's worktree, not of record), the tests, and a test-size smoke of the driver. Not launched.

# Filter option B at the 1.15 m tag: the scripted screen (INFO)

**Why.** Option B (L2.1, PROPOSED): in a Guard–Strike pair only the Guard drone gives way; the default splits each
correction evenly. R31 deferred P2 to "a 1.15 m screen, the convergence check and the L2.1 wall shortfall"; R51 brought
it back "before LS1.4"; R65 ruled: "the 30 scripted cells, even split against option B, at `tag_1p15`, landing off,
with the convergence count, on the CPU (0 GPU-h); pre-registered: LS1.4 keeps the even split; the result is evidence for
LS2". At 1.6 m option B was not testable with scripted play (T70: the tag fires before the filter acts). At 1.15 m the
filter acts first: T71 (landing on, 6 cells) saw option B lower mark_edge v straight on both tiers (tier 1 442 → 368)
and cost about × 3.6 per tick on tier 1 (CUDA).

**Pre-registered, whatever the screen shows:** LS1.4 keeps the even split; the result is INFO evidence for LS2 (no
gate, no pass mark; the controls are gated). Tier 1 (fast engine), CPU, scripted players only, T44's 1,000 3v3 starts,
one seed; observed in the training simulator. 0 GPU-h (task L2.1, cap 0.0, PROPOSED).

## Groups

Game: `configs/ste_l011/tag_1p15.toml` (T50's 1.15 m game: 3v3, tag 1.15 m one for one at 3-D centres, zone 1.6 m,
6.5 m lab arena, zone_disc_ring starts, filter on every pair, 1000 sweeps, check every 8, fitted PX4 response, landing
off). Each new file is that file value for value but for the keys its header names (`tests/test_ste_optb_1p15.py`).

| Group (gate file) | Game file | Filter share | Cells | Games |
|---|---|---|---|---|
| ctl_reference_replay (even split; must replay T50) | `configs/ste_l011/tag_1p15.toml` | equal | 5 × 6 | 30,000 |
| gy (option B) | `configs/ste_l2/optb_1p15_gy.toml` | guard_yields | 5 × 6 | 30,000 |

Both play from T50's reference (`configs/ste_l012b/screen_reference.npz`, `49014000…`: T44's starts, T50's games), so
every option B cell is paired game for game with its even-split cell (same start, same player seeds, CPU exact).

**No tag-off group.** With the tag off the tag radius is not read, so a tag-off game at 1.15 m is T70's tag-off game.
T70's tag-off pair (parked Guards; landing on but inert there) already gives the wall-like closeness with no tag: closest
approach 1.03 m (even split) against 0.82 m (still Guard v flank) and 0.85 m (ring Guard v flank) with option B
(`records/evidence/2026-11-24_ste_l25_screen/results.md`). It is cited, not re-run.

## Controls with known answers (gated by the driver; a failure stops the run, exit 6, before any reading)

T70's cheap controls, on the option B game where they can be:

| Control | Game | Known answer |
|---|---|---|
| ctl_tag_fires_3v3 | optb_1p15_gy_tag_10m (10 m tag), zero v zero, 100 ticks | every game 3 tags at step 1 |
| ctl_reach_fires_3v3 | T44's zone_2p4_tag_off, zero v straight, 200 ticks | every game a reach |
| ctl_reference_replay | tag_1p15 (T50's file and starts) | all 30 cells equal T50 game for game (CPU; the switch's C0 did this, 30 of 30) |
| ctl_same_seed | gy batch 0 played twice | every game equal (CPU: exact) |
| ctl_stand_still | optb_1p15_gy, every Guard v zero Strikes, 600 ticks | zero reaches |
| ctl_still_3v3 | optb_1p15_gy, zero v zero, 200 ticks | zero tags |
| ctl_tiny_tag | optb_1p15_gy_tag_0p05 (0.05 m tag), every Guard v straight, 600 ticks | zero tags |
| global | every group | tags one for one; one start set; no non-finite action |

The 600-tick caps are T70's, with T70's reason (spec L2_5_SPEC.md, Controls).

## The two counts (what R31's words turned out to mean)

- **The convergence check** (PLAN.md risk table: "Option B makes the filter fail to converge | L2 gate (T31 statistic)
  | keep the equal split for training"; PLAN.md "a convergence statistic in the option B gate (T31)"). T31's statistic:
  the share of games whose filter call does not converge within its 1,000 sweeps (about 40 % of the hangar games). T70
  and T71 **did not count it** (the driver recorded no convergence flag; LOG.md 24 Nov: "its convergence gate (PLAN L2
  row) has no record yet"); they reported only option B's cost (T70: × 5.3 CPU time tag off; T71: × 3.6 tier 1, × 2.8
  tier 2 per tick). This screen counts it: the sweep driver now records, per game over the slot's first game, the ticks
  on which the filter did not converge (`filter_unconverged_ticks`), took its push-apart emergency action
  (`filter_emergency_ticks`) and, with option B, fell back to the even split by its emergency rule
  (`filter_fallback_ticks`); recording changes no result (`tests/test_sweep_filter_counts.py`: the 1.15 m cells still
  replay T50).
- **The L2.1 wall shortfall** (WORK_BREAKDOWN L2: a Guard drone pinned at a wall cannot give way; the Strike drone closes
  to 0.39 m in tier 1, 0.60 m in tier 2, where the even split stops at 0.97 / 1.00 m; pinned by
  `tests/test_safety_filter_option_b.py`, where the fallback fires on 98 of 240 game-ticks). T70: not visible at 1.6 m
  (closest approach 1.600 m by construction; tag-off pair as above). T71: the minimum closest approach of any opposite
  pair 1.114–1.134 m at 1.15 m; the wall scene not among its cells. At 1.15 m it still cannot develop in a tag-on game:
  a live opposite pair inside 1.15 m is tagged out. This screen counts what can be counted: option B's **fallback games**
  (a Guard drone that could not give way: at a wall or between two Strike drones, which one is not recorded), the games
  whose closest live opposite pair came inside the 1.10 m filter distance (breach), and the smallest closest approach.

## Plumbing check (read before any number)

- **P-b, option B reached the game:** gy and ctl_reference_replay must differ, in at least one of their 30,000 paired
  games, in outcome, end step or closest 3-D approach. If not: "**option B not shown to reach the game**".

**Withholding.** If P-b fails: reading 1's words and reading 2's words are withheld; the numbers of both groups and
reading 3's counts are still reported, labelled "option B not shown to reach the game". If the reference replay or any
other control fails, the driver stops (exit 6) and nothing is read.

## Reading words (fixed now; INFO; no "validated")

Hold rate = Guard team wins of 1,000 games, Wilson 95 %. "Distinguishable" only when intervals do not overlap (about
40–60 games at 1,000). **"No change detected" means no change larger than this test can see, not "no effect".** One seed,
one start set, 30 cells, no multiplicity correction: a single distinguishable cell is read with care.

1. **Option B on and off** (P2), gy v ctl_reference_replay, per cell: "**option B raises the Guard team's hold**",
   "**option B lowers it**", else "**no change detected**", counted per Guard script; the paired readout (hold → reach,
   reach → hold, same outcome with the end step changed) per cell, per Guard script and in all; the driver's H, R, g*,
   s* of both groups side by side.
2. **The convergence count**, per cell and pooled over the 30 cells, both groups: games (finished first games) with at
   least one unconverged filter tick, with their Wilson interval, and unconverged ticks of all game ticks; the same for
   the emergency action; option B's fallback games and ticks. Words, per cell and pooled, on the games with an
   unconverged tick: "**option B raises the share of games with an unconverged filter tick**", "**option B lowers
   it**", else "**no change detected**".
3. **The wall-shortfall count**, per cell: option B's fallback games; breach games (closest live opposite pair under
   1.10 m) for both groups, with the words "**breach of the 1.10 m filter distance in k games**" or "**no breach of the
   1.10 m filter distance seen**"; the smallest and 5th-percentile closest approach; the driver's share of tags at the
   filter edge. Always stated beside it: the wall scene itself cannot develop in a tag-on game (above).

`scripts/ste_optb_1p15_read.py` applies these words to the run folder (T70's reader's loading, Wilson words and paired
readout, imported) and writes `optb_1p15_readings.md` / `.json`.

## What it supports and what it does not

**Supports:** for scripted players at 1.15 m with landing off, whether option B moves the Guard team's hold in each of
the 30 cells, how often the filter fails to converge or falls back under each share, and whether any breach of 1.10 m
appears. **Does not support:** anything about a trained team (one that learned the even split as a wall may lose more,
T70); tier 2 (T71: at 1.15 m with option B tier 1 does not predict tier 2 in one cell); landing on (T71 had it on;
LS1.4 runs landing off); the wall scene itself (above); flight; a rule for LS1.4 (pre-registered: even split). Vertical
Strike scripts not fitted in tier 1; scripted players decide every tick (L011-F1); option B is PROPOSED.

## Time (projected; CPU only)

Timing probe (RTX 5090 workstation CPU, 1 Dec 2026; session scratch scripts in the builder's worktree `runs/`, not
committed, not of record; 8 threads, nice 19, machine load 12–25 because another session's test suite ran beside it),
seconds per batch tick over ticks 0–100 / 100–300, T44's starts:

| Batch | Games | Even split | Option B |
|---|---|---|---|
| 30 cells (replay, gy, same seed) | 30,000 | 0.369 / 0.348 | 0.374 / 0.483 (× 1.39) |
| tiny-tag control (0.05 m tag, a busy filter) | 5,000 | not played | 0.377 / 0.643 |

On the CPU option B costs × 1.39 a tick over the even split here, not T71's × 3.6 (tier 1 on CUDA). The probe also
counted, in the first 300 ticks of the 30 cells: unconverged first-game ticks 0 (even split) and 171 (option B), option
B fallback ticks 642, emergency ticks 0 and 0 (a probe count, not a result).

| Group | Batches | Tick cap | Expected ticks | Expected s (8 threads) |
|---|---|---|---|---|
| ctl_tag_fires_3v3 | 1 | 100 | 1 | < 1 |
| ctl_reach_fires_3v3 | 1 | 200 | ~100 | 1 |
| ctl_reference_replay | 1 | 2,400 | ~500 (T50's games all end by tick 434) | ~175 |
| gy | 1 | 2,400 | 500–2,400 (not known before the run) | 240–1,160 |
| ctl_same_seed | 1 | 2,400 | as gy | 240–1,160 |
| ctl_stand_still | 1 | 600 | 600 | ~30 |
| ctl_still_3v3 | 1 | 200 | 200 | ~3 |
| ctl_tiny_tag | 1 | 600 | 600 | ~390 |
| clips (3 cells × 2 games) | | | | ~60 |
| **total** | **8** | **8,900** | | **≈ 1,150–3,000 s ≈ 20–50 min** |

Projection rate in the gate file 0.9 s per batch tick (the slowest measured, 0.643, with about × 1.4 margin for machine
load). Worst case 8,900 × 0.9 × 1.1 + 600 s clip reserve = 9,411 s = 2.61 h; the job's cap is **3.0 effective hours**
(the driver refuses a launch whose protected groups do not fit, QC I3, and re-times from its own gy batch). Launch with
`OMP_NUM_THREADS=8 MKL_NUM_THREADS=8` and not beside another long CPU job (the 1.15 m switch's calibration was stopped
once for CPU oversubscription).

## Launch (the lead launches; not run by the builder)

Task L2.1 (cap 0.0 GPU-h, PROPOSED in `configs/ste_learning.toml`; a CPU job asks 0). `<d>` the launch date; `<sha>`
the gate file's sha256 at launch (`sha256sum configs/ste_l2/optb_1p15_screen_gates.toml`).

```
cd ~/AirStack-starling-max2-dev/svg_training && unset PYTHONPATH && export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
~/miniconda3/envs/env_isaaclab/bin/python scripts/ste_job.py launch --task L2.1 --name optb_screen_1p15 \
  --run-dir runs/<d>_ste_optb_screen_1p15 --min-s 600 --gpu-h 0 --settings configs/ste_learning.toml -- \
  ~/miniconda3/envs/env_isaaclab/bin/python scripts/ste_sweep_l011.py --gates configs/ste_l2/optb_1p15_screen_gates.toml \
  --run-dir runs/<d>_ste_optb_screen_1p15 --cap-h 3.0 --expect-gates-sha256 <sha>
```

`--min-s 600`: the reference replay, the option B batch and the tiny-tag control alone take longer than that at the
measured rates.

After the run: P-b, then the three readings (`scripts/ste_optb_1p15_read.py --run-dir <run>`), into
`records/<d>_ste_optb_screen_1p15_record.md` (INFO) and a ledger row; evidence (results.md, controls.json, gates.toml,
the readings, the clips) under `records/evidence/`.
