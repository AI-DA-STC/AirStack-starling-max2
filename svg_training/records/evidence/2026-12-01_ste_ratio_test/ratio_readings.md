# L2.7 Blocking game team-size ratio test (INFO): readings

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); the blocking game (tag off). Observed in the training simulator; nothing here is a flight result. Spec `ste_learning/drafts/RATIO_TEST_SPEC.md`; gate file sha256 `ef1ae046374294b356ba1aa2bda07d709d7d6b5f2caeb48aa3f5f92ac9b2a9c5`; device cuda; 1000 games per cell.

## Controls (read these first)

| Control | Kind | Status | Detail |
|---|---|---|---|
| ctl_reach_fires_1v1 | reach_fires | **PASS** | 1000 reaches in 1000 games |
| ctl_reach_fires_5v3 | reach_fires | **PASS** | 1000 reaches in 1000 games |
| ctl_stand_still_1v1 | stand_still_never_reaches | **PASS** | 0 reaches in 6000 games |
| ctl_stand_still_5v3 | stand_still_never_reaches | **PASS** | 0 reaches in 6000 games |
| ctl_same_seed | same_seed_twice | **PASS** | 36000 games equal |
| tags_one_for_one | global | **PASS** | every played game one for one |
| paired_starts | global | **PASS** | 15 start setting(s), one set of starts each |
| no_tags | global | **PASS** | 0 tags in 530000 games |
| no_nonfinite_actions | global | **PASS** | 0 non-finite actions |

**Defended** (R68): the best Guard script (maximin: its worst hold over the Strike scripts is the highest) holds at least 50 %, read on the Wilson 95 % lower bound: "defended" when that bound is at least 50 %, "not defended" when the upper bound is below it, else "cannot tell". The point-estimate word is shown beside it. One seed, one start set per size, scripted players only.

## Ratio table: every Strike script

On the Wilson 95 % lower bound:

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | none up to the largest played | — |
| 2 | none up to the largest played | — |
| 3 | none up to the largest played | — |

On the point estimate (INFO):

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | none up to the largest played | — |
| 2 | none up to the largest played | — |
| 3 | none up to the largest played | — |

## Ratio table: without strike_high, strike_low (tier 1 vertical response not fitted (s2b.toml z_up_info))

On the Wilson 95 % lower bound:

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | 4 | — |

On the point estimate (INFO):

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | 4 | — |

## Best Guard script per team size

| Size | best Guard script | hardest Strike script | its hold (95 %) | word | point word | without z_up_info: best, hardest, hold, word |
|---|---|---|---|---|---|---|
| 1v1 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v1 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_mirror, strike_straight, 100.0 % (99.6–100.0), defended |
| 3v1 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_mark_edge, strike_straight, 100.0 % (99.6–100.0), defended |
| 4v1 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_mark_edge, strike_straight, 100.0 % (99.6–100.0), defended |
| 5v1 | guard_mark_edge | strike_low | 24.5 % (21.9–27.3) | not defended | not defended | guard_parked_ring, strike_straight, 100.0 % (99.6–100.0), defended |
| 1v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_field, strike_straight, 36.8 % (33.9–39.8), not defended |
| 3v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_field, strike_straight, 81.8 % (79.3–84.1), defended |
| 4v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_field, strike_straight, 100.0 % (99.6–100.0), defended |
| 5v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_ring, strike_straight, 100.0 % (99.6–100.0), defended |
| 1v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 3v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_field, strike_straight, 31.3 % (28.5–34.2), not defended |
| 4v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_field, strike_straight, 64.9 % (61.9–67.8), defended |
| 5v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_field, strike_straight, 76.4 % (73.7–78.9), defended |

## How the Strike drones got through

Each Strike drone that reached, at its closest 3-D approach to any Guard drone in its game: **clear** = no Guard drone within 1.10 + 0.5 m; **over** / **under** = in plan view inside the filter distance (1.10 m) of that Guard drone and at least 0.05 m above / below it; **around** = every other reach. Counts of reaching drones (share of them).

