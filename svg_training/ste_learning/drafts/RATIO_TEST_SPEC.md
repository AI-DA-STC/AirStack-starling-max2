INTERNAL · spec of the blocking game team-size ratio test (owner ruling R68), written before any of its runs; DRAFT until the lead's review freezes it · [../README.md](../README.md); the ruling: [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R68 (and R1/P1, P9, P12, R31, R51)

Written 1 Dec 2026 by the test's builder, before any run of the test. Run by the builder: CPU and GPU timing probes and
a T70 replay probe (scratch scripts in the builder's worktree `runs/`, not committed, not of record), the tests, and a
test-size CPU smoke of the driver and the reader. Not launched.

# The blocking game: scripted team-size ratio test (INFO)

**Why (R68, 1 Dec 2026).** The 1.15 m tag circle is set by the 1.10 m safety filter and is about 7–8 times the drone.
The candidate main game is a **blocking game with no tag**: area denial, the Guard team wins by keeping the Strike team
out of the zone until the clock ends, and the filter's 1.10 m bubble makes a Guard drone a wall (flyable today). The
owner: "find the optimal ratio where n amount of guard drones can successfully defend against x amt of strike drones";
"we cant ignore that the attacker drones might go underneth or above"; "go with the ratio test and record the best
policy". Ruled: full 3-D, no artificial height ceiling (only the lab's real limits); first a scripted ratio test, every
team size up to 5 Guard v 3 Strike, every Guard script against every Strike script; "defended" = the best Guard script
holds at least 50 % (lead's proposal, owner's "yeah"); clips of the best defending script per size. The blocking game
is not yet the main game; the LS2 headroom test and the LS2 build wait; the tag game's results stand as recorded.

**Question.** For each number of Strike drones x = 1, 2, 3: the smallest number of Guard drones n = 1..5 such that the
best scripted Guard team holds at least 50 % of games against every scripted Strike team.

**INFO only: no gate, no pass mark.** The controls are gated (a failed control stops the run and nothing is read).
Tier 1 (fast engine), scripted players only, one seed; observed in the training simulator.

## The game

`configs/ste_l2/ratio_1p15_tag_off.toml` = `configs/ste_l011/tag_1p15.toml` (T50's 1.15 m game) with **one key changed:
`[tag] mode` "nearest_pair_1for1" → "off"**. Every other value is the parent's (`tests/test_ste_ratio_test.py` checks the
file equals its parent but for that key):

- zone radius 1.6 m at the centre of the 6.5 m lab arena (keep-in walls 0.25 m inside); a **reach** = a live Strike
  drone's horizontal position inside the zone circle at any height (the game's own test, `core/game.py`); a **hold** =
  the 120 s clock (2,400 ticks of 0.05 s) ends first;
- Strike drones 0.5 m/s, Guard drones 0.333 m/s; starts `zone_disc_ring` (Guard drones in a disc of 0.8 m round the zone
  centre, 0.98 m at five Guard drones by the team-spacing rule; Strike drones on a ring of 2.75 m), all at 1.2 m height;
- the Starling layer: commander copy, the safety filter on every pair (1.10 m between 3-D centres, even split, 1000
  sweeps, check every 8), fitted PX4 response (exploratory); landing off (no drone is ever out with the tag off);
