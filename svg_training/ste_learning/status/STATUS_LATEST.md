INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-11-28 13:35 (+08:00) (event: full suite PASS; owner rulings R55 to R60; build plan reviewed; M5 built, in QC; the 1.15 m CPU check running)** · RTX 5090 · GPU idle · CPU: the check's refits and replays

**Main track:** route 3 at the 1.15 m tag: the LS1-R build. Plan done and ruled (R55 to R59); M5 (features and network) built on `ls1r-m5`, in QC; the scratch CPU check (R55) is refitting, replays next · **Side track:** pytest-xdist for the suite (R60): installed on the 5090, trial clean, 3.3 times faster

**Plain summary.** Today the plan for building the new skill network at the 1.15 m tag was written, read by the advisor and a reviewer, and every decision in it ruled. Before the build, a short CPU check refits the pilot networks on 1.15 m games and replays every cell, to find a problem while it can still be fixed; its games are collected and its fits nearly done. The first half of the build (M5: what each drone's network sees, and the network itself) is written and in review. Run 0 at 1.15 m cannot be a strong learner test against any Guard script (the best fixed line-up beats an untrained team by at most 93 of 1,000 games), so it becomes a basic check against the parked-ring Guard (R58). The test suite now also runs in parallel: same result, 22 minutes instead of 72. Observed in the training simulator.

## Watch

The route 3 flowchart, redrawn 26 Nov: LS1 stopped, the redesign's CPU trials below it (Stage 0 on hold).

![The five steps of route 3 with LS1 stopped and the LS1 redesign trials](../figures/ls_four_stages.png)

| The scripts fly flank | The LS1.1 network on the same start |
|---|---|
| ![Strike flank, scripts](../../records/evidence/2026-11-26_ste_ls1_fix_diagnosis/strike_strike_flank_g0_scripts.gif) | ![Strike flank, network](../../records/evidence/2026-11-26_ste_ls1_fix_diagnosis/strike_strike_flank_g0_net.gif) |

2-D top-down clips with the height panel, game 0 of LS1.1. Flank is the skill the network copies worst (0.33 command error against 0.05).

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
| ▶ Route 3, LS1 Distil | STOPPED on T94 (NOT DISTILLED, both teams; R49); redesign being drafted | PyTorch | tier 1 fast engine | the scripts copied into a skill network per team |
| Route 3, LS1.4 Head training | BUILT (M4 merged), NOT STARTED: needs both teams DISTILLED | PyTorch | tier 1 fast engine | the heads trained on the skill network, both sides |
| Route 3, LS2, self-play, LS3 | NOT STARTED (each needs its design note) | PyTorch | tier 1 fast engine | order by R41 |
| L7–L9 | NOT STARTED | — | AirStack simulator; real flight | owner's gate |

## Route 3, stage LS1, task by task

| ID | Plain name | Status | Simulator | Result |
|---|---|---|---|---|
| M1–M4 | The build: skill network, calibration, distillation, copy check, export, head training | DONE, all four merged (full suite 3,425 passed at M4) | tier 1 (CPU tests) | `79a3e10c` |
| LS1.5 | Calibration read, then the top-up (owner R48) | DONE (T90, T91, INFO) | tier 1 (CPU) | limits set by the owner (R48) |
| LS1.0 | Smokes and the CUDA label probe | DONE (T92, INFO) | tier 1; GPU probe | labels bit-equal on CUDA |
| LS1.1 | Distillation, one skill network per team | DONE (T93, INFO) | tier 1 (GPU) | 0.172 of 0.8 GPU-h |
| LS1.2 | Copy check against the scripts | **NOT DISTILLED** both teams (T94); every control PASS | tier 1 (CPU) | Guard 18 limit failures, Strike 98 |
| — | Diagnosis and the fix-round proposal | DONE, two reviewers (numbers, reasoning) | CPU scratch pilots | [proposal](../drafts/LS1_FIX_ROUND_PROPOSAL.md), section 0b the lead's recommendation |
| LS1.1-fix, LS1.2-fix | The one fix round the stop rules allow (R47) | NOT SPENT (owner R49) | — | — |
| — | Redesign of the skill network: design note, pilot marks, two reviewers | DONE (`c1bebc9a`); rules fixed after the focused re-review (`6625cf82`) | none | [LS1_REDESIGN.md](../drafts/LS1_REDESIGN.md) |
| — | Route 3 flowcharts redrawn: LS1 stopped, the redesign trials (owner asked) | DONE, one review round (numbers: no finding; completeness: 1 blocker, 4 minor, all fixed) | none | [route page](../LEARNED_SKILLS_ROUTE.md) |
| P0 | Stage 0 of the pilots: harness check, de-bias and mask replay, blended-switch replay, ONNX check (no training) | DONE: 0a PASS (T94 reproduced cell for cell); 0c every switch skill passes at 3 cm or wider (flank widest 3 cm), R3 eligible for all four; 0d PASS after three code fixes (closed forms within 5e-5 on 0.8 M rows per team; ONNX parity on every skill and rung); 0b and 0e INFO (0e: Guard under 30, Strike 6 cells over 30) | tier 1 (CPU) | about 1.5 to 2 h one at a time, 0 GPU-h; decides whether a learnable copy can pass at all |

| P1 | Stage 1: row-level fits (B, A3, A4, next rungs, control arms) | DONE for the ladder (all B fits eligible; R3: sacrifice 0.077 to 0.025, converge 0.096 to 0.036); control arms by the 4.3 rule: own frame needed on flank, mirror, field; the slow finish on high and field; C-head and C-one qualify on neither team (C-one misses on all four skills), so S-shared does not play; reported-only fits done | tier 1 (CPU) | scratch |
| P2 | Stage 2: closed-loop replay of every gated cell | **PASS both teams, two seeds**: Guard S1 (25 / 24, median 3 / 4); Strike S1 FAIL (one cell 31, sacrifice and converge command error), S2 PASS (16 / 15, median 3 / 2); C4 analogue PASS both; onnxruntime arm 0 games different (both teams) | tier 1 (CPU) | [results](../drafts/LS1_REDESIGN_PILOT_RESULTS.md) |
| P3 | Route 3 to the 1.15 m tag (R51): C0, A, C, B, D, E | DONE (E: FAIL both teams as a transfer result; limits R52; decisions 2, 8 accepted R53, R54) | tier 1 (CPU) | [record](../../records/2026-11-27_ste_ls1_1p15_switch_record.md) |
| B0 | The LS1-R build plan at 1.15 m | DONE: advisor (go with changes) and one reviewer (1 blocker, 7 should-fix), all folded in; ruled R55 to R59 | none | [plan](../drafts/LS1R_BUILD_1P15_PLAN.md) |
| B1 | The CPU check before the build (R55) | rows collected (absent share 0.155 / 0.146; near-switch 0.143 / 0.332: settings stay); 18 of 20 refits done; replays and controls next | tier 1 (CPU) | `runs/2026-11-28_ste_ls1r_check_1p15/` |
| M5 | Build: per-skill features (R1, R2, R3 for sacrifice and converge) and SkillNet v2 | built on `ls1r-m5` (`787004e7`; 625 passed, 1 skipped on the touched files, builder's run); QC review running | tests (CPU) | — |
| R0 | Run 0 ceilings at 1.15 m against four other Guards | DONE (scratch): parked_ring 966 / 873, mark_edge 643 / 578, mirror 638 / 575, field 371 / 355; none meets the 50-game rule; R58: parked_ring, mark 0.916 | tier 1 (CPU) | `runs/2026-11-28_ste_l3_run0_ceiling_1p15_*` |

GPU-h on route 3: 0.172 of 200 (`[budget_ls]`, R43).

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| — | Learner v2 note | NOT STARTED: after LS1 (R37) |
| NEAR-962 | Planned-pushes flight; the Crazyflie commanded gaps | unchanged from 24 Nov |

**Next.** The check's replays and its verdict (this afternoon); M5's QC, merge and suite; then M6 (training code, the gate file with R59's `[stop]` and R58's run 0) and the runs of record.

**Waiting on you.** Nothing blocking. Proposal: make the parallel suite (`-n 8`, `OMP_NUM_THREADS=2`) the default suite command in CLAUDE.md and the skills (same result, a third of the time). Push from GitHub Desktop.

**Usage:** 0 GPU-h. CPU: full suite 1 h 12 min, xdist trial 22 min, check collection about 5 min, refits about 1 h 10 min so far, four run 0 ceilings minutes each. Agents: advisor (Fable 5.2, 155k tokens), plan reviewer (Sonnet, 113k), M5 builder (Opus, 288k), check builder (Opus, 189k), M5 QC (Sonnet, running).

**Ready to push.** 1 commit on `development` (this one; the owner pushed the 58 before it); mirror updated after the commit; push from GitHub Desktop. `main` unchanged.
