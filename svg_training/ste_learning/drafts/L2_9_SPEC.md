INTERNAL · spec of task L2.9 (the ratio test with position noise, R70 point 3), written before any of its runs; FROZEN by the lead's review 2 Dec 2026 before the main launch (section at the end; gate file sha256 5e06cce7) · links: [HG_TASK_PLAN.md](HG_TASK_PLAN.md) "L2.8c" and "L2.9", [RATIO_TEST_SPEC.md](RATIO_TEST_SPEC.md) (T114's spec, the shape this test keeps), [L2_10_SPEC.md](L2_10_SPEC.md), [record T114](../../records/2026-12-01_ste_ratio_test_record.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R68, R69, R70

Written 2 Dec 2026 by the STE architect/engineer (Opus agent) on branch `l29-prep`, before any run of L2.9. CPU checks
only (the gate files loaded, the R70 scan, a start-draw check and a test-size CPU run of the main gate file in
`tests/test_ste_l29.py`); no GPU, no Isaac, nothing launched. Paths from `svg_training/`. Labels: FIXED (a ruling),
MEASURED (a record or file), PROPOSED (with a reason), OPEN (the lead's or owner's), UNVERIFIED (not checked).

Why a sibling file and not a section of RATIO_TEST_SPEC.md: that file is T114's spec of record, cited by T114's gate
file, record and tests; L2.9 is a new run with its own gate files, pilot and cap rule, as L2.10 has its own spec.

# L2.9: the ratio test with position noise (INFO)

## In plain words
- T114 asked, for every team size up to 5 Guard v 3 Strike, how many Guard drones the best scripted Guard team needs to
  hold the zone in at least half its games against every scripted Strike team. It played a game without position noise.
- L2.9 asks the same question again with tier 1's 1 cm position noise on (the commander reading the noisy estimate, as
  on the real drone) and with the five new height scripts: three Guard scripts that fly at the height of the attacker
  they mark and two attackers that change height late.
- The answer decides where route 1 training is needed (R70 point 5): a size no script defends goes to training.
- It runs on the RTX 5090. First two known cells of T114 are replayed (K1), then a short pilot times every size, the cap
  is set from the pilot and announced, then the full run. About 2 GPU-h expected, under 4 at most.

## Question
For each number of Strike drones x = 1, 2, 3: the smallest number of Guard drones n = 1..5 such that the best of the
nine scripted Guard teams holds at least 50 % of games against every one of the eight scripted Strike teams, in the
blocking game with position noise. Read three ways (every Strike script; without the late scripts; without any
vertical script). INFO only: no gate, no pass mark; the controls are gated (a failed control stops the run and nothing
is read). Tier 1, scripted players, one seed; observed in the training simulator.

## What changes against T114 (FIXED by the plan unless marked)

