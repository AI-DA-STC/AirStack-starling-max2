# L2.10 scripted screen (INFO): results

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory). Observed in the training simulator; nothing here is a flight result.

- Gate file `configs/ste_l2/l210_tier1_gates.toml`, sha256 `3024cc98c7fa5b5aee5fee8e04ea33a4f98b9ed0d4f4004b50c729ec7f49b585`; commit `04bad94c618b`; device cpu; seed 110000; 1000 games per cell, 10 cells per batch; effective 2046 s of a 2.0 h cap.

Run notes: **Never suspend the machine during a GPU job** (a suspend counts in full against the cap and is billed as GPU-hours; tooling task L07-SUSPEND). **Finding L011-F1**: the scripted players decide every tick (0.05 s), not at the sheet's 0.6 s decision period; this sweep measures scripted play at 0.05 s; L0.12's trainers must fix their decision period explicitly (T41's recipe used 12 ticks = 0.6 s).

Position noise (R70): on. Noiseless control groups (R70): ctl_reach_fires_2v1, ctl_reach_fires_3v2, ctl_reach_fires_4v3, ctl_k1_2v1, ctl_k1_3v2, ctl_k1_4v3.

## Controls (read these first)

| Control | Kind | Status | Detail |
|---|---|---|---|
| ctl_reach_fires_2v1 | reach_fires | **PASS** | 1000 reaches in 1000 games |
| ctl_reach_fires_3v2 | reach_fires | **PASS** | 1000 reaches in 1000 games |
| ctl_reach_fires_4v3 | reach_fires | **PASS** | 1000 reaches in 1000 games |
| ctl_stand_still_2v1 | stand_still_never_reaches | **PASS** | 0 reaches in 2000 games |
| ctl_stand_still_3v2 | stand_still_never_reaches | **PASS** | 0 reaches in 2000 games |
| ctl_stand_still_4v3 | stand_still_never_reaches | **PASS** | 0 reaches in 2000 games |
| ctl_k1_2v1 | cell_count_band | **PASS** | 0 holds in 1000 games, band 0-5 |
| ctl_k1_3v2 | cell_count_band | **PASS** | 819 holds in 1000 games, band 766-870 |
| ctl_k1_4v3 | cell_count_band | **PASS** | 618 holds in 1000 games, band 585-713 |
| ctl_same_seed | same_seed_twice | **PASS** | 10000 games equal |
| tags_one_for_one | global | **PASS** | every played game one for one |
| paired_starts | global | **PASS** | 3 start setting(s), one set of starts each |
| no_tags | global | **PASS** | 0 tags in 82000 games |
| no_nonfinite_actions | global | **PASS** | 0 non-finite actions |

Every control holds.

## Shortlist for L0.12 (rule: gate file [shortlist])

Shortlist: **m2v1, m4v3, m3v2**. Without the strike_high, strike_late_high, strike_late_low, strike_low columns (tier 1 vertical response not fitted (s2b.toml z_up_info)): m4v3, m3v2 (differs).

| Variant | H: best Guard's worst hold | g* | R: best Strike's worst reach | s* | d (games) | eligible | rank |
|---|---|---|---|---|---|---|---|
| m2v1 | 0.62 | guard_mirror_z | 0.38 | strike_late_low | 0.38 (380) | eligible | 1 |
| m3v2 | 0.70 | guard_field_z | 0.30 | strike_straight | 0.30 (303) | eligible | 3 |
| m4v3 | 0.38 | guard_field_z | 0.62 | strike_straight | 0.38 (377) | eligible | 2 |
| t2v1 | 0.60 | guard_mirror_z | 0.40 | strike_late_low | 0.40 (397) | eligible | report only |
| t3v2 | 0.70 | guard_field_z | 0.30 | strike_straight | 0.30 (302) | eligible | report only |
| t4v3 | 0.38 | guard_field_z | 0.62 | strike_straight | 0.38 (381) | eligible | report only |

## ctl_reach_fires_2v1: control reach_fires (2v1, game `reach`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zero | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.60 / 1.67 / 1.96 | 1.60 | 0 of 0 | n/a | 1.40 / 1.40 | 0 of 0 | 0 of 0 | n/a |

## ctl_reach_fires_3v2: control reach_fires (3v2, game `reach`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zero | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.59 / 1.62 / 1.72 | 1.59 | 0 of 0 | n/a | 1.40 / 1.40 | 0 of 0 | 0 of 0 | n/a |

## ctl_reach_fires_4v3: control reach_fires (4v3, game `reach`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zero | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.58 / 1.58 / 1.59 | 1.58 | 0 of 0 | n/a | 1.40 / 1.40 | 0 of 0 | 0 of 0 | n/a |

## ctl_stand_still_2v1: control stand_still_never_reaches (2v1, game `main`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_mirror_z | zero | 0 (+1000 unfinished) | n/a | n/a | n/a | n/a | n/a (None) | 0 | 0 | n/a / n/a / n/a | n/a | 0 of 0 | n/a | n/a / n/a | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | zero | 0 (+1000 unfinished) | n/a | n/a | n/a | n/a | n/a (None) | 0 | 0 | n/a / n/a / n/a | n/a | 0 of 0 | n/a | n/a / n/a | 0 of 0 | 0 of 0 | n/a |

## ctl_stand_still_3v2: control stand_still_never_reaches (3v2, game `main`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | zero | 0 (+1000 unfinished) | n/a | n/a | n/a | n/a | n/a (None) | 0 | 0 | n/a / n/a / n/a | n/a | 0 of 0 | n/a | n/a / n/a | 0 of 0 | 0 of 0 | n/a |
| guard_field | zero | 0 (+1000 unfinished) | n/a | n/a | n/a | n/a | n/a (None) | 0 | 0 | n/a / n/a / n/a | n/a | 0 of 0 | n/a | n/a / n/a | 0 of 0 | 0 of 0 | n/a |

## ctl_stand_still_4v3: control stand_still_never_reaches (4v3, game `main`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | zero | 0 (+1000 unfinished) | n/a | n/a | n/a | n/a | n/a (None) | 0 | 0 | n/a / n/a / n/a | n/a | 0 of 0 | n/a | n/a / n/a | 0 of 0 | 0 of 0 | n/a |
| guard_field | zero | 0 (+1000 unfinished) | n/a | n/a | n/a | n/a | n/a (None) | 0 | 0 | n/a / n/a / n/a | n/a | 0 of 0 | n/a | n/a / n/a | 0 of 0 | 0 of 0 | n/a |

## ctl_k1_2v1: control cell_count_band (2v1, game `k1`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_mirror | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.04 / 1.04 / 1.06 | 0.00 | 0 of 0 | n/a | 4.75 / 5.65 | 0 of 0 | 0 of 0 | n/a |

## ctl_k1_3v2: control cell_count_band (3v2, game `k1`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field | strike_straight | 1000 | 81.9 % (79.4–84.2) | 18.1 % (15.8–20.6) | 81.9 % (79.4–84.2) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.05 / 1.05 / 1.05 | 1.05 | 0 of 819 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |

## ctl_k1_4v3: control cell_count_band (4v3, game `k1`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field | strike_straight | 1000 | 61.8 % (58.7–64.8) | 38.2 % (35.2–41.3) | 61.8 % (58.7–64.8) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.05 / 1.05 / 1.05 | 1.05 | 0 of 618 | 4.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |

## m2v1: height scripts, main noise file, 2 Guard v 1 Strike, blocking game (tag off), commander reads the estimate (2v1, game `main`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_mirror_z | strike_straight | 1000 | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.04 | 1.00 | 0 of 1000 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 90.7 % (88.7–92.3) | 9.3 % (7.7–11.3) | 90.7 % (88.7–92.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.03 / 1.05 | 1.02 | 0 of 907 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 81.2 % (78.7–83.5) | 18.8 % (16.5–21.3) | 81.2 % (78.7–83.5) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.05 | 1.01 | 0 of 812 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 62.0 % (59.0–65.0) | 38.0 % (35.0–41.0) | 62.0 % (59.0–65.0) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.02 / 1.05 | 0.92 | 0 of 620 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 76.8 % (74.1–79.3) | 23.2 % (20.7–25.9) | 76.8 % (74.1–79.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.02 / 1.04 | 0.95 | 0 of 768 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_straight | 1000 | 0.7 % (0.3–1.4) | 99.3 % (98.6–99.7) | 0.7 % (0.3–1.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.04 | 0.00 | 0 of 7 | 2.00 | 11.00 / 14.05 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.06 | 0.00 | 0 of 0 | n/a | 4.80 / 5.70 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.04 / 1.07 | 0.00 | 0 of 0 | n/a | 4.45 / 4.85 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.97 / 1.01 / 1.06 | 0.00 | 0 of 0 | n/a | 4.35 / 4.70 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.05 | 0.00 | 0 of 0 | n/a | 4.60 / 5.65 | 0 of 0 | 0 of 0 | n/a |

## m3v2: height scripts, main noise file, 3 Guard v 2 Strike, blocking game (tag off), commander reads the estimate (3v2, game `main`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 1000 | 69.7 % (66.8–72.5) | 30.3 % (27.5–33.2) | 69.7 % (66.8–72.5) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.02 / 1.04 | 0.80 | 0 of 697 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 72.2 % (69.3–74.9) | 27.8 % (25.1–30.7) | 72.2 % (69.3–74.9) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.05 | 1.01 | 0 of 722 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 71.2 % (68.3–73.9) | 28.8 % (26.1–31.7) | 71.2 % (68.3–73.9) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.05 | 1.01 | 0 of 712 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 70.4 % (67.5–73.1) | 29.6 % (26.9–32.5) | 70.4 % (67.5–73.1) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.01 / 1.04 | 0.94 | 0 of 704 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 71.9 % (69.0–74.6) | 28.1 % (25.4–31.0) | 71.9 % (69.0–74.6) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.03 | 0.94 | 0 of 719 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.04 | 0.00 | 0 of 0 | n/a | 9.75 / 11.41 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.04 | 0.00 | 0 of 0 | n/a | 4.65 / 6.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.98 / 1.02 / 1.05 | 0.00 | 0 of 0 | n/a | 4.40 / 5.05 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.98 / 1.00 / 1.02 | 0.00 | 0 of 0 | n/a | 4.30 / 4.86 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.96 / 0.99 / 1.02 | 0.00 | 0 of 0 | n/a | 4.55 / 6.10 | 0 of 0 | 0 of 0 | n/a |

## m4v3: height scripts, main noise file, 4 Guard v 3 Strike, blocking game (tag off), commander reads the estimate (4v3, game `main`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 1000 | 37.7 % (34.7–40.7) | 62.3 % (59.3–65.3) | 37.7 % (34.7–40.7) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.03 | 0.71 | 0 of 377 | 4.00 | 18.90 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 39.1 % (36.1–42.2) | 60.9 % (57.8–63.9) | 39.1 % (36.1–42.2) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.03 / 1.04 | 1.00 | 0 of 391 | 4.00 | 30.55 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 39.5 % (36.5–42.6) | 60.5 % (57.4–63.5) | 39.5 % (36.5–42.6) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.03 / 1.04 | 1.00 | 0 of 395 | 4.00 | 30.25 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 39.4 % (36.4–42.5) | 60.6 % (57.5–63.6) | 39.4 % (36.4–42.5) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.97 / 1.00 / 1.03 | 0.90 | 0 of 394 | 4.00 | 31.30 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 40.9 % (37.9–44.0) | 59.1 % (56.0–62.1) | 40.9 % (37.9–44.0) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.98 / 1.00 / 1.02 | 0.93 | 0 of 409 | 4.00 | 32.33 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.98 / 1.01 / 1.03 | 0.00 | 0 of 0 | n/a | 9.15 / 10.61 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.02 / 1.04 | 0.00 | 0 of 0 | n/a | 4.65 / 5.25 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.02 / 1.05 | 0.00 | 0 of 0 | n/a | 4.40 / 4.75 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.97 / 0.99 / 1.02 | 0.01 | 0 of 0 | n/a | 4.30 / 4.65 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.97 / 0.99 / 1.01 | 0.00 | 0 of 0 | n/a | 4.60 / 5.25 | 0 of 0 | 0 of 0 | n/a |

## ctl_same_seed: control same_seed_twice (2v1, game `main`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_mirror_z | strike_straight | 1000 | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.04 | 1.00 | 0 of 1000 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 90.7 % (88.7–92.3) | 9.3 % (7.7–11.3) | 90.7 % (88.7–92.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.03 / 1.05 | 1.02 | 0 of 907 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 81.2 % (78.7–83.5) | 18.8 % (16.5–21.3) | 81.2 % (78.7–83.5) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.05 | 1.01 | 0 of 812 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 62.0 % (59.0–65.0) | 38.0 % (35.0–41.0) | 62.0 % (59.0–65.0) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.02 / 1.05 | 0.92 | 0 of 620 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 76.8 % (74.1–79.3) | 23.2 % (20.7–25.9) | 76.8 % (74.1–79.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.02 / 1.04 | 0.95 | 0 of 768 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_straight | 1000 | 0.7 % (0.3–1.4) | 99.3 % (98.6–99.7) | 0.7 % (0.3–1.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.04 | 0.00 | 0 of 7 | 2.00 | 11.00 / 14.05 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.06 | 0.00 | 0 of 0 | n/a | 4.80 / 5.70 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.04 / 1.07 | 0.00 | 0 of 0 | n/a | 4.45 / 4.85 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.97 / 1.01 / 1.06 | 0.00 | 0 of 0 | n/a | 4.35 / 4.70 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.05 | 0.00 | 0 of 0 | n/a | 4.60 / 5.65 | 0 of 0 | 0 of 0 | n/a |

## t2v1: height scripts, true-state INFO arm, 2 Guard v 1 Strike, blocking game (tag off), commander reads the true state (2v1, game `true`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_mirror_z | strike_straight | 1000 | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.03 / 1.04 / 1.05 | 1.03 | 0 of 1000 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 92.9 % (91.1–94.3) | 7.1 % (5.7–8.9) | 92.9 % (91.1–94.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.04 / 1.05 / 1.06 | 1.04 | 0 of 929 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 81.1 % (78.6–83.4) | 18.9 % (16.6–21.4) | 81.1 % (78.6–83.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.04 / 1.06 / 1.07 | 1.04 | 0 of 811 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 60.3 % (57.2–63.3) | 39.7 % (36.7–42.8) | 60.3 % (57.2–63.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.04 / 1.05 | 0.95 | 0 of 603 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror_z | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 76.6 % (73.9–79.1) | 23.4 % (20.9–26.1) | 76.6 % (73.9–79.1) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.04 / 1.05 | 0.96 | 0 of 766 | 2.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_straight | 1000 | 0.6 % (0.3–1.3) | 99.4 % (98.7–99.7) | 0.6 % (0.3–1.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.04 / 1.05 | 0.00 | 0 of 6 | 2.00 | 11.40 / 14.60 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.04 / 1.06 | 0.00 | 0 of 0 | n/a | 4.75 / 5.65 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.05 / 1.07 | 0.00 | 0 of 0 | n/a | 4.45 / 4.85 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.05 | 0.00 | 0 of 0 | n/a | 4.35 / 4.70 | 0 of 0 | 0 of 0 | n/a |
| guard_mirror | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.05 | 0.00 | 0 of 0 | n/a | 4.60 / 5.60 | 0 of 0 | 0 of 0 | n/a |

## t3v2: height scripts, true-state INFO arm, 3 Guard v 2 Strike, blocking game (tag off), commander reads the true state (3v2, game `true`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 1000 | 69.8 % (66.9–72.6) | 30.2 % (27.4–33.1) | 69.8 % (66.9–72.6) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.03 / 1.04 / 1.05 | 0.81 | 0 of 698 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 74.3 % (71.5–76.9) | 25.7 % (23.1–28.5) | 74.3 % (71.5–76.9) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.05 / 1.05 / 1.06 | 1.05 | 0 of 743 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 74.1 % (71.3–76.7) | 25.9 % (23.3–28.7) | 74.1 % (71.3–76.7) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.05 / 1.05 / 1.06 | 1.05 | 0 of 741 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 74.2 % (71.4–76.8) | 25.8 % (23.2–28.6) | 74.2 % (71.4–76.8) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.05 | 0.95 | 0 of 742 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 76.5 % (73.8–79.0) | 23.5 % (21.0–26.2) | 76.5 % (73.8–79.0) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.04 | 0.96 | 0 of 765 | 3.00 | 120.00 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.98 / 1.04 / 1.05 | 0.00 | 0 of 0 | n/a | 10.25 / 11.90 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.03 / 1.05 | 0.00 | 0 of 0 | n/a | 4.65 / 6.01 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.03 / 1.05 | 0.00 | 0 of 0 | n/a | 4.40 / 5.05 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.03 | 0.01 | 0 of 0 | n/a | 4.30 / 4.90 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.02 | 0.00 | 0 of 0 | n/a | 4.55 / 6.10 | 0 of 0 | 0 of 0 | n/a |

## t4v3: height scripts, true-state INFO arm, 4 Guard v 3 Strike, blocking game (tag off), commander reads the true state (4v3, game `true`)

| Guard | Strike | games | hold (95 %) | reach (95 %) | time-out | all Strikes tagged | tags/game (max) | start miss | start team-close games | closest 3-D min / p05 / p50 (m; among drones still in the game after the tag step) | closest horiz. min (m) | holds leaving no Guard | Guards left in holds (mean) | length median / p90 (s) | pushed together (share) | filter active at the tag, upper bound (share) | tags at the filter edge (share) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 1000 | 38.1 % (35.1–41.2) | 61.9 % (58.8–64.9) | 38.1 % (35.1–41.2) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.04 / 1.05 | 0.76 | 0 of 381 | 4.00 | 20.73 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 40.8 % (37.8–43.9) | 59.2 % (56.1–62.2) | 40.8 % (37.8–43.9) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.04 / 1.05 / 1.06 | 1.04 | 0 of 408 | 4.00 | 31.95 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 41.2 % (38.2–44.3) | 58.8 % (55.7–61.8) | 41.2 % (38.2–44.3) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.04 / 1.05 / 1.06 | 1.04 | 0 of 412 | 4.00 | 32.50 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 41.5 % (38.5–44.6) | 58.5 % (55.4–61.5) | 41.5 % (38.5–44.6) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.01 / 1.02 / 1.03 | 0.95 | 0 of 415 | 4.00 | 29.83 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field_z | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 42.1 % (39.1–45.2) | 57.9 % (54.8–60.9) | 42.1 % (39.1–45.2) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.02 / 1.03 | 0.95 | 0 of 421 | 4.00 | 33.35 / 120.00 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_straight | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.03 / 1.05 | 0.00 | 0 of 0 | n/a | 9.70 / 11.20 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.03 / 1.05 | 0.00 | 0 of 0 | n/a | 4.65 / 5.25 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.02 / 1.03 / 1.05 | 0.00 | 0 of 0 | n/a | 4.38 / 4.75 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_low (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 0.99 / 1.01 / 1.02 | 0.00 | 0 of 0 | n/a | 4.30 / 4.65 | 0 of 0 | 0 of 0 | n/a |
| guard_field | strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info)) | 1000 | 0.0 % (0.0–0.4) | 100.0 % (99.6–100.0) | 0.0 % (0.0–0.4) | 0.0 % (0.0–0.4) | 0.00 (0) | 0 | 0 | 1.00 / 1.01 / 1.02 | 0.00 | 0 of 0 | n/a | 4.58 / 5.25 | 0 of 0 | 0 of 0 | n/a |

