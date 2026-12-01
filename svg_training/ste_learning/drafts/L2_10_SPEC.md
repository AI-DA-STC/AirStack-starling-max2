INTERNAL · spec of task L2.10 (height scripts on tier 1 and tier 2, R70 point 4), written before any of its runs; built 2 Dec 2026 (branch l210-build, merged to development; gate values as below, unchanged); FROZEN by the lead's review 2 Dec 2026 (section at the end) · links: [HG_TASK_PLAN.md](HG_TASK_PLAN.md) "L2.10", [L2_6_SPEC.md](L2_6_SPEC.md), [RATIO_TEST_SPEC.md](RATIO_TEST_SPEC.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R70

Written 2 Dec 2026 by the STE architect (Opus agent), laptop session, before any build or run. Read-only CPU checks
only; no GPU, no Isaac. Paths from `svg_training/`. Labels: FIXED (a ruling), MEASURED (a record or file),
PROPOSED (with a reason), OPEN (the lead's or owner's), UNVERIFIED (not checked). Assumed built (L2.8, other
worktrees): the five scripts in `opponents/scripted.py`, the three `blocking_1p15_noise*.toml` game files, the gate-file
rule `[run] position_noise` + `noiseless_game_files`, its scan test, and the sweep control kind `cell_count_band` (K1).

# L2.10: Height scripts on tier 1 and tier 2 (INFO)

## In plain words
- We play the new height-matching Guard scripts and their parents against five attackers, at 2v1, 3v2 and 4v3, on
  both simulators, from the same starts. Then we ask, cell by cell, whether the fast simulator (tier 1) gives the same
  hold count as the Isaac Lab one (tier 2), within 0.10.
- Tier 1 runs first, on the CPU, with the ratio test's own driver: no new tier-1 code and no GPU time.
- Tier 2 runs on the laptop GPU, one Isaac process per team size (Isaac holds one world per process), from tier 1's
  own saved starts. A new small driver does this, reusing L2.6's play path and reading words.
- Every hold runs the full 120 s, so L2.10 costs more than the plan guessed: about 1.0 GPU-h expected, 1.6 at most,
  not the plan's 0.3–0.4. The plan's figure scaled T71, whose tag games ended within about 500 ticks. The lead tells
  the owner before the first GPU launch.
- Videos: 2-D and 3-D clips of one held and one reached game per size, taken from tier 2's counted games.

## Question
Plan L2.10 (R70 point 4): before L2.9, does tier 1 with position noise predict tier 2 for the height scripts? Per cell:
L2.6's words. If the `_z` Guard falls 0.10 or more below tier 1 against `strike_high` or `strike_low` (T13's gap), the
owner hears before L2.9 launches (HG_TASK_PLAN.md "L2.10", FIXED by the plan; reading 4).

## Route chosen: tier 1 by the sweep driver (CPU), tier 2 by a new per-size driver on tier 1's starts
**Why this route (PROPOSED).**
- Tier 1 needs nothing new. `scripts/ste_sweep_l011.py` already plays packed cells, draws starts per size as
  `ste/sweep.py` SweepGame does (`sweep.py:390-441`, own generator `:418`), saves each game's `start_pos_m` and
  `start_miss` (`sweep.py:714-721`, batch files `ste_sweep_l011.py:497-509`), gates reach fires, stand still, same
  seed, paired starts, no tags and no non-finite actions (T114), and gets the R70 noise rule and K1 from L2.8.
- It runs on the CPU (T113 did: `configs/ste_l2/ratio_t70_replay_gates.toml:30`), so tier 1 costs 0 GPU-h, replays are
  exact there, and it cannot slow the Isaac jobs if run first.
- Tier 2 plays tier 1's saved starts, so both tiers meet the same games. CLIP-T2 found that two devices drawing "the same
  seed" get different starts (T71 record, "What the spec did not anticipate"). Loading the starts removes that risk.
- One size per Isaac process is forced: `score.py:204` ("one size per process (one Isaac world)"),
  `ste_tier12_l26.py:670` (one world for the whole run), `compat/isaaclab_232.py:132-138` (one SimulationContext).

