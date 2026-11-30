Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory), on the GPU of the RTX 5090 workstation (owner R62, R63). Observed in the training simulator; not a flight result.

# 2026-11-30 The LS1-R build at the 1.15 m tag: LS1.0, the timing smoke, LS1.1, LS1.2 (record)

**Reviewed** (two reviewers, 30 Nov: numbers CONFIRMED on both teams; completeness: sound to act on). Written by the lead (Opus 5.5) from the run folders (`runs/2026-11-30_ste_ls1*r_*`, 5090 only)
and the job ledger. Plan: `ste_learning/drafts/LS1R_BUILD_1P15_PLAN.md` (sections 3, 4); code: M6a and M6b merged on
`development` (`554482e3`, `ce44b4b4`); gate file of record `configs/ste_ls1/distil_gates_1p15.toml` sha256
`6563b24bcc6b98d1464cbcc17c33ae0f120dd58839490d1f33ae02b5fbd5c24d`, fixed in the plan before any run (`8f902d47`); every
launch passed `--expect-gates-sha256` with it.

## LS1.0, the smoke (not of record): ledger T98

| Job | Run folder | Result |
|---|---|---|
| Distillation smoke, Guard | `2026-11-30_ste_ls10r_smoke_guard` | exit 0 in 18 s; 2 rounds (5,359 and 5,385 rows); `ctl_labels_are_the_scripts` PASS; network `93655059…`; 2-D clips (parked ring, scripts and network) |
| Distillation smoke, Strike | `2026-11-30_ste_ls10r_smoke_strike` | exit 0 in 19 s; 2 rounds (5,327 and 5,237 rows); `ctl_labels_are_the_scripts` PASS, C9 `ctl_features_are_the_scripts` PASS; network `7d76e281…`; 2-D clips (sacrifice) |
| Smoke read, Guard | `2026-11-30_ste_ls10r_smoke_read_guard` | done, 48 batches × 24 games a cell, 654 s; C1, C1m, C2 PASS (6, 6, 12 batches); verdict NOT_RUN by design (a smoke checks plumbing, F1) |
| Smoke read, Strike | `2026-11-30_ste_ls10r_smoke_read_strike` | done, 42 batches, 2,474 s; C1, C1m, C2 PASS (5, 5, 10 batches); verdict NOT_RUN by design |

- **Events.** The reads stopped at their caps three times (exit 3, clean; resumed at the next batch): the first caps
  (0.13 GPU-h a read, from the M6b estimate) were too low. LS1.0's cap was raised 0.3 → 0.6 → 0.8 → 1.0 GPU-h (PROPOSED,
  each announced; commits `18aa78a5`, `c12b5172`, `8dd87a61`), and each resume after a cap commit passed
  `--allow-code-change` (recorded in the run's `code.json`; the commits changed only the cap line and its test).
- **Cost.** LS1.0 used about 0.70 GPU-h (ledger). The network batches cost per game step, not per game: a batch of 24
  games a cell takes nearly a full batch's time (C4, the unfitted network, about 100 s a batch: its games run to the
  tick cap; `r2_net` against `guard_mark_inside`, 26 info cells, 378 s). Not yet explained: the build's read plays the
  network batches much slower per step than the check's scratch GPU replay (that replayed a whole 3x256 Guard assembly,
  150 cells × 1,000 games, in 253 s without deterministic mode). Open item before LS1.2's launch: measure one batch with
  and without `use_deterministic_algorithms`.

## The GPU timing smoke (not of record, LS1.1's key): ledger T99

`--timing-smoke`, both teams side by side, `2026-11-30_ste_ls11r_timing_{guard,strike}`, exit 0, 152 s each:

| Measure | Guard | Strike |
|---|---|---|
| Round 0 collection (4,096 games × 600 ticks, 6.47 M rows, 2 M kept) | 27.8 s | 27.3 s |
| Round 0 fit (`[fit] epochs` 40, 2 M rows, 9,766 steps a skill) | 122.6 s | 122.9 s |
| A training step (batch 8,192) | 6.9 ms | 6.8 ms |
| Features' share of a step | 0.18 | 0.43 |
| `one_code` at 49,152 rows | 11.8 ms | 13.8 ms |

From it, LS1.1 is about 0.7 GPU-h a team alone. Caps set before launch, announced (commits `d2c8ffd9`, `2ef91784`):
LS1.1 3.0 GPU-h (two teams side by side each count their wall time), LS1.2 2.0 GPU-h (PROPOSED).

## LS1.1, the distillation of record: ledger T100 (ABORTED folder) and T101

