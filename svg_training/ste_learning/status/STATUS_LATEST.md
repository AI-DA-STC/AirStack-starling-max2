INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-01 evening (+08:00) (event: machine switch to the laptop; blocking game main; plan pending)** · RTX 5090 · GPU idle · 0 training processes

**Main track:** the blocking game (no tag, R69) is the main game; next: Guards that cover height (R69), revised plan pending the owner's go (noise on by default, height-matching scripts, ratio test with noise, Isaac check, train where scripts fail) · **Side track:** none running

**Plain summary.** Without a tag, defenders win by being in the way. A scripted test across team sizes (noise off) said one more defender than attackers stops level attackers, but attackers flying high or low beat almost every defence. Then a check with 1 cm of realistic position noise showed the level result only held because every drone flew at exactly the same height: with noise, defenders must match the attacker's height, which works at 2v1 and 3v2 but not yet at 4v3. Observed in the training simulator; nothing flown.

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED | JAX (NUS), PyTorch | NUS 2-D game; tier 1; tier 2 | unchanged |
| L0–L3, L4–L6 | DONE | PyTorch | tier 1; tier 2 | unchanged |
| Route 3 LS1 (tag game, 1.15 m) | DONE (T102, T104, T112) | PyTorch | tier 1 | stands as recorded |
| L2.7 Blocking game ratio test | DONE (T113–T114, INFO, noise off) | PyTorch | tier 1 (GPU) | n = x + 1 v level attackers (noiseless only) |
| ▶ Height guards (R69) | PLAN PENDING the owner's go | PyTorch | tier 1; tier 2 check | drafts `HEIGHT_GUARD_DESIGN.md`, `VERTICAL_LOGS_REQUEST.md` |
| LS2, self-play | PAUSED by R68/R69 | PyTorch | tier 1 | |
| L7–L9 | NOT STARTED | — | AirStack simulator; real flight | owner's gate |

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| L1.3 / NEAR-962 | Vertical (and horizontal) flight logs for the drone-model fit | WAITING on the owner's flight; request drafted |
| — | User name in 10 older records | NOT STARTED: clean-up to propose |
| — | Flaky tests under CPU overload | NOT STARTED |

**Next.** On the owner's go: build the height-matching scripts and late-switch attackers (noise on), then the ratio test with noise.

**Waiting on you.** 1. Go for the revised height-guard plan (six points in HANDOFF §0). 2. The flight session for the vertical logs (NEAR-962), when convenient.

**Ready to push.** 58 commits on `development` (this one included); mirror updated; push from GitHub Desktop, then pull `development` on the laptop.