**Rejected (a): `scripts/score.py --presets physics`.** What is missing (MEASURED from the code):
- `--batch-per-pair` is required for physics and plays one batch per pair (`score.py:332`): 10 batches per size per
  tier. Each blocking batch runs to 2,400 ticks (holds), so 10 × 2,400 ticks at about 1,000 games (2v1 0.072 s/tick on
  the laptop, T12) ≈ 1,700 s per size against about 380 s packed (below): about 4–5 times the GPU-h.
- The physics parameter file comes only from the game file (`score.py:290-294` changes the backend only); the blocking
  file names v0 (`configs/ste_l2/ratio_1p15_tag_off.toml:67`), and the noise file cannot be a physics game
  (`core/game_config.py:338-340`). A third, tier-2-only game file would be needed.
- Starts: SvgGame's band draw on the game's device (`score.py:335`), not SweepGame's tiled draw, and not a saved set.
- No controls (`gates = []`, `score.py:313`), no C-1a, no run contract (cap, resume, stop), no L2.6 words, no clip capture.

**Rejected (b) in place: generalising `scripts/ste_tier12_l26.py`.** Hard-wired 3v3 and six drones (`:57`), T44's
starts (`:516`), known answers at 3v3 only (`:58`), C-1a at 3v3 (`:605`), one world per process (`:670`), a tag-fires
control that cannot fire with the tag off (`:677-678`), repeat copies gated only with the error off (all groups here
have noise, so all would be INFO), rule-pair plumbing built for rule changes, not script pairs. A list of sizes in one
process is impossible (above). Rewriting it would also change the code of a finished record (T71) and its tests.
**Kept from it, by import:** `predict_word`, `group_word`, `effect_word`, `cross_word` (`:345-377`), the
`condition_check` pattern (`:228-253`), the tiled control batches (`:676-678`), the Isaac start (`:917-934`), and from
L1.8 `isaac_world_factory` and `paired` (`ste_tier2_score_l18.py:742`, `:629`).

**Rejected (c) alone: the sweep driver on a physics game file.** It never starts Isaac (no `_isaac_app` import in
`ste_sweep_l011.py`), and `sweep.play_batch` builds SweepGame with no world (`sweep.py:701`); SvgGame refuses the
physics backend without one (`core/game.py:127-128`). So it carries tier 1 only.

## Tag off on tier 2: has it run? (MEASURED)
Yes, but not with this game. S2b's T13 played 60,000 tag-off physics games at 2v1 and 5v3 on this laptop
(`configs/s2_game.toml` has no `[tag]`, so the tag is off by default, `tests/test_tag_rule.py:274`; record
`records/2026-11-17_s2b_scripted_compare_record.md`: no upsets, no NaN). A CPU test plays the physics preset with the tag
off on the PyTorch world (`tests/test_score.py:259`). T71 played this arena, zone_disc_ring starts and the v1 nominal
file on tier 2, with the tag on, at 3v3. Never run: tag off + the blocking file + nominal + 2v1/3v2/4v3 + these
scripts. The CPU dry run and the Isaac smoke are its first contact.

## Cells and starts
| Size | Guard scripts | Strike scripts | Cells |
|---|---|---|---|
| 2v1 | `guard_mirror_z`, `guard_mirror` | `strike_straight`, `strike_high`, `strike_low`, `strike_late_low`, `strike_late_high` | 10 |
| 3v2 | `guard_field_z`, `guard_field` | the same five | 10 |
| 4v3 | `guard_field_z`, `guard_field` | the same five | 10 |

