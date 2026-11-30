INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-11-30 18:50 (+08:00) (event: LS1.2 of record DISTILLED on both teams; two reviewers)** · RTX 5090 · GPU idle · 0 training processes

**Main track:** route 3 at the 1.15 m tag: **LS1 passed** (the LS1-R build: per-skill networks, DISTILLED on both teams, T102); next LS1.3 export, the `[run0]` edit and the heads gate file, then LS1.4 head training · **Side track:** none running (known flaky test `test_record_steps` HUP trap under full-suite load)

**Plain summary.** Each team's scripted skills are now copied into small neural networks, one per skill, trained on the GPU. Replaying 1,000 games per match-up with the copies flying changes at most 10 games for Guard and 20 for Strike, against a limit of 31, and every control behaves as designed: the copy is good enough for the next stage, where the heads learn which skill to use when. Observed in the training simulator.

## Watch

| The scripts fly mirror | The LS1-R network on the same start |
|---|---|
| ![Guard mirror, scripts](../../records/evidence/2026-11-30_ste_ls1r_build_1p15/guard_guard_mirror_g0_scripts.gif) | ![Guard mirror, network](../../records/evidence/2026-11-30_ste_ls1r_build_1p15/guard_guard_mirror_g0_net.gif) |

2-D top-down clips with the height panel from LS1.1 (T101), copied into the evidence folder. `guard_mirror` was the skill that failed the 1.15 m check twice before its 3x256 network.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–4 | DONE | JAX (NUS), PyTorch | NUS 2-D game (JAX); copy of NUS 2-D game (PyTorch); tier 1; tier 2 Isaac Lab | port, conversion, ladder rows |
| NUS port Phase 5 | PAUSED (5.1 FAIL T43) | PyTorch | tier 1 fast engine | route (b) stopped; STE Guard policy T41 kept |
| NUS port Phase 6 docs | DONE (passes 1, 2) | none | none | public docs |
| L0 Game definition | DONE (G0 ruled 22 Nov) | PyTorch | tier 1; tier 2 Isaac Lab | |
| L1 Drone model | DONE except L1.6 (waits on L1.3 + NEAR-962) | PyTorch | tier 1; tier 2; AirStack simulator (logs) | |
| L2 Game rules in training | DONE | PyTorch | tier 1; tier 2 Isaac Lab | |
| L3 Learner (two routes) | DONE | PyTorch | tier 1; tier 2 Isaac Lab (smoke) | |
| L4–L6 pipeline check | DONE, both routes PIPELINE WORKS (INFO) | PyTorch | tier 1 fast engine; tier 2 Isaac Lab (smoke) | 2.29 of 20 GPU-h |
| ▶ Route 3, LS1 Distil | **DISTILLED both teams** (LS1-R at 1.15 m, T102); LS1.3 export next | PyTorch | tier 1 fast engine (GPU) | the scripts copied into one network per skill |
| Route 3, LS1.4 Head training | BUILT (M4), NOT STARTED: the `[run0]` edit and the heads gate file first | PyTorch | tier 1 fast engine | cap 5.5 GPU-h (R57) |
| Route 3, LS2, self-play, LS3 | NOT STARTED (each needs its design note) | PyTorch | tier 1 fast engine | order by R41 |
| L7–L9 | NOT STARTED | — | AirStack simulator; real flight | owner's gate |

## Route 3, stage LS1-R at 1.15 m, task by task

| ID | Plain name | Status | Simulator | Result / ETA |
|---|---|---|---|---|
| B1 | The 1.15 m check (scratch) | DONE: B test PASS (R61) | tier 1 | record 28 Nov |
| M6a, M6b | Build: per-skill fit, sizes, C9, export, GPU read | DONE, merged (`554482e3`, `ce44b4b4`), QC each, full suite PASS (one known flake) | tests | — |
| LS1.0 | Smoke on the GPU | DONE (T98, INFO); cap raised 0.3 → 1.0 (announced) | tier 1 (GPU) | 0.70 GPU-h |
| — | GPU timing smoke | DONE (T99, INFO) | tier 1 (GPU) | 0.08 GPU-h |
| LS1.1 | Distillation of record | DONE (T101); Guard's first folder ABORTED on GPU memory (T100), rerun alone | tier 1 (GPU) | 0.66 GPU-h |
| LS1.2 | Copy check of record | **DISTILLED both teams** (T102, PASS): Guard worst 10, Strike 20 of 31; controls 65 / 64 PASS; two reviewers | tier 1 (GPU) | 0.44 GPU-h |
| LS1.3 | Export and reload of both networks | NOT STARTED: next | CPU | — |
| — | `[run0]` edit (R58) and the heads gate file | NOT STARTED: after LS1.3; a new file of record, announced | none | — |
| LS1.6 | Clips (3-D) | WAITING on VID-1 (2-D clips in T101) | — | — |

GPU-h on route 3: 2.0 of 200 (`[budget_ls]`, R43).

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| — | `test_record_steps` HUP trap flaky under full-suite load | NOT STARTED: side task |
| R60 | pytest-xdist on the laptop | pending (GETTING_STARTED) |
| — | Learner v2 note | NOT STARTED: after LS1 (R37) |
| NEAR-962 | Planned-pushes flight; the Crazyflie commanded gaps | unchanged from 24 Nov |

**Next.** LS1.3 export and reload (CPU); then the `[run0]` edit and the heads gate file (announced); then LS1.4.

**Waiting on you.** Nothing blocking. Open proposal: the parallel suite as the default command.

**Usage:** today about 2.0 GPU-h (LS1.0 0.70, timing 0.08, LS1.1 0.66, LS1.2 0.44, scratch B and replay measurement about 0.45). Agents: M6a builder (Opus, about 0.5 M tokens) and QC (Sonnet), M6b builder (Opus, about 0.4 M) and QC (Sonnet), advisor (Opus agent, 0.2 M), record and result reviewers (Sonnet, about 0.6 M in all).

**Ready to push.** 31 commits on `development` (this one included); mirror updated; push from GitHub Desktop.