- **height**: the band 0.5–1.8 m (the lab's goal box, `goal_two_ours.yaml` arena_low/high, MEASURED) is the only height
  limit; Strike drones may climb or descend inside it. `[tag] radius_m` stays 1.15 (not read with the tag off).

With the tag off this file is `configs/ste_l011/tag_off.toml` but for the unread radius, and T70's tag-off game
(`configs/ste_l2/l25_landing_tag_off.toml`) but for the radius and the landing that is inert with no tag (both checked
by the tests).

**Geometry to keep in mind (not a measurement).** Guard scripts command no vertical speed: Guard drones stay near 1.2 m.
A Strike drone directly above or below a Guard drone would need a height gap of at least 1.10 m (2.3 m or 0.1 m), outside
the band. So a Strike drone cannot pass straight over or under a Guard drone here; what height buys it is a closer
pass in plan view (T70, tag off: closest horizontal approach 0.83–0.92 m for strike_high and strike_low against 1.03–1.07 m
for the level scripts). The classification below measures exactly that.

## Team sizes, players and cells

- **Sizes: all 15**, n Guard v x Strike with n = 1..5 and x = 1..3 (`r<n>v<x>` groups). None is dropped: the driver pads
  5 Guard and 3 Strike slots (`pad_guards` 5, `pad_strikes` 3) and every size draws its starts without a miss (probe on
  CUDA, 1,000 starts per size: 0 misses, 0 team-mates closer than the filter distance).
- **Guard scripts (6):** guard_parked_centre (one Guard drone flies to the centre; two or more hold their starts, the
  "still" team), guard_parked_ring (a ring at 0.8 m, 0.81 m at four, 0.98 m at five), guard_mark_edge (on the zone edge
  between the centre and the Strike drone it marks, Guard i marks live Strike drone i mod S), guard_mark_inside (the same
  at 0.6 × radius; the sixth Guard script of `opponents/scripted.py`, not in the study's eleven; R68 says every Guard
  script), guard_mirror (a ring at 1.2 × radius, copying the marked drone's sideways speed), guard_field (the edge point
  facing the nearest Strike drone, pushed off team-mates). Not played: `zero` (= guard_parked_centre at two or more Guard
  drones) and `random`.
- **Strike scripts (6):** strike_straight, strike_flank, strike_high (climbs to 1.7 m first), strike_low (descends to
  0.6 m first), strike_sacrifice, strike_converge. With one Strike drone sacrifice and converge fly exactly as straight
  (L0.11's test) and are not played: 4 Strike scripts at x = 1.
- **Cells:** every Guard script against every Strike script at each size: 24 cells at x = 1, 36 at x = 2 and 3; 5 × 24
  + 10 × 36 = **480 cells**, **1,000 games per cell** (480,000 games), each size's cells in one batch of up to 36,000
  games (36 cells per batch).
- **Starts:** per size, the sweep's paired-starts draw (`ste/sweep.SweepGame`): one draw of 1,000 starts from the game
  seed 110000 on the run's device, from the game file's start mode, tiled over the size's cells. So every cell of a size
  meets the same 1,000 starts (the `paired_starts` control checks one start set per size), and two sizes meet different
  starts. On CUDA the 3v3 draw is T44's own start set (sha256 `5aeba7ab…`, the set T50, T70 and the option B screen
  played; probe 1 Dec 2026). Player seeds: game seed + 101 (Guard), + 202 (Strike), as every sweep.

## Controls with known answers (gated: a failure stops the run, exit 6, before any reading)

| Control | Where | Known answer |
|---|---|---|
| ctl_reach_fires_1v1, _5v3 | zone 2.4 m tag-off file (T44's), still Guard drones v strike_straight, 200 ticks | a reach in every game (the zone test fires) |
| ctl_stand_still_1v1, _5v3 | the blocking game, every Guard script v still Strike drones, 600 ticks | zero reaches |
| ctl_same_seed | r5v3's batch played twice | every game equal (outcome, end step, tags, Strike drones left, starts exact; closest approach within 1e-6 m on CUDA) |
| no_tags (global, new) | every game of every group | zero tags (the tag never fires) |
| tags_one_for_one, paired_starts, no_nonfinite_actions (global) | every group | as in every sweep |
| **ctl_t70_replay** (its own CPU job, run first) | T70's 12 tag-off cells (2 parked Guard scripts × 6 Strike scripts, 3v3) on T44's 1,000 starts, the blocking game file | **every game equals T70's** (outcome, end step, tags, Strike drones left) |

The T70 replay is the "cell that replays a known reference": T70's `ctl_tag_off_landing` group (records/
2026-11-24_ste_l25_screen_record.md) played this game but for the unread tag radius (1.6 m) and the inert landing, on the
CPU. It cannot sit in the 15-size GPU file: the driver's `[reference]` plays every group of a gate file from the
reference's 3v3 starts, and on CUDA the replay would need tolerances. So it is a CPU job of its own
(`configs/ste_l2/ratio_t70_replay_gates.toml`, reference `configs/ste_l2/t70_tag_off_reference.npz`, made from T70's run
folder by `scripts/ste_l012_reference.py --variants ctl_tag_off_landing --as-variant ratio`). Builder's probe: the 12 cells
to 300 ticks equal T70's in all 12,000 games; a unit test replays two cells to 300 ticks. The GPU run's own 3v3 parked
cells are also compared with T70's (INFO, CUDA tolerances 10 / 20 games, the reader's T70 table), not gated.

