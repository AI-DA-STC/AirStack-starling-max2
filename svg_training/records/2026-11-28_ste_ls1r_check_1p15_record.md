Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory), replays on the CPU of the RTX 5090 workstation; the B test's fits and the GPU replay measurement on its GPU. Observed in the training simulator; not a flight result.

# 2026-11-28 to 30 The 1.15 m CPU check before the LS1-R build: first read, step one, the B test (record)

**Scratch, not of record** (no ledger row: the check runs outside `scripts/ste_job.py`). Written by the lead (Opus 5.5)
from the run folder `runs/2026-11-28_ste_ls1r_check_1p15/` (5090 only) and the evidence folder
`records/evidence/2026-11-28_ste_ls1r_check_1p15/` (code with paths scrubbed, every result and fit file, logs, and the
sha256 of the networks and the data rows, which are not committed: 11 MB and 4.6 GB). The rule and every mark were
written before each stage in `ste_learning/drafts/LS1R_BUILD_1P15_PLAN.md` section 2 (owner R55; step one's fit fixed
28 Nov ~15:10; the B test R61, commit `f36eca04`, before it ran).

## Purpose

Before the build (M6 and the runs of record), refit the redesign's per-skill networks on 1.15 m game rows and replay
every gated cell, so that a problem in the design shows up while it can still be fixed (section 2 of the plan). The
pilots had passed at the 1.6 m tag; step E of the 1.15 m switch had failed as a transfer result (networks fitted at
1.6 m, record `2026-11-27_ste_ls1_1p15_switch_record.md`).

## Set-up

| Item | Value |
|---|---|
| Gate file | `configs/ste_ls1/distil_gates_1p15.toml`, sha `d5fdd013…` (R52: `flips_max_games` 31, cell margin 0.045, pooled 0.01, command error 0.05 / 0.05 / 0.005) |
| Rule | `limit_failures` / `cell_failures` of `scripts/ste_ls1_equivalence.py`; headroom median ≤ 9 and ≤ 5 gated cells over 20 (else MARGINAL); the worse of two seeds decides; controls: script-oracle arm 0 changed games, C4 analogue (unfitted network) and permuted analogue (C5: code k flies the network of code perm[k]) each at least 15 of the 30 fixed cells missed |
| Cells | Guard 150 gated, Strike 130 gated (+26 INFO), 1,000 games a cell on T44's starts, against step C's stored 1.15 m script games |
| Rungs | Guard all R2; Strike R2, R3 on `strike_sacrifice` and `strike_converge` (R53, R54) |
| Rows | round 0 scripts-flown, round 3 flown by the check's networks (as the collector's DAgger); for step one and B also round 4, flown by the check's seed-1 assemblies (`shares_step1_*.json`); 4,096 games × 600 ticks a round, 2,000,000 kept per round (`absent_min_share` 0.2); held-out rows from games with `game % 5 == 0` |
| Fit | 3x128 (Linear + ELU), Adam, cosine 1e-3 to 1e-5 after 2 % warm-up, own-row weight 2, batch 8,192, 40,000 steps, 1,000,000 training rows from each round; seeds 150003 (s1) and 151003 (s2) |
| Code | scratch, `code/` of the evidence folder (from step E's harness and the pilots' `lsr.py`, both committed earlier); repository on `fe810ff1` to `4bf5bb20` (documents only in between) |
| Machine | RTX 5090 workstation; up to 4 CPU jobs × 6 threads |

Collection (MEASURED, round 0): absent-team-mate share before the keep 0.155 (Guard) / 0.146 (Strike); near-switch share
0.124 / 0.318 before the keep and 0.143 / 0.332 in the kept rows; so `absent_min_share` and the switch settings stay as
written (plan section 2). Round 0: about 6.5 M rows a team in about 1 minute; CPU fits 8 to 17 minutes each, 4 side by
side; replays 20 to 30 minutes a job.

Terms: R2 and R3 are input levels (R2 nearest-first features in the drone's own frame; R3 adds the script's margins);
the screen r7 is a fit's largest held-out command error per channel; the C4 analogue is an unfitted network, which
must fail at least 15 of the 30 fixed cells (the check can see a bad copy).

## Results

