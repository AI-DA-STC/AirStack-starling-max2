INTERNAL · plan for building the redesigned skill network (LS1-R) at the 1.15 m tag and its runs of record (owner R49 to R54, 28 Nov 2026): what is built, at which rungs and sizes, the marks, the GPU and CPU cost, the known risks from step E and the owner's decisions · links: [LS1_REDESIGN.md](LS1_REDESIGN.md) (the design, sections 3 and 5), [LS1_REDESIGN_PILOT_RESULTS.md](LS1_REDESIGN_PILOT_RESULTS.md) (the 1.6 m pilots), [LS1_1P15_SWITCH.md](LS1_1P15_SWITCH.md) (the move to 1.15 m), [the switch record](../../records/2026-11-27_ste_ls1_1p15_switch_record.md) (step E), [README.md](README.md)

# LS1-R build at the 1.15 m tag: plan (28 Nov 2026)

**Draft.** Written by the lead (Opus 5.5) before any build. Advisor read (Fable 5.2, read-only agent, 28 Nov 2026): go
with changes; all twelve folded in below. One reviewer (Sonnet 5.5, 28 Nov 2026): 1 blocker, 7 should-fix, 5 nits,
all folded in. Owner rulings on section 6: R55 (run the check), R56
(replace run 0), R57 (LS1.4 cap 5.5), R58 (run 0 against `guard_parked_ring`, mark 0.916), R59 (`[stop]` as drafted).
Training simulator, tier 1. Nothing here is flown.

## 0. In plain words