## Recording added to the driver (recording only: no game changes)

`ste/sweep.py` (`SweepGame`, `pass_update`, `PASS_KEYS`), for every sweep from now on, over each slot's first game:

- **the pass record**, per Strike drone [N, S]: its closest 3-D approach to any live Guard drone (`pass_d3_m`), and at
  that tick the horizontal distance (`pass_dh_m`) and the height difference, Strike minus Guard (`pass_dz_m`), to that
  Guard drone; and `reached`: the drone was inside the zone on the step its first game ended (the drone that reached).
  Computed from the end-of-step positions before the auto-reset;
- **busy**: `filter_active_ticks`, the first game's ticks on which the safety filter corrected any drone
  (`info["filter_corrected"]`), beside the convergence counts the driver already records (unconverged, emergency,
  option B fallback);
- **no_tags**: a global control, zero tags in every game.

Recording changes no result: T70's cells replay game for game with it on (`tests/test_ste_ratio_classify.py`), and the
recorder equals a numpy oracle in real games.

## Reading (pre-registered in the gate file's `[read]`; `scripts/ste_ratio_read.py`, `ste/ratio.py`)

**Hold** of a cell = Guard team wins of its 1,000 games (an unfinished game is not a hold; with the 2,400-tick cap equal to
the clock every game finishes), with the Wilson 95 % interval.

**Best Guard script per size (maximin).** For each Guard script, its worst hold over the Strike scripts played at that
size, and that Strike script (its hardest; ties to the lower Wilson upper bound, then the list order). The best Guard
script has the highest worst hold (ties to the higher worst lower bound, then the list order). This is "the best Guard
script holds against every Strike script".