| Size | reaching drones, all cells | over | under | around | clear | best Guard's cells: over / under / around / clear of reaching |
|---|---|---|---|---|---|---|
| 1v1 | 20385 | 3908 (19.2 %) | 4079 (20.0 %) | 7324 (35.9 %) | 5074 (24.9 %) | 0 / 0 / 1234 / 2766 of 4000 |
| 2v1 | 16156 | 4813 (29.8 %) | 4811 (29.8 %) | 5415 (33.5 %) | 1117 (6.9 %) | 375 / 373 / 2716 / 536 of 4000 |
| 3v1 | 15000 | 5311 (35.4 %) | 5311 (35.4 %) | 4378 (29.2 %) | 0 (0.0 %) | 634 / 634 / 2732 / 0 of 4000 |
| 4v1 | 14582 | 5388 (36.9 %) | 5804 (39.8 %) | 3390 (23.2 %) | 0 (0.0 %) | 903 / 902 / 2195 / 0 of 4000 |
| 5v1 | 12390 | 4635 (37.4 %) | 5755 (46.4 %) | 2000 (16.1 %) | 0 (0.0 %) | 39 / 755 / 0 / 0 of 794 |
| 1v2 | 43831 | 534 (1.2 %) | 721 (1.6 %) | 14928 (34.1 %) | 27648 (63.1 %) | 0 / 0 / 4579 / 5506 of 10085 |
| 2v2 | 31781 | 3942 (12.4 %) | 4460 (14.0 %) | 19743 (62.1 %) | 3636 (11.4 %) | 347 / 498 / 5714 / 1374 of 7933 |
| 3v2 | 25607 | 4443 (17.4 %) | 4765 (18.6 %) | 15946 (62.3 %) | 453 (1.8 %) | 550 / 733 / 5202 / 0 of 6485 |
| 4v2 | 24077 | 5890 (24.5 %) | 6137 (25.5 %) | 12050 (50.0 %) | 0 (0.0 %) | 907 / 1001 / 4192 / 0 of 6100 |
| 5v2 | 19610 | 6049 (30.8 %) | 6153 (31.4 %) | 7403 (37.8 %) | 5 (0.0 %) | 1076 / 1116 / 3549 / 0 of 5741 |
| 1v3 | 58765 | 515 (0.9 %) | 677 (1.2 %) | 15794 (26.9 %) | 41779 (71.1 %) | 0 / 0 / 5848 / 6533 of 12381 |
| 2v3 | 45161 | 1816 (4.0 %) | 2375 (5.3 %) | 26201 (58.0 %) | 14769 (32.7 %) | 443 / 636 / 6549 / 1919 of 9547 |
| 3v3 | 33566 | 4365 (13.0 %) | 5110 (15.2 %) | 23458 (69.9 %) | 633 (1.9 %) | 602 / 885 / 6654 / 0 of 8141 |
| 4v3 | 28379 | 5106 (18.0 %) | 5578 (19.7 %) | 17544 (61.8 %) | 151 (0.5 %) | 916 / 1058 / 4873 / 0 of 6847 |
| 5v3 | 22774 | 5810 (25.5 %) | 5986 (26.3 %) | 10838 (47.6 %) | 140 (0.6 %) | 1075 / 1121 / 4000 / 0 of 6196 |

## How often the safety filter was busy

Over the finished games of all cells of a size: ticks on which the filter corrected any drone (busy), did not converge within its sweeps, or used its push-apart emergency action; and the games with at least one such tick.

| Size | games | busy ticks (share of game ticks) | games busy | unconverged ticks | games unconverged | emergency ticks | games with emergency |
|---|---|---|---|---|---|---|---|
| 1v1 | 24000 | 8923221 (87.2 %) | 16987 | 0 | 0 | 0 | 0 |
| 2v1 | 24000 | 19457178 (95.3 %) | 20768 | 0 | 0 | 0 | 0 |
| 3v1 | 24000 | 22237293 (97.0 %) | 22400 | 0 | 0 | 0 | 0 |
| 4v1 | 24000 | 23550134 (98.1 %) | 23714 | 0 | 0 | 0 | 0 |
| 5v1 | 24000 | 28836891 (98.7 %) | 24000 | 0 | 0 | 0 | 0 |
| 1v2 | 36000 | 1315174 (36.0 %) | 27168 | 0 | 0 | 0 | 0 |
| 2v2 | 36000 | 24975616 (93.1 %) | 33540 | 0 | 0 | 0 | 0 |
| 3v2 | 36000 | 31201057 (96.3 %) | 35563 | 0 | 0 | 0 | 0 |
| 4v2 | 36000 | 34533740 (97.5 %) | 35968 | 0 | 0 | 0 | 0 |
| 5v2 | 36000 | 42205646 (98.2 %) | 36000 | 8 | 8 | 0 | 0 |
| 1v3 | 36000 | 1122834 (33.5 %) | 29367 | 0 | 0 | 0 | 0 |
| 2v3 | 36000 | 4414290 (71.7 %) | 35302 | 0 | 0 | 0 | 0 |
| 3v3 | 36000 | 23101169 (94.1 %) | 35664 | 0 | 0 | 0 | 0 |
| 4v3 | 36000 | 28200338 (97.0 %) | 35996 | 1 | 1 | 0 | 0 |
| 5v3 | 36000 | 36454607 (98.0 %) | 36000 | 3 | 1 | 0 | 0 |

## T70's tag-off cells (INFO, not a control)

12 of 12 parked cells agree with T70's tag-off cells (device cuda; on CUDA within the [read] tolerances). The exact CPU replay is the control job's.

| Guard | Strike | agrees | detail |
|---|---|---|---|
| guard_parked_centre | strike_straight | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_centre | strike_flank | True | holds 331 v T44 331, reaches 669 v 669; 0 of 1000 games differ (0 in outcome) |
| guard_parked_centre | strike_high | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_centre | strike_low | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_centre | strike_sacrifice | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_centre | strike_converge | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_ring | strike_straight | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_ring | strike_flank | True | holds 752 v T44 752, reaches 248 v 248; 1 of 1000 games differ (0 in outcome) |
| guard_parked_ring | strike_high | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_ring | strike_low | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_ring | strike_sacrifice | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |
| guard_parked_ring | strike_converge | True | holds 0 v T44 0, reaches 1000 v 1000; 0 of 1000 games differ (0 in outcome) |