| | T114 (`configs/ste_l2/ratio_test_gates.toml`) | L2.9 (`configs/ste_l2/ratio_noise_gates.toml`) |
|---|---|---|
| Game | `ratio_1p15_tag_off.toml` (no noise) | `blocking_1p15_noise.toml` (the same game + `[estimate_error]`, σ 0.0099 m / 0.022 m/s, commander reads the estimate) |
| Noise rule | none (frozen pre-R70 file) | `position_noise = "on"`; `noiseless_game_files = ["ratio", "zone_2p4_tag_off"]`, played by controls only |
| Guard scripts | 6 | 9: + `guard_mirror_z`, `guard_mark_edge_z`, `guard_field_z` (`opponents/height_scripts.py`) |
| Strike scripts | 6 (4 at one Strike drone) | 8: + `strike_late_low`, `strike_late_high` (6 at one Strike drone) |
| Cells | 480 | 5 × 54 + 10 × 72 = **990**, 1,000 games each (990,000 games), not trimmed |
| Cells per batch | 36 | 72: each size in one batch (54 at one Strike drone), PROPOSED (plan: "72 cells (or 54) a batch") |
| INFO arms | — | the three `_z` scripts × every Strike script at 2v1, 3v2, 4v3 on the true-state and the 3σ files: 6 groups, 132 cells (below) |
| Controls | reach fires, stand still, same seed, no tags, paired starts, no non-finite | the same, plus K1 (first) |
| Readings | two (with and without `z_up_info`) | three (`[read] late_info`; `z_up_info` gains the late scripts) |
| `[read]` T70 comparison | yes | none (a noisy game is not T70's; optional since L2.8c) |
| Device | RTX 5090 | RTX 5090 (owner, 2 Dec 2026; the plan named the laptop) |
| Cap | 1.2 GPU-h, probes before the gate file | from the pilot (owner, 2 Dec 2026), on the launch command and in `configs/ste_learning.toml` |

## The game and the files
- **Main game** `configs/ste_l2/blocking_1p15_noise.toml` (sha256 `6c784001…`): T114's blocking game (zone 1.6 m, 6.5 m
  arena, tag off, filter 1.10 m on every pair, height band 0.5–1.8 m, 120 s) plus tier 1's nominal estimate error (T63,
  EXPLORATORY), the commander and its filter reading the noisy estimate; the game, zone and scoring read the true state
  (`tests/test_r70_noise_default.py` pins it against its parent).
