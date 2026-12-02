INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-03 03:23 (+08:00) (event: L2.11 strike-dwell sweep done; record reviewed)** · RTX 5090 · GPU 4 % / 48 W / 1.5 GB of 32 GB · 0 training processes (0 paused)

**Main track:** L2.11 strike-dwell sweep DONE: a dwell alone does not make 4 Guard v 3 Strike defendable · **Side track:** HG-I fine-tune and M's fix round still waiting (R75); your choice of next step

**In plain words.**
- What was tested: making a Strike drone stay inside the zone for 0.5, 1 or 2 seconds before its team wins (today: one instant), to see whether 4 Guard drones can then hold off 3 Strike drones.
- What happened: no. The best scripted Guard team held 128 of 1,000 games at one instant and 129 / 132 / 136 at 0.5 / 1 / 2 s, against the 531 needed. When the Strike team wins, it now wins exactly the stay-time later: once a Strike drone is inside, nothing in this game can move it out. The stay time only helps where the Guard team already crowds the zone (2 Guard v 1 Strike: 603 → 1,000 of 1,000).
- Why it matters: a stay time works only if the Guard team can do something during it. That is idea 2 from your Crazyflie game, the contested zone (a Guard drone close to a Strike drone in the zone stops its countdown). Your choice is below.
- Watch: the three real-time 3-D clips sent in chat (game 199 at one instant and at 1 s; an ordinary 1 s win); GIFs in `records/evidence/2026-12-03_ste_l211_dwell/clips3d/`.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED | JAX (NUS), PyTorch | NUS 2-D game; tier 1 | unchanged |
| L0–L3, L4–L6 | DONE | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | unchanged |
| Route 3 LS1 (tag game) | DONE (T102, T104, T112) | PyTorch | tier 1 fast engine | stands |
| Height guards, HG-I | gate I DONE (T133–T135: C PASS, S PASS, M FAIL); fine-tune WAITING | PyTorch | tier 1; tier 2 Isaac Lab | waits on your choice |
| ▶ L2.11 strike dwell (R74 idea 1, R75, R76) | DONE (T136–T142), INFO | PyTorch | tier 1 fast engine; 3-D clips drawn in Isaac Lab | a dwell alone does not make 4v3 defendable |
| LS2, self-play | PAUSED by R68/R69 | PyTorch | tier 1 | |
| L7–L9 | NOT STARTED | none | AirStack simulator; real flight | your gate |

## Phase L2.11 strike-dwell sweep, task by task

| ID | Plain name | Status | Simulator | Result / ETA |
|---|---|---|---|---|
| L2.11 build | The dwell rule and its tools | DONE | none | QC: 1 minor fix; C0 `62171337` |
| L2.11.1 | Timing test (pilot) | DONE (T136) | tier 1 | 156 s; caps 1.8 GPU-h per run |
| L2.11.0 | N1-REPRO: the one-instant rule replays L2.9 exactly | DONE (T137), EQUAL | tier 1 | 198,000 games identical |
| L2.11.2 | 2 s run (N = 40) | DONE (T138) | tier 1 | 136 / 1,000 at 4v3; C-dwell FAIL on its frozen wording, accepted under R76 |
| L2.11.3 | 1 s run (N = 20) | DONE (T139) | tier 1 | 132 / 1,000 |
| L2.11.4 | 0.5 s run (N = 10) | DONE (T140) | tier 1 | 129 / 1,000 |
| L2.11 compare | All N side by side (CPU) | DONE (T141) | none | no team size changes its verdict |
| L2.11.5 | 3-D clips, real-time MP4s | DONE (T142) | tier 1 replays; Isaac Lab drawing | 3 games, 12 clips, 6 real-time MP4s |
| L2.11 record | `records/2026-12-03_ste_l211_dwell_record.md` | DONE | none | two reviewers + refuters; 10 fixes |

GPU-h: L2.11 used 3.43 logged by the job launcher plus about 0.6 for the rounding investigation (outside the launcher): about 4.0 of the 7.1 line.

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| R76 | Your ruling on the 2 s check (accept and continue) | DONE, recorded |
| HG-I gate-I test | The HG-I block test flags the HG-I record files | NOT STARTED |
| HG-I.7 / HG.5 records | Real-time re-render and height clips (T131/T132) | NOT STARTED |
| Run-0 record review | "Reviews: none yet" | NOT STARTED |
| L0.14 test | Start height 2.5 m outside the old band | NOT STARTED |
| L1.3 / NEAR-962 | Vertical flight logs | WAITING on your flight |
| — | User name in 10 older records; remove the `l211` worktree | NOT STARTED |

**Usage.** Since 22:06: three sweep runs (about 56 min each), the pilot, the replay check and the clips on the GPU; the rounding investigation (about 36 min of GPU); five review workflows of Sonnet agents (build QC, diagnosis, amendment and numbers, record); three full suites on CPU (about 10 min each).

**Next.** Your choice below; then the build of whichever you pick.

**Waiting on you.** (1) After L2.11: try the contested zone (idea 2), take-outs (idea 3, reopens R68), or go back to the HG-I fine-tune. (2) Whether to adopt a dwell as a game rule at all (it helps 2v1, changes nothing at 4v3).

**Ready to push.** Commits on `development`, mirror updated; push from GitHub Desktop. They hold the L2.11 build, R76, the record and this status.