| Team | Run folder | Commit | Result |
|---|---|---|---|
| Guard, first launch | `2026-11-30_ste_ls11r_distil_1p15_guard` | `2ef91784` | **ABORTED** at 31 s (exit 1, `torch.OutOfMemoryError` in the round-0 normaliser, after round 0's collection, 27.8 s): the Strike job beside it held 28.7 GiB of the 32 GiB. No fit, no network, no fit report; not resumed; kept, not deleted; replaced by `_b` |
| Guard | `2026-11-30_ste_ls11r_distil_1p15_guard_b` | `fa93fac8` | exit 0 in 1,049 s, alone on the GPU (launched after Strike ended); of record; network `363088883b088fd1…` |
| Strike | `2026-11-30_ste_ls11r_distil_1p15_strike` | `2ef91784` | exit 0 in 1,312 s; of record; network `959fb42ff0f077e1…` |

- Same gate file (`6563b24b…`), one launch each, `code.json` without changes; `2ef91784` and `fa93fac8` differ only by
  this record and the ledger. Two LS1.1 jobs do not fit side by side in the RTX 5090's 32 GB at these sizes.
- 4 rounds a team (script share 1, 0.5, 0.25, 0), 2,000,000 kept rows a round (absent share 0.2); the last fit on
  8,000,000 rows with the per-skill sizes from the B test, applied from the start (not a fix round: the one fix round,
  R59, is unspent): 3x256 and E 123 for `guard_mirror`, `guard_mark_edge`, `strike_converge`; 3x128 and E 62 for the rest.
- Controls: labels equal the scripts in every round (0 of 2,000,000 rows differ); Strike's C9 PASS in every round (0
  misses; tie share 4e-5 to 2.7e-4, ceiling 0.001).
- Final fit report (fresh net-flown rows; its screen is not the check's 0.10 cut): screen r7 Guard parked ring 0.0055,
  mark edge 0.0018, mirror 0.0062, field 0.0068; Strike straight 3e-5, flank 0.024, high 7e-4, low 8e-4, sacrifice
  0.018, converge 0.016.
- Videos: 2-D clips with the height panel, the network beside the scripts on the same start, 8 GIFs a team in each run's
  `videos/` (Guard: parked ring, field, mark edge, mirror; Strike: sacrifice, converge, flank, straight). 3-D clips:
  pending the 3-D renderer task (VID-1); the failed Guard folder has none. Copies of Guard mirror and Strike converge (scripts and network) are in
  `records/evidence/2026-11-30_ste_ls1r_build_1p15/`.

## LS1.2, the read of record: ledger T102

Both teams side by side on the GPU (owner R63), 1,000 games a cell on T44's starts, `[read] chunk_cells` 26, launched
18:05 on `fa93fac8`; Guard 833 s (55 batches), Strike 1,570 s (52 batches); one launch each, no resume.

| | Guard | Strike |
|---|---|---|
| **Verdict** | **DISTILLED** | **DISTILLED** |
| Gated cells | 150 (30 fixed, 120 mixed) | 130 (30 fixed, 100 mixed; 26 info cells reported, not gated) |
| Worst cell (limit 31 games) | 10: `guard_mirror` ×3 v `strike_converge` | 20: `strike_converge` ×3 v `guard_mirror` |
| Median, cells over 20 | 0, 0 | 1, 0 |
| Largest cell interval edge (limit ±0.045) | 0.018 | 0.021 |
| Pooled difference (limit ±0.01) | +0.0000 [-0.0002, +0.0002] | -0.0007 [-0.0010, -0.0003] |
| Largest active-channel RMSE (limit 0.05) | 0.0092 (`guard_field`) | 0.0237 (`strike_flank`) |
| Controls | 65 of 65 PASS | 64 of 64 PASS |

- Next worst cells: Guard 8, 8, 7, 6; Strike 19 (`strike_sacrifice` ×3 v `guard_parked_ring`), 15, 13, 12.
- Controls: C1 exact on cuda at tolerance 0 (30 fixed cells a side, every holds, reaches and outcome equal to T44's);
  C1m and C2 (the scripts as a network equal the same-device scripts arm game for game) PASS; C3 and C5 24 / 25 of 30 cells
  missed, C4 30 of 30 (15 needed); every C6 systematic arm read as failing (as it must), C7 noise passing.
- Caveats. C1 ties only the fixed cells to T44's CPU games (mixed and info cells have no T44 game; their reference is the
  same-device scripts arm); the R52 limits were calibrated on CPU replays and this is a GPU-against-GPU pairing, whose
  device rounding was not measured in this read (the worst cells, 10 and 20, sit far below 31). Strike's pooled interval
  excludes zero (the networks lose about 0.07 % of games), inside the margin. Guard's C6 bias arm fails only through the
  zero-command limit. A GPU read only; the CPU is the fallback and was not run.
- What it supports: at the 1.15 m tag, on T44's starts, the per-skill networks reproduce the 11 scripts within R52's
  limits, observed in the training simulator. Not: a better policy than the scripts (a copy), other tags or starts, or
  anything about flight. Head training (LS1.4) may start: R47 asks for DISTILLED on both sides, met.
- No videos in the read (it replays games to count them; the clips are LS1.1's and LS1.6's).

## GPU-hours (the job ledger; concurrent jobs counted once for their shared time)

LS1.0 0.70; the timing smoke 0.08; LS1.1 0.66 (Strike 0.36, Guard 0.29, the aborted folder 0.01); LS1.2 0.44 (Guard 0.23,
Strike 0.44 per job; run side by side). Route 3 (`[budget_ls]`): 2.0 of 200.

## Reviews

- **Numbers** (Sonnet 5.5, 30 Nov): CONFIRMED DISTILLED on both teams; recomputed every verdict input from the results,
  checked the gate sha, network shas, code pins, launches and controls; low findings only (the read's `job.json` leaves
  `exit_code` empty, the files say 0; the aborted folder to be named here).
- **Completeness** (Sonnet 5.5, 30 Nov): sound to act on; asked for the ABORTED entry, the corrected side-by-side
  wording, the unspent fix round, the caveats and the video statement (all folded in). No advisor was consulted for this
  result.
