INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-02 19:50 (+08:00) (event: owner ruling R74, the Crazyflie game; lead handover to session jeremychia-57)** · RTX 5090 · GPU 77 % / 162 W / 7.0 GB of 32 GB · 3 training processes (0 paused)

**Main track:** R74: the target game is now the lab's Crazyflie game (6 m ceiling, 3 m start); CFG.0 design note being drafted · **Side track:** HG-I gate-I copy runs (HG-I.1, seed 0) finishing; HG-I closes after their read (R74 (b))

**In plain words.**
- What was decided: the training simulator now aims at the Crazyflie Guard game the lab flies (6 m ceiling, drones start at 3 m), not the Starling-metre blocking game in a 0.5–1.8 m band.
- Why: three read-only evaluators found the 4v3 fine-tune would likely spend 18–22 GPU-h for a FAIL, and the 0.5–1.8 m band is the Starling goal box, not the lab's limit; real Crazyflie attackers go over defenders, which the old band makes impossible.
- Next: a design note (CFG.0) for that game in the pipeline, reviewed, then the build; the three HG-I copy runs already running finish and are recorded.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED | JAX (NUS), PyTorch | NUS 2-D game; tier 1 | unchanged |
| L0–L3, L4–L6 | DONE | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | unchanged |
| Route 3 LS1 (tag game, 1.15 m) | DONE (T102, T104, T112) | PyTorch | tier 1 fast engine | stands as recorded |
| Height guards (R69–R73), blocking game 0.5–1.8 m | CLOSING (R74) | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | gate-I copy runs finish; no fine-tune |
| ▶ CFG Crazyflie game (R74) | CFG.0 RUNNING | none yet | none yet (reference: the Crazyflie planner `plan_guard`) | design note first |
| LS2, self-play | PAUSED by R68/R69 | PyTorch | tier 1 fast engine | |
| L7–L9 | NOT STARTED | none | AirStack simulator; real flight | owner's gate |

## Phase CFG Crazyflie game, task by task

| ID | Plain name | Status | Simulator | Result / ETA |
|---|---|---|---|---|
| R74 | Owner ruling recorded | DONE | none | `cf6dd045` |
| CFG.0 | Design note: the Crazyflie game in the pipeline | RUNNING (Opus architect, read-only) | none | then advisor agent + two Sonnet reviewers (R22: it changes a decision) |
| HG-I.1 | Gate-I copy runs C 2v1, S 4v3, M 4v3, seed 0 | RUNNING | tier 1 fast engine | caps 0.4 / 2.0 / 2.0 GPU-h; M expected to fail gate I (its pilot copy failed straight 22–49 v 383) |
| HG-I record | Matrix (HG-I.0), pilots, gate I | NOT STARTED | none | after HG-I.1; draft from the Route 3 session to reuse; planned T129–T131 |

GPU-h: L1 + L2 used 7.49 of 13.0 (ledger `budget_l1_l2`); HG-I on its own budget lines (no owner limit, R71).

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| HG-I.7 / HG.5 records | Real-time re-render and height clips records (T131/T132 planned) | NOT STARTED |
| Run-0 record review | `records/2026-12-02_ste_hg_run0_record.md` says "Reviews: none yet" | NOT STARTED |
| L0.14 test | fails on the re-cloned Crazyflie repo (start 2.5 m outside the old band) | to fix inside CFG |
| L1.3 / NEAR-962 | Vertical flight logs for the drone-model fit | WAITING on the owner's flight |
| — | User name in 10 older records | NOT STARTED |

**Usage.** This session: four read-only reviewer agents (Opus) for the over-the-top and next-step reviews; one Opus architect now. GPU: the three HG-I.1 jobs (launched by the Route 3 session about 19:40).

**Next.** (1) HG-I.1 ends → read gate I, write the HG-I record (one Sonnet review). (2) CFG.0 draft → advisor agent and two Sonnet reviewers → bring the owner the lead's calls.

**Waiting on you.** Nothing blocking now; the CFG.0 owner calls come with the reviewed note.

**Ready to push.** 67 commits on `development`; mirror not yet updated; push from GitHub Desktop. They hold the HG run 0, HG-I build and fills, the clips, and R74.
