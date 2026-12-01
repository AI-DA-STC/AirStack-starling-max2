INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-01 (+08:00) (event: LS1.4 prep done; filter option B screen INFO; owner asked about the LS1.4 cap)** · RTX 5090 · GPU idle · 0 training processes

**Main track:** route 3 at the 1.15 m tag: LS1 done (DISTILLED T102, export T104); **LS1.4 head training prepared** (gate files filled and hashed, both pilots and both run 0 marks done); waiting on the owner's answer on the LS1.4 cap before any training run · **Side track:** filter option B screen at 1.15 m done (R65, T108, INFO)

**Plain summary.** Everything for head training is ready and locked: the settings files, the run 0 pass mark (0.916 for both routes, re-measured and checked), and the two short pilots on the GPU. The pilots show the network skills train about as fast as the scripts, but route 3's Strike jobs use too much GPU memory to share the card, so the whole of LS1.4 is projected at about 5.6 GPU-h against its 5.5 cap: the owner has been asked. The filter test: option B makes the Guards slightly weaker and the filter sometimes fails to settle (0.5 % of games); head training keeps the current even split. Observed in the training simulator.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED (5.1 FAIL T43) | JAX (NUS), PyTorch | NUS 2-D game (JAX); tier 1; tier 2 Isaac Lab | unchanged |
| L0–L3, L4–L6 pipeline check | DONE | PyTorch | tier 1; tier 2 Isaac Lab | unchanged |
| Route 3, LS1 Distil + export | DONE (T102 DISTILLED, T104 export PASS) | PyTorch | tier 1 (GPU) | |
| ▶ Route 3, LS1.4 Head training | **PREPARED**; WAITING on the owner's cap answer | PyTorch | tier 1 fast engine (GPU) | route 2 against route 3, two seeds each, at 1.15 m |
| Route 3, LS2, self-play, LS3 | NOT STARTED | PyTorch | tier 1 | |
| L7–L9 | NOT STARTED | — | AirStack simulator; real flight | owner's gate |

## LS1.4 at 1.15 m, task by task

| ID | Plain name | Status | Simulator | Result / ETA |
|---|---|---|---|---|
| 0a | Three 1.15 m gate files and the reader | DONE (QC sound; merged) | none | — |
| 0b, 2 | Run 0 ceilings, scripts and network | DONE (T105, INFO): 966 / 873, mark 0.916, oracle PASS both | tier 1 (CPU) | 0 GPU-h |
| 1 | Route 2 pilot at 1.15 m | DONE (T106, INFO): T41 recipe, 550 M confirmed | tier 1 (GPU) | 0.12 GPU-h |
| 3 | Files filled and hashed | DONE (`0ec1282c`) | none | — |
| LS1.4-P | Route 3 pilot (timing check) | DONE (T107, INFO): projection about 5.6 of 5.5 GPU-h | tier 1 (GPU) | 0.12 GPU-h |
| 5–10 | Run 0s, Guard and Strike runs, both routes, two seeds | WAITING on the owner (cap) | tier 1 (GPU) | — |
| 11, 13 | Export of route 3 teams; the read with two reviewers | NOT STARTED | CPU | — |

GPU-h: LS1.4 0.25 of 5.5; route 3 about 2.25 of 200.

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| R65 | Filter option B screen at 1.15 m | DONE (T108, INFO): one cell lower under option B; 149 of 30,000 games unconverged |
| — | `test_record_steps` and two other tests flaky under CPU overload | NOT STARTED: side task |

**Next.** On the owner's answer: route 3's run 0s (alone), route 2's run 0 + Guard pairs, then the Guard and Strike runs; the projection re-checked after the first route 3 job.

**Waiting on you.** 1. The LS1.4 cap (R57 re-ask): raise to 6.5 (recommended), keep 5.5 without the post-run 3-D clips, or pack the GPU tighter. Blocks every LS1.4 training run.

**Ready to push.** 47 commits on `development` (this one included); mirror updated; push from GitHub Desktop.