## Every cell

### 1v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 693 | 307 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 541 | 459 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 421 | 579 |
| guard_parked_ring | strike_flank | 31.9 % (29.1–34.9) | 681 | 0 | 0 | 173 | 508 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 233 | 0 | 164 | 603 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 233 | 149 | 618 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_mark_edge | strike_flank | 85.3 % (83.0–87.4) | 147 | 0 | 0 | 147 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 920 | 0 | 80 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 962 | 38 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_mark_inside | strike_flank | 83.3 % (80.9–85.5) | 167 | 0 | 0 | 167 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 916 | 0 | 84 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 960 | 40 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_mirror | strike_flank | 75.7 % (72.9–78.3) | 243 | 0 | 0 | 243 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 919 | 0 | 81 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 962 | 38 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field | strike_flank | 85.3 % (83.0–87.4) | 147 | 0 | 0 | 147 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 920 | 0 | 80 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 962 | 38 | 0 |

### 2v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 872 | 128 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 375 | 0 | 433 | 192 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 373 | 411 | 216 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 854 | 146 |
| guard_parked_ring | strike_flank | 90.4 % (88.4–92.1) | 96 | 0 | 0 | 96 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 438 | 0 | 359 | 203 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 438 | 330 | 232 |
| guard_mark_edge | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_flank | 98.7 % (97.8–99.2) | 13 | 0 | 0 | 13 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.1 % (0.0–0.6) | 999 | 0 | 0 | 999 | 0 |
| guard_mark_inside | strike_flank | 96.7 % (95.4–97.6) | 33 | 0 | 0 | 33 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_flank | 98.5 % (97.5–99.1) | 15 | 0 | 0 | 15 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |

### 3v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 634 | 0 | 366 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 634 | 366 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_ring | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 677 | 0 | 323 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 677 | 323 | 0 |
| guard_mark_edge | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |

### 4v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 903 | 0 | 97 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 902 | 98 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_ring | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 903 | 0 | 97 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 902 | 98 | 0 |
| guard_mark_edge | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 35.6 % (32.7–38.6) | 644 | 644 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 6.2 % (4.9–7.9) | 938 | 938 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |

### 5v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 96.1 % (94.7–97.1) | 39 | 39 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 24.5 % (21.9–27.3) | 755 | 0 | 755 | 0 | 0 |
| guard_mark_inside | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 40.4 % (37.4–43.5) | 596 | 596 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |

### 1v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1998 | 0 | 0 | 1403 | 595 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1353 | 0 | 0 | 904 | 449 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1996 | 0 | 0 | 0 | 1996 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 2000 | 0 | 0 | 0 | 2000 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1049 | 0 | 0 | 746 | 303 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1689 | 0 | 0 | 1526 | 163 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1575 | 0 | 0 | 440 | 1135 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1196 | 0 | 0 | 240 | 956 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1663 | 111 | 0 | 365 | 1187 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1717 | 0 | 166 | 336 | 1215 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 0 | 0 | 402 | 607 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1392 | 0 | 0 | 342 | 1050 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1142 | 0 | 0 | 485 | 657 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1012 | 0 | 0 | 496 | 516 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1131 | 128 | 0 | 286 | 717 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1116 | 0 | 163 | 212 | 741 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 758 | 249 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1010 | 0 | 0 | 10 | 1000 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1148 | 0 | 0 | 502 | 646 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 488 | 519 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1133 | 104 | 0 | 324 | 705 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1119 | 0 | 150 | 239 | 730 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 0 | 0 | 882 | 121 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1009 | 0 | 0 | 9 | 1000 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1140 | 0 | 0 | 480 | 660 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1011 | 0 | 0 | 502 | 509 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1133 | 119 | 0 | 294 | 720 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1120 | 0 | 159 | 217 | 744 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 0 | 0 | 759 | 242 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1010 | 0 | 0 | 10 | 1000 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1026 | 0 | 0 | 275 | 751 |
| guard_field | strike_flank | 13.5 % (11.5–15.8) | 866 | 0 | 0 | 200 | 666 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1023 | 72 | 0 | 167 | 784 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1021 | 0 | 83 | 139 | 799 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 0 | 0 | 490 | 516 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |

### 2v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1314 | 0 | 0 | 1039 | 275 |
| guard_parked_centre | strike_flank | 21.5 % (19.1–24.2) | 799 | 0 | 0 | 799 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1588 | 347 | 0 | 832 | 409 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1739 | 0 | 498 | 775 | 466 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 0 | 0 | 1011 | 6 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1476 | 0 | 0 | 1258 | 218 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1262 | 0 | 0 | 927 | 335 |
| guard_parked_ring | strike_flank | 46.8 % (43.7–49.9) | 535 | 0 | 0 | 535 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1405 | 294 | 0 | 679 | 432 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1481 | 0 | 372 | 628 | 481 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 0 | 0 | 984 | 18 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1443 | 0 | 0 | 1188 | 255 |
| guard_mark_edge | strike_straight | 19.9 % (17.5–22.5) | 908 | 0 | 0 | 880 | 28 |
| guard_mark_edge | strike_flank | 75.0 % (72.2–77.6) | 264 | 0 | 0 | 254 | 10 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1174 | 750 | 0 | 372 | 52 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1190 | 0 | 813 | 300 | 77 |
| guard_mark_edge | strike_sacrifice | 54.4 % (51.3–57.5) | 468 | 0 | 0 | 453 | 15 |
| guard_mark_edge | strike_converge | 90.6 % (88.6–92.3) | 136 | 0 | 0 | 119 | 17 |
| guard_mark_inside | strike_straight | 25.6 % (23.0–28.4) | 871 | 0 | 0 | 828 | 43 |
| guard_mark_inside | strike_flank | 41.7 % (38.7–44.8) | 607 | 0 | 0 | 597 | 10 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1301 | 804 | 0 | 433 | 64 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1355 | 0 | 897 | 381 | 77 |
| guard_mark_inside | strike_sacrifice | 50.6 % (47.5–53.7) | 502 | 0 | 0 | 482 | 20 |
| guard_mark_inside | strike_converge | 89.4 % (87.3–91.2) | 150 | 0 | 0 | 128 | 22 |
| guard_mirror | strike_straight | 27.8 % (25.1–30.7) | 826 | 0 | 0 | 798 | 28 |
| guard_mirror | strike_flank | 39.7 % (36.7–42.8) | 611 | 0 | 0 | 611 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1162 | 746 | 0 | 359 | 57 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1190 | 0 | 818 | 304 | 68 |
| guard_mirror | strike_sacrifice | 18.2 % (15.9–20.7) | 830 | 0 | 0 | 820 | 10 |
| guard_mirror | strike_converge | 90.8 % (88.8–92.4) | 129 | 0 | 0 | 112 | 17 |
| guard_field | strike_straight | 36.8 % (33.9–39.8) | 632 | 0 | 0 | 632 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1063 | 1001 | 0 | 62 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1081 | 0 | 1062 | 19 | 0 |
| guard_field | strike_sacrifice | 75.3 % (72.5–77.9) | 247 | 0 | 0 | 127 | 120 |
| guard_field | strike_converge | 98.5 % (97.5–99.1) | 23 | 0 | 0 | 17 | 6 |

