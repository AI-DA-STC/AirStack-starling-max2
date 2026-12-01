# L2.9 scripted screen (INFO): results

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory). Observed in the training simulator; nothing here is a flight result.

- Gate file `configs/ste_l2/ratio_noise_k1_gates.toml`, sha256 `5b2701aa2a9ebe8d9e756f9ff6a90972ddedf51ee2aca2399aacfb6293dccaee`; commit `04bad94c618b`; device cuda (NVIDIA GeForce RTX 5090); seed 110000; 1000 games per cell, 1 cells per batch; effective 58 s of a 0.2 h cap.

Run notes: **Never suspend the machine during a GPU job** (a suspend counts in full against the cap and is billed as GPU-hours; tooling task L07-SUSPEND). **Finding L011-F1**: the scripted players decide every tick (0.05 s), not at the sheet's 0.6 s decision period; this sweep measures scripted play at 0.05 s; L0.12's trainers must fix their decision period explicitly (T41's recipe used 12 ticks = 0.6 s).

Position noise (R70): on. Noiseless control groups (R70): ctl_k1_2v1, ctl_k1_3v2.

## Controls (read these first)

| Control | Kind | Status | Detail |
|---|---|---|---|
| ctl_k1_2v1 | cell_count_band | **PASS** | 0 holds in 1000 games, band 0-5 |
| ctl_k1_3v2 | cell_count_band | **PASS** | 818 holds in 1000 games, band 766-870 |
| tags_one_for_one | global | **PASS** | every played game one for one |
| paired_starts | global | **PASS** | 2 start setting(s), one set of starts each |
| no_tags | global | **PASS** | 0 tags in 2000 games |
| no_nonfinite_actions | global | **PASS** | 0 non-finite actions |

Every control holds.

## Shortlist for L0.12 (rule: gate file [shortlist])

Shortlist: **none eligible**. Without the strike_high columns (tier 1 vertical response not fitted (s2b.toml z_up_info)): none eligible (same).

| Variant | H: best Guard's worst hold | g* | R: best Strike's worst reach | s* | d (games) | eligible | rank |
|---|---|---|---|---|---|---|---|

## ctl_k1_2v1: control cell_count_band (2v1, game `ratio`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_mirror | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.04 / 1.04 / 1.06 | 0.00 | 0 of 0 | n/a | 4.70 / 5.66 | 0 of 0 | 0 of 0 | n/a |

## ctl_k1_3v2: control cell_count_band (3v2, game `ratio`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field | strike_straight | 1000 | 81.8 % (79.3–84.1) | 18.2 % (15.9–20.7) | 81.8 % (79.3–84.1) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.05 / 1.05 / 1.05 | 1.05 | 0 of 818 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |

## Batches (speed and memory)

| Batch | size | games | ticks | s | game-steps/s | peak reserved (GiB) |
|---|---|---|---|---|---|---|
| ctl_k1_2v1/b00 | 2v1 | 1000 | 200 | 2.5 | 80,741 | 0.03 |
| ctl_k1_3v2/b00 | 3v2 | 1000 | 2400 | 55.1 | 43,537 | 0.03 |

## Clips (videos/)

- clips not made: --no-clips (tests only)

Confounds stated before the run: zone_2p4: not screened here; arena_7p5: not screened here; height_offset_cell: not screened here (two known cells of T114 only)
