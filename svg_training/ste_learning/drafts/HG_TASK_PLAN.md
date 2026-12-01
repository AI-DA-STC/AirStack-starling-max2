INTERNAL · task plan for owner ruling R70 (the revised height-guard plan, 1 Dec 2026): what is built, in what order, with which checks, before any run · links: [HEIGHT_GUARD_DESIGN.md](HEIGHT_GUARD_DESIGN.md), [RATIO_TEST_SPEC.md](RATIO_TEST_SPEC.md), [VERTICAL_LOGS_REQUEST.md](VERTICAL_LOGS_REQUEST.md), [record T114](../../records/2026-12-01_ste_ratio_test_record.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R69, R70

# Height guards after R70: task plan (DRAFT, 1 Dec 2026, laptop)

**Status: DRAFT v2.** Written by the lead (Opus 5.5) on the RTX 5070 Ti laptop; v1 read by the advisor (an Opus agent, owner's
session rule; CPU probes in its scratch folder, now `hg_probes/probe4_noise.py`), every change it asked for folded in (v2). Training simulator, tier 1 (fast engine, Starling layer on) unless said.
Labels: FIXED (a ruling), MEASURED (a record or file), PROPOSED (with a reason), OPEN (the owner's). Paths from
`svg_training/`.

## In plain words
- Every gated run from now on plays with tier 1's position noise (about 1 cm), with the commander reading the drone's
  noisy estimate as on the real drone. A gated run without noise must say so in its gate file and is labelled
  "noiseless (R70)", INFO only. Unit tests stay noiseless (owner, 1 Dec 2026).
- Five new scripts: three Guard scripts that fly at the height of the attacker they mark, and two attackers that fly
  level and change height only when a Guard is close or the zone is near. Tests are written before the code.
- Order: build (L2.8), then a short Isaac Lab (tier 2) check of the best height scripts (L2.10), because tier 2 never
  flies drones exactly level and could overturn the tier 1 picture cheaply; then the full ratio test with noise
  (L2.9) on the laptop GPU; training only where no script defends.
- 2-D and 3-D videos of the best games of every run (owner, 1 Dec 2026).

## Tasks (IDs in the L1 + L2 budget, `configs/ste_learning.toml`)

| Order | R70 point | ID | Plain name | Where | GPU-h |
|---|---|---|---|---|---|
| 1 | 1, 2 | L2.8 | Noise default, height scripts, ratio-test tooling (build, tests first) | CPU | 0 |
| 2 | 4 | L2.10 | Height scripts in Isaac Lab (tier 2 early check) | laptop GPU | about 0.3–0.4 (T71: 0.145 on the RTX 5090); spec and gate file after L2.8 |
| 3 | 3 | L2.9 | Ratio test with position noise (scripted, every size to 5v3) | laptop GPU | from the pilot; lead's guess 2–4 |
| 4 | 5 | — | Route 1 training where scripts fail | laptop GPU | own spec after L2.9's read; needs a cap ruling (below) |
| — | 6 | — | Vertical flight-log request fixed | doc | done (`aeeb961b`, one reviewer) |

Budget: L1 + L2 used 5.047 of 13.0 GPU-h on 1 Dec 2026 (laptop ledger own rows 3.532 + the RTX 5090's 1.515 carried:
0.907 to 25 Nov + T114 0.608; `scripts/ste_job.py status`). L2.10 + L2.9 at about 0.4 + 4 would leave about 3.5 for
training; the design note asked about 6.7 for its training stage, so training needs the owner's cap ruling (design note
decision 4) before it starts. Said now so it is not a surprise.

## L2.8a Position noise on by default (R70 point 1)

**Scope (FIXED, owner 1 Dec 2026: "noise only in gated runs; unit tests stay noiseless").** Every run with a gate file
(scripted sweeps, training, scoring) plays a game file whose `[estimate_error]` is on.

**What the noisy numbers so far rest on (MEASURED, advisor probe 4, 200 games a cell, CPU, not of record).** Probes 1–3
in `hg_probes/` all ran the noiseless file; the noisy numbers quoted in the T114 record had no saved code. Probe 4
reproduces them: 2v1 guard_mirror v strike_straight 4/200 with the commander reading the estimate, 1/200 reading the
true state; the height scripts are nearly the same either way (2v1 mirror_z v low 160 v 162; 3v2 field_z v straight
142 v 144); closest 3-D approach 0.993 m (estimate) v 1.035 m (true). The 75–90 % and 34–38 % figures in HANDOFF §0 are
not reproduced from git; they are labelled UNREPRODUCED until L2.9 replaces them.

**Game files (PROPOSED):**
| File | What | Use |
|---|---|---|
| `configs/ste_l2/blocking_1p15_noise.toml` | `ratio_1p15_tag_off.toml` + the l26 `[estimate_error]` block, but `commander_reads = "estimate"` (the real drone's commander reads EKF2 odometry, `core/game_config.py:149-151`; the record's 4/200 used it) | the main game from now |
| `configs/ste_l2/blocking_1p15_noise_true.toml` | the same with `commander_reads = "true"` (as tier 2's PhysicsLayer reads) | INFO arm, a few cells |
| `configs/ste_l2/blocking_1p15_noise_3sigma.toml` | the main file with both sigmas × 3 (σ is EXPLORATORY, one value for every axis; hold rates are steep in σ) | INFO bracket on the best `_z` cells |
Tests: each equals its parent value for value but for the named keys; the noise block equals the l26 file's but for
`commander_reads` (and the sigmas in the 3σ file).

**The rule in code (ste/sweep.py and the scan test):**
1. `[run] position_noise = "on" | "noiseless"`, an OPTIONAL key (`_SECTION_OPTIONAL`, `ste/sweep.py:190-197` checks keys
   exactly), so the 35 gate files that exist before R70 still load unchanged; a test loads all of them.
2. `[run] noiseless_game_files = [<names from [games]>]` lists the only noiseless files a `"on"` gate file may name; the
   driver refuses (exit 2) any group whose role is not `control` (sweep, sensitivity or any other) that plays one, and
   writes the noiseless control groups into its meta.
3. `"noiseless"`: the driver writes the label "noiseless (R70): INFO only" into meta, results and readings; the reader
   prints it in its title. (Every sweep gate file is already kind INFO, so kind cannot carry this.)
4. Scan test (`tests/test_r70_noise_default.py`): every `*gates*.toml` under `configs/`; the 35 pre-R70 files are frozen
   by path AND sha256 (a frozen file that changes fails); every other file must carry `position_noise`; the test
   collects every string value ending in `.toml` anywhere in the file (`[games]` tables, `game_file =`, `skills_gates`,
   `cells`, nested), resolves each from `svg_training/`, FAILS CLOSED on one it cannot resolve, and with `"on"` requires
   every resolved game file (a file with `[game]` and `[arena]`) to have the noise on unless its `[games]` name (or path)
   is in `noiseless_game_files`. A tier 2 (physics backend) game file cannot carry `[estimate_error]`
   (`core/game_config.py:338-340`): it counts as noise-on when its physics params file has any `state_error_*` above 0. Gate files referenced by a gate file are scanned as gate files.
5. Training drivers get the same driver-side check when the training spec is written (point 5); the scan test covers
   their gate files from now on.

## L2.8b Height scripts (R70 point 2)

Appended at the end of `source/svg_training/opponents/scripted.py` (line numbers cited elsewhere stay) and added to
`REGISTRY`. Vertical command as `_StrikeHeight` does: `vz = clamp(dz / STEER_RAMP_M, -1, 1)`, vertical first, the
horizontal part scaled by `sqrt(1 - vz²)`, yaw rate 0; drones that are out get zeros; with the Starling layer off (a
2-D game) each new script returns exactly its parent's action. The observation carries the true state
(`core/starling_layer.py:36-39`, `models/fitted.py:219-220`, `core/game.py:218`), so a Guard tracking a 1 cm wander asks
vz ≈ 0.04: no chatter, and **no deadband** (a deadband would leave a height gap and bring the knife edge back).

| Name | Parent | Height it flies to |
|---|---|---|
| `guard_mirror_z` | `guard_mirror` | the height of the Strike drone it marks, picked by the parent's own `_marked` code (`scripted.py:88-101`, refactored only to also return the pick, parents' actions unchanged bit for bit) |
| `guard_mark_edge_z` | `guard_mark_edge` | the same |
| `guard_field_z` | `guard_field` | the height of the nearest Strike drone in plan view, the parent's own argmin (`scripted.py:133-135`) |
| `strike_late_low` | `strike_straight` | holds its height (vz 0) until a live Guard drone is within `keepout_strike_m + 0.3` m in plan view (as `strike_flank`'s clearance) or its plan-view distance to the zone centre is below zone radius + `LATE_SWITCH_M`; then to `BAND_INSET_M` above the band floor, vertical first |
| `strike_late_high` | `strike_straight` | the same to `BAND_INSET_M` below the band top |

- Guard target height is clamped to the band inset (`lo + BAND_INSET_M` to `hi - BAND_INSET_M`, the high and low
  scripts' own targets); with no live Strike drone the vertical command is 0.
- `LATE_SWITCH_M = 0.9` m (PROPOSED, the scratch probe's value). The Guard-relative trigger is added because
  guard_mirror sits about 0.32 m outside the zone edge, so a head-on attacker is blocked about 1.42 m out and a
  zone-only trigger would switch only after it slid inward (advisor): a weak attacker would flatter "defended".
- The late scripts are stateless and do not latch: outside both triggers they hold height (vz 0).

**Tests first** (`tests/test_ste_height_scripts.py`, written and seen to fail before the code):
1. The five names are in `REGISTRY`; each refuses the wrong team.
2. Level drones (every relative height 0): each `_z` script's action equals its parent's bit for bit (control K2 as a
   unit test), on hand-built observations and on a short CPU game (noiseless file, level Strike scripts, 64 games,
   outcomes and end steps equal game for game). The parents' actions are unchanged by the refactor (fixed-seed
   observations, before and after).
3. Height step: a marked Strike drone 0.3 m above gives vz = +1 and zero horizontal speed; 0.1 m above gives vz = 0.4
   and the horizontal part scaled by sqrt(0.84); below gives the negative.
4. The pick: with three Strike drones at three heights, each Guard's vz follows the drone the parent steers towards; a
   Strike drone that is out is never picked.
5. Clamp: a Strike drone reported outside the band inset gives a target at the inset.
6. Starling layer off: every new script returns its parent's action exactly.
7. Out drones (either team's own drone out) get all-zero actions.
8. Late scripts: with no Guard near and far from the zone, vz = 0 and the horizontal part equals `strike_straight`'s
   exactly; a Guard inside the clearance OR the zone near switches them, vz towards the right band edge, vertical
   first; at the edge height vz = 0 and they fly straight in.
9. Noise reaches the drone's height (positive control): in a 32-game CPU game of still drones on the main noise file,
   the TRUE z of each drone wanders with a standard deviation between 0.3 and 3 cm (catches "off" and "wrong units").

## L2.8c Ratio-test tooling (for L2.9; built with L2.8, tests first)
1. **Control kind `cell_count_band`** in `ste/sweep.py` (a one-cell group with `expect_min`, `expect_max` holds; a count
   outside stops the run, exit 6). K1 (T114 replay, the noiseless game, its own seed and starts draw): `guard_mirror`
   2v1 v `strike_high`, band 0–5 of 1,000 (T114 0); `guard_field` 3v2 v `strike_straight`, band 766–870 (T114 818 ±
   3 SD of the difference between two 1,000-game draws, √2 · 12.2 = 17.2 → ±52; binomial SD √(1000 · 0.818 · 0.182) =
   12.2; v2 had ±3 SD of one draw, 782–854, which would stop about 3.5 % of good runs: L2.10 spec review). Why a band: T114's per-game files are on the RTX 5090 only and the
   laptop's torch build may sum differently, so an exact replay cannot be checked here; the band still catches a
   different game. K1 runs first in the L2.9 job and in its pilot (or as a short control job before the pilot if the
   pilot mode cannot play it; the builder checks).
2. **Reader** (`scripts/ste_ratio_read.py`, two readings hard-coded at `:97`, `:106`, `:180`, `:231`, `:305`): a third
   reading, without the late scripts (a `[read]` list, not hard-coded); `[read] t70_reference` optional (r3v3 on the noisy
   file is not T70); a whole-table caveat line when any `_z` Guard or `z_up_info` Strike is played ("height results rest
   on tier 1's unfitted vertical response"); the "noiseless (R70)" title label. Tests on a synthetic results file.
3. `z_up_info` gains the two late scripts.

Builders: two Opus builders in parallel on separate files and worktree branches from `development`: (1) L2.8b scripts
(`scripted.py`, its test file); (2) L2.8a + L2.8c (game files, `ste/sweep.py`, `scripts/ste_ratio_read.py`, the scan
test, their tests). One Sonnet QC review each; fast-forward to `development`; full suite in the background.

## L2.10 Isaac Lab check (R70 point 4), before L2.9
Spec and gate file after L2.8 merges. First the builder checks that the L2.6 tier 2 driver (T71) can play a tag-off
blocking game on the physics backend (that backend refuses `[estimate_error]`; tier 2 has its own state error) and at
2v1 and 4v3 (L2.6 never played them). Cells: at 2v1 `guard_mirror_z`, at 3v2 and 4v3 `guard_field_z` (probe picks;
L2.9 has not run), each with its parent, against `strike_straight`, `strike_high`, `strike_low` and the two late
scripts; games per cell sized to the laptop's 12 GB from a pilot (1,000 where it fits). Reading INFO: tier 1 (noise on)
and tier 2 agree on a cell when they differ by at most 0.10 (L2.6's rule). If the best `_z` script falls ≥ 0.10 below
tier 1 on high or low (T13's gap), the owner hears before L2.9 launches. Videos: 2-D and 3-D clips of one held and one
reached game per size from tier 2 itself.

## L2.9 Ratio test with position noise (R70 point 3)

Same shape as T114 (spec `RATIO_TEST_SPEC.md`, driver `scripts/ste_sweep_l011.py`, reader `scripts/ste_ratio_read.py`),
with these changes, written into a new spec section and a new gate file `configs/ste_l2/ratio_noise_gates.toml` before
any run:

| | T114 (noiseless) | L2.9 |
|---|---|---|
| Game file | `ratio_1p15_tag_off.toml` | `blocking_1p15_noise.toml`; `position_noise = "on"`; noiseless files only for K1 and the reach-fires controls |
| Guard scripts | 6 | 9 (+ the three `_z`) |
| Strike scripts | 6 (4 at one Strike drone) | 8 (+ late low, late high; 6 at one Strike drone) |
| Cells | 480 | 5 × 54 + 10 × 72 = 990, 1,000 games each (990,000 games); not trimmed (the parents' noisy collapse is still scratch) |
| INFO arms | — | the best `_z` script's cells at 2v1, 3v2, 4v3 on the `true` file and the 3σ file |
| Starts, seeds | game seed 110000, paired per size | the same |
| Controls (gated, stop on fail) | reach fires, stand still, same seed, no tags, paired starts, no non-finite actions | the same, plus K1 (L2.8c) |
| Reading | defended = best Guard script's worst hold, Wilson 95 % lower bound ≥ 50 %; with and without `z_up_info` | the same; three readings: all eight Strike scripts; without the late scripts; without any `z_up_info` script; whole-table caveat |
| Device | RTX 5090 | laptop RTX 5070 Ti, 12 GB; memory sized by the pilot and stated in the record |

- **Pilot (rates, memory):** after K1, 120 ticks at each of the 15 sizes with 72 cells (or 54) a batch on the laptop,
  `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`; fills `[projection.seconds_per_batch_tick]` and gives the peak
  memory. The cap is set from it (every batch to its 2,400-tick clock, × 1.1, + the clip reserve) and announced to the
  owner before launch.
- **Read and record:** the three readings, the noiseless T114 numbers beside them as INFO, a record and ledger rows.
  Two Sonnet reviewers (a numbers check against the run files and a completeness check), because this result decides
  where training is needed.
- **Videos (owner, 1 Dec 2026: "record videos 2D and 3D of the best runs/policies"; STANDARDS §8):** 2-D top-down clips
  with a height panel of each size's best Guard script against its hardest Strike script (T114's rule), and of the best
  `_z` script against `strike_high`, `strike_low` and each late script at 2v1, 3v2 and 4v3; 3-D Isaac Lab videos (top
  view and 3-D view, MP4 + GIF, `scripts/ste_job.py post-clips3d`) of the key games: at 2v1, 3v2 and 4v3 the best `_z`
  script's worst cell (one held, one reached game) and the old best script against `strike_high` (the over/under pass),
  about 6. The record lists every path.

## What these runs cannot show
Real flight; the real vertical response (until the flight-log fit); observation noise (scripts and policies see exact
positions, so the `_z` results are optimistic); attackers that adapt; other arenas, speeds or filter options. Observed
in the training simulator only.

## Order, checks and stop rules
1. Plan v2 committed → two builders in parallel (L2.8b; L2.8a + c), tests first → one Sonnet QC each → merge → full
   suite in the background.
2. L2.10 spec and gate file → one Sonnet review → pilot → run → read (one reviewer, INFO) → owner told if it disagrees.
3. L2.9 spec section and gate file → one Sonnet review → K1 and pilot → cap announced → advisor (Opus agent) before
   launch → run → read → two Sonnet reviewers → record, ledger, status, videos.
4. The training spec (point 5) after L2.9's read, with the cap question, brought to the owner.

Stop rules: a failed control stops the run (exit 6); the noise rule refuses a gate file before any game; projected
GPU-h above the announced cap stops and asks; a builder that needs a change outside `svg_training/` stops and asks.
