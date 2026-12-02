INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-02 21:00 (+08:00) (event: R74 corrected: the owner meant ideas from the Crazyflie game, discussed first; rule ideas next)** · RTX 5090 · GPU 77 % / 162 W / 7.0 GB of 32 GB · 3 training processes (0 paused)

**Main track:** R74 (corrected): what to take from the lab's Crazyflie game to improve the STE game; discussion with the owner, rule ideas first; nothing built · **Side track:** HG-I gate-I copy runs (HG-I.1, seed 0) finishing; R73 stands

**In plain words.**
- What changed: the lead first read R74 as "make the Crazyflie Guard game the target"; the owner clarified they meant "what can we use from the Crazyflie game to improve our game", discussed first. R74 is rewritten; R73 (imitation then fine-tune) stands.
- Next: discuss the rule ideas (a strike dwell, a contested strike, a take-out rule), then a cheap scripted check of each, only on the owner's word.
- The CFG.0 design note (written under the first reading) is kept as reference, not adopted.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED | JAX (NUS), PyTorch | NUS 2-D game; tier 1 | unchanged |
| L0–L3, L4–L6 | DONE | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | unchanged |
| Route 3 LS1 (tag game, 1.15 m) | DONE (T102, T104, T112) | PyTorch | tier 1 fast engine | stands as recorded |
| ▶ Height guards (R69–R73), blocking game 0.5–1.8 m | HG-I.1 RUNNING | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | gate-I copy runs; fine-tune pending the rule discussion |
| Ideas from the Crazyflie game (R74) | DISCUSSION with the owner | none | none | rule ideas first; CFG.0 note kept as reference |
| LS2, self-play | PAUSED by R68/R69 | PyTorch | tier 1 fast engine | |
| L7–L9 | NOT STARTED | none | AirStack simulator; real flight | owner's gate |

## Current tasks

| ID | Plain name | Status | Simulator | Result / ETA |
|---|---|---|---|---|
| R74 | Owner ruling recorded, then corrected | DONE | none | `cf6dd045`, corrected this commit |
| CFG.0 | Design note: the Crazyflie game in the pipeline (first reading of R74) | DONE as reference, not adopted | none | draft v2 after an advisor agent and two Sonnet reviews; not committed |
| HG-I.1 | Gate-I copy runs C 2v1, S 4v3, M 4v3, seed 0 | RUNNING | tier 1 fast engine | caps 0.4 / 2.0 / 2.0 GPU-h; M expected to fail gate I (its pilot copy failed straight 22–49 v 383) |
| HG-I record | Matrix (HG-I.0), pilots, gate I | NOT STARTED | none | after HG-I.1; draft from the Route 3 session to reuse; planned T129–T131 |

GPU-h: L1 + L2 used 7.49 of 13.0 (ledger `budget_l1_l2`); HG-I on its own budget lines (no owner limit, R71).

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| HG-I.7 / HG.5 records | Real-time re-render and height clips records (T131/T132 planned) | NOT STARTED |
| Run-0 record review | `records/2026-12-02_ste_hg_run0_record.md` says "Reviews: none yet" | NOT STARTED |
| L0.14 test | fails on the re-cloned Crazyflie repo (start 2.5 m outside the old band) | NOT STARTED: fix by extracting the study's commit 637c534 |
| L1.3 / NEAR-962 | Vertical flight logs for the drone-model fit | WAITING on the owner's flight |
| — | User name in 10 older records | NOT STARTED |

**Usage.** This session: four read-only reviewer agents (Opus) for the over-the-top and next-step reviews; one Opus architect now. GPU: the three HG-I.1 jobs (launched by the Route 3 session about 19:40).

**Next.** (1) Rule-ideas discussion with the owner. (2) HG-I.1 ends → read gate I, write the HG-I record (one Sonnet review).

**Waiting on you.** The rule-ideas discussion (it decides whether the HG-I fine-tune or a rule change comes next).

**Ready to push.** 69 commits on `development`; mirror updated after this commit; push from GitHub Desktop. They hold the HG run 0, HG-I build and fills, the clips, and R74 (corrected).