## Batches (speed and memory)

| Batch | size | games | ticks | s | game-steps/s | peak reserved (GiB) |
|---|---|---|---|---|---|---|
| ctl_reach_fires_2v1/b00 | 2v1 | 1000 | 100 | 0.8 | 126,607 | n/a |
| ctl_reach_fires_3v2/b00 | 3v2 | 1000 | 100 | 1.2 | 82,986 | n/a |
| ctl_reach_fires_4v3/b00 | 4v3 | 1000 | 100 | 1.5 | 64,820 | n/a |
| ctl_stand_still_2v1/b00 | 2v1 | 2000 | 600 | 13.5 | 89,045 | n/a |
| ctl_stand_still_3v2/b00 | 3v2 | 2000 | 600 | 20.6 | 58,203 | n/a |
| ctl_stand_still_4v3/b00 | 4v3 | 2000 | 600 | 28.0 | 42,792 | n/a |
| ctl_k1_2v1/b00 | 2v1 | 1000 | 200 | 2.7 | 73,800 | n/a |
| ctl_k1_3v2/b00 | 3v2 | 1000 | 2400 | 82.8 | 28,986 | n/a |
| ctl_k1_4v3/b00 | 4v3 | 1000 | 2400 | 112.1 | 21,403 | n/a |
| m2v1/b00 | 2v1 | 10000 | 2400 | 136.2 | 176,223 | n/a |
| m3v2/b00 | 3v2 | 10000 | 2400 | 235.8 | 101,790 | n/a |
| m4v3/b00 | 4v3 | 10000 | 2400 | 472.8 | 50,762 | n/a |
| ctl_same_seed/b00 | 2v1 | 10000 | 2400 | 126.3 | 190,012 | n/a |
| t2v1/b00 | 2v1 | 10000 | 2400 | 133.4 | 179,923 | n/a |
| t3v2/b00 | 3v2 | 10000 | 2400 | 231.9 | 103,477 | n/a |
| t4v3/b00 | 4v3 | 10000 | 2400 | 445.2 | 53,904 | n/a |

## Clips (videos/)

- clips not made: --no-clips (tests only)

Confounds stated before the run: zone_2p4: not screened here; the zone 2.4 m game file is used only by the reach_fires controls (tag off); arena_7p5: not screened here (the 6.5 m lab arena only); height_offset_cell: not screened here; tier 1's vertical response is not fitted (z_up_info), the reason for tier 2