### 3v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1143 | 0 | 0 | 1143 | 0 |
| guard_parked_centre | strike_flank | 59.4 % (56.3–62.4) | 418 | 0 | 0 | 418 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1356 | 550 | 0 | 806 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1540 | 0 | 733 | 807 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 1004 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1024 | 0 | 0 | 1024 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1110 | 0 | 0 | 1110 | 0 |
| guard_parked_ring | strike_flank | 91.4 % (89.5–93.0) | 86 | 0 | 0 | 86 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1269 | 563 | 0 | 706 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1376 | 0 | 667 | 709 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 0 | 0 | 1005 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1009 | 0 | 0 | 1009 | 0 |
| guard_mark_edge | strike_straight | 32.9 % (30.1–35.9) | 677 | 0 | 0 | 670 | 7 |
| guard_mark_edge | strike_flank | 70.7 % (67.8–73.4) | 293 | 0 | 0 | 290 | 3 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1010 | 770 | 0 | 206 | 34 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1015 | 0 | 772 | 183 | 60 |
| guard_mark_edge | strike_sacrifice | 72.0 % (69.1–74.7) | 280 | 0 | 0 | 268 | 12 |
| guard_mark_edge | strike_converge | 87.1 % (84.9–89.0) | 129 | 0 | 0 | 83 | 46 |
| guard_mark_inside | strike_straight | 37.0 % (34.1–40.0) | 634 | 0 | 0 | 628 | 6 |
| guard_mark_inside | strike_flank | 52.6 % (49.5–55.7) | 474 | 0 | 0 | 471 | 3 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1023 | 753 | 0 | 240 | 30 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1057 | 0 | 792 | 215 | 50 |
| guard_mark_inside | strike_sacrifice | 22.3 % (19.8–25.0) | 777 | 0 | 0 | 772 | 5 |
| guard_mark_inside | strike_converge | 84.3 % (81.9–86.4) | 157 | 0 | 0 | 142 | 15 |
| guard_mirror | strike_straight | 39.7 % (36.7–42.8) | 607 | 0 | 0 | 599 | 8 |
| guard_mirror | strike_flank | 73.6 % (70.8–76.2) | 264 | 0 | 0 | 264 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1030 | 795 | 0 | 201 | 34 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 796 | 177 | 58 |
| guard_mirror | strike_sacrifice | 57.6 % (54.5–60.6) | 425 | 0 | 0 | 389 | 36 |
| guard_mirror | strike_converge | 87.1 % (84.9–89.0) | 130 | 0 | 0 | 86 | 44 |
| guard_field | strike_straight | 81.8 % (79.3–84.1) | 182 | 0 | 0 | 182 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1012 | 1012 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1005 | 0 | 1005 | 0 | 0 |
| guard_field | strike_sacrifice | 94.5 % (92.9–95.8) | 55 | 0 | 0 | 53 | 2 |
| guard_field | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 4v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1031 | 0 | 0 | 1031 | 0 |
| guard_parked_centre | strike_flank | 53.2 % (50.1–56.3) | 468 | 0 | 0 | 468 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1148 | 907 | 0 | 241 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 1001 | 240 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 0 | 0 | 1003 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1209 | 0 | 0 | 1209 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1029 | 0 | 0 | 1029 | 0 |
| guard_parked_ring | strike_flank | 84.8 % (82.4–86.9) | 152 | 0 | 0 | 152 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1134 | 893 | 0 | 241 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1226 | 0 | 986 | 240 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 0 | 0 | 1001 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1302 | 0 | 0 | 1302 | 0 |
| guard_mark_edge | strike_straight | 43.5 % (40.5–46.6) | 565 | 0 | 0 | 565 | 0 |
| guard_mark_edge | strike_flank | 71.1 % (68.2–73.8) | 289 | 0 | 0 | 289 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1029 | 1014 | 0 | 15 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1033 | 0 | 1014 | 19 | 0 |
| guard_mark_edge | strike_sacrifice | 62.8 % (59.8–65.7) | 372 | 0 | 0 | 372 | 0 |
| guard_mark_edge | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 38.4 % (35.4–41.5) | 616 | 0 | 0 | 616 | 0 |
| guard_mark_inside | strike_flank | 73.1 % (70.3–75.8) | 269 | 0 | 0 | 269 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1038 | 1032 | 0 | 6 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1059 | 0 | 1054 | 5 | 0 |
| guard_mark_inside | strike_sacrifice | 69.0 % (66.1–71.8) | 310 | 0 | 0 | 310 | 0 |
| guard_mark_inside | strike_converge | 99.7 % (99.1–99.9) | 3 | 0 | 0 | 3 | 0 |
| guard_mirror | strike_straight | 38.3 % (35.3–41.4) | 617 | 0 | 0 | 617 | 0 |
| guard_mirror | strike_flank | 69.9 % (67.0–72.7) | 301 | 0 | 0 | 301 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1006 | 989 | 0 | 17 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1014 | 0 | 991 | 23 | 0 |
| guard_mirror | strike_sacrifice | 55.2 % (52.1–58.3) | 448 | 0 | 0 | 448 | 0 |
| guard_mirror | strike_converge | 98.5 % (97.5–99.1) | 18 | 0 | 0 | 18 | 0 |
| guard_field | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1055 | 1055 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1091 | 0 | 1091 | 0 | 0 |
| guard_field | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 5v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1024 | 0 | 0 | 1024 | 0 |
| guard_parked_centre | strike_flank | 55.3 % (52.2–58.4) | 447 | 0 | 0 | 447 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1076 | 1076 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1116 | 0 | 1116 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 1007 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1071 | 0 | 0 | 1071 | 0 |
| guard_parked_ring | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1057 | 1057 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1095 | 0 | 1095 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 45.1 % (42.0–48.2) | 549 | 0 | 0 | 549 | 0 |
| guard_mark_edge | strike_flank | 82.5 % (80.0–84.7) | 175 | 0 | 0 | 175 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1010 | 952 | 0 | 58 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1018 | 0 | 960 | 58 | 0 |
| guard_mark_edge | strike_sacrifice | 68.9 % (66.0–71.7) | 311 | 0 | 0 | 311 | 0 |
| guard_mark_edge | strike_converge | 96.9 % (95.6–97.8) | 31 | 0 | 0 | 31 | 0 |
| guard_mark_inside | strike_straight | 52.8 % (49.7–55.9) | 472 | 0 | 0 | 472 | 0 |
| guard_mark_inside | strike_flank | 69.3 % (66.4–72.1) | 307 | 0 | 0 | 307 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1022 | 975 | 0 | 47 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1047 | 0 | 982 | 65 | 0 |
| guard_mark_inside | strike_sacrifice | 62.9 % (59.9–65.8) | 371 | 0 | 0 | 371 | 0 |
| guard_mark_inside | strike_converge | 91.2 % (89.3–92.8) | 88 | 0 | 0 | 88 | 0 |
| guard_mirror | strike_straight | 40.7 % (37.7–43.8) | 593 | 0 | 0 | 593 | 0 |
| guard_mirror | strike_flank | 76.6 % (73.9–79.1) | 234 | 0 | 0 | 234 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1009 | 966 | 0 | 43 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1017 | 0 | 977 | 40 | 0 |
| guard_mirror | strike_sacrifice | 61.0 % (57.9–64.0) | 390 | 0 | 0 | 385 | 5 |
| guard_mirror | strike_converge | 97.3 % (96.1–98.1) | 27 | 0 | 0 | 27 | 0 |
| guard_field | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1023 | 1023 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1023 | 0 | 1023 | 0 | 0 |
| guard_field | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 1v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 2421 | 0 | 0 | 1713 | 708 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1520 | 0 | 0 | 1213 | 307 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 2496 | 0 | 0 | 0 | 2496 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 2486 | 0 | 0 | 0 | 2486 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1109 | 0 | 0 | 788 | 321 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 2349 | 0 | 0 | 2134 | 215 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1988 | 0 | 0 | 510 | 1478 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1492 | 0 | 0 | 74 | 1418 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 2183 | 175 | 0 | 423 | 1585 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 2209 | 0 | 231 | 381 | 1597 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1019 | 0 | 0 | 305 | 714 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1857 | 0 | 0 | 484 | 1373 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1825 | 0 | 0 | 541 | 1284 |
| guard_mark_edge | strike_flank | 3.4 % (2.4–4.7) | 1088 | 0 | 0 | 209 | 879 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1900 | 97 | 0 | 402 | 1401 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1904 | 0 | 128 | 312 | 1464 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 0 | 0 | 640 | 365 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1099 | 0 | 0 | 0 | 1099 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1865 | 0 | 0 | 617 | 1248 |
| guard_mark_inside | strike_flank | 2.8 % (1.9–4.0) | 1094 | 0 | 0 | 245 | 849 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1911 | 68 | 0 | 473 | 1370 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1897 | 0 | 98 | 383 | 1416 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 778 | 229 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1237 | 0 | 0 | 0 | 1237 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1825 | 0 | 0 | 532 | 1293 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1165 | 0 | 0 | 228 | 937 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1896 | 101 | 0 | 383 | 1412 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1902 | 0 | 140 | 293 | 1469 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 0 | 0 | 649 | 357 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1084 | 0 | 0 | 0 | 1084 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1792 | 0 | 0 | 308 | 1484 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1290 | 0 | 0 | 80 | 1210 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1859 | 74 | 0 | 215 | 1570 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1862 | 0 | 80 | 164 | 1618 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 297 | 710 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1116 | 0 | 0 | 20 | 1096 |