The redesigned skill network (one small network per script, each reading the game from its own drone's frame) copied
all 11 scripts well enough at the 1.6 m tag (pilots, PASS on both teams at two seeds). Route 3 now runs at the 1.15 m
tag (R51). The same networks, replayed unchanged at 1.15 m, fail (step E): they never saw drones 1.15 to 1.6 m apart.
The build fits its own networks on 1.15 m games, so E's fail is a known risk, not a verdict on the design.

The owner's rulings fix the design: per-skill networks (R49, pilots); R3 inputs for `strike_sacrifice` and
`strike_converge` (R53); `guard_field` at R2 (R54); the 1.15 m copy limits (R52). This plan says what is built, how it
is checked, what it costs, and the one choice the lead puts first: **a short CPU check at 1.15 m before the build
(section 2)**.

## 1. Fixed by the rulings and the pilots

| Item | Value | Source |
|---|---|---|
| Shape | one MLP per skill, 3x128, Linear + ELU, run all then pick by `gather` | LS1_REDESIGN 3.4; pilots (S-shared did not play) |
| Rungs | Guard: every skill R1 + R2 (`guard_parked_centre` masked to exact 0); Strike: straight, flank, high, low at R1 + R2, sacrifice and converge at R3 | pilots S1 (Guard), S2 (Strike); R53, R54 |
| Output frames, mask | zone-line frame; `[K, 4]` mask from round 0's labels (`initial_net` leaves it all ones, so C4 keeps its meaning) | 3.5, 3.6 |
| Fit | Adam, 2 % warm-up, cosine 1e-3 to 1e-5, own-row weight 2, masked per-skill loss, fit seed 150003; batch 8,192 | 3.7; the pilots' settings |
| Final-round epochs | E = 1.5 × steps × 8,192 / 8,000,000, rounded up: **62** for 40,000 steps; **123** for 80,000 steps, which section 2's B result gives `guard_mirror`, `guard_mark_edge` and `strike_converge` (with 3x256); so E is per skill | 3.7's rule; section 2 |
| Data | 4 DAgger rounds, script share 1, 0.5, 0.25, 0; 4,096 games × 600 ticks; 2,000,000 kept rows a round; absent quota; switch floor; label control 1e-5 | 3.1 (unchanged) |
| Game and gates | `configs/ste_ls1/distil_gates_1p15.toml` (R52 limits, `d5fdd013…`) gets the 3.8 changes; the 1.6 m file is left as it is | R51, R52 |
| Copy check | LS1.2 at 1,000 games a cell on T44's starts, every R52 limit and control C1 to C7; on the GPU with a same-device reference (R63, section 3; the equivalence script changes for that only) | 3.8, 4.4, R63 |
| C9 | an LS1.1 driver control (`ste_ls1_distil.py`), not an LS1.2 one: for `strike_sacrifice` and `strike_converge`, the scripts' switch quantities rebuilt from the R3 features equal the scripts' own within `features_check_atol` 5e-5 on every kept row (ties excluded and counted). 3.3 defines C9 through the R4 closed forms; the build ports the needed closed forms (the pilots' `lsr.py` `r4_block`, `s0d.py`) as driver-only code, R4 itself is not built | 3.3, 4.2 (0d), 5.1 |
| Stop rule | NOT DISTILLED: no limit moves; one announced fix round; then LS1 stops. Today's `fix_round` text allows `[data]`, `[dagger]`, `[net] hidden` and `[net] zeroed_inputs`, not `[fit]` epochs and not new inputs. 3.8 has the build replace the `[stop]` text in the owner's wording; that wording is ruled (R59, decision S, section 6) | `[stop]` of the gate file, R47 |

## 2. First: a CPU check at 1.15 m before the build (P4, lead's recommendation)

**The question.** Does the pilot design, fitted on 1.15 m rows, pass the 1.15 m copy check? E says the 1.6 m fit does
not carry over; it cannot say whether a 1.15 m fit passes. The build costs about 1.5 to 2.5 agent-days before its first
run of record; this check costs a few CPU hours and reuses the pilot harness (scratch, not of record).

**How (scratch, CPU, 0 GPU-h).**
1. Rows at 1.15 m, per team, with the existing collector (`distil`; `_check_net` and `one_code` accept the pilot
   assembly: `_check_net` reads `team`, `skills` in `[players]` order and `team_size` 3, `one_code` calls
   `forward(obs, slot, z)`. The keep errors do not: `row_error` reaches `_flat_codes`, which runs the network on K
   copies of each row, so the driver also patches `distil._flat_codes` to use the assembly's `all_flat`, as the pilot
   harness patched `skill_net.all_codes`, with a test that both paths agree on a few hundred rows), on
   the CPU, the R52 gate file's `[data]` and its seeds (never T44's starts): round index 0 (scripts fly, share 1) and
   round index 3 (`round_seed` of round 3; the E pilot assemblies fly, share 0, so their errors set the keep weights),
   2,000,000 kept rows each as the collector keeps them. `lsr` is pointed at `tag_1p15`, as in E.
   **Measured here, at full size, before the keep** (`Rows.absent()`, the near-switch flag): the natural share of rows
   with a team-mate absent at 1.15 m (`absent_min_share` 0.2 was set at 1.6 m from 0.22 and 0.27) and the near-switch
   share (`switch_jump` 0.2, `switch_floor` 1.0 were set at 1.6 m). **Rule, written now:** `absent_min_share` stays 0.2
   if the 1.15 m natural share of either team is at least 0.1 (the keep then lifts absent rows at most twice their
   natural share; above 0.2 it is harmless, the keep takes the larger); below 0.1 the lead reports it and asks the
   owner before M6. `switch_jump` and `switch_floor` stay unless the 1.15 m near-switch share of round 0 is below half
   or above twice the same share on LS1.1's round 0 rows (1.6 m, `runs/2026-11-26_ste_ls11_distil_*`), measured the
   same way (LS1.1's fit report holds it over kept rows only, so both are read over kept rows); then the lead proposes
   values to the owner before M6.
   **Measured (28 Nov ~12:20, `runs/2026-11-28_ste_ls1r_check_1p15/results/shares_*.json`):** natural absent share
   0.155 (Guard), 0.146 (Strike), at least 0.1, so `absent_min_share` stays 0.2; near-switch share of round 0 over kept
   rows 0.143 (Guard; 0.167 at 1.6 m) and 0.332 (Strike; 0.303 at 1.6 m), inside half to twice, so `switch_jump` and
   `switch_floor` stay. Collection took about 1 to 2.5 min a round per team, not the 0.5 to 1.5 h estimated.
2. Refit the deciding assemblies with the pilots' exact fit: 3x128, 40,000 steps, batch 8,192, **1,000,000 training
   rows from round 0 and 1,000,000 from round 3, games with `game % 5 != 0`** (held-out rows `game % 5 == 0`), fit
   seeds 150003 and 151003: Guard S1 (all R2), Strike S2 (R3 on sacrifice and converge); 20 fits (4 Guard skills and
   6 Strike skills, two seeds each; `guard_parked_centre` is masked to exact 0 and not fitted).
3. Replay every gated cell at 1.15 m with the E harness against step C's script games, both seeds; plus the controls:
   the script-oracle arm, the C4 analogue and **the gate's C5 control on the check's networks** (each code flies the
   next skill's network, as `cells.toml` sets it; at least 15 of the 30 fixed cells missed per team, at both seeds; C3
   replays T44's scripts with no network, so it has no network form): C3 and C5 have never been run on
   per-skill networks at either tag, and at 1.15 m there are many lopsided cells (22 Guard, 30 Strike; E's C4 fell to
   26 of 30 on the Guard team), so a control that would fail in LS1.2 is found here.

**Marks, written now (as E's):** LS1_REDESIGN 4.4 with R52's limits; headroom median ≤ 9 and ≤ 5 cells over 20; worse
of two seeds; controls: the script-oracle arm 0 changed games, the C4 analogue and the permuted analogue each ≥ 15 of
30 fixed cells missed (either failing voids the read).

**What each result means.**

| Result | Next |
|---|---|
| PASS on both teams | build as section 3; the build's own LS1.2 decides |
| MARGINAL on a team (gate limits met, headroom missed) | owner decision 6 of the redesign (4.5), not waived: the lead brings the cells and a recommendation before M6 |
| FAIL on a team | the failing skills are **4.4's trigger set** (the pilots' `stage2.trigger_set` hard-codes 30; the check's driver uses 31) of the failing replay, word for word, with R52's limit in its cell kind (cells with b + c > 31 or an interval not inside ±0.045). **Step one, data** (like 4.4's rescue, but without its ratio test: the check's rows are already 1.15 m network-flown rows, so there is no state shift to test for): one more round flown by this check's own seed-1 refit assemblies (round index 4 of `[data]`, its own seeds, never T44's starts), every skill of the trigger set refitted at both seeds on rounds 0, 3 and 4, every gated cell replayed at both seeds. The build has 4 DAgger rounds and 8,000,000 final-round rows, so a FAIL on two rounds is weak evidence against the rungs. Step one's fit, fixed before it runs (28 Nov ~15:10, after the check's first read): 1,000,000 training rows from each of rounds 0, 3 and 4 (`game % 5 != 0`), 40,000 steps, batch 8,192, the skills' own rungs, seeds 150003 and 151003; skills outside the trigger set keep their check fits. **Step two, size**, only if step one fails: the triggered skills at 3x256 and 80,000 steps where their 4.3 screen r7 is above 0.10 (and E becomes 123). **Rungs**: R3 only where a skill has an R3 block (sacrifice, converge, flank, high, low, field). R53 covers sacrifice and converge only, and M5 builds R3 for those two only: R3 on flank, high, low or field is reported and needs owner decision 2 again (4.5) and an M5 addition before it enters the build. `guard_mark_edge`, `guard_mirror` and `guard_parked_ring` have no R3 block, so their next rung is R4, which hands the network the scripts' decisions: it may be reported, never adopted without owner decision 3, and M5 does not build it. Same marks, both seeds. The result and any change go to the owner before M6 |

**Step one's result and the B test (owner R61, 30 Nov 2026; fixed before it runs).** Step one read FAIL on both teams
(Guard worst cell 43 / 44 games, Strike 32 / 32, against 31; every failing cell is `guard_mirror` against
`strike_converge`; controls and command errors pass). Step two does not apply (the screens are 0.010 to 0.044, under
0.10), so the ladder above is spent and the owner chose B ("go with B", 30 Nov): a CPU test of the size lever that the
fix round may use (R59 `[net] hidden`), before the build relies on it. Scratch, not of record.
- Device (owner "go", 30 Nov ~12:10, after the CPU fits had run 8 minutes without a first checkpoint, MEASURED): the six fits
  train on the RTX 5090 (row draws from the same CPU generator; the net is moved back to the CPU before saving), and
  every replay stays on the CPU, so the reused script-oracle and C4 results stay comparable. A device change only:
  skills, sizes, data, seeds, rule and marks as below. The stopped CPU fits wrote no network; their logs are kept
  apart in the run folder.
- Skills: `guard_mirror` and `guard_mark_edge` (R2), `strike_converge` (R3): step one's trigger set.
- Fit: 3x256 (Linear + ELU), 80,000 steps, otherwise step one's fit word for word (1,000,000 training rows from each of
  rounds 0, 3 and 4 with `game % 5 != 0`, batch 8,192, cosine 1e-3 to 1e-5, own-row weight 2), seeds 150003 and
  151003. Every other skill keeps its check fit (P4).
- Replays: every gated cell at both seeds (replay set 6), plus the permuted analogue at both seeds; the script-oracle
  arm and the C4 analogue are the first read's. Same rule, same R52 limits, headroom marks, worse of two seeds.
- Reading (as fixed before the run): PASS on both teams means the size lever fixes this pairing, and M6 carries 3x256
  for these three skills as the fix round's named option (the build's own LS1.2 still decides). A FAIL or MARGINAL goes
  back to the owner (A: build anyway; C: R4 for `guard_mirror`, decision 3), with nothing else changed.
