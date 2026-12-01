INTERNAL · the latest status of STE's own learning track and the NUS port, overwritten at every update by the `train-status` skill · [../README.md](../README.md); the history: [LOG.md](LOG.md)

**Status, 2026-12-02 06:45 (+08:00) (event: morning digest; L2.10 and L2.9 done, training build running)** · GPU 1 % / 32 W / 0.9 GB of 32 GB · 0 training processes (0 paused) · RTX 5090

**Main track:** height guards (R69/R70): L2.10 DONE, L2.9 DONE; R70 point 5 training: spec frozen, run-0 build RUNNING (CPU, no GPU yet) · **Side track:** none

## Morning digest (overnight 2 Dec, RTX 5090, owner away)

**Plain summary.**
- **What was tested:** with the drones' small position-sensing noise switched on (R70), the new height-matching Guard scripts were played on the fast simulator and on Isaac Lab (L2.10), then in the full team-size test (L2.9).
- **What happened:** noise breaks plain level blocking: the old Guard scripts hold at most 7.8 % at 3v2 and 3.2 % at 4v3, and 0 against height or late attackers. The height-matching scripts defend 1 attacker with 2 Guards and 2 attackers with 3 Guards. With 3 attackers, nothing up to 5 Guards defends: the best script holds 12.8 % at 4v3. Isaac Lab agreed or was kinder to the Guards, never harsher (no flag).
- **Why it matters:** 4v3 is where scripts fail, so 4v3 is what training targets (R70 point 5), with 2v1 as the control.

**Worth a look (two things).**
1. The lead's calls under your R71 "just train whatever" ruling, listed in `ste_learning/drafts/TRAIN_HG_SPEC.md` §20, among them:
   - margin 0.03;
   - late-switch attackers held out of training and not gated;
   - win-only reward first;
   - an Isaac Lab check before any reader page;
   - a new budget section `[budget_hg]` (no owner limit; the per-job caps come from the pilots);
   - a third run 0 at 4v3 against the sacrifice attacker.

   Each can be changed.
2. The L1 + L2 caps were rebalanced (announced in chat overnight): L1.11 and L1.13, both finished on the laptop, went to 0.1 each; L2.9 got 3.1. The caps still sum to 12.6 of 13.

**Watch.**
- [4v3, Isaac Lab, a height-matching Guard team holding](../../records/evidence/2026-12-02_ste_l210/clips3d/4v3_hold_guard_field_z_v_strike_straight_g1_3d.gif)
- [2v1, Isaac Lab, holding a late-dropping attacker](../../records/evidence/2026-12-02_ste_l210/clips3d/2v1_hold_guard_mirror_z_v_strike_late_low_g0_3d.gif)
- [4v3, fast simulator, the attackers getting through](../../records/evidence/2026-12-02_ste_l29/clips3d/4v3_reach_guard_mark_edge_z_v_strike_straight_g0_3d.gif)

## Phases

| Phase | Status | Math library | Simulator | What |
|---|---|---|---|---|
| NUS port Phases 1–6 | DONE / PAUSED | JAX (NUS), PyTorch | NUS 2-D game; tier 1; tier 2 | unchanged |
| L0–L3, L4–L6 | DONE | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | unchanged |
| Route 3 LS1 (tag game, 1.15 m) | DONE (T102, T104, T112) | PyTorch | tier 1 fast engine | stands as recorded |
| L2.7 Blocking game ratio test (noise off) | DONE (T113–T114, INFO) | PyTorch | tier 1 fast engine | superseded for decisions by L2.9 (noise on, R70) |
| ▶ Height guards (R69, R70, R71) | RUNNING | PyTorch | tier 1 fast engine; tier 2 Isaac Lab | L2.8, L2.10, L2.9 done; training (R70 point 5) being built |
| LS2, self-play | PAUSED by R68/R69 | PyTorch | tier 1 fast engine | |
| L7–L9 | NOT STARTED | none | AirStack simulator; real flight | owner's gate |

## Height guards, task by task

| ID | Plain name | Status | Simulator | Result |
|---|---|---|---|---|
| L2.8 | Noise rule, height scripts, late-switch attackers | DONE (laptop) | none | full suite on the RTX 5090: 3727 passed, 0 failed |
| L2.10 | Height scripts on tier 1 v tier 2 | INFO, DONE | tier 1 fast engine; tier 2 Isaac Lab | every control PASS; no owner flag; 2v1, 3v2 defended on both tiers, 4v3 not (tier 2 365–444 of 1,000) ([record](../../records/2026-12-02_ste_l210_height_tier12_record.md), T115–T120) |
| L2.9 | Ratio test with position noise | INFO, DONE | tier 1 fast engine | every control PASS; x=1: 2 Guards, x=2: 3, x=3: none up to 5 (4v3 best 12.8 %); two reviewers ([record](../../records/2026-12-02_ste_l29_ratio_noise_record.md), T121–T124) |
| HG spec | Route 1 Guard training spec (R70 point 5) | DONE (frozen for the build) | none | 4v3 trained, 2v1 control; run 0 R0a 2v1 v high, R0b 4v3 v straight, R0c 4v3 v sacrifice; two review rounds |
| HG build | Run-0 code: tag-off, noise rule, held-out pool, Guard run 0, references, gate files | RUNNING | none | Opus builders, then Sonnet QC; CPU only |
| HG.0 / HG.1 | Pilot, run 0 | QUEUED | tier 1 fast engine | after the build's QC and the full suite |

**GPU-hours.**
- L2.10: 0.41 of its cap of 1.6 (R71), clips included.
- L2.9: 1.71 of 3.1; the main run's cap was 2.4, the lead's, set from the pilot.
- L1 + L2 used 7.17 of 13.0.
- Training is booked to its own section, `[budget_hg]`, with no owner limit (R71).

**Reviews.**
- L2.10 build: one Sonnet QC.
- L2.10 record: one reviewer.
- L2.9 spec: one reviewer, plus the Opus advisor agent before launch (GO, with three spec changes).
- L2.9 record: two reviewers.
- Training spec: two rounds of two reviewers.
- Clip tools: one QC each.

## Other workstreams

| ID | Plain name | Status |
|---|---|---|
| L1.3 / NEAR-962 | Vertical flight logs for the drone-model fit | WAITING on the owner's flight |
| — | User name in 10 older records | NOT STARTED: clean-up to propose |

**Usage.** Agents for builds, records and reviews (Opus builders, Sonnet reviewers); three full suites of about 55–72 min on the CPU; GPU 2.1 h overnight.

**Next.** Merge the run-0 build after its QC and the full suite; the pilot (HG.0), then run 0 (HG.1) on the RTX 5090; main runs only if run 0 learns.

**Waiting on you.** Nothing blocking. Read the lead's calls in TRAIN_HG_SPEC §20 when convenient.

**Ready to push.** 21 commits on `development` ahead of `origin/development`, this one not included; mirror updated. Push from GitHub Desktop.