### 2v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1630 | 0 | 0 | 1262 | 368 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1025 | 0 | 0 | 1025 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 2054 | 443 | 0 | 1063 | 548 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 2235 | 0 | 636 | 966 | 633 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1039 | 0 | 0 | 1025 | 14 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1564 | 0 | 0 | 1208 | 356 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1514 | 0 | 0 | 1077 | 437 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 1004 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1822 | 345 | 0 | 872 | 605 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1909 | 0 | 453 | 787 | 669 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 0 | 0 | 978 | 27 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1333 | 0 | 0 | 897 | 436 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1331 | 0 | 0 | 986 | 345 |
| guard_mark_edge | strike_flank | 12.2 % (10.3–14.4) | 895 | 0 | 0 | 631 | 264 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1431 | 266 | 0 | 651 | 514 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1453 | 0 | 350 | 522 | 581 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1015 | 0 | 0 | 915 | 100 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1024 | 0 | 0 | 67 | 957 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1375 | 0 | 0 | 1060 | 315 |
| guard_mark_inside | strike_flank | 8.8 % (7.2–10.7) | 941 | 0 | 0 | 748 | 193 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1518 | 266 | 0 | 795 | 457 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1535 | 0 | 342 | 660 | 533 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 0 | 0 | 959 | 58 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1028 | 0 | 0 | 53 | 975 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1330 | 0 | 0 | 987 | 343 |
| guard_mirror | strike_flank | 2.9 % (2.0–4.1) | 988 | 0 | 0 | 705 | 283 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1420 | 267 | 0 | 636 | 517 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1451 | 0 | 360 | 504 | 587 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1014 | 0 | 0 | 968 | 46 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1027 | 0 | 0 | 110 | 917 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1008 | 0 | 0 | 600 | 408 |
| guard_field | strike_flank | 79.5 % (76.9–81.9) | 205 | 0 | 0 | 92 | 113 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1011 | 229 | 0 | 278 | 504 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1008 | 0 | 234 | 215 | 559 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 0 | 0 | 831 | 171 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 64 | 936 |

