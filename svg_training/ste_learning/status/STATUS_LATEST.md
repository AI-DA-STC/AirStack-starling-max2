INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-11-30 13:15 (+08:00) (event: the 1.15 m check's B test PASS both teams; GPU replay measured)** · RTX 5090 · GPU idle · 0 training processes

**Main track:** route 3 at the 1.15 m tag: the LS1-R build. M5 merged; the 1.15 m CPU check read FAIL twice (first read, step one), all on `guard_mirror` against `strike_converge`; the owner chose B (R61): bigger networks for the three skills of that pairing: **PASS both teams, both seeds** · **Side track:** the M6 plan now has GPU training and GPU replays (R62, R63)

**Plain summary.** The check copies each drone script into a small network, then replays 1,000 games a match-up and counts how many end differently (limit 31). After two tries every match-up passed except `guard_mirror` against `strike_converge` (43 to 44 games). The B test retrains the three skills of that pairing with networks twice as wide (3x256, 80,000 steps). They trained on the GPU in 9 minutes, and the replays pass on both teams at both seeds: Guard's worst match-up 18 / 16 games, Strike's 24 / 25 (limit 31). So the build carries the bigger size for those three skills from the start. Replays on the GPU were measured too: the same counts in every match-up, 3 to 5 times faster. The machine restarted this morning and wiped the check's scratch code; it was rebuilt from the session record and proved identical before use. Observed in the training simulator.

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
| ▶ Route 3, LS1 Distil | LS1-R build at 1.15 m: M5 merged, the check's B test RUNNING, M6 NOT STARTED | PyTorch | tier 1 fast engine | the scripts copied into a skill network per team |
| Route 3, LS1.4 Head training | BUILT (M4 merged), NOT STARTED: needs both teams DISTILLED | PyTorch | tier 1 fast engine | cap 5.5 GPU-h (R57) |
| Route 3, LS2, self-play, LS3 | NOT STARTED (each needs its design note) | PyTorch | tier 1 fast engine | order by R41 |
| L7–L9 | NOT STARTED | — | AirStack simulator; real flight | owner's gate |

## Route 3, stage LS1-R at 1.15 m, task by task

| ID | Plain name | Status | Simulator | Result / ETA |
|---|---|---|---|---|
| B0 | The LS1-R build plan at 1.15 m | DONE, ruled R55 to R59; R61 to R63 added today | none | [plan](../drafts/LS1R_BUILD_1P15_PLAN.md) |
| M5 | Build: per-skill features and SkillNet v2 | DONE, merged (`c9b28c2e`, `84bcccce`, `743a3979`); full suite PASS | tests (CPU) | — |
| R0 | Run 0 ceilings at 1.15 m | DONE (scratch); R58: parked_ring, mark 0.916 | tier 1 (CPU) | — |
| B1 | The CPU check, first read | FAIL both teams: Guard worst cell 51 / 42 games, Strike 41 / 29 (limit 31); controls PASS | tier 1 (CPU) | `results/judged.md` |
| B1 | The check, step one (one more round of data) | FAIL both teams: Guard 43 / 44, Strike 32 / 32; every failing cell `guard_mirror` v `strike_converge`; controls PASS | tier 1 (CPU) | `results/judged_step1.md` |
| B1 | Scratch code rebuilt after the 30 Nov restart | DONE: byte-identical to the 28 Nov copies; both verdicts re-judged identically | none | backup in the run folder |
| B1 | B test (R61): 3x256, 80,000 steps for `guard_mirror`, `guard_mark_edge`, `strike_converge` | **PASS** both teams, both seeds (Guard 18 / 16, Strike 24 / 25; controls PASS); two reviewers (numbers CONFIRMED) | tier 1 (fits GPU, replays CPU) | `results/judged_B.md`; M6 carries 3x256 for these three skills |
| B1 | GPU against CPU replay measurement (owner "ok") | INFO: every network cell identical; oracle 0 outcomes changed in 280 cells, one detail-only game difference; 3 to 5 times faster | tier 1 (GPU and CPU) | the M6 GPU read keeps the same-device reference |
| M6 | Build: training code (per-skill sizes), export, gate file, GPU read (R63) | NOT STARTED: next, after the check's record | — | — |
| LS1.0–LS1.3 | Smoke, distillation, copy check, export of record | NOT STARTED: after M6 | tier 1 | — |

GPU-h on route 3: 0.172 of 200 in the ledger (`[budget_ls]`, R43), plus about 0.15 of scratch GPU time today (B's six fits side by side, 9 minutes, not a ledger row).

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| R60 | pytest-xdist for the suite | DONE on the 5090; laptop install pending (GETTING_STARTED) |
| — | Check record and evidence (code, results) into git | NOT STARTED: after B's verdict, two reviewers |
| — | HANDOFF and status for the laptop | WAITING: the planned 28 Nov switch did not happen; still on the 5090 |
| — | Learner v2 note | NOT STARTED: after LS1 (R37) |
| NEAR-962 | Planned-pushes flight; the Crazyflie commanded gaps | unchanged from 24 Nov |

**Next.** The check's record and evidence into git (code with paths scrubbed, results), then M6 (training code with per-skill sizes, export, gate file, the GPU read).

**Waiting on you.** 1. Proposal still open: make the parallel suite (`-n 8`) the default suite command in CLAUDE.md and the skills. Blocks nothing.

**Usage:** today about 0.15 GPU-h of scratch for B's fits and about 0.3 for the GPU replay measurement. CPU: B's stopped CPU fits 8 min, B's replays 12:17–12:52, doc test runs. Agents: plan reviewer (Sonnet, 68k tokens), B reviewers (Sonnet, 67k and 73k).

**Ready to push.** 7 commits on `development` (`fe810ff1` to this one: R55–R63, LS1.4 cap 5.5, pytest-xdist, M5, the build plan with the B test, its result and the GPU read); mirror updated; push from GitHub Desktop.
