# L2.7 scripted screen (INFO): results

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory). Observed in the training simulator; nothing here is a flight result.

- Gate file `configs/ste_l2/ratio_t70_replay_gates.toml`, sha256 `7ada6b39042b56b21ddf748240e64610c235efeea1d5205027a69eeee1e71225`; commit `b43b20ec60c8`; device cpu; seed 110000; 1000 games per cell, 12 cells per batch; effective 304 s of a 0.5 h cap.

Run notes: **Never suspend the machine during a GPU job** (a suspend counts in full against the cap and is billed as GPU-hours; tooling task L07-SUSPEND). **Finding L011-F1**: the scripted players decide every tick (0.05 s), not at the sheet's 0.6 s decision period; this sweep measures scripted play at 0.05 s; L0.12's trainers must fix their decision period explicitly (T41's recipe used 12 ticks = 0.6 s).

## Controls (read these first)

| Control | Kind | Status | Detail |
|---|---|---|---|
| ctl_t70_replay | reference_replay | **PASS** | 12 cells replay the reference's cells on its starts |
| tags_one_for_one | global | **PASS** | every played game one for one |
| paired_starts | global | **PASS** | 1 start setting(s), one set of starts each |
| no_tags | global | **PASS** | 0 tags in 12000 games |
| no_nonfinite_actions | global | **PASS** | 0 non-finite actions |

Every control holds.

## Shortlist for L0.12 (rule: gate file [shortlist])

Shortlist: **none eligible**. Without the strike_high, strike_low columns (tier 1 vertical response not fitted (s2b.toml z_up_info)): none eligible (same).

| Variant | H: best Guard's worst hold | g* | R: best Strike's worst reach | s* | d (games) | eligible | rank |
|---|---|---|---|---|---|---|---|

## ctl_t70_replay: control reference_replay (3v3, game `ratio`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| parked (holds starts; = still at 2+ Guards) | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.07 / 1.07 / 1.07 | 1.07 | 0 of 0 | n/a | 2.90 / 3.05 | 0 of 0 | 0 of 0 | n/a |
| parked (holds starts; = still at 2+ Guards) | strike_flank | 1000 | 33.1 % (30.3–36.1) | 66.9 % (63.9–69.7) | 33.1 % (30.3–36.1) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.03 / 1.04 / 1.08 | 1.03 | 0 of 331 | 3.00 | 7.15 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| parked (holds starts; = still at 2+ Guards) | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.09 / 1.10 / 1.10 | 0.92 | 0 of 0 | n/a | 3.40 / 3.45 | 0 of 0 | 0 of 0 | n/a |
| parked (holds starts; = still at 2+ Guards) | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.10 / 1.10 / 1.12 | 0.87 | 0 of 0 | n/a | 3.60 / 3.65 | 0 of 0 | 0 of 0 | n/a |
| parked (holds starts; = still at 2+ Guards) | strike_sacrifice | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.06 / 1.06 / 1.07 | 1.06 | 0 of 0 | n/a | 3.05 / 3.75 | 0 of 0 | 0 of 0 | n/a |
| parked (holds starts; = still at 2+ Guards) | strike_converge | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.06 / 1.06 / 1.08 | 1.06 | 0 of 0 | n/a | 9.95 / 15.45 | 0 of 0 | 0 of 0 | n/a |
| guard_parked_ring | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.06 / 1.06 / 1.07 | 1.06 | 0 of 0 | n/a | 2.90 / 3.10 | 0 of 0 | 0 of 0 | n/a |
| guard_parked_ring | strike_flank | 1000 | 75.2 % (72.4–77.8) | 24.8 % (22.2–27.6) | 75.2 % (72.4–77.8) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.03 / 1.04 / 1.07 | 1.03 | 0 of 752 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_parked_ring | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.08 / 1.09 / 1.10 | 0.87 | 0 of 0 | n/a | 3.40 / 3.45 | 0 of 0 | 0 of 0 | n/a |
| guard_parked_ring | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.09 / 1.09 / 1.10 | 0.83 | 0 of 0 | n/a | 3.60 / 3.65 | 0 of 0 | 0 of 0 | n/a |
| guard_parked_ring | strike_sacrifice | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.04 / 1.06 / 1.07 | 1.04 | 0 of 0 | n/a | 3.10 / 7.46 | 0 of 0 | 0 of 0 | n/a |
| guard_parked_ring | strike_converge | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.06 / 1.06 / 1.08 | 1.06 | 0 of 0 | n/a | 10.05 / 15.86 | 0 of 0 | 0 of 0 | n/a |

## Batches (speed and memory)

| Batch | size | games | ticks | s | game-steps/s | peak reserved (GiB) |
|---|---|---|---|---|---|---|
| ctl_t70_replay/b00 | 3v3 | 12000 | 2400 | 283.0 | 101,754 | n/a |

## Clips (videos/)

- videos/guard_parked_ring_v_strike_flank.gif: guard_parked_ring v strike_flank, game 0, outcome hold at 120.0 s (1.15 MB, 21 s to make)

Confounds stated before the run: zone_2p4: not screened here; arena_7p5: not screened here; height_offset_cell: not screened here (the loaded starts are T44's as they were)
