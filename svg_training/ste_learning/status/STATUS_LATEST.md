INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-01 (+08:00) (event: LS1.4 read NO DROP on both teams; two reviewers)** · RTX 5090 · GPU idle · 0 training processes

**Main track:** route 3 at the 1.15 m tag: **LS1 complete** (DISTILLED T102, export T104, head training T109–T112 NO DROP BEYOND THE MARGIN on both teams); next LS2 or self-play, each with its design note · **Side track:** none

**Plain summary.** Teams whose heads choose between the network copies scored as well as teams choosing between the scripts, within the owner's margins, on both teams and two seeds each: the copy carries training. It is still script-level play: the Guard teams changed little during training on either side, and the Strike runs of record did not learn against the Guard field script on either side (as at 1.6 m); run 0 learned on all four. Observed in the training simulator; nothing flown.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED (5.1 FAIL T43) | JAX (NUS), PyTorch | NUS 2-D game (JAX); tier 1; tier 2 Isaac Lab | unchanged |
| L0–L3, L4–L6 pipeline check | DONE | PyTorch | tier 1; tier 2 Isaac Lab | unchanged |
| Route 3, LS1 Distil + export | DONE (T102, T104) | PyTorch | tier 1 (GPU) | |
| Route 3, LS1.4 Head training | **DONE: NO DROP BEYOND THE MARGIN both teams (T112, INFO)** | PyTorch | tier 1 fast engine (GPU) | 3.10 of 6.5 GPU-h (R66) |
| ▶ Route 3, LS2 / self-play / LS3 | NOT STARTED (each needs its design note; order R41) | PyTorch | tier 1 | |
| L7–L9 | NOT STARTED | — | AirStack simulator; real flight | owner's gate |

## LS1.4 at 1.15 m, task by task

| ID | Plain name | Status | Simulator | Result |
|---|---|---|---|---|
| 0a–4 | Files, ceilings, pilots, hashes, option B screen | DONE (T105–T108) | tier 1 | marks 0.916; projection 5.6 → cap 6.5 (R66) |
| 5–6 | Run 0s, both routes, two seeds | DONE (PASS ×4) | tier 1 (GPU) | 993 of 1,000 each |
| 7–8 | Guard runs | DONE (T109, T110) | tier 1 (GPU) | route 2 662 / 679, route 3 665 / 671 (best script 645) |
| 9–10 | Strike runs | DONE (driver: INCONCLUSIVE, did not learn) | tier 1 (GPU) | 365–366 v 355 both arms |
| 11 | Export of route 3 teams | DONE (T111) | CPU | reload PASS ×4 |
| 12 | Scores against outside teams (LS1.4-H) | DROPPED (no 1.15 m route 1 team) | — | — |
| 13 | The read, two reviewers | DONE (T112): NO DROP both teams | CPU | Guard 0.7395 v 0.7368; Strike 0.9928 v 0.9937 |

GPU-h: LS1.4 3.10 of 6.5; route 3 about 5.1 of 200.

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| R65 | Filter option B screen at 1.15 m | DONE (T108, INFO) |
| — | Flaky tests under CPU overload (`test_record_steps` and two others) | NOT STARTED: side task |

**Next.** The owner picks what follows LS1 (R41 order): LS2 skill fine-tuning or self-play; the lead then writes its design note.

**Waiting on you.** 1. What next after LS1: LS2 or self-play (R41).

**Ready to push.** 46 commits on `development` (this one included); mirror updated; push from GitHub Desktop.