- **Result (30 Nov ~12:52): PASS on both teams, both seeds; controls PASS.** Guard worst cell 18 / 16 games (none over
  20, median 1 / 0); Strike 24 / 25 (2 / 3 cells over 20, median 1); limit 31. Script-oracle arm 0 changed games (150 and
  130 cells), C4 analogue 25 / 30 and 30 / 30 missed, permuted (C5) analogue 24 and 25 of 30 missed (15 needed). Row
  screens: `guard_mirror` 0.0095 / 0.0097 (step one 0.029), `strike_converge` 0.031 / 0.030, `guard_mark_edge` 0.0033.
  Two reviewers: numbers CONFIRMED (judge re-run byte-identical; the later device edits did not touch these replays);
  reasoning below. `runs/2026-11-28_ste_ls1r_check_1p15/results/judged_B.md` (5090 only until the check's evidence is
  committed).
- **What it shows, and what not.** 3x256 at 80,000 steps, on this check's rows (rounds 0, 3, 4; 3,000,000 training rows),
  clears the limit for this pairing. Size and steps changed together, so it does not say which one did it; it is a
  scratch check on three rounds, not the build's four DAgger rounds and 8,000,000 rows, and the build's own LS1.2 decides.
  Strike's room is thinner than Guard's: `strike_converge` against `guard_mark_edge` (24 / 22) and the unchanged
  `strike_sacrifice` cells (parked_ring 21 / 25, parked_centre 14 / 20) sit 6 to 11 games under the limit, and
  `strike_flank` has the highest Strike screen (0.043). Strike's pooled interval excludes zero (about 0.1 to 0.2 % of
  games lost by the networks), inside the ±0.01 margin. Cells move up to 5 games between seeds.