### 3v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1252 | 0 | 0 | 1252 | 0 |
| guard_parked_centre | strike_flank | 33.1 % (30.3–36.1) | 673 | 0 | 0 | 673 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1623 | 602 | 0 | 1021 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1879 | 0 | 885 | 994 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 0 | 0 | 1009 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1705 | 0 | 0 | 1705 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1202 | 0 | 0 | 1202 | 0 |
| guard_parked_ring | strike_flank | 75.2 % (72.4–77.8) | 248 | 0 | 0 | 248 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1491 | 579 | 0 | 912 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1643 | 0 | 747 | 896 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1011 | 0 | 0 | 1011 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1759 | 0 | 0 | 1759 | 0 |
| guard_mark_edge | strike_straight | 20.0 % (17.6–22.6) | 870 | 0 | 0 | 870 | 0 |
| guard_mark_edge | strike_flank | 54.1 % (51.0–57.2) | 471 | 0 | 0 | 471 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1206 | 791 | 0 | 411 | 4 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1252 | 0 | 863 | 377 | 12 |
| guard_mark_edge | strike_sacrifice | 44.1 % (41.1–47.2) | 562 | 0 | 0 | 562 | 0 |
| guard_mark_edge | strike_converge | 92.5 % (90.7–94.0) | 116 | 0 | 0 | 116 | 0 |
| guard_mark_inside | strike_straight | 5.9 % (4.6–7.5) | 1040 | 0 | 0 | 1040 | 0 |
| guard_mark_inside | strike_flank | 49.4 % (46.3–52.5) | 523 | 0 | 0 | 523 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1324 | 790 | 0 | 532 | 2 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1437 | 0 | 930 | 492 | 15 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 1004 | 0 |
| guard_mark_inside | strike_converge | 90.5 % (88.5–92.2) | 152 | 0 | 0 | 152 | 0 |
| guard_mirror | strike_straight | 23.5 % (21.0–26.2) | 837 | 0 | 0 | 837 | 0 |
| guard_mirror | strike_flank | 44.4 % (41.3–47.5) | 572 | 0 | 0 | 571 | 1 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1192 | 791 | 0 | 395 | 6 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1248 | 0 | 881 | 354 | 13 |
| guard_mirror | strike_sacrifice | 24.0 % (21.5–26.7) | 761 | 0 | 0 | 761 | 0 |
| guard_mirror | strike_converge | 92.4 % (90.6–93.9) | 92 | 0 | 0 | 89 | 3 |
| guard_field | strike_straight | 31.3 % (28.5–34.2) | 687 | 0 | 0 | 637 | 50 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1021 | 812 | 0 | 102 | 107 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1019 | 0 | 804 | 78 | 137 |
| guard_field | strike_sacrifice | 61.8 % (58.7–64.8) | 382 | 0 | 0 | 367 | 15 |
| guard_field | strike_converge | 69.7 % (66.8–72.5) | 303 | 0 | 0 | 35 | 268 |

### 4v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1065 | 0 | 0 | 1065 | 0 |
| guard_parked_centre | strike_flank | 54.7 % (51.6–57.8) | 453 | 0 | 0 | 453 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1254 | 916 | 0 | 338 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1391 | 0 | 1058 | 333 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 1007 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1677 | 0 | 0 | 1677 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1065 | 0 | 0 | 1065 | 0 |
| guard_parked_ring | strike_flank | 70.2 % (67.3–73.0) | 298 | 0 | 0 | 298 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1254 | 912 | 0 | 342 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1385 | 0 | 1053 | 332 | 0 |
| guard_parked_ring | strike_sacrifice | 0.2 % (0.1–0.7) | 998 | 0 | 0 | 998 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1011 | 0 | 0 | 1011 | 0 |
| guard_mark_edge | strike_straight | 31.6 % (28.8–34.5) | 707 | 0 | 0 | 707 | 0 |
| guard_mark_edge | strike_flank | 53.5 % (50.4–56.6) | 467 | 0 | 0 | 467 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1101 | 758 | 0 | 342 | 1 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1141 | 0 | 816 | 323 | 2 |
| guard_mark_edge | strike_sacrifice | 62.5 % (59.5–65.4) | 376 | 0 | 0 | 375 | 1 |
| guard_mark_edge | strike_converge | 88.1 % (85.9–90.0) | 123 | 0 | 0 | 105 | 18 |
| guard_mark_inside | strike_straight | 17.0 % (14.8–19.5) | 862 | 0 | 0 | 862 | 0 |
| guard_mark_inside | strike_flank | 46.3 % (43.2–49.4) | 538 | 0 | 0 | 538 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1132 | 776 | 0 | 356 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1195 | 0 | 831 | 364 | 0 |
| guard_mark_inside | strike_sacrifice | 2.3 % (1.5–3.4) | 981 | 0 | 0 | 981 | 0 |
| guard_mark_inside | strike_converge | 80.4 % (77.8–82.7) | 200 | 0 | 0 | 196 | 4 |
| guard_mirror | strike_straight | 30.9 % (28.1–33.8) | 711 | 0 | 0 | 711 | 0 |
| guard_mirror | strike_flank | 44.1 % (41.1–47.2) | 562 | 0 | 0 | 560 | 2 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1099 | 766 | 0 | 333 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1140 | 0 | 816 | 321 | 3 |
| guard_mirror | strike_sacrifice | 50.2 % (47.1–53.3) | 506 | 0 | 0 | 506 | 0 |
| guard_mirror | strike_converge | 86.6 % (84.3–88.6) | 138 | 0 | 0 | 98 | 40 |
| guard_field | strike_straight | 64.9 % (61.9–67.8) | 351 | 0 | 0 | 351 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1026 | 978 | 0 | 42 | 6 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1058 | 0 | 1004 | 36 | 18 |
| guard_field | strike_sacrifice | 95.5 % (94.0–96.6) | 45 | 0 | 0 | 45 | 0 |
| guard_field | strike_converge | 93.8 % (92.1–95.1) | 62 | 0 | 0 | 6 | 56 |