- **INFO files**: `blocking_1p15_noise_true.toml` (commander reads the true state, as tier 2's PhysicsLayer) and
  `blocking_1p15_noise_3sigma.toml` (both sigmas × 3).
- **Control files** (noiseless, listed in `noiseless_game_files`): `ratio_1p15_tag_off.toml` (K1) and
  `configs/ste_l011/zone_2p4_tag_off.toml` (reach fires). `ste/sweep.py` refuses any non-control group on them.
- **Gate files** (this spec): `configs/ste_l2/ratio_noise_gates.toml` (the test), `ratio_noise_k1_gates.toml` (the K1
  control job), `ratio_noise_pilot_gates.toml` (the pilot). All three say `position_noise = "on"` and pass the R70 scan.

## Sizes, players and cells
- **Sizes: all 15**, `r<n>v<x>`, n = 1..5, x = 1..3, padded slots 5 and 3 as T114.
- **Guard scripts (9)**, in this order (ties go to the earlier, so a parent beats its `_z` script on a tie): the six of
  T114, then `guard_mirror_z`, `guard_mark_edge_z`, `guard_field_z`.
- **Strike scripts (8)**: T114's six, then `strike_late_low`, `strike_late_high`. At one Strike drone sacrifice and
  converge fly as straight and are not played (6 scripts).
- **Starts and seeds**: per size one draw of 1,000 starts from game seed 110000 on CUDA, tiled over the cells (T114's
  starts at every size); players seed + 101 / + 202. The noise block does not touch the start draw: K1's noiseless file,
  the main file and both INFO files draw the same starts at each size (`tests/test_ste_l29.py`, CPU draw; the
  `paired_starts` control checks it on CUDA in the run), so every INFO cell and every K1 cell is paired with its main cell.

## INFO arms (PROPOSED)
The plan asks for "the best `_z` script's cells at 2v1, 3v2, 4v3 on the `true` file and the 3σ file". The best `_z`
script is not known before the run, so all three `_z` scripts are played against every Strike script there: groups
`i_true_<size>` and `i_3sigma_<size>`, 18 cells at 2v1 and 24 at 3v2 and 4v3 each, 132 cells. They use the format's
role `sensitivity` with `strike_start_dz_m = 0` (no offset: `ste/sweep.py:538` leaves the draw untouched), because a
`sweep` group at an existing size would collide with that size in the reader (`scripts/ste_ratio_read.py:82` collects
every sweep group and keys the sizes by team size). The reader never sees them; they are read from `results.json`.
They run last and are **not protected**: if the cap runs short the driver cuts them first (`scripts/ste_sweep_l011.py`
`project_cuts`). Cosmetic: `results.md` titles them "Sensitivity: every Strike drone starts 0 mm higher"
(`scripts/ste_sweep_l011.py:726`) with an empty base column; the record names them INFO arms.

## Controls with known answers (gated: a failure stops the run, exit 6, before any reading)

| Control | Where | Known answer |
|---|---|---|
| **ctl_k1_2v1** (first) | `ratio` (noiseless), 2v1, guard_mirror v strike_high | holds in **0–5** of 1,000 (T114: 0) |
| **ctl_k1_3v2** | `ratio` (noiseless), 3v2, guard_field v strike_straight | holds in **766–870** of 1,000 (T114: 818; ± 3 SD of the difference of two 1,000-game draws, √2 × 12.2 = 17.2 → ± 52) |
| ctl_reach_fires_1v1, _5v3 | `zone_2p4_tag_off` (noiseless), still Guard drones v strike_straight, 200 ticks | a reach in every game |
| ctl_stand_still_1v1, _5v3 | the noisy game, every Guard script v still Strike drones, 600 ticks | zero reaches |
| ctl_same_seed | r5v3's batch played twice | every game equal; closest approach within 1e-6 m (with the noise on, this also checks the estimate-error stream repeats from the seed: the precondition for the 3-D replays) |
| no_tags, tags_one_for_one, paired_starts, no_nonfinite_actions (global) | every game of every group | as T114 |

K1 is `cell_count_band` (`ste/sweep.py:897`, checked at `scripts/ste_sweep_l011.py:348-350`); an unfinished game fails
it, so it plays the full 2,400 ticks.

**How K1 runs (decided, with the code).** The driver's pilot mode cannot play a control:
`scripts/ste_sweep_l011.py:818-881` (`pilot()`) times only the cells of `pilot_cells` (`:884-888`, every Strike script
against `[pilot] guard_order`) on the game of a group named `base` (`:822`), steps them for `warmup_ticks + ticks`, and
never calls `evaluate_controls` (`:308`). So K1 is **its own short control job** before the pilot,
`configs/ste_l2/ratio_noise_k1_gates.toml` (sweep mode, the two K1 groups only, CUDA, seed 110000), and runs **again
first** in the test itself (the same two groups lead the main gate file). Cost: two one-cell batches to 2,400 ticks;
worst case at T114's 36-cell rates 543 s with margin and clip reserve, cap 0.2 GPU-h; expected about 0.02–0.05
(one-cell rate UNVERIFIED). A K1 failure (exit 6) stops L2.9 before the pilot: the game or the code differs from
T114's, and the lead finds out why before anything else runs.

## Reading (pre-registered in `[read]`; `scripts/ste_ratio_read.py`, `ste/ratio.py`)
Unchanged from T114 (spec RATIO_TEST_SPEC.md "Reading"), on the new cells:
- **Hold** = Guard team wins of a cell's 1,000 games, with the **Wilson 95 %** interval.
- **Best Guard script per size (maximin)**: each Guard script's worst hold over the Strike scripts of the reading, its
  hardest Strike script (ties: lower Wilson upper bound, then list order); the best has the highest worst hold (ties:
  higher worst lower bound, then list order).
- **Defended (T114's rule, R68's 50 % line)**: the best script's worst hold has its Wilson lower bound ≥ 50 % (531 of
  1,000 or more); **not defended**: upper bound < 50 % (469 or fewer); **cannot tell** between. The point-estimate word is
  printed beside it.
- **Three readings** (`scripts/ste_ratio_read.py` `readings()`): (1) every Strike script; (2) without `[read] late_info`
  = strike_late_low, strike_late_high; (3) without `z_up_info` = strike_high, strike_low and the two late scripts. Each
  gives the ratio table (smallest defended n per x; larger n not defended flagged) on the lower bound and the point
  estimate.
- **Height caveat**: the reader prints a whole-table caveat whenever a `_z` Guard script or a `z_up_info` Strike script
  is played, so on every table here: height results rest on tier 1's unfitted vertical response (exploratory).
