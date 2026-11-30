Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory), on the GPU of the RTX 5090 workstation (owner R62, R63). Observed in the training simulator; not a flight result.

# 2026-11-30 The LS1-R build at the 1.15 m tag: LS1.0, the timing smoke, LS1.1, LS1.2 (record)

**Draft, in progress.** Written by the lead (Opus 5.5) from the run folders (`runs/2026-11-30_ste_ls1*r_*`, 5090 only)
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

## LS1.1, the distillation of record

Launched 30 Nov 17:23, both teams side by side, `runs/2026-11-30_ste_ls11r_distil_1p15_{guard,strike}`, 1.3 GPU-h asked
each. Result: pending.

## LS1.2, the read of record

Pending.