- **Decision (lead, under the owner's delegation of technical calls; recorded, owner told 30 Nov): M6 carries 3x256 from
  the start** for `guard_mirror`, `guard_mark_edge` and `strike_converge` (the other skills 3x128), with 80,000 steps for
  those three (E becomes 123 for them; section 4's central case). Reason: step one failed twice at 3x128 on the same
  cells, and holding the known fix back would likely spend the build's one fix round on it. The fix round keeps `[net]
  hidden` for any further size change; `strike_sacrifice` and `strike_flank` are its named next candidates. `[net]
  hidden` is one list today, so M6 adds a per-skill size (schema, loader, hash, `tests/test_ste_ls1_1p15_files.py`).
- The 28 Nov scratch code was lost when the machine restarted on 30 Nov. It was rebuilt from the session transcript
  (the committed step E and pilot code plus the recorded edits) and checked before B: the rebuilt scripts match the
  check agent's 28 Nov copies byte for byte, and re-judging the stored replays reproduces `judged.json` and
  `judged_step1.json` exactly.

**Cost (estimate).** Agent time about 2 to 3 h. CPU: collection about 0.5 to 1.5 h a team (two rounds; not yet timed
on the CPU; about 3 GB of memory per collected round per team), fits about 1.5 to 2 h with 4 jobs side by side,
replays and controls about 1.5 to 2 h. **About 4 to 6 h wall clock, 0 GPU-h**; a FAIL's step one adds about 2 to 3 h.
It runs while M5's code is written (section 3 does not depend on it until M6).

**Threads (RTX 5090 machine today, 32 threads; the laptop tonight, 24).** The full suite (one process) and the two run
0 ceilings (8 threads each) are running; the check's collection starts at 2 jobs × 6 threads, its fits go to 4 × 6
only after the ceilings end, and M5's own tests run at most 4 threads. Load is watched; D was stopped at load 98 on
27 Nov. At the switch tonight a running job stops cleanly at its next checkpoint and resumes on the laptop.

**Without it:** the build goes straight on; if its LS1.2 fails at 1.15 m, today's fix round can change the data, the
relabelling rounds and the size, but not inputs (rungs), so a rung problem found then stops LS1 again.

## 3. The build (as LS1_REDESIGN 5.1, at 1.15 m)

| Merge | Content | Size (estimate, 5.1) |
|---|---|---|
| M5 | `source/svg_training/ste/skill_features.py` (R1, R2, R3 for sacrifice and converge only; no R4), SkillNet v2 in `skill_net.py` (batched per-skill MLP, input mask, frames, `out_mask`, `all_codes_flat`, FORMAT 2), their tests (features never read 6, 7, 10, 11; masked channels exactly 0; ONNX within 1e-5; row-wise) | about 300 code, 300 tests |
| M6 | `distil.py` (fit schedule, masked loss, own-row weight, features), `export.py`, `ste_ls1_distil.py` (C9 with the ported closed forms of sacrifice and converge), `ste_l6_export.py` (FORMAT check), the gate file `distil_gates_1p15.toml` `[net]` (with per-skill sizes: 3x256 and 80,000 steps for `guard_mirror`, `guard_mark_edge`, `strike_converge`, section 2's B result), `[fit]`, `[data]` and `[stop]` per 3.8 and decision S (PROPOSED values, lead fills and hashes after QC); the run 0 opponent and mark in `skills_gates_1p15.toml` `[run0]` (decision 3); the GPU read in `ste_ls1_equivalence.py` and the GPU smoke in `ste_ls1_distil.py` (below, R62 and R63) | about 380 code, 320 tests |

Each merge: QC review (one reviewer), full suite in the background. R4 is not built (no assembly uses it); C9's
closed forms for sacrifice and converge are ported as driver-only code (in M6's figure). The build rewrites `distil_gates_1p15.toml`, so `tests/test_ste_ls1_1p15_files.py` changes with it.

**GPU training and GPU replays in M6 (owner R62 and R63, 30 Nov 2026).** Every PyTorch fit runs on the GPU (R62) and
the read (LS1.2) replays on the GPU (R63). The GPU and the CPU round differently in the last place and a game amplifies
it (step D, MEASURED: random noise 0.02 on the Strike copy changes up to 31 games in one cell,
[LS1_1P15_LIMIT_OPTIONS.md](LS1_1P15_LIMIT_OPTIONS.md)), so a GPU read compares like with like. What M6 changes:
- **Measured first (30 Nov, scratch, MEASURED).** The check's replay run on the RTX 5090 against the same stored CPU
  script games: B's seed-1 assemblies (Guard 150 cells, Strike 156) gave the same counts as their CPU replays in every
  cell (games changed, wins of each arm, pooled interval); command errors agree to 2e-5 at most; 3 to 5 times faster
  (4 to 6 min against 21 to 28). The script-oracle arm changed 0 game outcomes in 280 cells, but one game of one mixed
  cell (`guard_mirror + guard_parked_centre + guard_mark_edge` against `strike_converge`) ended differently in a detail
  that is not the outcome (the oracle control's game-for-game check), the same on a second run: GPU against CPU is not
  bit-exact everywhere, though it is deterministic. So the design below keeps the reference on the same device (it
  needs no tolerance for C2), and C1's CUDA keys start PROPOSED at 0 (`replay_count_tol_cuda_games` 0 holds or reaches
  apart, `replay_differ_tol_cuda_games` 0 outcomes different) on the fixed cells (T50 step C0: 30 of 30 exact; this run:
  0 outcomes changed); the CUDA branch of `exploit.replay_ok` already ignores a detail-only difference by design. They
  are confirmed or set by the C1 measurement before LS1.2.
- **Scripts.** `scripts/ste_ls1_equivalence.py` today refuses `[read] device = "cuda"` and a job with `gpu_h` other
  than 0 (its `_job_problem` and device check, both pre-flight); `scripts/ste_ls1_distil.py` refuses a `[smoke] device`
  other than "cpu" and a GPU job at `--gpu-h 0`. Both accept the GPU after M6; their docstrings and the tests that
  assert the refusals change with them. The smoke read (`--smoke`) plays on `[smoke] device` like the full read.
- **Reference stages on the same device.** Every reference stage plays on the GPU at the read's batch shape: C1 (the
  scripts on the fixed cells), C1m (mixed cells) and R2S (info cells). Every network arm (C2, C4, C5, C6, C7, R1) is
  compared with those GPU games, never with T44's CPU games. C3 (permuted from T44, no play) stays as it is: the one
  control still read on T44's CPU games. `[read] chunk_cells` (6, measured on the CPU) is measured again on the GPU and
  written before the read; it is part of `layout.json`.
- **C1 on the GPU.** C1 compares the GPU scripts arm with T44 on the fixed cells only (C1m and R2S have no T44 game)
  through the existing CUDA branch of `exploit.replay_ok` and its keys `replay_count_tol_cuda_games` and
  `replay_differ_tol_cuda_games` (already used by the L0 GPU replays), not a new key. Their values for the read are
  PROPOSED from one measured GPU-against-T44 replay of the scripts (a few cells, before LS1.2) and fixed in the gate file
  before the read. C1 stays a control: a miss stops the read (INCONCLUSIVE, exit 6, as today).
- **What C2 proves.** On the CPU, C1 ties the replay to T44 exactly and C2 then proves the network plumbing. On the GPU,
  C2 (`ScriptOracle` through `NetTwoLevelDispatch`) must still equal the GPU scripts arm game for game, with its command
  error within `[data] label_check_atol` as today: exact on the plumbing, while the tie to T44 is C1's tolerance only.
- **Limits.** The R52 limits were calibrated on CPU replays. C6 and C7 are judged against them as before, now as
  GPU-against-GPU pairs; the C1 measurement shows how much of a limit device rounding alone uses, reported with it.
- **Determinism.** `CUBLAS_WORKSPACE_CONFIG=:4096:8` set at the top of the script, before CUDA starts (so a resumed
  process has it too), and `torch.use_deterministic_algorithms(True)`. A test plays one batch of the scripts arm twice on
  the GPU and asks for identical games. GPU tests skip where CUDA is absent (the suite runs with
  `CUDA_VISIBLE_DEVICES=""`), so M6's QC runs that test file by hand on the RTX 5090.
- **GPU-hours (PROPOSED, set from the GPU timing smoke before each task runs).** LS1.0 (smoke fit and smoke read) and
  LS1.2 (the read) become GPU jobs; their caps in `configs/ste_learning.toml` (now 0.0, PROPOSED) are set then. The C1
  measurement and the `chunk_cells` measurement are paid from the timing smoke's share of LS1.1's 0.628 GPU-h left.
  Route 3 has no overall cap (R39, R43).
- **Fallback.** If C2 is not exact on the GPU or the determinism test fails, the read runs on the CPU as today, with the
  same gate file in a new run folder (`layout.json` records the device, and a resume refuses a changed one); no limit
  moves. The 1.15 m check (section 2) and its B test stay CPU replays (their reused oracle and C4 arms are CPU results).
  The calibration reads (LS1.5) keep `device = "cpu"` until the same change is made there.

## 4. The runs of record

| Job | What | Device | Marks |
|---|---|---|---|
| LS1.0 | smoke at smoke sizes (16 games × 120 ticks: too few rows to measure the absent share; section 2 measures it) | GPU (R62; was CPU) | runs end to end |
| GPU timing smoke | one round and one `one_code` call at 49,152 rows (5.2) | GPU, from LS1.1's cap | measures the fit, the features' overhead and the LS1.4 effect |
| LS1.1 | distillation, both teams side by side | GPU | the controls of the driver (labels, C8, C9) |
| LS1.2 | copy check of record | GPU with a same-device reference (R63; CPU is the fallback) | R52's limits and C1 to C7; DISTILLED or NOT DISTILLED per team |

**Gate file of record (fixed 30 Nov 2026, after M6a and M6b merged, `ce44b4b4`; before any run of record):** `configs/ste_ls1/distil_gates_1p15.toml` sha256 `6563b24bcc6b98d1464cbcc17c33ae0f120dd58839490d1f33ae02b5fbd5c24d` (its pins: `skills_gates_1p15.toml` `9d5bcf92…`, `cells.toml` `464fa2db…`, the scripts `b7ccafde…`, the game `tag_1p15.toml` `b2e09683…`). Every launch of LS1.0, the timing smoke, LS1.1 and LS1.2 passes `--expect-gates-sha256` with it. The C1 measurement before M6b's last commit ran on `7faf34c0…`, which differs only by one comment (LS1.0's cap). A later change to the file is a new file of record, announced first.

New run folders `runs/<date>_ste_ls11r_distil_1p15_{guard,strike}`, `runs/<date>_ste_ls12r_read_1p15_{guard,strike}`,
new ledger rows and one record. Videos as STANDARDS section 8 (LS1.1's clips).

**GPU-hours.** LS1.1's cap 0.8, 0.172 used, 0.628 left; the timing smoke (about 0.02, estimate) is paid from it too.
At 3x128 and E = 62 the redesign's low case applies: about 0.08 GPU-h per team (union about 0.1) without the
features' overhead, about 0.14 to 0.18 per team with it (5.3): both asks fit under the 0.6 left. **If E becomes 123**
(the central case): about 0.15 per team without the overhead, 0.24 to 0.31 with it; with the features cached the two
asks fit, uncached they reach the 0.6 left, and the lead raises LS1.1's cap to about 1.2 (the redesign's rule, 5.3)
and announces it before launch. The timing smoke decides which case applies.

**CPU (the fallback).** LS1.2 about 40 to 46 min (Guard) and 60 to 85 min (Strike) on the CPU (5.4); on the GPU 3 to 5 times faster (section 3's measurement); LS1.0 minutes.

## 5. Known risks from step E (named before the build)

- **Guard team against `strike_converge`.** 12 of the 13 Guard cells over 31 at 1.15 m; at 1.15 m converge commits
  closer, and `guard_mark_edge` and `guard_mirror` copies lost most there. The build's DAgger rows at 1.15 m hold these
  states; section 2 checks whether that is enough.
- **`guard_field`'s command error** (0.068 at 1.15 m with 1.6 m rows; 0.011 at 1.6 m). It is the best Guard script at
  1.15 m (g*), so its cells weigh more in head training.
- **`strike_converge` against mirror and mark_edge**: 34 (both seeds) and 32 (seed 1) games in S2 at 1.15 m, the
  only Strike cells over 31 (S2 at 1.6 m peaked at 16 and 15; at 1.6 m S1's single failing cell, 31, was also a
  converge cell).
- Headroom: the build's own read has no headroom mark (the gate limits decide), so a pass near 31 is a pass.

## 6. Decisions for the owner

| # | Decision | Ruling or recommendation |
|---|---|---|
| A | Run the CPU check at 1.15 m (section 2) beside the M5 build | **ruled R55: yes** |
| 3 | Run 0 against the parked Guard at 1.15 m: the best constant line-up reaches 984 of 1,000 and an untrained team 899 (mark 0.934, 18 games above the untrained team's upper bound; T97) | **ruled R56: replace.** Ceilings at 1.15 m by `scripts/ste_l3_run0_ceiling.py` (the untrained team as the script defines it: `strike_straight` on every drone), against `guard_mark_edge` and `guard_parked_ring` first, then `guard_mirror` and `guard_field`. **The lead's new rule** (not in the sources; the old rule only requires the mark above the untrained team's upper bound, which parked_centre meets by 18 games): the mark (best − 50) must be at least 50 games above the untrained team's Wilson upper bound; the opponent with the widest gap that meets it is proposed to the owner; if none does, the lead brings the options to the owner before LS1.4. The chosen opponent and its mark go into `skills_gates_1p15.toml` `[run0]` in M6. A harder run 0 may need more training: R46's 0.6 GPU-h ask per run 0 is re-checked against the timing smoke and announced if it moves |
| 3b | Run 0 at 1.15 m, after the four ceilings (28 Nov, scratch: copies of `skills_gates_1p15.toml` with only `[run0] opponent` changed, `runs/2026-11-28_ste_l3_run0_ceiling_1p15_{parked_ring,mark_edge,mirror,field}`, every control PASS). Best constant line-up / untrained team (Wilson upper bound) / mark − upper bound: parked_centre 984 / 899 (916) / +18; parked_ring 966 / 873 (892) / +24; mark_edge 643 / 578 (608) / −15; mirror 638 / 575 (605) / −17; field 371 / 355 (385) / −64. **No opponent meets the lead's 50-game rule**: at 1.15 m the best constant line-up beats the untrained team by only 16 to 93 games against every Guard script, so a run 0 built on 'reach the best constant choice less 50' cannot be a strong learner control at this tag | options for the owner: (a) **parked_ring, mark 0.916** (24 above the untrained bound; the largest gap, 93), run 0 read as a plumbing check that the learner improves on the untrained team, said so in the record (lead's recommendation); (b) keep parked_centre, mark 0.934 (18 above); (c) drop run 0 at 1.15 m and let LS1.4's main runs against route 2's arm carry the learner evidence | **ruled R58: (a)**, parked_ring, mark 0.916, read as a plumbing check ("a, fix round as drafted", 28 Nov 2026) |
| 4 | The LS1.4 GPU cap (R43: 4.0): route 2's comparison arm redone at 1.15 m adds about 0.9 to 1.1 GPU-h plus a 0.06 recipe pilot: 4.0 + 0.96 to 1.16 = **4.96 to 5.16** (earlier written "near 5.3") | **ruled R57: 5.5.** Written into `configs/ste_learning.toml` `[budget_ls.task_cap_gpu_h]` (and its test) after the running suite ends, with R55 to R57 in the rulings table. The features' cost inside `one_code` (LS1.4's main call) is not measured (1.5 to 3 times on the CPU); if the timing smoke puts LS1.4 above 5.5, the lead asks again before launch |
| S | The `[stop]` text the build writes (3.8, "in the owner's wording"). Lead's draft: "NOT DISTILLED: no limit is moved. One announced fix round is allowed. It may change only `[data]`, `[dagger]`, `[net] hidden`, `[net] zeroed_inputs` and `[fit] final_epochs`; not `[net.rung]` (new inputs are a named later build, R47). If it still fails, LS1 stops and the record says which skills do not copy and why." | **ruled R59: as drafted** (28 Nov 2026); adds `final_epochs` (the redesign's schedule lever) to today's list, keeps rungs out; M6 writes it into `[stop]` |

## 7. Order and time (estimates)

1. Owner answered A, 3, 3b, 4, S (R55 to R59).
2. Side by side: M5 code in its own worktree (agent, about 0.75 to 1.25 days) · section 2 check (CPU, about 4 to 6 h)
   · run 0 ceilings (CPU, running).
3. M6 after M5, adjusted by section 2's result (B: per-skill sizes), in two merges one after the other (both touch the
   gate file): **M6a** the distillation code (per-skill sizes and schedule, normaliser, `_flat_codes`, mask), export,
   C9, the gate file's `[net]`, `[fit]`, `[data]`, `[stop]`, the timing-smoke mode, and the GPU smoke (R62); **M6b** the
   GPU read (R63) in `ste_ls1_equivalence.py`, its C1 CUDA keys in the distil file's `[read]` (not the shared skills
   file). Lead's decisions after the advisor's read of M6a's brief (Opus agent, 30 Nov): `[run0]` (R58) moves to the
   LS1.4 prep, because editing `skills_gates_1p15.toml` re-hashes its pins in the distil file and in the two 1.15 m
   calibration files of record, and LS1.0 to LS1.2 do not read it; the fit matches the check's `fit_skill` (sampler with
   replacement, schedule every round, loss, normaliser, init); per-skill sizes as one stack per size group; the gate
   files are hashed once, after M6b and its measured values; LS1.0's cap 0.05 GPU-h, PROPOSED (the smoke trains on the
   GPU).
4. LS1.0, the timing smoke, LS1.1, LS1.2.

About 2 to 3 days of calendar time to LS1.2's verdict; GPU about 0.12 to 0.4 (low case, with the smoke) or up to about
0.65 (central case, features uncached) for LS1.1 and its smoke.