- **How they got through** (over, under, around, clear; T114's thresholds `min_dz_m` 0.05, `clear_margin_m` 0.5) and
  **how busy the filter was**, per size, as T114.
- **INFO arms** (read by hand from `results.json`, written into the record; no word, ratio or training-list entry
  changes). At each of 2v1, 3v2 and 4v3:
  - *The script S*: the best `_z` script, chosen once, **on the main file**: maximin among the three `_z` scripts only,
    over every Strike script played at the size (reading 1: six at 2v1, eight at 3v2 and 4v3), with the reader's tie
    rules. The same S is read in all three files; it is not chosen again per file.
  - *Its cells*: S against each of those Strike scripts on the main, true-state and 3σ files, with Wilson 95 %
    intervals and, per Strike script, the paired difference to the main file (same starts).
  - *S's worst hold per file*: S's lowest hold over that same Strike set, in each file on its own (the hardest Strike
    script may differ between files; each is printed).
  - *S's word per file*: T114's defended rule applied to S's worst hold in that file. This is S's own word, not the
    size's word in the ratio table (the size's best script may be a non-`_z` script).
  - Flag 1, "leans on the commander's input": S's worst hold on the true-state file differs from its worst hold on the
    main file by 0.10 or more (100 of 1,000 games), in either direction.
  - Flag 2, "leans on σ" (EXPLORATORY): S's word is "defended" on the main file and "not defended" or "cannot tell"
    on the 3σ file.
  - A flag goes to the owner beside the result; it changes nothing above.
- **Beside it, INFO**: T114's noiseless words and holds per size (record T114), and the UNREPRODUCED HANDOFF §0 figures
  replaced by these.
- **Withholding**: any control not PASS, or a cut or stopped sweep group: no word, no ratio (reader rule). A cut INFO arm
  only removes that arm's INFO lines.

## What would change the decision (which sizes go to training; R69, R70 point 5)
R69 named Guard teams that cover height at 2v1, 3v2 and 4v3 as the training target; R70 point 5: route 1 training only
where the scripts fail, "likely 4v3 plus a 2v1 control". Pre-registered here (PROPOSED), for each of 2v1, 3v2, 4v3, on
reading 1 and the Wilson lower bound:

| L2.9 says at the size | Then |
|---|---|
| defended | no route 1 training at that size; the best script is its scripted baseline. The smallest such R69 size may still be trained as R70's control (the training spec decides) |
| not defended or cannot tell | the size goes on the training list |
| reading 1 fails, reading 2 defended | the failure is the late-switch attackers: the training opponent pool must hold both late scripts |
| reading 2 fails, reading 3 defended | the failure rests on strike_high / strike_low, i.e. on tier 1's unfitted vertical response: the owner decides whether to train before the vertical fit (L1.3) |
| L2.10's reading 4 fired at the size (tier 2 ≥ 0.10 below tier 1 for the `_z` script against high or low) | the word is marked "tier 1 only"; training at that size goes to the owner |
| the size fails only through cells where L2.10 found tier 2 more than 0.10 ABOVE tier 1 (the `_z` script against the vertical or late Strike scripts: 2v1 high/low/late, 3v2 high/low/late; T117-T119) | marked "tier 1 pessimistic" (added before launch on the Opus advisor's read, 2 Dec 2026); training at that size goes to the owner |

"Fails" = not defended or cannot tell. Rows 3 and 4 add to row 2 (the size is on the training list either way); they
say which attackers the training pool must hold. No other case exists: readings 2 and 3 drop Strike scripts from
reading 1 (3's dropped set contains 2's), and over fewer Strike scripts every Guard script's worst hold can only rise,
so the best script's worst hold can only rise; at 1,000 games the Wilson lower bound rises with the count. A size
defended in reading 1 is therefore defended in readings 2 and 3, and one defended in reading 2 is defended in reading 3.
The control-size line of row 1 is not an L2.9 outcome: L2.9 supplies the word, the training spec names the control.

So the expected outcome (4v3 trained, 2v1 a control) changes if 4v3 is defended (no 4v3 training), if 2v1 or 3v2 is not
defended (they join), or if every failure sits in reading 2 or 3 (the training target becomes the late or vertical
attackers, or waits for the fit). The other 12 sizes feed only the ratio table.

## Pilot and cap (owner, 2 Dec 2026: "L2.9 cap comes from its pilot")
**Why a pilot file.** `pilot()` needs a group named `base` (`scripts/ste_sweep_l011.py:822`). The main gate file has
none, and naming one of its sizes `base` would title it "base case: 3v3, tag 1.6 m…" in the driver's figures
(`scripts/make_ste_l011_figures.py:103-106`). So the pilot runs `configs/ste_l2/ratio_noise_pilot_gates.toml`, whose
`[players]`, `blocking` game, `[pilot]` and clip reserve equal the main file's (tested).

**The pilot.** `--pilot`, RTX 5090, alone on the GPU (owner's rule: short pilots and speed measurements alone),
`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`. At each of the 15 sizes, 72 cells × 1,000 games (all nine Guard
against all eight Strike scripts; at one Strike drone the two duplicates are timed too, so the 54-cell batches there are
charged at the 72-cell rate, about a third high), 20 warm-up ticks then 120 timed ticks. Writes seconds per tick, game-
steps per second and peak reserved memory per size (`pilot.json`, `pilot.md`; the pilot.md projection covers only the
pilot file's own `base` group and is not read). Expected about 0.07 GPU-h; cap 0.2.

**The projection table (filled from the pilot, before the first launch).** For each size: the pilot's seconds per tick
× 1.5, rounded up to three decimals (T114's rule; 1.5 covers the later ticks, MEASURED × 1.47 slower at 5v3 in T114's
probe), one line per size with the measured value in a comment. This is the only edit to the main gate file after the
pilot; it is a time estimate, not a gate. Until it is filled, the driver refuses the main file
(`require_projection = true`, `scripts/ste_sweep_l011.py:190-192`, tested).

**The cap of the test (the rule, fixed now).**
`cap_main_h` = (Σ over every batch of the plan of its tick cap × the filled rate of its size) × 1.1 + 600 s, in hours,
rounded up to 0.1. That is exactly the driver's own launch check (`project_cuts`, `scripts/ste_sweep_l011.py:409`):
below it the driver cuts the INFO arms, below the protected groups alone it refuses (tested). The plan has 59,200
batch-ticks (15 sizes × 2,400, same seed 2,400, K1 2 × 2,400, reach fires 2 × 200, stand still 2 × 600, INFO arms
6 × 2,400); every batch is charged as a full 72-cell batch, so K1 and the INFO arms are charged high. Computed with
`project_grid(<main file>, <the pilot's points>)` after the table is filled:

```
PYTHONPATH=source:scripts $PY -c "import json, ste_sweep_l011 as d; from svg_training.ste import sweep; \
g = sweep.load_gates('configs/ste_l2/ratio_noise_gates.toml'); \
t = g.projection['seconds_per_batch_tick']; pts = [{'size': s, 'cells': 72, 'seconds_per_tick': v} for s, v in t.items()]; \
print(d.project_grid(g, pts)[0]['with_margin_gpu_h'])"
```

**The task cap.** L2.9's line in `configs/ste_learning.toml` = K1 job used + pilot used + `cap_main_h` + the 3-D clip
job's cap (0.75, below), announced to the owner before the launch (plan), with the hours left for training.
**Stop and ask** instead of announcing if the task cap comes out above 4.0 GPU-h (the plan's upper guess) or the pilot's
peak reserved memory at 5v3 is above 8 GiB (room for a sibling job); the cheaper options then: 500 games per cell, the
INFO arms only at 4v3, or 36 cells a batch (each a gate-file change before any run, re-pinned).

**Sharing the GPU.** The rates come from a solo pilot, so the test runs alone too. Beside a sibling job
(`--allow-siblings`) the slowdown is unmeasured (UNVERIFIED): the lead either runs it alone or announces a cap × 1.5.

## GPU-hours on the RTX 5090 (projection; nothing measured for L2.9 yet)
Expected: T114's 2,188 s scaled by the cell-weighted per-tick cost (T114's 36-cell probe rates, linear in games:
× 2.30 for 990 + 72 same-seed + 132 INFO + 2 K1 cells against T114's 480 + 36, each cell weighted by its size's
per-cell rate; the plain cell count gives 1,196 / 516 = 2.32): about 5,000 s. Noise and the `_z`
scripts add work per tick (UNVERIFIED; the pilot measures it). Ceiling: the cap rule with T114's probe rates × 2 (× 2.25
at one Strike drone) standing in for the pilot: 8,175 s × 1.1 + 600 s = 9,593 s = 2.665 h (the driver's
`project_grid`, 28 batches), 2.7 rounded up.

| Job | Expected | Ceiling |
|---|---|---|
| K1 control job (`ratio_noise_k1_gates.toml`) | 0.02–0.05 | 0.2 (worst case 0.15) |
| Pilot (`ratio_noise_pilot_gates.toml`, `--pilot`) | about 0.07 | 0.2 |
| Test (`ratio_noise_gates.toml`) | about 1.4 (1.2–2.0) | from the pilot; about 2.7 by the stand-in rates |
| 3-D clip job (below) | 0.3–0.5 | 0.75, PROPOSED |
| Reader, 2-D clips | 0 (CPU) | 0 |
| **L2.9** | **about 1.9** | **about 3.85** |

Budget (owner, 2 Dec 2026, not yet committed): L1 + L2 13.0 GPU-h, 5.054 used before L2.10, L2.10's cap 1.6: 6.35 left
for L2.9 and training. After L2.9: about 4.4 expected, 2.5 at the ceiling. The design note asked about 6.7 for
training: the training cap ruling (plan, design note decision 4) is still needed.

## Videos (STANDARDS §8; owner, 1 Dec 2026: "record videos 2D and 3D of the best runs/policies")
**2-D (CPU, the clip seed 680000's own starts, the noisy game, top-down with the height panel):**
1. Driver's own clips, fixed in `[clips]`: 3v2, `guard_field_z` v strike_high, `guard_field_z` v strike_late_low and
   `guard_field` v strike_high, 2 games each (the first is drawn).
2. Reader's clips (T114's rule, `[read] clip_*`): per size the best Guard script (reading 1) against its hardest Strike
   script, the first reach and the first hold among 4 clip games.
3. Extra 2-D set (plan "L2.9"), fixed now: at 2v1, 3v2, 4v3, the best `_z` script (as for the INFO arms) against
   strike_high, strike_low, strike_late_low and strike_late_high, and the parent of that script against strike_high;
   first reach and first hold among 4 clip games each. **Tool not built**: the reader draws only its own pick; a
   post-read step reusing `viz/replay.record_games` / `render_replay` is needed (open question 3).

**3-D (Isaac Lab renderer, top view and 3-D view, MP4 + GIF), about six, from the run's own counted games.** Pick rule,
fixed now, per size in 2v1, 3v2, 4v3: the best `_z` script's hardest cell (reading 1; ties as the reader):
(a) its lowest-index held game; (b) its lowest-index reached game; if that cell has no reach, instead the parent
script against strike_high, its lowest-index reached game whose pass label is over or under (else its lowest-index
reached game): the pass the `_z` scripts are meant to stop. Six games; a cell with no hold gives one game. The chosen
size's batch is replayed on CUDA and every game checked against the record (`viz/replay3d.capture_batch`,
`check_against_record`, as `scripts/ste_vid1_capture.py`), then drawn (`viz/replay3d.save_trajectory`,
`scripts/make_ste_3d.py`), holds at every 4th tick with the speed in the caption (as L2.10). Needs `ctl_same_seed` PASS.
**Tool not built** for a ratio run (RATIO_TEST_SPEC.md "Clips" costed it at about 200 lines plus tests); until it is
built and run, the record says the 3-D clips are pending. Cost about 0.2 h replays (three batches at 72 cells) + about
0.25 h rendering.

## Order and launch (the lead launches; nothing here was run)
0. Before any launch: L2.9 in `TASK_IDS["L2"]` (`source/svg_training/ste/config.py:42`) and a cap line in
   `configs/ste_learning.toml` `[budget_l1_l2.task_cap_gpu_h]` (first 0.4 = K1 job + pilot), with its test. Without
   it `scripts/ste_job.py launch --task L2.9` is refused, and the pilot raises `KeyError` after measuring, before it
   writes `pilot.json` (`scripts/ste_sweep_l011.py:875`, `:891-896`). One Sonnet review of this spec and the gate files.
1. `nvidia-smi`: no other GPU job. K1 job:
```
unset PYTHONPATH; PY=~/miniconda3/envs/env_isaaclab/bin/python
env -u CUDA_VISIBLE_DEVICES PYTHONPATH=source PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True $PY scripts/ste_job.py \
  launch --task L2.9 --name ratio_noise_k1 --run-dir runs/<d>_ste_ratio_noise_k1 --min-s 30 --gpu-h 0.2 \
  --settings configs/ste_learning.toml -- $PY scripts/ste_sweep_l011.py --gates configs/ste_l2/ratio_noise_k1_gates.toml \
  --run-dir runs/<d>_ste_ratio_noise_k1 --cap-h 0.2 --expect-gates-sha256 <sha>
$PY scripts/ste_job.py wait ratio_noise_k1      # DONE exit=0, both K1 PASS, before step 2
```
2. Pilot (alone on the GPU), the same line with `--name ratio_noise_pilot`, `--run-dir runs/<d>_ste_ratio_noise_pilot`,
   `--gates configs/ste_l2/ratio_noise_pilot_gates.toml --pilot`, `--gpu-h 0.2 --cap-h 0.2`, `--min-s 30`.
3. Fill `[projection.seconds_per_batch_tick]` from `pilot.json`; compute `cap_main_h`; raise L2.9's line; commit; announce
   the cap to the owner (or stop and ask, above). Advisor read (an Opus agent, plan step 3) before the launch.
4. Test: the K1 line with `--name ratio_noise_test`, `--run-dir runs/<d>_ste_ratio_noise_test`,
   `--gates configs/ste_l2/ratio_noise_gates.toml`, `--gpu-h <cap_main_h> --cap-h <cap_main_h>`, `--min-s 1800`, the
   filled file's sha256.
5. Reader (CPU): `PYTHONPATH=source $PY scripts/ste_ratio_read.py --run-dir runs/<d>_ste_ratio_noise_test`; the INFO arm
   table, the extra 2-D clips and the 3-D job (its own launcher job, `--gpu-h 0.75`) once their tools exist.
6. Two Sonnet reviewers (numbers against the run files; completeness), record, ledger rows, status, videos.

Stop rules: a failed control stops its job (exit 6) and nothing after it is launched; the noise rule refuses a gate file
before any game (exit 2); a gate file whose sha256 changed after its first launch is refused (a new pin, a new run
folder); projected GPU-h above the announced cap stops and asks; a change outside `svg_training/` stops and asks.

## What it cannot show
Real flight; the real vertical response (tier 1's is not fitted; the flight-log request is pending); observation noise
(the scripts see exact positions, so the `_z` results are optimistic); attackers that adapt (scripts are not best
responses: trained Strike teams may need more Guard drones); tier 2 (L2.10 checks three sizes); other arenas, speeds,
start layouts or filter options; σ beyond one value per axis (EXPLORATORY, bracketed at × 3 only at three sizes). One
seed and one start set per size; no multiplicity correction over 990 cells. Observed in the training simulator only.

## Open questions for the lead
1. Adding L2.9 to `TASK_IDS` and `configs/ste_learning.toml` (step 0) is left to the lead: L2.10's work edits the same
   lines, and the cap line follows the owner's 2 Dec ruling, not yet committed. It blocks the first launch (the K1 job
   too: `ste_job.py launch --task L2.9` is refused, and `--pilot` raises `KeyError` in `gates_cap_h` before it writes
   `pilot.json`). The L1 + L2 task caps sum to 12.3 of 13.0 today and the loader refuses a sum above the phase cap
   (`ste/config.py:204`): L2.9 at 0.4 alone fits (12.7), L2.9 at 0.4 with L2.10 at 1.6 does not (14.3), so the line
   lands with the lead's rebalance of the finished tasks' caps to their used hours (5.054 before L2.10).
2. 72 cells a batch is the plan's choice; the filter's early stop is batch-wide, so a larger batch may iterate more
   sweeps per tick. The pilot measures only 72. Measure 36 as well (one more line in `[pilot]`, about 0.05 GPU-h)?
3. The extra 2-D clips and the 3-D clips need a post-read tool (about 200 lines plus tests), not needed for the launch.
4. The INFO arms print under the driver's "sensitivity" heading; a two-line driver change could label a zero-offset
   sensitivity group "INFO arm". Worth it, or the record explains?
5. The K1 band on the RTX 5090 replays T114's own starts, so an exact count (0 and 818) is likely; the band is kept as
   the plan wrote it.

## Lead's review (2 Dec 2026, RTX 5090, before the main launch): frozen
- **Reviews.** One Sonnet review of this spec and the three gate files (6 findings, one fix round, commit `f8fc33e4` before
  the merge). Opus advisor agent before launch (not the built-in tool): GO with three spec changes, applied here; the gate
  file did not change for them.
- **Done before the main launch.** K1 job PASS (0 and 818 holds, T114's exact counts on this machine;
  `runs/2026-12-02_ste_l29_k1`, RTX 5090 only). Pilot (`runs/2026-12-02_ste_l29_pilot`): 37.7-185.5 ms per tick at 72
  cells, peak reserved 1.88 GiB at 5v3; the main file's `[projection.seconds_per_batch_tick]` filled from it (× 1.5,
  rounded up) before the first launch: gate file sha256 `5e06cce7`. Driver projection of the plan: 7,272 s = 2.02 h worst
  case; × 1.1 + 600 s = 2.39 h. **Cap: 2.4 GPU-h** (the lead's, from the pilot; R71). Expected about 1.3 h (K1 and the
  INFO arms are charged far above their cost). L2.9 task cap 3.1 (configs/ste_learning.toml): K1 0.2 + pilot 0.2 asked +
  2.4; the 3-D clip job needs a budget line before it launches.
- **Decision table, new row** (above): "tier 1 pessimistic", the reverse of row 5. L2.10 found tier 1 up to 0.38 below
  tier 2 for the `_z` scripts against the vertical and late Strike scripts; a size failing only there goes to the owner.
- **Expected silences, said in advance.** 4v3 is likely "not defended" in every reading (L2.10: `_z` 377-409 of 1,000
  over all five Strike scripts, hardest strike_straight): it is a level-blocking-under-noise gap, not a height gap;
  rows 3 and 4 cannot fire there. The INFO arms' flags will likely stay silent (L2.10's true-state arm moved holds by at
  most 46 games; flag 1 needs 100).
- **Speed check (pre-registered).** r5v3 is the first sweep group after the controls. If its measured mean exceeds 0.279
  s per tick (its table rate, 1.5 × the pilot), the lead stops the job (SIGTERM, resumable) and re-caps before 5v2 and 4v3
  run; the driver also re-projects at every group boundary from measured rates and refuses a protected group that would
  not fit (`scripts/ste_sweep_l011.py` project_cuts).
- Optional K1 4v3 cell not added (needs a re-pin; the 3v2 K1 already shows the game and code equal T114's).