### 5v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1010 | 0 | 0 | 1010 | 0 |
| guard_parked_centre | strike_flank | 19.0 % (16.7–21.5) | 810 | 0 | 0 | 810 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1075 | 1075 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1121 | 0 | 1121 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 1007 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1173 | 0 | 0 | 1173 | 0 |
| guard_parked_ring | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1072 | 1072 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1116 | 0 | 1116 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 76.3 % (73.6–78.8) | 237 | 0 | 0 | 237 | 0 |
| guard_parked_ring | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 23.6 % (21.1–26.3) | 765 | 0 | 0 | 765 | 0 |
| guard_mark_edge | strike_flank | 64.2 % (61.2–67.1) | 358 | 0 | 0 | 358 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1022 | 869 | 0 | 148 | 5 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1056 | 0 | 895 | 151 | 10 |
| guard_mark_edge | strike_sacrifice | 55.9 % (52.8–58.9) | 441 | 0 | 0 | 441 | 0 |
| guard_mark_edge | strike_converge | 90.4 % (88.4–92.1) | 96 | 0 | 0 | 64 | 32 |
| guard_mark_inside | strike_straight | 22.3 % (19.8–25.0) | 778 | 0 | 0 | 778 | 0 |
| guard_mark_inside | strike_flank | 53.9 % (50.8–57.0) | 461 | 0 | 0 | 461 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1048 | 897 | 0 | 151 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1085 | 0 | 907 | 178 | 0 |
| guard_mark_inside | strike_sacrifice | 36.6 % (33.7–39.6) | 634 | 0 | 0 | 634 | 0 |
| guard_mark_inside | strike_converge | 86.6 % (84.3–88.6) | 134 | 0 | 0 | 108 | 26 |
| guard_mirror | strike_straight | 19.3 % (17.0–21.9) | 807 | 0 | 0 | 807 | 0 |
| guard_mirror | strike_flank | 61.9 % (58.8–64.9) | 381 | 0 | 0 | 381 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1021 | 874 | 0 | 142 | 5 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1062 | 0 | 898 | 146 | 18 |
| guard_mirror | strike_sacrifice | 42.5 % (39.5–45.6) | 575 | 0 | 0 | 575 | 0 |
| guard_mirror | strike_converge | 92.9 % (91.1–94.3) | 71 | 0 | 0 | 41 | 30 |
| guard_field | strike_straight | 76.4 % (73.7–78.9) | 236 | 0 | 0 | 236 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1037 | 1023 | 0 | 14 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 1049 | 16 | 0 |
| guard_field | strike_sacrifice | 99.8 % (99.3–99.9) | 2 | 0 | 0 | 2 | 0 |
| guard_field | strike_converge | 98.2 % (97.2–98.9) | 18 | 0 | 0 | 4 | 14 |

## Clips (videos/)

- videos/ratio_1v1_guard_parked_centre_v_strike_straight_reach.gif: 1v1 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 1v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v1_guard_parked_centre_v_strike_straight_reach.gif: 2v1 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.04 MB)
- 2v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_3v1_guard_parked_centre_v_strike_straight_reach.gif: 3v1 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 3v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_4v1_guard_parked_centre_v_strike_straight_reach.gif: 4v1 guard_parked_centre v strike_straight, clip game 0, reach at 3.1 s (0.05 MB)
- 4v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_5v1_guard_mark_edge_v_strike_low_reach.gif: 5v1 guard_mark_edge v strike_low, clip game 0, reach at 7.7 s (0.13 MB)
- 5v1 guard_mark_edge v strike_low: no hold among the 4 clip games (3 s)
- videos/ratio_1v2_guard_parked_centre_v_strike_straight_reach.gif: 1v2 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 1v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v2_guard_parked_centre_v_strike_straight_reach.gif: 2v2 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 2v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_3v2_guard_parked_centre_v_strike_straight_reach.gif: 3v2 guard_parked_centre v strike_straight, clip game 0, reach at 3.0 s (0.05 MB)
- 3v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_4v2_guard_parked_centre_v_strike_straight_reach.gif: 4v2 guard_parked_centre v strike_straight, clip game 0, reach at 3.0 s (0.05 MB)
- 4v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_5v2_guard_parked_centre_v_strike_straight_reach.gif: 5v2 guard_parked_centre v strike_straight, clip game 0, reach at 4.0 s (0.06 MB)
- 5v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_1v3_guard_parked_centre_v_strike_straight_reach.gif: 1v3 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 1v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v3_guard_parked_centre_v_strike_straight_reach.gif: 2v3 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 2v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_3v3_guard_parked_centre_v_strike_straight_reach.gif: 3v3 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 3v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_4v3_guard_parked_centre_v_strike_straight_reach.gif: 4v3 guard_parked_centre v strike_straight, clip game 0, reach at 3.0 s (0.05 MB)
- 4v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_5v3_guard_parked_centre_v_strike_straight_reach.gif: 5v3 guard_parked_centre v strike_straight, clip game 0, reach at 5.8 s (0.08 MB)
- 5v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (3 s)

## Figures

- figures/ratio_heatmap.png