**"Defended" (R68's line, 50 %): read on the Wilson 95 % lower bound.** Pre-registered:

- **defended**: the best Guard script's worst hold has its Wilson 95 % lower bound ≥ 50 %;
- **not defended**: its upper bound < 50 %;
- **cannot tell**: the interval holds 50 % (at 1,000 games: 470 to 530 holds, 47.0 % to 53.0 %; 531 holds is the first "defended", 469 the highest "not defended"; corrected before the run after QC).

Why the lower bound and not the point estimate: the best Guard script is the highest of six worst cases on one seed and
one start set, which pushes its point estimate up; calling a size defended only when the data exclude a hold below 50 %
keeps that selection from making the call. The point-estimate word ("defended" at ≥ 50 %) is printed beside it in every
table, so the owner's literal line is visible too.

**The ratio table**, per x: the smallest n that is "defended"; "none up to 5" if none; and any larger n that is **not**
defended (a non-monotone row: with scripted players more Guard drones can do worse, for example guard_mark_edge
stacking several Guard drones on one Strike drone). Shown four times: on the lower bound and on the point estimate,
with every Strike script and **without strike_high and strike_low** (tier 1's vertical response is not fitted:
`z_up_info`; a row that changes without them leans on that unfitted response).

**How the Strike drones got through** (each Strike drone that reached, at its closest 3-D approach to any Guard drone in
its game; `ste/ratio.classify_passes`, thresholds in `[read]`, PROPOSED):

- **clear**: no Guard drone came within 1.10 + 0.5 = 1.60 m in 3-D (unopposed: the Guard team was elsewhere);
- **over** / **under**: in plan view inside the filter distance of that Guard drone (horizontal distance < 1.10 m: a flat
  wall of bubbles would have stopped it) and at least 0.05 m above / below it;
- **around**: every other reach (beside a Guard drone, through a gap between two, or level with one, a filter breach
  included).

Counts of reaching drones and shares, per size over all cells, over the best Guard script's cells and its hardest cell,
and per cell. Hand-made trajectories pin the rule (`tests/test_ste_ratio_classify.py`: 0.98 m in plan and 0.5 m higher
is over, 0.5 m lower under, 1.15 m beside around, 4 m away clear, 1.0 m in plan at the same height around, 3 cm higher
around, no reach unlabelled).

**How often the filter was busy**, per size over all cells: ticks on which the filter corrected any drone (share of game
ticks) and games with one; ticks and games with an unconverged filter call; ticks and games with the push-apart
emergency action.

**Figure:** `figures/ratio_heatmap.png`, the best Guard script's worst hold by Guard drones (columns) × Strike drones
(rows), each square with the hold, the word and the script; every Strike script beside without high/low.

**Withholding:** if any control is not PASS, or the run stopped before every cell was played, no word and no ratio is
written; the numbers are listed as not read. "Observed in the training simulator"; never "validated".

## Clips

- **The driver's own clips** (STANDARDS §8, chosen now): 3v3, guard_mark_edge v strike_high and guard_mirror v
  strike_flank, two games each, CPU, clip seed 680000.
- **The reader's clips** (R68: "clips of the best defending script per size"): for each of the 15 sizes, the best Guard
  script against its hardest Strike script, `clip_games` = 4 games on the CPU from the clip seed 680000 (their own starts,
  never the scoring starts), the first reach and the first hold, each if one exists: 2-D top-down GIFs with the height
  panel (`viz/replay.py`, as the sweep's clips), `videos/ratio_<size>_<guard>_v_<strike>_<reach|hold>.gif`. Illustrative
  games of the cell, not the run's own games.
- **3-D Isaac Lab clips: feasible with existing tooling, not built here (pending).** The path exists:
  `viz/replay3d.capture_batch` plays a recorded sweep batch again on the run's device keeping chosen games and
  `check_against_record` proves them equal to the run's own (as `scripts/ste_vid1_capture.py` does for L0.11), then
  `viz/replay3d.save_trajectory` and `scripts/make_ste_3d.py --replay` / `--encode` draw them from two cameras. What it
  would take: a post-step script (about 200 lines plus tests) that picks the key games from the run's per-game arrays
  (proposed: for each x, the best Guard script's hardest cell at the smallest defended n and at n − 1, one reach and one
  hold: about 3–6 games), replays each chosen size's batch (up to 2,400 × 0.13 s ≈ 5 min at 5v3 on the RTX 5090), and
  renders 0.1 s per tick per camera (a 120 s hold ≈ 8 min for two cameras, a reach ≈ 1 min). About 0.3–0.75 GPU-h for
  3–6 games. Until it is built and run, the record says the 3-D clips are pending.

## What it supports and what it does not

**Supports:** with scripted players in tier 1 at the 1.15 m game's settings with the tag off, at each team size up to
5v3, how well the best of the six scripted Guard teams holds against the hardest of the scripted Strike teams; the
smallest scripted Guard team that holds at least half its games (on the lower bound); how reaches happen (over, under,
around, unopposed) and how busy the filter is.

**Does not support:** what trained Guard drones need (trained teams may need fewer; trained Strike drones may need more
Guard drones: scripts are not best responses); tier 2 or flight (tier 1's vertical response is not fitted, `z_up_info`;
on the physics drone a 1 mm offset flipped over/under outcomes, T13); other arenas, zones, speeds or start layouts; a
decision to switch the main game (R68: the blocking game is the candidate, not yet switched); the tag game's results
(they stand). One seed and one start set per size; no multiplicity correction across 480 cells. Scripted players decide
every 0.05 s tick (L011-F1).

## Device and time

**GPU (RTX 5090) for the test**, CPU for its control job. Probes, 1 Dec 2026 (not of record; remote-desktop service the
only other GPU process): seconds per batch tick, 36 cells × 1,000 games (24 at one Strike drone), ticks 20–120:

| x \ n | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | 0.0143 | 0.0191 | 0.0261 | 0.0312 | 0.0395 |
| 2 | 0.0268 | 0.0345 | 0.0416 | 0.0516 | 0.0810 |
| 3 | 0.0324 | 0.0403 | 0.0483 | 0.0747 | 0.0884 |

A later window (ticks 300–900) ran × 1.47 slower at 5v3 (0.130), × 1.41 at 5v1, × 1.0–1.07 at 1v1, 1v3, 3v1, 3v3. The
gate file's projection = these × 1.5, rounded up. **Memory:** without `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`
PyTorch's cache reserved up to 29.7 GiB of the 32 GiB (allocated under 0.4 GiB); with it the peak reserved was 1.0 GiB at
5v3 and the rates did not change. Launch with it.

| Job | Worst case | Expected | Ask |
|---|---|---|---|
| GPU test (`ratio_test_gates.toml`) | 15 sweep batches 2,357 s + same seed 319 s + controls 124 s = 2,800 s, × 1.1 + 600 s clip reserve = 3,680 s = **1.02 h** | **about 0.5–0.75 GPU-h** (1,559 s at the early rates if every batch plays its full clock, as any cell with a time-out makes it; later ticks up to × 1.47 slower at five Guard drones; plus about 2 min of driver clips) | `--gpu-h 1.2`, `--cap-h 1.2` |
| CPU control job (`ratio_t70_replay_gates.toml`) | 2,400 × 0.2 × 1.1 + 300 s = 828 s = 0.23 h | about 4–5 min (measured 0.107 s per tick, 8 threads) | `--gpu-h 0`, `--cap-h 0.5` |
| Reader (CPU) | | about 10–15 min with the 15 sizes' clips (probe, 5v3, 4 threads: 4 clip games to the 2,400-tick clock recorded in 31 s, a reach GIF drawn in 2 s; a 120 s hold GIF has 300 frames); seconds with `--no-clips` | 0 |

On 8 CPU threads the whole test would take about 3–4 h (extrapolated, not measured: CPU probe: 0.107 s per tick for 12,000 games at 3v3; 36,000
games at up to eight drones are slower), hence the GPU. Task **L2.7** (this test), cap **1.2 GPU-h, PROPOSED** in
`configs/ste_learning.toml` [budget_l1_l2] (L1 + L2 used 4.45 of 13.0 on 1 Dec 2026; the task caps then add up to 12.3).

## Launch (the lead launches; not run by the builder)

`<d>` the launch date; `<sha>` each gate file's sha256 at launch (`sha256sum configs/ste_l2/<file>`). From
`~/AirStack-starling-max2-dev/svg_training` after the merge, `nvidia-smi` showing no other training job:

```
unset PYTHONPATH; PY=~/miniconda3/envs/env_isaaclab/bin/python
# 1. the CPU control job (T70's tag-off cells replayed game for game), first
env -u CUDA_VISIBLE_DEVICES PYTHONPATH=source OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 $PY scripts/ste_job.py launch \
  --task L2.7 --name ratio_t70_replay --run-dir runs/<d>_ste_ratio_t70_replay --min-s 120 --gpu-h 0 \
  --settings configs/ste_learning.toml -- $PY scripts/ste_sweep_l011.py --gates configs/ste_l2/ratio_t70_replay_gates.toml \
  --run-dir runs/<d>_ste_ratio_t70_replay --cap-h 0.5 --expect-gates-sha256 <sha>
$PY scripts/ste_job.py wait ratio_t70_replay          # DONE exit=0 and controls.json ctl_t70_replay PASS before step 2
# 2. the GPU test
env -u CUDA_VISIBLE_DEVICES PYTHONPATH=source PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True $PY scripts/ste_job.py \
  launch --task L2.7 --name ratio_test --run-dir runs/<d>_ste_ratio_test --min-s 900 --gpu-h 1.2 \
  --settings configs/ste_learning.toml -- $PY scripts/ste_sweep_l011.py --gates configs/ste_l2/ratio_test_gates.toml \
  --run-dir runs/<d>_ste_ratio_test --cap-h 1.2 --expect-gates-sha256 <sha>
$PY scripts/ste_job.py wait ratio_test
# 3. the reading and the clips (CPU)
PYTHONPATH=source $PY scripts/ste_ratio_read.py --run-dir runs/<d>_ste_ratio_test
```

`--min-s 900`: the 15 batches alone take longer than that at the measured rates. After the run: the record
`records/<d>_ste_ratio_test_record.md` (INFO) with the ratio table, the heat map and the clips, a ledger row per job,
evidence (results.md, controls.json, gates.toml, ratio_readings.md/.json, the figure, the clips) under
`records/evidence/`.
