INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-02 22:06 (+08:00) (event: L2.11 build done on branch `l211-dwell`; QC review running)** · RTX 5090 · GPU 5 % / 49 W / 1.3 GB of 32 GB · 0 training processes (0 paused)

**Main track:** L2.11 strike-dwell sweep (R75): the Strike team must stay N ticks inside the zone to win; N = 40, 20, 10 beside N = 1 · **Side track:** HG-I fine-tune and M's fix round on hold until L2.11 reads (R75)

**In plain words.**
- What changed: the builder finished every item of the frozen L2.11 spec on branch `l211-dwell` (8 commits). The rule runs through one counter at every N, and N = 1 plays the old game bit for bit (golden test, 3 CPU paths).
- Now: a QC review (5 Sonnet reviewers, each checked by a Sonnet refuter) of the branch against the frozen spec.
- Next: fixes if any → merge (C0) → full suite → pilot → caps → N1-REPRO → N = 40, 20, 10.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED | JAX (NUS), PyTorch | NUS 2-D game; tier 1 | unchanged |
| L0–L3, L4–L6 | DONE | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | unchanged |
| Route 3 LS1 (tag game, 1.15 m) | DONE (T102, T104, T112) | PyTorch | tier 1 fast engine | stands as recorded |
| Height guards (R69–R73), blocking game 0.5–1.8 m | HG-I gate I DONE (T133–T135); fine-tune PAUSED by R75 | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | C PASS, S PASS, M FAIL |
| ▶ L2.11 strike dwell (R74 rule idea 1, R75) | BUILT; QC RUNNING | PyTorch | tier 1 fast engine | spec frozen `0e4f42bc`; branch `l211-dwell` |
| LS2, self-play | PAUSED by R68/R69 | PyTorch | tier 1 fast engine | |
| L7–L9 | NOT STARTED | none | AirStack simulator; real flight | owner's gate |

## Phase L2.11 strike-dwell sweep, task by task

| ID | Plain name | Status | Simulator | Result / ETA |
|---|---|---|---|---|
| L2.11 build | Dwell rule, budget section, game/gate files, compare and clip scripts, tests | DONE (branch) | none | 8 commits `bc1f25e3`..`d3fa9238`; L2.11 tests 108 pass; full suite 4211 pass, 2 fail (both known, from outside the branch; QC re-checking) |
| L2.11 QC | Review of the branch against the frozen spec | RUNNING | none | workflow, 5 lenses + refuters |
| L2.11 merge | Fast-forward into `development` (C0), full suite `-n 8` | QUEUED | none | after QC |
| L2.11.1 | Pilot (sets each run's cap) | QUEUED | tier 1 fast engine | cap 0.2 GPU-h |
| L2.11.0 | N1-REPRO: N = 1 replays L2.9 (T123) | QUEUED | tier 1 fast engine | cap 0.5; about 0.19 GPU-h expected |
| L2.11.2–.4 | Sweep runs N = 40, 20, 10, checks after each | QUEUED | tier 1 fast engine | caps from the pilot, each ≤ 1.8 |
| L2.11.5 | 3-D clips with real-time MP4 | QUEUED | tier 1 fast engine | cap 1.0 |

GPU-h: L1 + L2 used 7.49 of 13.0 (ledger `budget_l1_l2`). L2.11 has its own section `[budget_l211]`, total 7.1 (about 3.7 expected); you'll hear the caps after the pilot, before the main runs.

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| HG-I.7 / HG.5 records | Real-time re-render and height clips records (T131/T132 planned) | NOT STARTED |
| Run-0 record review | `records/2026-12-02_ste_hg_run0_record.md` "Reviews: none yet" | NOT STARTED |
| L0.14 test | fails on the re-cloned Crazyflie repo (start 2.5 m outside the old band) | NOT STARTED |
| HG-I gate-I test | `test_ste_hg_imit_gates.py` block-use test flags the 14 record files of `245c15d3` | NOT STARTED (found by the builder) |
| L1.3 / NEAR-962 | Vertical flight logs for the drone-model fit | WAITING on the owner's flight |
| — | User name in 10 older records | NOT STARTED |

**Usage.** This session since 21:00: one Opus builder agent (about 87 min; it used the built-in advisor tool, against R70: noted for the record); QC workflow of 10 Sonnet agents now. GPU idle.

**Next.** (1) L2.11 QC → fixes → merge and full suite. (2) L2.11.1 pilot → the caps to you. (3) L2.11.0 N1-REPRO, then N = 40.

**Waiting on you.** (1) Rule idea 2: whether take-outs are on the table (reopens R68). (2) Whether a contested strike comes after the dwell. Neither blocks L2.11.

**Ready to push.** 73 commits on `development`; mirror updated; push from GitHub Desktop. They hold the HG run 0, HG-I build, fills and record, the clips, R74/R75 and the frozen L2.11 spec.
