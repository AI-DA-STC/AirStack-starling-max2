INTERNAL · FROZEN 2 Dec 2026 (lead, after review; freeze notes at the end) · task L2.11 strike-dwell sweep (ruling R75) · [DISCUSSION R75](../DISCUSSION_2026-11-19_20.md)

v2 spec of task L2.11 "Strike-dwell sweep" (owner ruling R75), written before any of its runs, by the
ste-architect (read-only; CPU reading only, nothing run) · links: [L2_9_SPEC.md](L2_9_SPEC.md) (the shape kept),
[record L2.9](../../records/2026-12-02_ste_l29_ratio_noise_record.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R68-R75

Paths from `svg_training/` in the dev worktree `~/AirStack-starling-max2-dev/svg_training` (the only tree any step runs
from). Labels: FIXED (a ruling or the lead's decision), MEASURED (a record or file), PROPOSED (with a reason), OPEN (the
lead's or owner's), UNVERIFIED (not checked). Tier 1, scripted players; observed in the training simulator.

# L2.11: the strike-dwell sweep (INFO)

## Question (FIXED, R75)
With `[partner_rules] win_steps_in_zone` = N (a Strike drone must stay inside the zone circle N consecutive ticks; its
count resets on leaving or dropping out; the Strike team wins on the tick any live Strike drone reaches N), N = 10, 20,
40 (0.5, 1.0, 2.0 s) beside N = 1 (today's game): how does L2.9's defended map change, and does a dwell make 4v3
defendable by the scripted Guard teams? Everything else is L2.9's: blocking game, tag off, position noise on, L2.9's
starts (seed 110000, so cells pair game by game), nine Guard and eight Strike scripts, 15 sizes, 1,000 games a cell,
L2.9's "defended" (reading 1, Wilson 95 % lower bound of the best Guard script's worst hold >= 50 %, i.e. >= 531 of 1,000).
INFO: no gate on the outcome; the controls and the checks below are gated. All three N run, N = 40 first (FIXED).

## What exists (MEASURED, with the code)
- The key exists (`core/game_config.py:36`, every game file, e.g. `configs/ste_l2/blocking_1p15_noise.toml:49`) and is
  refused unless 1 (`core/game.py:89-90`). The zone test is one line, `core/game.py:314-318`: today `strike_win` = any
  live Strike drone with horizontal distance <= zone radius. The rule is built on branch `l211-dwell` (worktree
  `~/AirStack-starling-max2-l211`, FIXED); it reaches the runs only through the merge of step 0.
- Pairing across N holds by construction: the game calls `_new_games(done)` every tick with a full mask
  (`core/game.py:349`) and every reset draws full tensors (`models/estimator_effect.py:136-142`: "the streams stay aligned
  whichever drones restart"), so a slot's first game sees the same random stream whatever N ends other games. The one
  coupling left is the filter's early stop, which gathers unconverged games batch-wide and equals the fixed loop "up to
  float rounding" (`core/safety_filter.py:52-57`). So, per game, a hold at N=1 should stay a hold at every N > 1, and
  holds nest: H(1) ⊆ H(10) ⊆ H(20) ⊆ H(40). Exact or near-exact: UNVERIFIED until the r4v3 tripwire (step 4).
- The driver has **no per-cell or per-group override**: a group names a `[games]` entry, a file pinned by sha256
  (`ste/sweep.py:219-236`, `:395-409`). The reader keys its size readings by team size
  (`by_size = {sweep.parse_size(s["size"]): ...}`, `scripts/ste_ratio_read.py:209-210`), so two N values in one gate file
  would collide on the same size. Hence **one gate file and one run per N**, reader unchanged, and a CPU comparison
  script across the runs.
- `reached` (the pass record, `ste/sweep.py:466-487`) is set for **every** live Strike drone inside the zone circle on the
  step the first game ended, whatever the outcome (`:487`). At N=1 that is exactly the drones that won. At N > 1 it would
  also mark drones with a partial count in a won game, and drones inside at the 2,400-tick time-out of a held game, and the
  reader's reaching-drone counts and pass labels would mix them in. **A build change is needed** (builder item 1c).
- Both "ignore the Strike team" Guard scripts are already among the nine: `guard_parked_centre`
  (`opponents/scripted.py:291-299`; one Guard flies to the centre and stops, two or more hold their starts = zero
  command, the same as `zero`/`ZeroActions` `:66-70`, registry `:213`) and `guard_parked_ring` (`:302-347`, parks on a
  ring, "ignores the Strike drones"); registered at `:479-480`. In L2.9 both hold **0 of 1,000 in every cell at every
  size** (`runs/2026-12-02_ste_l29_main/ratio_readings.md`, "Every cell"). So H2 costs no extra games.

## Files (PROPOSED; one key changed per game file, as `tests/test_r70_noise_default.py` pins L2.9's)
| New file | Parent | Change |
|---|---|---|
| `configs/ste_l2/blocking_1p15_noise_dwell{10,20,40}.toml` | `blocking_1p15_noise.toml` (sha `6c784001`) | `win_steps_in_zone` = N |
| `configs/ste_l2/zone_2p4_tag_off_dwell{10,20,40}.toml` | `configs/ste_l011/zone_2p4_tag_off.toml` (`86613ffd`) | the same (reach-fires control, noiseless) |
| `configs/ste_l2/dwell_n{10,20,40}_gates.toml` | `ratio_noise_gates.toml` (`5e06cce7`) | below |
| `configs/ste_l2/dwell_pilot_gates.toml` | `ratio_noise_pilot_gates.toml` | task line of the pilot, game = the N=40 file |
No new file for N=1: **L2.9's main run T123 is the N=1 arm** (same game file, same seed, same cells), and N1-REPRO shows
the merged dwell build plays it bit for bit.

**Each `dwell_n<N>_gates.toml` against L2.9's file:** `[run] task` = its budget task ID (below); `[games]` `blocking` =
the dwell-N file, `ratio` (K1, noiseless, N=1, unchanged), `zone_2p4_tag_off` = the dwell-N zone file, both noiseless in
`noiseless_game_files`; `[players]`, `[read]`, `[controls]`, `cells_per_batch` 72, seed, `ticks_cap` 2400 **unchanged**
(the batch shape and cell order must equal L2.9's or the pairing breaks). Removed: the six INFO arms (`i_true_*`,
`i_3sigma_*`, L2.9's noise question, 1,100 s of L2.9's 4,871 s). Changed: `ctl_reach_fires_*` `ticks` 200 -> 300 (L2.9's
reach batches ended by tick 100, record lines 56-57; + 40 dwell ticks); `ctl_same_seed` `of_group` r5v3 -> r3v2 (146 s
instead of 582 s; two Strike drones exercise the "any live Strike drone" count). Group order: K1 x2, reach fires x2, stand
still x2, **r4v3** (the key size first: the speed check and the tripwire), r3v2, `ctl_same_seed`, then the other 13 sizes as
L2.9. Every group protected. `[clips]` (driver's own, fixed now): group r4v3, cells guard_mark_edge_z v strike_straight
(L2.9's 4v3 hardest cell), guard_field_z v strike_sacrifice (0 of 1,000 at N=1), guard_field v strike_straight (a level
script), 2 games. `[projection.seconds_per_batch_tick]` empty until the pilot, `require_projection = true`
(`scripts/ste_sweep_l011.py:190`).

## Controls (gated: a failure stops the job, exit 6, nothing read)
| Control | Where | Known answer |
|---|---|---|
| **N1-REPRO** (own job, before any N run) | the merged build at commit C (step 2) replays L2.9's r2v1, r3v2, r4v3 batches: **198 cells, 198,000 games** (r2v1 54 + r3v2 72 + r4v3 72), `scripts/ste_l29_clips.py --only replay` on T123 | every game EQUAL: outcome, end tick, tags, Strike drones left, starts exactly; closest approach within 1e-6 m (the tool's own check; it passed on L2.9's code, record line 371). Because the win test runs through the counter at N=1 too (builder 1a), this covers the counter |
| ctl_k1_2v1, ctl_k1_3v2 | each run, T114's noiseless N=1 game | 0-5 and 766-870 (L2.9 and T114: 0 and 818) |
| ctl_reach_fires_1v1, _5v3 | the dwell-N zone 2.4 m file, still Guard drones v strike_straight, 300 ticks | a win in every game (the dwell win fires) |
| ctl_stand_still_1v1, _5v3 | the dwell-N main game, every Guard script v still Strike drones | zero wins |
| ctl_same_seed | r3v2 played twice | every game equal (the count is deterministic) |
| no_tags, tags_one_for_one, paired_starts, no_nonfinite_actions | every game | as L2.9 |

**Checks in `scripts/ste_dwell_compare.py`** (gated on the read; any subset of runs that includes N=1). A failure
withholds every word; the lead stops before the next launch and finds out why.
- **C-code**: the compare script refuses unless N1-REPRO's `replay3d.json` commit equals the `code.json` commit of every
  N run given, those runs' commits are equal to each other and to C, and each `code.json` diff is empty.
- **C-pair**: per size, the start sha256 of every cell equals L2.9's (`results.json`), and the batch cell lists equal
  L2.9's `cells/r<size>__b00.json`.
- **C-mono**: per cell, games held at N=1 and won by the Strike team at N (nesting violations). Expected 0 or a handful
  (float rounding); more than 10 of 1,000 in any cell = suspect the build or cross-batch divergence (PROPOSED).
- **C-dwell**: in the reach-fires games, win tick at N minus L2.9's win tick (same starts) >= N - 1 in every game and
  = N - 1 in most; every game won at N has its win tick >= its N=1 win tick + N - 1 (PROPOSED).
- **H2** (below).

## H2, the triviality check (human gate, FIXED by the lead)
At each N, per size: `guard_parked_centre` and `guard_parked_ring`, each one's worst hold over the Strike scripts
(reading 1). If either is "defended" at any size, **that N is flagged trivial: the lead stops the sequence and asks the
owner** before the next launch and before anything is read out. Today (N=1) both hold 0 everywhere (MEASURED). INFO flag
beside it (PROPOSED, to the owner, stops nothing): a parked script "defended" in reading 2 or 3 only, or any parked cell
>= 100 of 1,000.

## Reading (pre-registered; per run the unchanged reader, then the compare script)
Tables in the record:
1. **Best Guard script's worst-cell hold per size and N**: 15 rows x N = 1, 10, 20, 40: script, hardest Strike script,
   hold (Wilson 95 %), word; readings 2 and 3 beside it as L2.9.
2. **Defended map**: the 5 x 3 grid per N, the words, the ratio row (smallest defended n per x) per N, and the sizes whose
   word changes from N=1.
3. **4v3 in detail**: the nine Guard scripts' worst hold and hardest Strike script per N; the 9 x 8 cell table at N=1 and
   at N=40; for the best script's hardest cell, games converted (won at N=1, held at N) and the reverse (C-mono).
4. **Reach times** (from `end_step`): per N, at 4v3 for the best script's hardest cell and pooled over its 72 cells: wins,
   median and 10th/90th percentile win time (s); among games won at both N=1 and N, the delay (the N=1 tick is the first
   entry, by the pairing); the N=1 wins whose first entry came after tick 2400 - N + 1 (the clock's clip); per size, the
   median win time (json only).
5. **Passes and filter** per size and N (reader output, with `reached` as fixed by builder 1c). Note on the table: at
   N > 1 games run longer, so reaching-drone counts and closest-approach labels are not like-for-like with N=1.
6. **H2 table**: both parked scripts' worst hold per size and N.

**What counts as "a dwell makes 4v3 defendable"** (reading 1, Wilson lower bound): at some N in {10, 20, 40}, 4v3 is
"defended" (best of nine scripts' worst hold over eight Strike scripts >= 531 of 1,000), with every control PASS, N1-REPRO
EQUAL, C-code, C-pair, C-mono and C-dwell clean, and H2 silent at that N. N* = the smallest such N.
| Result | Said as |
|---|---|
| defended at N* = 10 or 20 | "a dwell of N* ticks makes 4v3 defendable by script S" (S named; also whether S is a level parent script) |
| defended only at N = 40 | the same, "only at 2.0 s, twice the lab's 1.0 s" |
| "cannot tell" at N = 40 | "not shown" (the interval straddles 50 %) |
| not defended at N = 40 | "a dwell alone does not make 4v3 defendable with these scripts"; by nesting no smaller N would |
| H2 fires at N | N excluded from every statement; the owner decides |
A size whose word goes from defended at N=1 to not defended at N > 1 contradicts nesting: C-mono is examined first.

## Limits named in advance
- **Neither team's scripts are dwell-aware; the direction of the bias is unknown** (the lead's decision). The Strike
  scripts steer for the zone centre (`scripted.py:168-172`) and stay there; strike_converge stops once inside (`:462`,
  `:473`, pace 0); none chooses where to linger, waits for a gap, dodges out and back in, or uses a decoy to cover a dwell
  (this side favours the Guard team). The Guard scripts hold edge or ring stations (`scripted.py:105-112`, `:125-145`,
  `:148-161`); none tries to push a Strike drone that is already inside back out, which is how a dwell is defended (this
  side favours the Strike team). The record states both and claims no net direction.
- **The clock clips dwells.** A Strike drone that first enters in the last N - 1 ticks cannot win (up to 2.0 s of 120 s at
  N=40): small, towards the Guard team; counted in table 4.
- Dropping out never happens in this game (tag off, `dropout_fraction` 0): the reset-on-drop-out rule is covered by the
  engine's unit tests only. Plus every limit of L2.9 (record "What it supports"): tier 1, unfitted vertical response,
  exploratory noise, one seed, no multiplicity correction over 4 x 990 cells.

## What the builder adds (`ste-software-engineer`; tests first; one QC review, R75)
1. **Engine** on `l211-dwell` (the lead's rule) with its tests:
   a. The win test runs through the counter at every N, N=1 included (no `if N == 1` early return), so N1-REPRO covers it.
      N=1 bit-identical on existing goldens and on an L2.9-sized CPU batch.
   b. Win on exactly the N-th consecutive tick; reset on leaving (in at t, out at t+1, in again restarts at 1); reset on
      drop-out / tag-out; "any live Strike drone" with two drones interleaving (no pooled counts); a count reaching N on
      tick 2400 is a Strike win (today's tie order, `core/game.py:314`); reset with the auto-reset; observation unchanged
      (obs golden); N < 1 or non-integer refused. UNVERIFIED: that `core/game.py:314-318` is the only zone-win test the
      sweep path uses (grep `zone_radius_m` in `core/`, `ste/`, `viz/replay3d.py`).
   c. **`reached`**: `pass_update` (`ste/sweep.py:466-487`) marks only the drone(s) whose count reached N on the step the
      first game ended (the counter's value kept before the auto-reset). Tests: at N=1 bit-identical to today; at N > 1 a
      held game with a drone inside at tick 2400 marks none; a won game with two drones inside, one below N, marks one.
2. **Game and gate files** above, with `tests/test_ste_l211.py` on the model of `tests/test_ste_l29.py`: each file loads,
   pins its game files, passes the R70 scan (`ste/noise_rule.py:173`); each game file equals its parent but for one key;
   per size the planned batches equal L2.9's cell lists; group order and protection as above; projection empty -> driver
   refuses; same start draw as L2.9 per size (CPU); a tiny CPU run of one dwell file with every control passing.
3. **`scripts/ste_dwell_compare.py`** (CPU, about 250 lines + tests on synthetic run folders): `--run 1=<T123> [--run
   40=...] [--run 20=...] [--run 10=...]`, any subset with N=1; `--groups r4v3` restricts C-pair and C-mono to named
   groups whose batches are on disk (the tripwire on a running job). Refuses unless pins match, every control PASS
   (finished runs), the main game's `win_steps_in_zone` equals the label, and C-code holds. Runs C-code, C-pair, C-mono,
   C-dwell, H2; writes `dwell_readings.md/.json` (tables 1-6) and two figures (defended map per N; 4v3 win-time CDF per N).
4. **`scripts/ste_l211_clips.py`** (pick + replay, reusing `viz/replay3d.capture_batch` / `check_against_record` as
   `ste_l29_clips.py`; about 150 lines + tests). 3-D pick rule, fixed now, at 4v3 in the N=20 run (the lab's 1.0 s), the
   best script's hardest cell: (a) the lowest-index game held at N=20 and won at N=1 (a "dwell save"); (b) its
   lowest-index win at N=20; (c) game (a) replayed from T123. Fallbacks: no (a) -> the lowest-index hold; no hold -> (b)
   only. Writes `pick3d.json` for `scripts/ste_clips3d_picks.py` (real-time MP4 on by default, R73 (b)).
5. **Budget section** (the lead's decision): `[budget_l211]` in `configs/ste_learning.toml`, after `[budget_hg]`, `phases =
   ["L211"]` (the loader requires the name to spell the phases, `ste/config.py:237-239`), phase key `"L211"` in
   `TASK_IDS` (`ste/config.py:37`) with task IDs (PROPOSED) `L2.11.0` repro 0.5, `L2.11.1` pilot 0.2, `L2.11.2` N=40 1.8,
   `L2.11.3` N=20 1.8, `L2.11.4` N=10 1.8, `L2.11.5` clips (3-D replays and render) 1.0; **section cap 7.1 GPU-h**, lead's
   cap, no owner limit (R71). Later sections are read generically (`ste/config.py:259-272`, `:221-240`), so no loader
   code change is expected (UNVERIFIED); tests: the settings file loads with the section, its caps sum to 7.1,
   `phase_of("L2.11.2") == "L211"`, `ste_job.py launch --task L2.11.0` is accepted and its GPU-h is booked to the section.
   Added with its test at step 0, before any GPU job. The lines are ceilings set once; later they are only lowered.
No driver or reader change. 2-D clips need no tool: each run's reader draws, per size, the best script v its hardest
Strike script, first win and first hold among 4 clip games, with the height panel, plus the driver's `[clips]`.

## Pilot, caps and GPU-hours (RTX 5090; MEASURED from L2.9 unless marked)
**Pilot** (alone on the GPU): `dwell_pilot_gates.toml --pilot`, N=40, all 15 sizes at 72 cells, 20 + 120 ticks, as L2.9
(L2.9's took 154 s = 0.043 GPU-h). Fill each N file's table from it (x 1.5, rounded up; one table, the same in the three
files), before that file's first launch. Stop and ask if peak reserved memory at 5v3 > 8 GiB (L2.9: 1.88 pilot, 2.13 run)
or any size's rate is > 1.3 x L2.9's pilot (the counter should cost nothing).
**Cap per N run**: L2.9's rule, Σ over batches of tick cap x filled rate, x 1.1 + 600 s, rounded up to 0.1 h, computed
from the pilot and written on that run's launch line (`--gpu-h` = `--cap-h`) before it launches. It must be at most the
run's task line (1.8); if it comes out above, stop and ask (the line is not raised silently). Batch-ticks per run: 15 x
2,400 + same seed 2,400 + K1 4,800 + reach fires 600 + stand still 1,200 = 45,000. With L2.9's filled table as the
stand-in: 5,046 s -> 1.71 h, hence the 1.8 line.
**Expected per run**: L2.9's 15 size batches took 3,068 s (record lines 32-46); + up to 173 s where 1v2/1v3 stopped early
at N=1 and may now run to 2,400 ticks; + same seed r3v2 146 s, K1 56 s, other controls about 30 s, clips and start about
40 s: **about 3,500 s = 1.0 GPU-h (0.85-1.15)**. L2.9's 1.353 was this plus its INFO arms (1,100 s) and a 5v3 same seed.

| Job (task ID) | Expected | Line |
|---|---|---|
| N1-REPRO (`L2.11.0`) | 0.19 (L2.9's same job: 671 s) | 0.5 |
| Pilot (`L2.11.1`) | 0.05 | 0.2 |
| Runs N=40, 20, 10 (`L2.11.2-4`) | 3 x 1.0 = 3.0 | 3 x 1.8 |
| 3-D replays (r4v3 of the N=20 run and of T123) and render, 3 games, real-time MP4 (`L2.11.5`) | 0.26 + 0.2 (render UNVERIFIED) | 1.0 |
| Reader, compare, 2-D clips | 0 (CPU) | 0 |
| **L2.11** | **about 3.7** | **7.1** |
The runs go one at a time, alone on the GPU (rates from a solo pilot): each launch waits on the previous run's checks.

## Order and commands (the lead launches; nothing here was run)
0. **Build, merge, pin.** In order: commit on `l211-dwell` (worktree `~/AirStack-starling-max2-l211`); one QC review;
   full suite on CPU, `-n 8`, output quoted in the status; rebase on `development` and fast-forward merge into
   `development` in the dev worktree (RTX 5090): merge commit **C0**. L2.11 announced to the owner as a side track (chat
   and status: the question, R75, 3.7 expected / 7.1 line, booked to `[budget_l211]`) before the first GPU job; status
   every 30 min while jobs run (the phase table, the "Main track · Side track" line with GPU-h used of the line).
   Preflight before every job (`<commit>` = C0 for the pilot, C for every later job):
```
cd ~/AirStack-starling-max2-dev/svg_training && test "$(git rev-parse HEAD)" = "<commit>" && test -z "$(git status --porcelain)"
nvidia-smi        # no other GPU job (and no owner pause in effect)
unset PYTHONPATH; PY=~/miniconda3/envs/env_isaaclab/bin/python
T123=~/AirStack-starling-max2-dev/svg_training/runs/2026-12-02_ste_l29_main
```
1. Pilot at C0 (timing only; its commit is not part of C-code):
```
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True $PY scripts/ste_job.py launch --task L2.11.1 --name l211_pilot \
  --run-dir runs/<d>_ste_l211_pilot --min-s 30 --gpu-h 0.2 --settings configs/ste_learning.toml -- \
  env PYTHONPATH=source $PY scripts/ste_sweep_l011.py --gates configs/ste_l2/dwell_pilot_gates.toml \
  --run-dir runs/<d>_ste_l211_pilot --cap-h 0.2 --pilot
```
2. Fill the three projection tables from `pilot.json`, compute each run's cap (`project_grid`, L2_9_SPEC.md "The cap of
   the test"), check each against its 1.8 line, commit the three gate files on `development`: commit **C**, recorded in
   the status and later the record. Announce the three caps. From here every job runs at C.
3. N1-REPRO at C (anything not EQUAL: exit 1, stop):
```
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True $PY scripts/ste_job.py launch --task L2.11.0 --name l211_repro \
  --run-dir runs/<d>_ste_l211_repro --min-s 300 --gpu-h 0.5 --settings configs/ste_learning.toml -- \
  env PYTHONPATH=source $PY scripts/ste_l29_clips.py --run-dir $T123 --out runs/<d>_ste_l211_repro --only replay
```
   Check `runs/<d>_ste_l211_repro/replay3d.json`: `all_equal` true and `commit` = C.
4. Runs, **N=40, then 20, then 10**, each after the previous run's checks are clean:
```
... ste_job.py launch --task L2.11.<2|3|4> --name l211_n<N> --run-dir runs/<d>_ste_l211_n<N> --min-s 600 --gpu-h <cap> \
  ... -- env PYTHONPATH=source $PY scripts/ste_sweep_l011.py --gates configs/ste_l2/dwell_n<N>_gates.toml \
  --run-dir runs/<d>_ste_l211_n<N> --cap-h <cap> --expect-gates-sha256 <filled sha>
```
   **Tripwire (N=40 only)**: once `cells/r4v3__b00.npz` is on disk (about 8 min in), while the job runs:
   `CUDA_VISIBLE_DEVICES="" PYTHONPATH=source $PY scripts/ste_dwell_compare.py --run 1=$T123 --run 40=runs/<d>_ste_l211_n40
   --groups r4v3 --out runs/<d>_ste_l211_trip40`: C-pair and C-mono on r4v3 alone against T123's r4v3. Failure -> SIGTERM.
   **After each run**: `PYTHONPATH=source $PY scripts/ste_ratio_read.py --run-dir runs/<d>_ste_l211_n<N>`, then
   `ste_dwell_compare.py --run 1=$T123 --run N=runs/<d>_ste_l211_n<N> --out runs/<d>_ste_l211_check<N>`. The next launch
   waits on C-code, C-pair, C-mono, C-dwell and H2 all clean.
5. `ste_dwell_compare.py --run 1=$T123 --run 40=... --run 20=... --run 10=... --out runs/<d>_ste_l211_compare` (CPU);
   then `ste_l211_clips.py` (replay, `--task L2.11.5`) and `ste_clips3d_picks.py` (`--task L2.11.5`). All on the RTX 5090
   (T123's folder is there only, not in git).
6. Two Sonnet reviewers (numbers against the run files; completeness), ledger rows, record (commit C pinned), status; then
   the owner question: adopt N (which) as the game rule, none, or go on to the contested-strike sweep (R75 (2)).

## Stop rules
- A control fails (exit 6), N1-REPRO not EQUAL or not at C, the tripwire fails, or any of C-code, C-pair, C-mono, C-dwell
  fails: stop; nothing after it launches and nothing is read out.
- H2 fires at an N: stop the sequence, ask the owner before the next run and before any word is reported.
- Pilot: memory > 8 GiB at 5v3, or a rate > 1.3 x L2.9's: stop and ask. A run's computed cap above its 1.8 line: stop and
  ask. Speed check: r4v3, the first sweep group, measured above its table rate -> SIGTERM (resumable), re-cap within the
  line, announce. The driver re-projects at each group boundary and refuses a group that would not fit
  (`scripts/ste_sweep_l011.py:409`).
- A dirty tree or HEAD not at C: no launch. A gate file changed after its first launch is refused by the driver
  (`:168-171`). An owner pause (`scripts/gpu_pause.sh`) is never resumed by the session. Anything outside `svg_training/`:
  stop and ask.
- All three N run (the lead's decision); whether to drop N=10 and N=20 after a clean N=40 is the lead's
  call alone, made only after N=40's checks, and announced.

## Changes from v1 (pre-run review, 9 findings upheld)
1. Build pinned: commit, QC, full suite, fast-forward merge to `development` (C0); pilot at C0; tables filled into C;
   N1-REPRO and every N run at C from the dev worktree, clean tree; C-code check; counter runs at N=1 (builder 1a);
   N1-REPRO is 198 cells / 198,000 games (advisor F1, completeness F2, numbers F1).
2. Compare script takes any subset with N=1; checks gate each next launch; r4v3 tripwire during N=40; a skip of N=10/20 only as the lead's call after N=40's checks (advisor F3).
3. `reached` is a build change (builder 1c) with tests; table 5 note (advisor F5, numbers F2).
4. Reader citation `scripts/ste_ratio_read.py:209-210` (numbers F3).
5. `[budget_l211]`, six lines, 7.1 cap, at step 0; per-run caps from the pilot within each line; side-track announcement
   and status cadence (completeness F3).
6. Bias unknown, both causes; "upper bound" removed; all three N, N=40 first (completeness F4).


## Freeze notes (lead, 2 Dec 2026; they take precedence over the text above)

Frozen after a pre-run review (an Opus advisor agent and two Sonnet checkers; each finding challenged by two Sonnet
refuters: 9 upheld, all applied in v2) and an application check of v2 (nine Sonnet checkers: all nine applied). The
application check found five small points, settled here:

1. **C-code compares commits by their 12-character prefix.** `scripts/ste_l29_clips.py:294-296` writes `rev-parse
   --short=12` into `replay3d.json`; `code.json` holds the full 40-character hash (`scripts/ste_sweep_l011.py:115`). The
   compare script normalises both to 12 characters before comparing. "Fast-forward merge commit C0" means the new HEAD of
   `development` after the fast-forward; no merge commit is made.
2. **The r4v3 tripwire and `--groups` mode read the per-batch files** (`cells/r4v3__b*.json` `start_sha256`, and the
   batch `.npz` arrays), not `results.json`, which a running job has not yet written.
3. **Files touched:** builder 1c edits `ste/sweep.py` `pass_update` (and its call site, `ste/sweep.py:566-568`, which
   passes the counter's value from before the auto-reset). "No driver or reader change" in the text means: no change to
   the driver's gate or run logic and none to the reader. `reached` stays bit-identical at N = 1, including T123's
   per-game arrays.
4. **Existing tests that the new budget section changes** are updated in the same build, with the change explained:
   `tests/test_ste_config.py` (the exact set of section names, about line 121; the `later_budgets` tuple, about lines
   144-145 and 657), and any other test that pins the budget section list (the builder greps for `budget_hg`).
5. **All three N run** (N = 40, then 20, then 10). The option to skip N = 10 and N = 20 after N = 40 is **not taken**.

## Amendment R76 (owner, 3 Dec 2026; after the N = 40 run, before N = 20)
The N = 40 run failed C-dwell's sweep clause (14 of 794,118 games, early through the filter's early-stop drift; [DISCUSSION R76](../DISCUSSION_2026-11-19_20.md)). The owner accepted the run and amended the clause for the runs not yet played: per cell, at most 1 % of the games won at both N may come earlier than the N = 1 tick + N - 1 (as C-mono); the reach-fires clause stays exact. N = 40 keeps its FAIL against the frozen clause in the record. The text above is not edited.