- 1,000 games per cell (L2.6's resolution; fits, see Memory). Game seed 110000 (T114's), per size one draw of 1,000
  starts tiled over the size's cells (SweepGame's rule), drawn by tier 1 on the CPU. The CPU draw is not T114's CUDA
  draw: these are new starts (MEASURED: `_start_gen` is on the game's device, `sweep.py:418`).
- The tier-1 `_true` arm plays the same starts (same seed, size and draw); its cells are in the starts check.
- Tier 2 adds one repeat cell per size (the `_z` Guard v `strike_straight` again): its world is 11 × 1,000 games.
- Tier 2 loads the starts from tier 1's main batch of that size, checks that every tier-1 cell of the size has one
  sha256, writes `starts.npz` and its sha256 into its run folder, and plays them through `exploit.FixedStartsGame`
  (`exploit.py:602-613`) via `exploit.play_cells` (`:775-815`) with a Reference built from them.

## Game and parameter files
| Use | File | Note |
|---|---|---|
| Tier 1 main (gated words) | `configs/ste_l2/blocking_1p15_noise.toml` | blocking game + tier 1's noise, commander reads the estimate (L2.8a) |
| Tier 1 INFO arm | `configs/ste_l2/blocking_1p15_noise_true.toml` | commander reads the true state, as tier 2's commander does; CPU, free |
| Tier 2 | built by the driver from the main file: `estimate_error` reset to off, `starling_layer.backend = "physics"`, `physics_params = "params/starling_physics_v1_nominal.toml"` | the physics backend refuses `[estimate_error]` (`core/game_config.py:338-340`); one `replace` call, so the check runs once on the final values (`:411-433`) |
| Tier 2 state error | `params/starling_physics_v1_nominal.toml` | v1 but for the six `state_error_*` keys (T63 values, EXPLORATORY), as L1.8 and T71 used |
| K1 (control) | `configs/ste_l2/ratio_1p15_tag_off.toml` | noiseless; in `noiseless_game_files` |
| Reach fires (control) | `configs/ste_l011/zone_2p4_tag_off.toml` (tier 2: its physics form, built the same way) | noiseless; in `noiseless_game_files` (T114's control game) |

Both gate files carry `[run] position_noise = "on"` and name their game files and `noiseless_game_files` explicitly
(tier 2: `[games]` main = the noise file, reach = the zone 2.4 m file; `noiseless_game_files = ["reach"]`). Scan rule
for tier 2 (MUST, the L2.8 builder is adding it to the shared scan function): a physics-backend game counts as noise-on
when its parameter file has any `state_error_*` above 0. The tier-2 driver applies the same rule to every config it
builds and refuses a noise-off one (all `state_error_*` 0, or a noiseless file) outside a control batch. Its condition check (L2.6's pattern): the tier-2 config equals the blocking file (`ratio_1p15_tag_off.toml`) but
for the backend and the parameter file; the parameter file differs from v1 only in `state_error_*` and flies its values.

## Controls (gated: a FAIL stops that job, exit 6, and the reader writes no word)
| Control | Where | Known answer |
|---|---|---|
| reach_fires_<size> | tier 1 and tier 2, zone 2.4 m game, `zero` v `strike_straight`, 200 ticks (tier 2: tiled over 11 cells) | every game a reach; a single miss stops the job (the still Guards sit within 0.8 + 1.10 = 1.9 m of the centre, inside the 2.4 m zone edge, so nothing can block: a miss means a broken zone test, a drone that did not fly 0.35 m in 10 s, or an upset). T114 played it at 1v1 and 5v3 only (1,000 of 1,000 each); never at these sizes, never on tier 2: first contact |
| stand_still_<size> | tier 1 and tier 2, 600 ticks (T114's window), both Guard scripts v `zero` (tier 2: alternating over 11 cells) | 0 reaches. T114: 0 of 6,000 at 1v1 and 5v3 only; other sizes and tier 2 are first contact |
| k1_<size> | tier 1, noiseless file, `cell_count_band` | 2v1 `guard_mirror` v `strike_high` 0–5; 3v2 `guard_field` v `strike_straight` 766–870; 4v3 `guard_field` v `strike_straight` 585–713 (PROPOSED, below) |
| same_seed | tier 1, the 2v1 main batch played twice (CPU) | equal game for game |
| paired_starts, no_tags, no_nonfinite_actions | tier 1 (sweep's) and tier 2 | one start set per size; 0 tags; 0 non-finite actions |
| tier1_run_ok | tier 2, before Isaac starts | tier-1 run complete, every control PASS, its gate file's sha256 = the one pinned |
| condition_<size> | tier 2 | above |
| starts_<size> | tier 2, every batch | every cell's `start_sha256` = `starts.npz`'s |
| C-1a before every tier-2 batch | tier 2 | Isaac Lab v the torch twin, 20 ticks, ≤ 0.02 m (L0.13; `source/svg_training/ste/tier2_train.py:422-440` at the run's size) |
| tier2_<size> | tier 2 | ran the physics drone; 0 non-finite wrench or setpoint |
| z_lift_<tier>_<size> | reader; tier 2 from the kept trajectories; tier 1 from a 40-tick CPU capture of the same four cells (`viz/replay3d.capture_batch`, 1,000 games a cell, the run's seed, so the run's starts) | median over games of the live Guard drones' mean height at tick 40 (2.0 s): `_z` v `strike_high` ≥ 1.40 m; `_z` v `strike_low` ≤ 1.00 m; both parents within 1.20 ± 0.05 m (below) |

**K1 bands (PROPOSED, SHOULD from review).** These starts are a new 1,000-game draw, not T114's, so the count differs
from T114's single count by the noise of both: SD of the difference = √2 × the binomial SD. Band = T114's count ± 3 SD
of the difference: 3v2 818 ± 52 (SD 12.2); 4v3 649 ± 64 (SD 15.1); the 0-of-1,000 cell keeps 0–5 (L2.8c).

**Why z_lift is a known answer.** `strike_high` and `strike_low` move vertically first to 1.7 m and 0.6 m (`BAND_INSET_M`
0.1 m inside the 0.5–1.8 m band, `opponents/scripted.py:244`, `:350-368`), at 0.5 m/s, so by about 1.2 s the Strike
drone is at its height. It then needs at least 2.75 − 0.8 − 1.10 = 0.85 m of closing before the filter acts, which
takes past 2.0 s, so at tick 40 no contact has shaped the heights. A `_z` Guard aims at its Strike drone's height at up
to 0.333 m/s with no deadband (HG_TASK_PLAN L2.8b), so by 2.0 s it is at least 0.2 m off 1.20 m unless the script did
not act. The parents never command vertical speed (`scripted.py:33`) and hover within a few cm. A failed z_lift means
the height rule did not reach that tier: no word is written for that size.

INFO, not gated: tier 2's repeat cell (copy noise; each copy draws its own state error), upsets, the true-height spread of
the kept tier-2 games, the tier-1 `_true` arm.

## Reading (INFO; words fixed now; Wilson 95 %; "observed in the training simulator")
1. **Per cell, tier 1 (main file) v tier 2:** L2.6's words (`ste_tier12_l26.py:345-353`): "tier 2 differs by more than
   T13's 0.10" if |gap| > 0.10; else "tier 1 predicts tier 2" if the intervals overlap; else "tier 2 differs, inside
   T13's 0.10". At 1,000 games overlap needs a gap under about 0.06. 30 cells, no multiplicity correction.
2. **Per size:** L2.6's group words (`:355-360`) over its 10 cells.
3. **Does height matching help on both tiers?** Per size and Strike script, parent → `_z` per tier: "raises / lowers the
   Guard team's hold" or "no change detected"; across tiers L2.6's cross words (`:363-377`).
4. **Owner flag (FIXED by the plan):** any size where the `_z` Guard's tier-2 hold minus tier-1 hold ≤ −0.10 against
   `strike_high` or `strike_low`, on the main arm OR the `_true` arm: "the owner hears before L2.9 launches". The late
   scripts are shown beside, not flagged. Boundary: the flag includes exactly −0.10 (the plan's "0.10 or more below");
   reading 1's "differs by more than T13's 0.10" excludes it (L2.6's code, `> 0.10`). A cell at exactly −0.100 is
   therefore flagged and worded inside 0.10 on purpose: at the boundary the owner is told.
5. **Maximin per size and tier:** the best Guard script's worst hold over the five Strike scripts, with T114's
   "defended" rule (Wilson lower bound ≥ 50 %). Says whether tier 2 would change L2.9's word at these three sizes.
- Readings 1–5 use the main (estimate) tier-1 file; the `_true` arm is shown beside them, INFO, with the same words.
- Also INFO: same-outcome share and paired counts (`paired`); closest 3-D approach; the height difference at each Strike
  drone's closest Guard approach (`pass_dz_m`, sweep's pass record, also for tier 2, build item 2); game length; the
  `_true` arm's words against tier 2. Tier 2's commander reads the true state and tier 1's main file the estimate, so the
  `_true` arm is the closer analogue; the main file is what L2.9 plays.

## Memory and GPU-hours (laptop RTX 5070 Ti, 12 GB; the desktop holds about 1.6 GB)
**Memory (PROPOSED from MEASURED points).** Laptop, tier 2, 3v3, process memory (nvidia-smi): 1,024 games 2,491 MiB;
8,192 games 3,523; 16,384 games 4,703 (`records/2026-11-21_ste_l02_speed_record.md:39-53`): about 2.35 GB plus
0.024 MB per drone body. This run's worlds: 2v1 33,000 bodies ≈ 3.2 GB; 3v2 55,000 ≈ 3.7 GB; 4v3 77,000 ≈ 4.2 GB, plus
the capture (320 games × 2,401 ticks × 7 drones × 5 floats, about 0.11 GB at full length) and the C-1a twins. Peak
with the desktop: about 6–7 GB at 4v3. No T71, T13, T14 or L1.8 record states memory. The smoke measures it (torch
peak reserved and nvidia-smi device-wide after each batch); `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`. The
smoke plays 100 ticks, so its capture holds about 1/24 of the full buffer: its peak is read with a 0.5 GB margin added
(the full capture plus allocator slack).

**Rates.** Laptop, tier 2: 3v3 15,000 games, a full 2,400-tick batch 616–637 s, 0.26 s/tick (T64,
`records/2026-11-23_ste_l18_tier2_record.md:53-55`); 3v3 8,192 games 0.20 s/tick (T48). Scaled to 11,000 games by drone
count (T48: 2v1/3v3 0.65, 5v3/3v3 1.37), with ×1.4 at 4v3 for the blocking game's filter load (T114 tier 1: 4v3 costs
2.2 × 3v3 per game-tick, `records/evidence/2026-12-01_ste_ratio_test/results.md:700-710`, diluted by tier 2's filter
share of about 0.27, T12): 2v1 0.13, 3v2 0.19, 4v3 0.32 s/tick (PROPOSED). Fixed per process 150 s (T64: about 75 s for
Isaac, the world and three C-1a). Laptop/5090 factor about 2.5 per tick (T71 3v3 7,000 games 0.080 v T48 8,192 games
0.200), UNVERIFIED (different game files and counts); not used, the rates above are laptop rates.

| Job | Ticks | Expected | Cap (worst: rates × 1.5, then × 1.1) |
|---|---|---|---|
| Tier 1, all sizes (CPU) | — | 0 GPU-h; about 0.5–1 h wall (T113's CPU 9.8 µs per 3v3 game-tick, scaled; laptop CPU UNVERIFIED) | 0 |
| Smoke, 4v3 only, 100 ticks of every batch | 300 | 0.07 | 0.10 |
| Tier 2, 2v1 | 200 + 600 + 2,400 | 0.16 | 0.24 |
| Tier 2, 3v2 | same | 0.21 | 0.32 |
| Tier 2, 4v3 | same | 0.33 | 0.52 |
| 3-D render, 6 games (holds at every 4th tick, OPEN) | — | 0.24 (5090-measured render constants, `scripts/ste_l5_clips3d.py:101-110`; laptop UNVERIFIED) | 0.40 |
| **L2.10** | | **about 1.0** | **1.6 (PROPOSED task cap)** |

The 600-tick stand-still on tier 2 costs about 0.02, 0.03 and 0.05 GPU-h at 2v1, 3v2 and 4v3 (about 0.10 in all; worth it:
T114 never played it here). **Rise against the plan:** HG_TASK_PLAN put L2.10 at 0.3–0.4 GPU-h from T71's 0.145 on
the RTX 5090; T71's batches ended within about 500 ticks, these run 2,400, on the slower laptop. The lead tells the
owner (side-track rule: why and GPU-h when added).

Every main batch is expected to run its full 2,400 ticks: one hold in 11,000 games keeps the batch going. The budget
on 1 Dec 2026: 5.047 of 13.0 used; L2.10 at about 1.0 plus L2.9's 2–4 leaves about 4–6 for training (plan: cap ruling).
Cheaper options for the lead: 500 games per cell (about −25 % of tier-2 time, intervals about 1.4 × wider); 3-D only
for the reaches plus one hold (≈ −0.1); not cheaper: tier 1 is already free.

## Videos (STANDARDS §8; owner, 1 Dec 2026)
- The tier-2 main batch keeps every tick of the first 32 games of every cell, `_z` and parent (`viz/replay3d._CaptureFixedGame`,
  `replay3d.py:96-135`), so clips are the counted games, not replays (T64: CUDA tier 2 is not bit-exact).
- Pick rule (fixed now): per size, the `_z` cells in order of tier-2 holds, lowest first (ties: the gate file's Strike
  order); the first cell whose kept games hold both outcomes gives its lowest-index hold and lowest-index reach;
  failing that, the same over the parent cells, then any kept game of the other outcome at that size; none: "not
  among the kept games". Each size so gets one held and one reached game for both 2-D and 3-D.
- 2-D: top-down with the height panel (`viz/replay.render_replay`, as `scripts/ste_l26_clips.py`), CPU, by the reader.
- 3-D: top view and 3-D view, MP4 + GIF, the VID-1 renderer on the picked trajectories (display drones, positions and
  yaw only: tier 2's tilt is not drawn). Holds at every 4th tick with the speed in the caption (lead's call; full rate
  ≈ 0.64 GPU-h at 5090 constants). Its own launcher job after the reader.

## Build list (one Opus builder; tests first, each seen to fail; about 900 lines of code, 400 of tests)
1. `configs/ste_l2/l210_tier1_gates.toml` (sweep format; `position_noise = "on"`, `noiseless_game_files` = K1's and
   reach fires' files; device cpu; seed 110000; groups: controls first, then m2v1, m3v2, m4v3, same seed, then the
   `_true` arm `t2v1`, `t3v2`, `t4v3`). Tests: loads with `sweep.load_gates`; passes the R70 scan test; 30 main cells.
2. `ste/exploit.py` `play_cells`: return the pass record (`PASS_KEYS`, already kept by every SweepGame step,
   `sweep.py:505-521`) and an optional `keep` capture returning `trajectories`. Test: without `keep` every existing key
   is unchanged bit for bit (CPU); with `keep`, the trajectories' outcome and end step equal the per-game arrays.
3. `configs/ste_l2/l210_tier2_gates.toml` (own format: `[run]` with the noise keys, `[job]` per-size caps, games,
   params, the tier-1 gate path and sha256, cells, controls, laptop fallback rates, clip rule, reading).
4. `scripts/ste_tier2_l210.py --size S --tier1-run <folder>`: Isaac headless, one size; controls above; per-game
   files, kept trajectories, peak memory and seconds per tick per batch; run contract as L2.6 (cap, resume, exit codes);
   `--dry-cpu` on the PyTorch world for tests.
5. `scripts/ste_l210_read.py`: CPU; refuses unless the tier-1 run and three tier-2 runs are complete with every control
   PASS; z_lift (with its tier-1 CPU capture); readings 1–5, results.md / results.json, 2-D clips, the pick list for the 3-D job.
6. Tests (`tests/test_ste_l210.py`): gate files load and pin; the tier-2 config equals the blocking file plus two keys;
   starts from a fake tier-1 folder load, and a changed start is refused; the tier-2 gate file passes the R70 scan; a
   physics config whose parameter file has every `state_error_*` at 0, or a noiseless file, is refused outside a
   control; z_lift passes on the torch world with the real scripts and fails with the parent named as `_z`; the K1 bands; a dry-CPU run at 2v1, 3v2 and 4v3 (16 games, 60 ticks) passes every control; reach fires and stand still on
   the torch world; the words reuse L2.6's (imported); the owner-flag and pick rules; nothing written outside the run folder.

## Order and stop rules
1. Build → one Sonnet QC → merge. 2. Spec + gate files → one Sonnet review. 3. Tier-1 CPU job (not alongside any GPU
   job). 4. Smoke at 4v3 (`isaac_preflight.sh --approved-headless`, alone on the GPU). 5. Tier 2: 2v1, 3v2, 4v3, one
   launch each through `scripts/ste_job.py`. 6. Reader → one reviewer (INFO) → 3-D job → record, ledger row.
- A failed control stops its job (exit 6); the reader writes no word.
- Before any tier-2 launch the smoke must show: every control PASS; 0 non-finite values; C-1a ≤ 0.02 m; device-wide peak
  + 0.5 GB ≤ 10.5 GB. Above that: 500 games per cell, gate file re-pinned before any run, the owner told.
- A job stopped midway (tier 1 or tier 2: cap, signal, crash) resumes with the same command at the next unchecked batch
  (run contract); a gate file whose sha256 changed after its first launch is refused (exit 2): a new pin means a new
  run folder.
- A size whose worst case exceeds its cap is refused before Isaac starts (exit 2); projected L2.10 GPU-h above the
  announced cap stops and asks.
- Reading 4 fires: the lead tells the owner before L2.9 launches.
- A change needed outside `svg_training/`: stop and ask.

## What it cannot show
- Flight. Tier 2 is another simulator (PhysX, PX4 1.14 cascade copy, SIM-ONLY yaw gains), not the AirStack simulator.
- The real vertical response: neither tier is fitted to vertical flight logs (VERTICAL_LOGS_REQUEST pending).
- The same noise on both tiers: tier 1 has position and velocity error read by the commander (main file); tier 2 has
  position, velocity and attitude error inside the cascade, with the commander reading the true state. Tier 1 carries
  a 0.148 s lumped delay, tier 2 none (L2.6). The `_true` arm separates only the first difference.
- Observation noise (scripts see exact positions), adaptive attackers, other sizes (L2.9), other arenas or speeds.
- One start set per size, one seed, 1,000 games: shifts under about 40–60 games are not seen; paired games are read with
  unpaired intervals.
- 3-D clips draw positions and yaw only, not tilt.

## Lead's review (2 Dec 2026, RTX 5090 session): frozen, with the build's deviations
Build reviewed by one Sonnet QC (7 findings), one fix round (run-contract tests for exits 3-6 and resume; the capture's
parked-drone fill vectorised) and a Sonnet verifier. Recorded here, none moves a gate value:
- **Machine.** L2.10 runs on the RTX 5090 (owner R71), not the laptop. The laptop rates stay in the tier-2 gate file as
  the fallback; a run of record needs `--rates-from` a passed smoke, so the 5090's own measured rates set each size's
  projection. The smoke's memory guard (device-wide + 0.5 GB <= 10.5 GB) is kept at the laptop value on the 5090's 32 GB:
  conservative, and it keeps the run sized for either machine.
- **Noise check is position-only.** The tier-2 driver uses the shared `noise_rule.game_noise`: a physics parameter file
  counts as noise-on when a `state_error_pos*` key is above 0 (a velocity or attitude sigma alone is not position noise,
  as in tier 1). Stricter than this spec's "any `state_error_*`" above; everything the spec refuses is still refused.
- **tier1_run_ok is a refusal before Isaac (exit 2, nothing written)**, not a gated FAIL (exit 6): an unfinished tier-1
  run must not make the tier-2 folder terminal. Recorded as PASS in `controls.json` when it holds.
- **Memory guard gated in the smoke only**; INFO in a run of record (a finished, valid batch is never failed after the
  fact; the run of record depends on the smoke having passed it).
- **C-1a plays the size's `_z` Guard v `strike_high`** (20 ticks, <= 0.02 m, seed 130102) instead of L0.13's
  mark_edge v straight, so the check exercises vertical flight. In the gate file.
- **The reader pairs tier 1's first n games per cell with tier 2's n** (both 1,000 in the run: no change).
- **The tier-2 gate file lists `blocking` in `noiseless_game_files`**: the condition check's reference file, never played.
- **3v2 cap 0.32** is 1 s under the laptop-fallback worst case (1,153 s); unreachable in a run of record (smoke rates
  required). Kept.
- **Budget** (lead, announced to the owner): L2.6 1.5 -> 0.2 (done, 0.145 used), L1.11 1.2 -> 0.1 and L1.13 2.1 -> 0.1
  (finished on the laptop, 0 GPU-h on the RTX 5090 ledger), L2.10 = 1.6 FIXED (R71), L2.9 = 3.1 PROPOSED (set again from
  its pilot). The L1 + L2 task caps sum to 12.6 of 13.0.