| Stage | What changed | Guard worst cell (s1 / s2) | Strike worst cell (s1 / s2) | Controls | Result |
|---|---|---|---|---|---|
| First read (28 Nov; fits CPU) | — | 51 / 42 | 41 / 29 | PASS | **FAIL** both teams |
| Step one (28 Nov, plan's FAIL row; fits CPU) | round 4 flown by the check's s1 networks; the trigger set (`guard_mirror`, `guard_mark_edge`, `strike_converge`) refitted on rounds 0, 3, 4 | 43 / 44 | 32 / 32 | PASS | **FAIL** both teams |
| B test (30 Nov, R61; fits GPU) | the same three skills at 3x256 and 80,000 steps, rounds 0, 3, 4; fitted on the GPU (R62) | 18 / 16 | 24 / 25 | PASS | **PASS** both teams |

Limit 31 games a cell. Full tables: `results/judged.md`, `judged_step1.md`, `judged_B.md`.

- **Where it failed.** Every failing cell of the first read and of step one is `guard_mirror` against
  `strike_converge`, from both sides (worst: `guard_mirror` ×3 against `strike_converge`, 51 then 43 / 44 games;
  `strike_converge` ×3 against `guard_mirror`, 41 then 32 / 32). Command errors passed throughout.
- **Step two did not apply.** The plan's step two (3x256 where the screen r7 is above 0.10) was not triggered: the
  triggered skills' screens were 0.009 to 0.046 (first read 0.010 to 0.046, step one 0.009 to 0.044). The ladder was spent and the owner chose B ("go with B", R61).
- **B in detail** (two seeds): Guard median 1 / 0, none over 20, pooled interval [-0.0004, +0.0001] and
  [-0.0003, +0.0003]; Strike median 1 / 1, 2 / 3 cells over 20, pooled interval [-0.0018, -0.0009] and
  [-0.0020, -0.0012]. Script-oracle 0 changed games (150 and 130 cells), C4 analogue 25 / 30 and 30 / 30 missed,
  permuted analogue 24 and 25 of 30 missed. Row screens: `guard_mirror` 0.0095 / 0.0097 (step one 0.029 / 0.028),
  `guard_mark_edge` 0.0033 / 0.0033, `strike_converge` 0.031 / 0.030.
- **Strike's closest cells under B:** `strike_converge` against `guard_mark_edge` 24 / 22, `strike_sacrifice` against
  `guard_parked_ring` 21 / 25 (not refitted in B; unchanged from the first read), `strike_converge` against
  `guard_mirror` 20 / 25; `strike_sacrifice` against `guard_parked_centre` 14 / 20. `strike_flank` has the highest Strike screen (0.043).

## What it shows

- 3x256 at 80,000 steps, on these rows (three rounds, 3,000,000 training rows a skill), clears the 1.15 m limit for the
  one pairing that failed. Size and steps changed together, so the check does not say which one did it.
- It is a scratch check: three rounds, not the build's four DAgger rounds and 8,000,000 final-round rows. The build's
  own LS1.2 decides; this check is a reason to expect it to pass, not a substitute.
- Strike's room is thinner than Guard's (6 to 7 games at the worst cell; 2 to 3 of 5 cells allowed over 20); cells move
  up to 5 games between seeds. Strike's pooled interval excludes zero (the networks lose about 0.1 to 0.2 % of games),
  inside the ±0.01 margin.
- The lead's decision, recorded in the plan (section 2) under the owner's delegation of technical calls: M6 carries
  3x256 and 80,000 steps for `guard_mirror`, `guard_mark_edge` and `strike_converge` from the start (per-skill `[net]`
  sizes), so the one fix round (R59) is not spent on a known fix; `strike_sacrifice` and `strike_flank` are the fix
  round's named next candidates.

## GPU against CPU replays (30 Nov, after B; owner "ok")

The check's replay run on the GPU against the same stored CPU script games (`results/gpu_*.json`): B's seed-1
assemblies gave identical counts in every cell (Guard 150, Strike 156: games changed, each arm's wins, pooled interval);
command errors agree within 4e-5 (RMSE) and 7e-5 (largest error); about 4.6 to 4.9 times faster (253 s against 1,243 s
for Guard, 366 s against 1,691 s for Strike). The script-oracle arm changed 0 outcomes in 280 cells, but Guard's oracle
file reads FAIL on its own pass flag: one game of one mixed cell (`guard_mirror + guard_parked_centre + guard_mark_edge`
against `strike_converge`, batch `c2_oracle__strike_converge_02`) differed in a detail other than the outcome, the same
on a second run on the GPU and equal on the CPU (`logs/gpu_oracle_rerun_c2_strike_converge_02.txt`). So the GPU is deterministic
but not bit-identical to the CPU: the M6 GPU read compares with a reference played on the same device (plan section 3,
R63). GPU time, scratch, as wall time on the one GPU: the six fits side by side 12:08 to 12:17 (about 0.15 h; each
logs about 505 s of fitting, sharing the GPU), the replay measurement about 0.3 h.

## Events

- **28 Nov, ~15:10:** step one's fit fixed in the plan before it ran (left uncommitted at the time; committed 30 Nov in
  `f36eca04` with the B test).
- **30 Nov, 09:26:** the workstation restarted and cleared the session scratchpad that held the check's code. The code
  was rebuilt from the session transcript (the committed step E and pilot code, then every recorded edit replayed in
  order; the edits carry their own asserts) and checked before B: the rebuilt scripts match the check agent's 28 Nov
  copies byte for byte, and re-judging the stored replays reproduces `judged.json` and `judged_step1.json` exactly
  (`logs/code_rebuild_check.txt`).
- **30 Nov, 11:59 to 12:07:** B's fits started on the CPU as first planned; stopped after 8 minutes with no checkpoint
  (no network written; logs in `logs/cpu_b_stopped/`) and rerun on the GPU (owner "go"; plan note).
- **30 Nov, after B's replays:** device switches added to `lsr.py` and `replay3.py` for the GPU measurement (default
  CPU); B's replays had all started before the edit (the reviewer checked file times and the absent `device` key).

## Code versions

`code/` holds the final scratch code; `code/versions/` the copies taken before each change (step one's `fit2_step1.py`,
`lsr_step1.py`, `judge3_step1.py`; `fit2_cpuB.py` before the GPU fit; `lsr_preGPUreplay.py`, `replay3_preGPU.py` before
the GPU replay switch). `judge3.py` for B differs from step one's only by a label, the fit-size sanity check that
admits the pre-declared P6 fits, and two fit-report fields (size, device).

## Reviews

- **B result, numbers** (Sonnet 5.5, 30 Nov): CONFIRMED; the judge re-run byte-identical; the fits match the
  pre-declaration; the device edits did not reach B's replays. Nits only (Strike's room, metadata without lr and
  own-row weight).
- **B result, reasoning** (Sonnet 5.5, 30 Nov): the claim narrowed to "3x256 at 80,000 steps passes" (size and steps
  confounded); carry 3x256 in `[net]` from the start (adopted); name sacrifice and flank as next candidates (adopted).
- **This record** (Sonnet 5.5, 30 Nov): no blockers; four corrections folded in (command-error and speed figures, the
  Guard GPU oracle's pass flag, CPU fit times, terms), and the two transcript-only claims given evidence files.
