# L2.11.3 Blocking game team-size ratio test (INFO): readings

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); the blocking game (tag off). Observed in the training simulator; nothing here is a flight result. Spec `ste_learning/drafts/RATIO_TEST_SPEC.md`; gate file sha256 `0e14c9c9e54a83744c1bc72c60abb62933458625a1aaf895fe669267aefce4f5`; device cuda; 1000 games per cell.

## Controls (read these first)

| Control | Kind | Status | Detail |
|---|---|---|---|
| ctl_k1_2v1 | cell_count_band | **PASS** | 0 holds in 1000 games, band 0-5 |
| ctl_k1_3v2 | cell_count_band | **PASS** | 818 holds in 1000 games, band 766-870 |
| ctl_reach_fires_1v1 | reach_fires | **PASS** | 1000 reaches in 1000 games |
| ctl_reach_fires_5v3 | reach_fires | **PASS** | 1000 reaches in 1000 games |
| ctl_stand_still_1v1 | stand_still_never_reaches | **PASS** | 0 reaches in 9000 games |
| ctl_stand_still_5v3 | stand_still_never_reaches | **PASS** | 0 reaches in 9000 games |
| ctl_same_seed | same_seed_twice | **PASS** | 72000 games equal |
| tags_one_for_one | global | **PASS** | every played game one for one |
| paired_starts | global | **PASS** | 15 start setting(s), one set of starts each |
| no_tags | global | **PASS** | 0 tags in 1084000 games |
| no_nonfinite_actions | global | **PASS** | 0 non-finite actions |

**Defended** (R68): the best Guard script (maximin: its worst hold over the Strike scripts is the highest) holds at least 50 %, read on the Wilson 95 % lower bound: "defended" when that bound is at least 50 %, "not defended" when the upper bound is below it, else "cannot tell". The point-estimate word is shown beside it. One seed, one start set per size, scripted players only.

**Caveat (whole table):** height results rest on tier 1's unfitted vertical response (guard_field_z, guard_mark_edge_z, guard_mirror_z, strike_high, strike_late_high, strike_late_low, strike_low played; not fitted to flight logs, so every height result here is exploratory); observed in the training simulator.

## Ratio table: every Strike script

On the Wilson 95 % lower bound:

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | none up to the largest played | — |

On the point estimate (INFO):

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | none up to the largest played | — |

## Ratio table: without strike_late_low, strike_late_high (late scripts)

On the Wilson 95 % lower bound:

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | none up to the largest played | — |

On the point estimate (INFO):

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | none up to the largest played | — |

## Ratio table: without strike_high, strike_low, strike_late_low, strike_late_high (tier 1 vertical response not fitted (s2b.toml z_up_info))

On the Wilson 95 % lower bound:

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | none up to the largest played | — |

On the point estimate (INFO):

| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |
|---|---|---|
| 1 | 2 | — |
| 2 | 3 | — |
| 3 | none up to the largest played | — |

## Best Guard script per team size

| Size | best Guard script | hardest Strike script | its hold (95 %) | word | point word | without z_up_info: best, hardest, hold, word | without late scripts: best, hardest, hold, word |
|---|---|---|---|---|---|---|---|
| 1v1 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v1 | guard_field_z | strike_flank | 99.7 % (99.1–99.9) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 3v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 4v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 5v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 1v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v2 | guard_field_z | strike_late_low | 26.1 % (23.5–28.9) | not defended | not defended | guard_field_z, strike_straight, 34.0 % (31.1–37.0), not defended | guard_field_z, strike_low, 26.4 % (23.8–29.2), not defended |
| 3v2 | guard_field_z | strike_late_low | 69.7 % (66.8–72.5) | defended | defended | guard_field_z, strike_straight, 70.4 % (67.5–73.1), defended | guard_field_z, strike_straight, 70.4 % (67.5–73.1), defended |
| 4v2 | guard_field_z | strike_straight | 85.1 % (82.8–87.2) | defended | defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended |
| 5v2 | guard_field_z | strike_straight | 88.9 % (86.8–90.7) | defended | defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended |
| 1v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 3v3 | guard_mirror_z | strike_sacrifice | 4.9 % (3.7–6.4) | not defended | not defended | guard_mirror_z, strike_sacrifice, 4.9 % (3.7–6.4), not defended | guard_mirror_z, strike_sacrifice, 4.9 % (3.7–6.4), not defended |
| 4v3 | guard_mark_edge_z | strike_straight | 13.2 % (11.2–15.4) | not defended | not defended | guard_mark_edge_z, strike_straight, 13.2 % (11.2–15.4), not defended | guard_mark_edge_z, strike_straight, 13.2 % (11.2–15.4), not defended |
| 5v3 | guard_mark_edge_z | strike_straight | 14.5 % (12.5–16.8) | not defended | not defended | guard_mark_edge_z, strike_straight, 14.5 % (12.5–16.8), not defended | guard_mark_edge_z, strike_straight, 14.5 % (12.5–16.8), not defended |

## How the Strike drones got through

Each Strike drone that reached, at its closest 3-D approach to any Guard drone in its game: **clear** = no Guard drone within 1.10 + 0.5 m; **over** / **under** = in plan view inside the filter distance (1.10 m) of that Guard drone and at least 0.05 m above / below it; **around** = every other reach. Counts of reaching drones (share of them).

| Size | reaching drones, all cells | over | under | around | clear | best Guard's cells: over / under / around / clear of reaching |
|---|---|---|---|---|---|---|
| 1v1 | 51448 | 12696 (24.7 %) | 12858 (25.0 %) | 23504 (45.7 %) | 2390 (4.6 %) | 1667 / 1560 / 2773 / 0 of 6000 |
| 2v1 | 32121 | 12383 (38.6 %) | 12161 (37.9 %) | 7577 (23.6 %) | 0 (0.0 %) | 0 / 1 / 4 / 0 of 5 |
| 3v1 | 32386 | 13769 (42.5 %) | 13900 (42.9 %) | 4717 (14.6 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 4v1 | 29400 | 12476 (42.4 %) | 13318 (45.3 %) | 3606 (12.3 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 5v1 | 27072 | 10950 (40.4 %) | 13047 (48.2 %) | 3075 (11.4 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 1v2 | 77181 | 5769 (7.5 %) | 5627 (7.3 %) | 31352 (40.6 %) | 34433 (44.6 %) | 1708 / 1636 / 6726 / 0 of 10070 |
| 2v2 | 67564 | 16370 (24.2 %) | 16461 (24.4 %) | 34569 (51.2 %) | 164 (0.2 %) | 287 / 364 / 3173 / 50 of 3874 |
| 3v2 | 59786 | 17840 (29.8 %) | 17813 (29.8 %) | 24010 (40.2 %) | 123 (0.2 %) | 252 / 275 / 1025 / 1 of 1553 |
| 4v2 | 53591 | 17941 (33.5 %) | 18361 (34.3 %) | 17289 (32.3 %) | 0 (0.0 %) | 72 / 96 / 38 / 0 of 206 |
| 5v2 | 51026 | 18662 (36.6 %) | 18607 (36.5 %) | 13757 (27.0 %) | 0 (0.0 %) | 52 / 61 / 24 / 0 of 137 |
| 1v3 | 89046 | 5380 (6.0 %) | 5244 (5.9 %) | 33503 (37.6 %) | 44919 (50.4 %) | 1707 / 1604 / 8050 / 0 of 11361 |
| 2v3 | 80215 | 11103 (13.8 %) | 11009 (13.7 %) | 43784 (54.6 %) | 14319 (17.9 %) | 2230 / 2253 / 5794 / 0 of 10277 |
| 3v3 | 72858 | 18898 (25.9 %) | 19342 (26.5 %) | 33621 (46.1 %) | 997 (1.4 %) | 378 / 454 / 4934 / 0 of 5766 |
| 4v3 | 65678 | 19514 (29.7 %) | 20147 (30.7 %) | 25832 (39.3 %) | 185 (0.3 %) | 395 / 475 / 3915 / 2 of 4787 |
| 5v3 | 62275 | 20857 (33.5 %) | 20864 (33.5 %) | 20369 (32.7 %) | 185 (0.3 %) | 618 / 656 / 3662 / 25 of 4961 |

## How often the safety filter was busy

Over the finished games of all cells of a size: ticks on which the filter corrected any drone (busy), did not converge within its sweeps, or used its push-apart emergency action; and the games with at least one such tick.

| Size | games | busy ticks (share of game ticks) | games busy | unconverged ticks | games unconverged | emergency ticks | games with emergency |
|---|---|---|---|---|---|---|---|
| 1v1 | 54000 | 8960255 (69.3 %) | 50429 | 0 | 0 | 0 | 0 |
| 2v1 | 54000 | 54214837 (96.0 %) | 52434 | 0 | 0 | 0 | 0 |
| 3v1 | 54000 | 54675723 (97.3 %) | 54000 | 0 | 0 | 0 | 0 |
| 4v1 | 54000 | 62081217 (98.8 %) | 54000 | 0 | 0 | 0 | 0 |
| 5v1 | 54000 | 68471778 (99.0 %) | 54000 | 0 | 0 | 0 | 0 |
| 1v2 | 72000 | 3263607 (42.0 %) | 68955 | 0 | 0 | 0 | 0 |
| 2v2 | 72000 | 30321231 (88.9 %) | 71172 | 0 | 0 | 0 | 0 |
| 3v2 | 72000 | 43641000 (95.5 %) | 72000 | 0 | 0 | 0 | 0 |
| 4v2 | 72000 | 56169742 (97.9 %) | 72000 | 0 | 0 | 0 | 0 |
| 5v2 | 72000 | 60413832 (98.3 %) | 72000 | 32 | 26 | 0 | 0 |
| 1v3 | 72000 | 3242800 (43.2 %) | 69984 | 0 | 0 | 0 | 0 |
| 2v3 | 72000 | 5616119 (64.0 %) | 71887 | 0 | 0 | 0 | 0 |
| 3v3 | 72000 | 24659190 (90.1 %) | 71999 | 0 | 0 | 0 | 0 |
| 4v3 | 72000 | 34723782 (96.4 %) | 72000 | 0 | 0 | 0 | 0 |
| 5v3 | 72000 | 39334181 (97.6 %) | 72000 | 4 | 3 | 0 | 0 |

## T70's tag-off cells (INFO, not a control)

Not compared: no [read] t70_reference.

## Every cell

### 1v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 7 | 9 | 984 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 1 | 1 | 998 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 708 | 0 | 292 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 695 | 305 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 855 | 145 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 951 | 0 | 49 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 6 | 670 | 323 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 49 | 32 | 595 | 324 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 389 | 0 | 181 | 430 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 388 | 160 | 452 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 396 | 157 | 447 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 394 | 0 | 192 | 414 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1000 | 77 | 75 | 848 | 0 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1000 | 74 | 65 | 861 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1000 | 58 | 59 | 883 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1000 | 46 | 62 | 892 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1000 | 68 | 74 | 858 | 0 |
| guard_mirror | strike_flank | 0.9 % (0.5–1.7) | 991 | 35 | 38 | 918 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 74 | 55 | 871 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 52 | 77 | 871 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mirror_z | strike_flank | 77.2 % (74.5–79.7) | 228 | 0 | 0 | 228 | 0 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 2 | 0 | 998 | 0 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 2 | 998 | 0 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 656 | 344 | 0 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 598 | 0 | 402 | 0 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mark_edge_z | strike_flank | 88.7 % (86.6–90.5) | 113 | 0 | 0 | 113 | 0 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 665 | 335 | 0 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 555 | 0 | 445 | 0 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field_z | strike_flank | 88.4 % (86.3–90.2) | 116 | 0 | 0 | 116 | 0 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1 | 999 | 0 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 647 | 353 | 0 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 554 | 0 | 446 | 0 |

### 2v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 12 | 8 | 980 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 20 | 15 | 965 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 825 | 0 | 175 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 825 | 175 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 837 | 163 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 841 | 0 | 159 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 21 | 21 | 958 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 152 | 166 | 682 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 786 | 0 | 214 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 786 | 214 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 796 | 204 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 802 | 0 | 198 | 0 |
| guard_mark_edge | strike_straight | 3.5 % (2.5–4.8) | 965 | 205 | 162 | 598 | 0 |
| guard_mark_edge | strike_flank | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.5 % (0.2–1.2) | 995 | 164 | 122 | 709 | 0 |
| guard_mark_inside | strike_flank | 86.8 % (84.6–88.8) | 132 | 25 | 26 | 81 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 1.0 % (0.5–1.8) | 990 | 294 | 202 | 494 | 0 |
| guard_mirror | strike_flank | 98.7 % (97.8–99.2) | 13 | 2 | 4 | 7 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 233 | 186 | 581 | 0 |
| guard_field | strike_flank | 99.0 % (98.2–99.5) | 10 | 1 | 1 | 8 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_late_low | 99.6 % (99.0–99.8) | 4 | 0 | 2 | 2 | 0 |
| guard_mirror_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_flank | 99.6 % (99.0–99.8) | 4 | 0 | 0 | 4 | 0 |
| guard_mark_edge_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_low | 99.8 % (99.3–99.9) | 2 | 0 | 1 | 1 | 0 |
| guard_mark_edge_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_flank | 99.7 % (99.1–99.9) | 3 | 0 | 0 | 3 | 0 |
| guard_field_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 99.8 % (99.3–99.9) | 2 | 0 | 1 | 1 | 0 |
| guard_field_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 3v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 21 | 17 | 962 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 22 | 30 | 948 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 42 | 30 | 928 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 201 | 191 | 608 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 6.2 % (4.9–7.9) | 938 | 382 | 374 | 182 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 6.4 % (5.0–8.1) | 936 | 221 | 254 | 461 | 0 |
| guard_mark_inside | strike_flank | 46.1 % (43.0–49.2) | 539 | 128 | 184 | 227 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 2.7 % (1.9–3.9) | 973 | 381 | 417 | 175 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 371 | 403 | 226 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 4v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 49 | 33 | 918 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 56 | 53 | 891 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 53 | 56 | 891 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 229 | 198 | 573 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 70.9 % (68.0–73.6) | 291 | 139 | 135 | 17 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 33.0 % (30.2–36.0) | 670 | 670 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 31.3 % (28.5–34.2) | 687 | 687 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 51.1 % (48.0–54.2) | 489 | 137 | 184 | 168 | 0 |
| guard_mark_inside | strike_flank | 97.3 % (96.1–98.1) | 27 | 9 | 6 | 12 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 51.5 % (48.4–54.6) | 485 | 241 | 229 | 15 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 5.7 % (4.4–7.3) | 943 | 943 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 14.6 % (12.5–16.9) | 854 | 854 | 0 | 0 | 0 |
| guard_field | strike_straight | 4.6 % (3.5–6.1) | 954 | 409 | 424 | 121 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 5v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 100 | 92 | 808 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 72 | 96 | 832 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 175 | 189 | 636 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 256 | 213 | 531 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 97.4 % (96.2–98.2) | 26 | 9 | 16 | 1 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 80.1 % (77.5–82.5) | 199 | 199 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 22.1 % (19.6–24.8) | 779 | 0 | 779 | 0 | 0 |
| guard_mark_edge | strike_late_low | 12.8 % (10.9–15.0) | 872 | 0 | 872 | 0 | 0 |
| guard_mark_edge | strike_late_high | 76.3 % (73.6–78.8) | 237 | 237 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 21.3 % (18.9–23.9) | 787 | 340 | 320 | 127 | 0 |
| guard_mark_inside | strike_flank | 99.6 % (99.0–99.8) | 4 | 1 | 2 | 1 | 0 |
| guard_mark_inside | strike_high | 0.1 % (0.0–0.6) | 999 | 980 | 19 | 0 | 0 |
| guard_mark_inside | strike_low | 0.2 % (0.1–0.7) | 998 | 8 | 990 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.3 % (0.1–0.9) | 997 | 21 | 976 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.7 % (0.3–1.4) | 993 | 956 | 37 | 0 | 0 |
| guard_mirror | strike_straight | 82.7 % (80.2–84.9) | 173 | 62 | 105 | 6 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 41.3 % (38.3–44.4) | 587 | 587 | 0 | 0 | 0 |
| guard_mirror | strike_low | 3.1 % (2.2–4.4) | 969 | 0 | 969 | 0 | 0 |
| guard_mirror | strike_late_low | 3.4 % (2.4–4.7) | 966 | 0 | 966 | 0 | 0 |
| guard_mirror | strike_late_high | 45.7 % (42.6–48.8) | 543 | 543 | 0 | 0 | 0 |
| guard_field | strike_straight | 5.7 % (4.4–7.3) | 943 | 404 | 406 | 133 | 0 |
| guard_field | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 1v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1385 | 12 | 10 | 1363 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1121 | 3 | 3 | 1115 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1224 | 657 | 0 | 567 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1227 | 0 | 698 | 529 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1030 | 9 | 8 | 1013 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1565 | 0 | 0 | 1565 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 917 | 326 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1275 | 1027 | 0 | 248 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1241 | 2 | 7 | 755 | 477 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1067 | 16 | 11 | 513 | 527 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1190 | 356 | 0 | 266 | 568 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1225 | 0 | 415 | 227 | 583 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 9 | 8 | 588 | 411 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1323 | 4 | 3 | 519 | 797 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1216 | 0 | 416 | 244 | 556 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 379 | 0 | 270 | 533 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1060 | 9 | 8 | 658 | 385 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1006 | 25 | 17 | 534 | 430 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1052 | 341 | 0 | 105 | 606 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1040 | 0 | 308 | 82 | 650 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 60 | 48 | 655 | 238 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1006 | 0 | 0 | 8 | 998 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1045 | 0 | 312 | 87 | 646 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1051 | 359 | 0 | 105 | 587 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1057 | 13 | 8 | 742 | 294 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1006 | 19 | 23 | 625 | 339 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1046 | 376 | 0 | 151 | 519 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1046 | 0 | 373 | 121 | 552 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 57 | 49 | 757 | 137 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 7 | 1000 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 398 | 123 | 535 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1057 | 397 | 0 | 165 | 495 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1064 | 9 | 6 | 681 | 368 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1004 | 24 | 45 | 507 | 428 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1050 | 344 | 0 | 101 | 605 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 285 | 102 | 655 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 44 | 55 | 662 | 241 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1014 | 4 | 1 | 19 | 990 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1061 | 0 | 320 | 101 | 640 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 351 | 0 | 113 | 586 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1024 | 6 | 10 | 502 | 506 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 26 | 25 | 382 | 567 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1005 | 213 | 0 | 91 | 701 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1008 | 0 | 186 | 76 | 746 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 45 | 41 | 512 | 403 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1008 | 0 | 184 | 84 | 740 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1019 | 230 | 0 | 100 | 689 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1067 | 7 | 2 | 693 | 365 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1009 | 39 | 35 | 509 | 426 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1064 | 0 | 0 | 680 | 384 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1073 | 0 | 0 | 696 | 377 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 4 | 0 | 746 | 251 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 7 | 997 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1067 | 0 | 122 | 607 | 338 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1058 | 89 | 0 | 609 | 360 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1065 | 8 | 3 | 663 | 391 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1005 | 19 | 20 | 532 | 434 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1058 | 0 | 0 | 643 | 415 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1059 | 0 | 0 | 658 | 401 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 0 | 3 | 743 | 254 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1006 | 0 | 0 | 6 | 1000 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1061 | 0 | 124 | 569 | 368 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1059 | 91 | 0 | 587 | 381 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1012 | 4 | 7 | 489 | 512 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1005 | 13 | 13 | 413 | 566 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1015 | 0 | 0 | 476 | 539 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1020 | 0 | 0 | 487 | 533 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 0 | 2 | 588 | 410 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1028 | 0 | 98 | 435 | 495 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1027 | 69 | 0 | 450 | 508 |

### 2v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1192 | 18 | 13 | 1161 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1012 | 89 | 96 | 827 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1203 | 943 | 0 | 260 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 992 | 249 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 8 | 21 | 988 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1368 | 11 | 14 | 1343 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1223 | 0 | 998 | 225 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1215 | 1002 | 0 | 213 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1134 | 13 | 12 | 1109 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1004 | 138 | 142 | 724 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1138 | 798 | 0 | 340 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1192 | 0 | 869 | 323 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 36 | 32 | 935 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1368 | 27 | 30 | 1306 | 5 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1183 | 0 | 883 | 300 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1133 | 834 | 0 | 299 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1057 | 93 | 99 | 865 | 0 |
| guard_mark_edge | strike_flank | 1.2 % (0.7–2.1) | 997 | 195 | 189 | 613 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1066 | 1045 | 0 | 21 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1068 | 0 | 1050 | 18 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1008 | 146 | 143 | 719 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1372 | 327 | 334 | 711 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 1045 | 11 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1064 | 1050 | 0 | 14 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1060 | 153 | 75 | 832 | 0 |
| guard_mark_inside | strike_flank | 0.1 % (0.0–0.6) | 1014 | 114 | 132 | 768 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1092 | 1056 | 0 | 36 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1102 | 0 | 1063 | 39 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 242 | 109 | 658 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1187 | 419 | 356 | 412 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1090 | 0 | 1062 | 28 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1085 | 1057 | 0 | 28 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1057 | 95 | 92 | 870 | 0 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1006 | 146 | 159 | 701 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1041 | 1019 | 0 | 22 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1063 | 0 | 1051 | 12 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1012 | 164 | 155 | 693 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1299 | 281 | 323 | 695 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1059 | 0 | 1046 | 13 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 1039 | 0 | 11 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1006 | 146 | 145 | 715 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1002 | 209 | 180 | 613 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1029 | 1029 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1044 | 0 | 1044 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 214 | 170 | 516 | 103 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1399 | 302 | 251 | 840 | 6 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1036 | 0 | 1036 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 1036 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 28.7 % (26.0–31.6) | 774 | 10 | 5 | 759 | 0 |
| guard_mirror_z | strike_flank | 36.8 % (33.9–39.8) | 638 | 103 | 64 | 471 | 0 |
| guard_mirror_z | strike_high | 26.2 % (23.6–29.0) | 769 | 1 | 0 | 768 | 0 |
| guard_mirror_z | strike_low | 25.4 % (22.8–28.2) | 779 | 0 | 0 | 779 | 0 |
| guard_mirror_z | strike_sacrifice | 33.7 % (30.8–36.7) | 674 | 11 | 10 | 653 | 0 |
| guard_mirror_z | strike_converge | 91.5 % (89.6–93.1) | 106 | 1 | 1 | 104 | 0 |
| guard_mirror_z | strike_late_low | 23.9 % (21.4–26.6) | 810 | 0 | 246 | 564 | 0 |
| guard_mirror_z | strike_late_high | 25.3 % (22.7–28.1) | 788 | 167 | 0 | 621 | 0 |
| guard_mark_edge_z | strike_straight | 18.0 % (15.7–20.5) | 872 | 10 | 3 | 859 | 0 |
| guard_mark_edge_z | strike_flank | 76.1 % (73.4–78.6) | 251 | 14 | 12 | 225 | 0 |
| guard_mark_edge_z | strike_high | 14.9 % (12.8–17.2) | 886 | 2 | 0 | 884 | 0 |
| guard_mark_edge_z | strike_low | 14.1 % (12.1–16.4) | 906 | 0 | 2 | 904 | 0 |
| guard_mark_edge_z | strike_sacrifice | 56.7 % (53.6–59.7) | 439 | 9 | 15 | 415 | 0 |
| guard_mark_edge_z | strike_converge | 91.6 % (89.7–93.2) | 110 | 0 | 1 | 109 | 0 |
| guard_mark_edge_z | strike_late_low | 13.6 % (11.6–15.9) | 908 | 0 | 327 | 581 | 0 |
| guard_mark_edge_z | strike_late_high | 14.4 % (12.4–16.7) | 885 | 261 | 0 | 624 | 0 |
| guard_field_z | strike_straight | 34.0 % (31.1–37.0) | 660 | 1 | 0 | 659 | 0 |
| guard_field_z | strike_flank | 95.4 % (93.9–96.5) | 50 | 8 | 10 | 32 | 0 |
| guard_field_z | strike_high | 28.2 % (25.5–31.1) | 718 | 0 | 0 | 718 | 0 |
| guard_field_z | strike_low | 26.4 % (23.8–29.2) | 736 | 0 | 0 | 736 | 0 |
| guard_field_z | strike_sacrifice | 77.3 % (74.6–79.8) | 227 | 0 | 0 | 184 | 43 |
| guard_field_z | strike_converge | 98.3 % (97.3–98.9) | 17 | 0 | 0 | 10 | 7 |
| guard_field_z | strike_late_low | 26.1 % (23.5–28.9) | 739 | 0 | 354 | 385 | 0 |
| guard_field_z | strike_late_high | 27.4 % (24.7–30.2) | 727 | 278 | 0 | 449 | 0 |

### 3v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1092 | 17 | 14 | 1061 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 191 | 177 | 642 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1162 | 1162 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1193 | 0 | 1193 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 16 | 21 | 970 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1025 | 7 | 2 | 1016 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1209 | 0 | 1209 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1178 | 1178 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1079 | 20 | 14 | 1045 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1009 | 254 | 217 | 538 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1118 | 1118 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1149 | 0 | 1149 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 38 | 35 | 932 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1013 | 6 | 9 | 998 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1186 | 0 | 1186 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1116 | 1116 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1002 | 155 | 149 | 698 | 0 |
| guard_mark_edge | strike_flank | 8.0 % (6.5–9.8) | 920 | 189 | 173 | 558 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1013 | 973 | 0 | 40 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1019 | 0 | 971 | 45 | 3 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 270 | 295 | 435 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1019 | 310 | 284 | 406 | 19 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1021 | 0 | 984 | 35 | 2 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 984 | 0 | 30 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1006 | 177 | 155 | 674 | 0 |
| guard_mark_inside | strike_flank | 0.5 % (0.2–1.2) | 996 | 182 | 182 | 632 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1034 | 1003 | 0 | 31 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1057 | 0 | 1023 | 34 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 189 | 206 | 605 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1000 | 321 | 295 | 374 | 10 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1057 | 0 | 1032 | 25 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1035 | 1016 | 0 | 19 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1006 | 206 | 161 | 639 | 0 |
| guard_mirror | strike_flank | 6.0 % (4.7–7.6) | 940 | 217 | 223 | 500 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1031 | 994 | 0 | 36 | 1 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 996 | 43 | 3 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 234 | 212 | 553 | 2 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1055 | 326 | 268 | 437 | 24 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1034 | 0 | 992 | 40 | 2 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1027 | 994 | 0 | 33 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1005 | 267 | 261 | 477 | 0 |
| guard_field | strike_flank | 0.3 % (0.1–0.9) | 997 | 241 | 199 | 557 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1008 | 1008 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1024 | 0 | 1024 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 324 | 319 | 354 | 3 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1067 | 246 | 195 | 626 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1012 | 0 | 1012 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 34.0 % (31.1–37.0) | 660 | 30 | 29 | 601 | 0 |
| guard_mirror_z | strike_flank | 74.1 % (71.3–76.7) | 259 | 36 | 26 | 197 | 0 |
| guard_mirror_z | strike_high | 37.9 % (34.9–40.9) | 627 | 2 | 0 | 625 | 0 |
| guard_mirror_z | strike_low | 37.3 % (34.4–40.3) | 630 | 0 | 2 | 628 | 0 |
| guard_mirror_z | strike_sacrifice | 59.4 % (56.3–62.4) | 406 | 11 | 10 | 384 | 1 |
| guard_mirror_z | strike_converge | 87.4 % (85.2–89.3) | 127 | 1 | 1 | 94 | 31 |
| guard_mirror_z | strike_late_low | 37.3 % (34.4–40.3) | 633 | 0 | 262 | 371 | 0 |
| guard_mirror_z | strike_late_high | 37.1 % (34.2–40.1) | 635 | 230 | 0 | 405 | 0 |
| guard_mark_edge_z | strike_straight | 28.4 % (25.7–31.3) | 720 | 32 | 30 | 658 | 0 |
| guard_mark_edge_z | strike_flank | 67.8 % (64.8–70.6) | 322 | 21 | 18 | 283 | 0 |
| guard_mark_edge_z | strike_high | 29.7 % (26.9–32.6) | 706 | 0 | 0 | 706 | 0 |
| guard_mark_edge_z | strike_low | 29.3 % (26.6–32.2) | 711 | 0 | 1 | 710 | 0 |
| guard_mark_edge_z | strike_sacrifice | 73.7 % (70.9–76.3) | 264 | 16 | 12 | 235 | 1 |
| guard_mark_edge_z | strike_converge | 88.3 % (86.2–90.1) | 117 | 1 | 0 | 96 | 20 |
| guard_mark_edge_z | strike_late_low | 29.2 % (26.5–32.1) | 712 | 0 | 310 | 402 | 0 |
| guard_mark_edge_z | strike_late_high | 30.0 % (27.2–32.9) | 704 | 252 | 0 | 452 | 0 |
| guard_field_z | strike_straight | 70.4 % (67.5–73.1) | 307 | 21 | 20 | 266 | 0 |
| guard_field_z | strike_flank | 95.7 % (94.3–96.8) | 49 | 19 | 18 | 12 | 0 |
| guard_field_z | strike_high | 72.7 % (69.9–75.4) | 273 | 0 | 0 | 273 | 0 |
| guard_field_z | strike_low | 71.2 % (68.3–73.9) | 288 | 0 | 0 | 288 | 0 |
| guard_field_z | strike_sacrifice | 94.7 % (93.1–95.9) | 53 | 2 | 1 | 49 | 1 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 69.7 % (66.8–72.5) | 303 | 0 | 236 | 67 | 0 |
| guard_field_z | strike_late_high | 72.0 % (69.1–74.7) | 280 | 210 | 0 | 70 | 0 |

### 4v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1026 | 28 | 27 | 971 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 211 | 205 | 594 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1085 | 1085 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1161 | 0 | 1161 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 59 | 47 | 896 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1142 | 56 | 62 | 1024 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1170 | 0 | 1170 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1096 | 1096 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1022 | 40 | 32 | 950 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1012 | 258 | 256 | 498 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1072 | 1072 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1143 | 0 | 1143 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 81 | 91 | 828 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1174 | 72 | 66 | 1036 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1164 | 0 | 1164 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1101 | 1101 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 1.5 % (0.9–2.5) | 985 | 218 | 244 | 523 | 0 |
| guard_mark_edge | strike_flank | 59.9 % (56.8–62.9) | 401 | 100 | 116 | 185 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1020 | 1020 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1025 | 0 | 1025 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 28.4 % (25.7–31.3) | 716 | 222 | 214 | 280 | 0 |
| guard_mark_edge | strike_converge | 69.5 % (66.6–72.3) | 334 | 147 | 123 | 64 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1028 | 0 | 1028 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1013 | 1013 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.8 % (0.4–1.6) | 998 | 271 | 251 | 476 | 0 |
| guard_mark_inside | strike_flank | 27.9 % (25.2–30.8) | 724 | 202 | 270 | 252 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1023 | 1023 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1041 | 0 | 1041 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 9.2 % (7.6–11.2) | 908 | 309 | 302 | 297 | 0 |
| guard_mark_inside | strike_converge | 86.9 % (84.7–88.9) | 132 | 49 | 59 | 24 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1049 | 0 | 1049 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1020 | 1020 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.2 % (0.1–0.7) | 1000 | 245 | 266 | 489 | 0 |
| guard_mirror | strike_flank | 52.7 % (49.6–55.8) | 473 | 92 | 80 | 301 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1012 | 1012 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1014 | 0 | 1014 | 0 | 0 |
| guard_mirror | strike_sacrifice | 8.1 % (6.6–10.0) | 919 | 269 | 231 | 419 | 0 |
| guard_mirror | strike_converge | 18.7 % (16.4–21.2) | 926 | 378 | 331 | 217 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1022 | 0 | 1022 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1008 | 297 | 336 | 375 | 0 |
| guard_field | strike_flank | 96.3 % (94.9–97.3) | 37 | 19 | 12 | 6 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1025 | 1025 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1048 | 0 | 1048 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 341 | 313 | 346 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1141 | 330 | 300 | 511 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1047 | 0 | 1047 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1024 | 1024 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 32.5 % (29.7–35.5) | 675 | 46 | 39 | 590 | 0 |
| guard_mirror_z | strike_flank | 72.1 % (69.2–74.8) | 279 | 1 | 4 | 274 | 0 |
| guard_mirror_z | strike_high | 34.3 % (31.4–37.3) | 657 | 6 | 0 | 651 | 0 |
| guard_mirror_z | strike_low | 33.6 % (30.7–36.6) | 664 | 1 | 3 | 660 | 0 |
| guard_mirror_z | strike_sacrifice | 55.0 % (51.9–58.1) | 450 | 18 | 17 | 415 | 0 |
| guard_mirror_z | strike_converge | 98.5 % (97.5–99.1) | 16 | 1 | 0 | 15 | 0 |
| guard_mirror_z | strike_late_low | 30.9 % (28.1–33.8) | 691 | 0 | 494 | 197 | 0 |
| guard_mirror_z | strike_late_high | 31.3 % (28.5–34.2) | 687 | 490 | 0 | 197 | 0 |
| guard_mark_edge_z | strike_straight | 32.5 % (29.7–35.5) | 675 | 27 | 42 | 606 | 0 |
| guard_mark_edge_z | strike_flank | 72.8 % (70.0–75.5) | 272 | 14 | 7 | 251 | 0 |
| guard_mark_edge_z | strike_high | 40.4 % (37.4–43.5) | 596 | 2 | 1 | 593 | 0 |
| guard_mark_edge_z | strike_low | 39.9 % (36.9–43.0) | 601 | 0 | 5 | 596 | 0 |
| guard_mark_edge_z | strike_sacrifice | 63.4 % (60.4–66.3) | 366 | 26 | 21 | 319 | 0 |
| guard_mark_edge_z | strike_converge | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_mark_edge_z | strike_late_low | 36.3 % (33.4–39.3) | 637 | 1 | 486 | 150 | 0 |
| guard_mark_edge_z | strike_late_high | 38.2 % (35.2–41.3) | 618 | 444 | 0 | 174 | 0 |
| guard_field_z | strike_straight | 85.1 % (82.8–87.2) | 154 | 49 | 72 | 33 | 0 |
| guard_field_z | strike_flank | 95.5 % (94.0–96.6) | 49 | 22 | 24 | 3 | 0 |
| guard_field_z | strike_high | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_field_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_high | 99.8 % (99.3–99.9) | 2 | 1 | 0 | 1 | 0 |

### 5v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1020 | 96 | 87 | 837 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1008 | 232 | 219 | 557 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1077 | 0 | 1077 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 119 | 121 | 765 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1043 | 127 | 131 | 785 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1081 | 0 | 1081 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1045 | 1045 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1014 | 243 | 242 | 529 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1001 | 300 | 280 | 421 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1044 | 1044 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1055 | 0 | 1055 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 348 | 216 | 437 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1033 | 286 | 272 | 475 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1066 | 0 | 1066 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1033 | 1033 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 1.8 % (1.1–2.8) | 985 | 262 | 253 | 470 | 0 |
| guard_mark_edge | strike_flank | 81.2 % (78.7–83.5) | 188 | 50 | 49 | 89 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1011 | 1011 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 1016 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 37.3 % (34.4–40.3) | 627 | 199 | 207 | 221 | 0 |
| guard_mark_edge | strike_converge | 77.0 % (74.3–79.5) | 243 | 103 | 92 | 48 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1020 | 0 | 1020 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1012 | 1012 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 1.3 % (0.8–2.2) | 993 | 272 | 270 | 451 | 0 |
| guard_mark_inside | strike_flank | 35.0 % (32.1–38.0) | 650 | 223 | 252 | 175 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1018 | 1018 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1034 | 0 | 1034 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 7.6 % (6.1–9.4) | 924 | 303 | 293 | 328 | 0 |
| guard_mark_inside | strike_converge | 79.5 % (76.9–81.9) | 206 | 72 | 74 | 60 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1029 | 0 | 1029 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1017 | 1017 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.4 % (0.2–1.0) | 996 | 262 | 271 | 463 | 0 |
| guard_mirror | strike_flank | 67.0 % (64.0–69.8) | 330 | 76 | 70 | 184 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1010 | 1010 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 1016 | 0 | 0 |
| guard_mirror | strike_sacrifice | 10.8 % (9.0–12.9) | 892 | 230 | 235 | 427 | 0 |
| guard_mirror | strike_converge | 28.1 % (25.4–31.0) | 777 | 343 | 296 | 138 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1018 | 0 | 1018 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1013 | 376 | 397 | 240 | 0 |
| guard_field | strike_flank | 99.3 % (98.6–99.7) | 7 | 2 | 4 | 1 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1019 | 1019 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_sacrifice | 3.4 % (2.4–4.7) | 966 | 399 | 382 | 185 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1086 | 441 | 368 | 277 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 1014 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 42.1 % (39.1–45.2) | 579 | 44 | 35 | 500 | 0 |
| guard_mirror_z | strike_flank | 77.5 % (74.8–80.0) | 225 | 22 | 22 | 181 | 0 |
| guard_mirror_z | strike_high | 39.7 % (36.7–42.8) | 603 | 7 | 0 | 596 | 0 |
| guard_mirror_z | strike_low | 39.2 % (36.2–42.3) | 608 | 0 | 8 | 600 | 0 |
| guard_mirror_z | strike_sacrifice | 61.7 % (58.6–64.7) | 383 | 22 | 21 | 340 | 0 |
| guard_mirror_z | strike_converge | 97.1 % (95.9–98.0) | 29 | 0 | 0 | 29 | 0 |
| guard_mirror_z | strike_late_low | 34.7 % (31.8–37.7) | 653 | 1 | 406 | 246 | 0 |
| guard_mirror_z | strike_late_high | 35.4 % (32.5–38.4) | 646 | 388 | 0 | 258 | 0 |
| guard_mark_edge_z | strike_straight | 43.7 % (40.7–46.8) | 563 | 44 | 45 | 474 | 0 |
| guard_mark_edge_z | strike_flank | 88.2 % (86.1–90.1) | 118 | 9 | 2 | 107 | 0 |
| guard_mark_edge_z | strike_high | 42.5 % (39.5–45.6) | 575 | 4 | 1 | 570 | 0 |
| guard_mark_edge_z | strike_low | 41.5 % (38.5–44.6) | 585 | 0 | 8 | 577 | 0 |
| guard_mark_edge_z | strike_sacrifice | 70.9 % (68.0–73.6) | 291 | 25 | 26 | 240 | 0 |
| guard_mark_edge_z | strike_converge | 97.4 % (96.2–98.2) | 26 | 0 | 0 | 26 | 0 |
| guard_mark_edge_z | strike_late_low | 37.5 % (34.6–40.5) | 625 | 0 | 417 | 208 | 0 |
| guard_mark_edge_z | strike_late_high | 39.3 % (36.3–42.4) | 607 | 389 | 0 | 218 | 0 |
| guard_field_z | strike_straight | 88.9 % (86.8–90.7) | 117 | 44 | 50 | 23 | 0 |
| guard_field_z | strike_flank | 98.1 % (97.1–98.8) | 20 | 8 | 11 | 1 | 0 |
| guard_field_z | strike_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_high | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |

### 1v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1541 | 9 | 16 | 1516 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1167 | 5 | 5 | 1157 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1380 | 640 | 0 | 740 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1344 | 0 | 662 | 682 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1029 | 7 | 6 | 1016 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 2118 | 0 | 0 | 2118 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1374 | 0 | 915 | 459 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1408 | 1046 | 0 | 362 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1452 | 7 | 4 | 920 | 521 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1193 | 2 | 1 | 533 | 657 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1312 | 373 | 0 | 276 | 663 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1347 | 0 | 431 | 254 | 662 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1029 | 5 | 10 | 484 | 530 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1657 | 1 | 0 | 700 | 956 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1359 | 0 | 440 | 254 | 665 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1317 | 385 | 0 | 277 | 655 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1360 | 8 | 17 | 812 | 523 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1087 | 8 | 8 | 392 | 679 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1241 | 299 | 0 | 172 | 770 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 298 | 121 | 822 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 37 | 41 | 556 | 369 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1112 | 0 | 0 | 0 | 1112 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 288 | 139 | 816 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1261 | 332 | 0 | 158 | 771 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1374 | 15 | 9 | 952 | 398 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1073 | 14 | 10 | 517 | 532 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1286 | 395 | 0 | 217 | 674 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1239 | 0 | 363 | 169 | 707 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 27 | 49 | 680 | 245 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1260 | 0 | 0 | 0 | 1260 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1257 | 0 | 381 | 166 | 710 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1267 | 409 | 0 | 210 | 648 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1343 | 10 | 13 | 777 | 543 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1094 | 9 | 6 | 364 | 715 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1246 | 309 | 0 | 162 | 775 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1261 | 0 | 282 | 142 | 837 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 28 | 45 | 567 | 363 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1127 | 2 | 3 | 9 | 1113 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1246 | 0 | 274 | 135 | 837 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1252 | 321 | 0 | 173 | 758 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1332 | 3 | 10 | 519 | 800 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1121 | 6 | 4 | 162 | 949 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1251 | 184 | 0 | 126 | 941 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1229 | 0 | 141 | 106 | 982 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 21 | 34 | 351 | 601 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1085 | 0 | 0 | 17 | 1068 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1245 | 0 | 138 | 124 | 983 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1256 | 192 | 0 | 125 | 939 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1348 | 11 | 5 | 814 | 518 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1082 | 5 | 3 | 361 | 713 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1280 | 0 | 0 | 754 | 526 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1235 | 0 | 0 | 763 | 472 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 634 | 370 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1079 | 0 | 0 | 0 | 1079 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1280 | 0 | 107 | 747 | 426 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1239 | 80 | 0 | 730 | 429 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1363 | 9 | 5 | 832 | 517 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1062 | 8 | 12 | 379 | 663 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1247 | 0 | 0 | 751 | 496 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1236 | 0 | 0 | 779 | 457 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 624 | 376 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1102 | 0 | 0 | 0 | 1102 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1265 | 0 | 110 | 743 | 412 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1279 | 76 | 0 | 734 | 469 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1346 | 3 | 3 | 535 | 805 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1125 | 4 | 6 | 145 | 970 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1247 | 0 | 0 | 486 | 761 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1226 | 0 | 0 | 476 | 750 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 0 | 0 | 389 | 617 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1091 | 0 | 0 | 14 | 1077 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1242 | 0 | 89 | 480 | 673 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1232 | 75 | 0 | 465 | 692 |

### 2v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1358 | 19 | 11 | 1328 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1009 | 45 | 37 | 927 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1335 | 1047 | 0 | 288 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1340 | 0 | 1058 | 282 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1031 | 17 | 13 | 1001 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1462 | 1 | 3 | 1458 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1395 | 0 | 1131 | 264 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1347 | 1101 | 0 | 246 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1258 | 13 | 14 | 1231 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1008 | 102 | 89 | 817 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1246 | 835 | 0 | 411 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1290 | 0 | 909 | 381 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 37 | 22 | 945 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1270 | 0 | 1 | 1244 | 25 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1292 | 0 | 949 | 342 | 1 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1278 | 916 | 0 | 362 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1172 | 22 | 21 | 1052 | 77 |
| guard_mark_edge | strike_flank | 0.3 % (0.1–0.9) | 1010 | 53 | 66 | 772 | 119 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1145 | 651 | 0 | 258 | 236 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 638 | 194 | 313 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 109 | 103 | 767 | 38 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1024 | 6 | 9 | 66 | 943 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 659 | 215 | 291 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1158 | 694 | 0 | 247 | 217 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1189 | 41 | 39 | 1096 | 13 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1017 | 72 | 75 | 848 | 22 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1155 | 799 | 0 | 237 | 119 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1147 | 0 | 768 | 231 | 148 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1018 | 124 | 90 | 803 | 1 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1039 | 11 | 12 | 59 | 957 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 809 | 215 | 141 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1188 | 856 | 0 | 233 | 99 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1166 | 23 | 20 | 1048 | 75 |
| guard_mirror | strike_flank | 0.4 % (0.2–1.0) | 1011 | 97 | 95 | 762 | 57 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1134 | 621 | 0 | 280 | 233 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1128 | 0 | 598 | 227 | 303 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1012 | 83 | 87 | 810 | 32 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1048 | 17 | 15 | 130 | 886 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1129 | 0 | 606 | 231 | 292 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1166 | 667 | 0 | 276 | 223 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1009 | 9 | 11 | 749 | 240 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1001 | 153 | 151 | 597 | 100 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1009 | 371 | 0 | 187 | 451 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1011 | 0 | 337 | 137 | 537 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 184 | 184 | 519 | 117 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1010 | 0 | 343 | 145 | 522 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1010 | 379 | 0 | 191 | 440 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1187 | 17 | 11 | 1083 | 76 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1013 | 87 | 95 | 778 | 53 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1122 | 1 | 0 | 1044 | 77 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1137 | 0 | 0 | 1064 | 73 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1013 | 54 | 49 | 883 | 27 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1018 | 0 | 0 | 109 | 909 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1153 | 0 | 198 | 900 | 55 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1151 | 148 | 0 | 936 | 67 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1166 | 9 | 11 | 1073 | 73 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1018 | 74 | 70 | 760 | 114 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1128 | 0 | 1 | 1042 | 85 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1127 | 0 | 0 | 1054 | 73 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 54 | 62 | 845 | 49 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1021 | 0 | 0 | 80 | 941 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1130 | 0 | 180 | 882 | 68 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1139 | 150 | 0 | 919 | 70 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1016 | 6 | 4 | 765 | 241 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1055 | 68 | 77 | 811 | 99 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1021 | 0 | 0 | 771 | 250 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 0 | 780 | 236 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 62 | 58 | 765 | 117 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1021 | 0 | 220 | 595 | 206 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1026 | 198 | 0 | 604 | 224 |

### 3v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1180 | 18 | 21 | 1141 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1009 | 179 | 164 | 666 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1258 | 1258 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1304 | 0 | 1304 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 15 | 16 | 985 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1510 | 39 | 28 | 1443 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1370 | 0 | 1370 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1299 | 1299 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1149 | 17 | 19 | 1113 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1021 | 256 | 274 | 491 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1223 | 1223 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1264 | 0 | 1264 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 28 | 24 | 957 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1533 | 37 | 51 | 1445 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1277 | 0 | 1277 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1224 | 1224 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1043 | 114 | 118 | 811 | 0 |
| guard_mark_edge | strike_flank | 0.1 % (0.0–0.6) | 1014 | 187 | 175 | 652 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1090 | 1085 | 0 | 5 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1111 | 0 | 1106 | 5 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 155 | 154 | 695 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1639 | 423 | 434 | 782 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1111 | 0 | 1107 | 4 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1099 | 1099 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1070 | 125 | 125 | 820 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1022 | 129 | 126 | 767 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1100 | 1098 | 0 | 2 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 1142 | 3 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 138 | 170 | 696 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1244 | 432 | 509 | 303 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1152 | 0 | 1151 | 1 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1145 | 1144 | 0 | 1 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1045 | 121 | 133 | 791 | 0 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1017 | 161 | 157 | 699 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1085 | 1082 | 0 | 3 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1112 | 0 | 1107 | 5 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 161 | 142 | 699 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1442 | 379 | 336 | 727 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1107 | 0 | 1104 | 3 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1103 | 1103 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1012 | 152 | 147 | 697 | 16 |
| guard_field | strike_flank | 0.3 % (0.1–0.9) | 999 | 237 | 240 | 522 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1012 | 830 | 0 | 100 | 82 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 830 | 89 | 112 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 275 | 227 | 500 | 3 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1463 | 244 | 211 | 741 | 267 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1038 | 0 | 836 | 97 | 105 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1009 | 835 | 0 | 94 | 80 |
| guard_mirror_z | strike_straight | 13.1 % (11.1–15.3) | 915 | 37 | 45 | 833 | 0 |
| guard_mirror_z | strike_flank | 46.6 % (43.5–49.7) | 545 | 50 | 57 | 438 | 0 |
| guard_mirror_z | strike_high | 22.0 % (19.5–24.7) | 820 | 2 | 0 | 818 | 0 |
| guard_mirror_z | strike_low | 22.2 % (19.7–24.9) | 808 | 0 | 2 | 806 | 0 |
| guard_mirror_z | strike_sacrifice | 4.9 % (3.7–6.4) | 954 | 59 | 58 | 837 | 0 |
| guard_mirror_z | strike_converge | 93.0 % (91.2–94.4) | 80 | 0 | 1 | 79 | 0 |
| guard_mirror_z | strike_late_low | 21.1 % (18.7–23.7) | 828 | 0 | 291 | 537 | 0 |
| guard_mirror_z | strike_late_high | 23.4 % (20.9–26.1) | 816 | 230 | 0 | 586 | 0 |
| guard_mark_edge_z | strike_straight | 7.6 % (6.1–9.4) | 967 | 43 | 39 | 885 | 0 |
| guard_mark_edge_z | strike_flank | 57.3 % (54.2–60.3) | 442 | 23 | 17 | 402 | 0 |
| guard_mark_edge_z | strike_high | 17.8 % (15.6–20.3) | 859 | 1 | 0 | 858 | 0 |
| guard_mark_edge_z | strike_low | 17.7 % (15.5–20.2) | 867 | 0 | 0 | 867 | 0 |
| guard_mark_edge_z | strike_sacrifice | 2.9 % (2.0–4.1) | 973 | 139 | 114 | 720 | 0 |
| guard_mark_edge_z | strike_converge | 93.7 % (92.0–95.0) | 96 | 1 | 0 | 95 | 0 |
| guard_mark_edge_z | strike_late_low | 15.8 % (13.7–18.2) | 888 | 0 | 351 | 537 | 0 |
| guard_mark_edge_z | strike_late_high | 18.3 % (16.0–20.8) | 862 | 267 | 0 | 595 | 0 |
| guard_field_z | strike_straight | 16.1 % (14.0–18.5) | 846 | 6 | 12 | 813 | 15 |
| guard_field_z | strike_flank | 63.2 % (60.2–66.1) | 405 | 90 | 76 | 239 | 0 |
| guard_field_z | strike_high | 13.6 % (11.6–15.9) | 864 | 2 | 0 | 843 | 19 |
| guard_field_z | strike_low | 13.5 % (11.5–15.8) | 866 | 0 | 1 | 850 | 15 |
| guard_field_z | strike_sacrifice | 0.4 % (0.2–1.0) | 1003 | 102 | 84 | 814 | 3 |
| guard_field_z | strike_converge | 69.6 % (66.7–72.4) | 304 | 0 | 0 | 38 | 266 |
| guard_field_z | strike_late_low | 13.4 % (11.4–15.7) | 867 | 0 | 595 | 266 | 6 |
| guard_field_z | strike_late_high | 13.9 % (11.9–16.2) | 862 | 544 | 0 | 310 | 8 |

### 4v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1051 | 31 | 35 | 985 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 191 | 184 | 635 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1151 | 1151 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1219 | 0 | 1219 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 52 | 51 | 903 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1060 | 69 | 58 | 933 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1270 | 0 | 1270 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 1182 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1054 | 33 | 31 | 990 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1016 | 279 | 317 | 420 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1146 | 1146 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1242 | 0 | 1242 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 110 | 107 | 786 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1025 | 68 | 55 | 902 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1235 | 0 | 1235 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1168 | 1168 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1028 | 167 | 172 | 689 | 0 |
| guard_mark_edge | strike_flank | 2.0 % (1.3–3.1) | 982 | 212 | 182 | 588 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1056 | 1055 | 0 | 1 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1081 | 0 | 1078 | 3 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 255 | 268 | 480 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1033 | 341 | 329 | 358 | 5 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1075 | 0 | 1073 | 2 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1058 | 1058 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1021 | 198 | 185 | 638 | 0 |
| guard_mark_inside | strike_flank | 0.3 % (0.1–0.9) | 999 | 198 | 199 | 602 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1074 | 1073 | 0 | 1 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1106 | 0 | 1105 | 1 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 214 | 268 | 521 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1025 | 293 | 412 | 317 | 3 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1126 | 0 | 1126 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1085 | 1085 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1024 | 179 | 181 | 664 | 0 |
| guard_mirror | strike_flank | 0.2 % (0.1–0.7) | 999 | 226 | 176 | 597 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1057 | 1056 | 0 | 1 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 1058 | 7 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 243 | 233 | 529 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1120 | 295 | 301 | 504 | 20 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1072 | 0 | 1069 | 3 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1054 | 1054 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1010 | 300 | 319 | 391 | 0 |
| guard_field | strike_flank | 3.7 % (2.7–5.1) | 964 | 236 | 216 | 512 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1021 | 970 | 0 | 49 | 2 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1047 | 0 | 989 | 44 | 14 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 289 | 296 | 418 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1223 | 263 | 242 | 663 | 55 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1053 | 0 | 996 | 48 | 9 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 994 | 0 | 40 | 2 |
| guard_mirror_z | strike_straight | 18.0 % (15.7–20.5) | 838 | 64 | 57 | 717 | 0 |
| guard_mirror_z | strike_flank | 43.6 % (40.6–46.7) | 566 | 68 | 68 | 430 | 0 |
| guard_mirror_z | strike_high | 28.6 % (25.9–31.5) | 728 | 1 | 1 | 726 | 0 |
| guard_mirror_z | strike_low | 27.7 % (25.0–30.6) | 739 | 1 | 1 | 737 | 0 |
| guard_mirror_z | strike_sacrifice | 6.7 % (5.3–8.4) | 938 | 171 | 136 | 631 | 0 |
| guard_mirror_z | strike_converge | 87.8 % (85.6–89.7) | 126 | 0 | 0 | 108 | 18 |
| guard_mirror_z | strike_late_low | 28.7 % (26.0–31.6) | 736 | 1 | 338 | 397 | 0 |
| guard_mirror_z | strike_late_high | 29.8 % (27.0–32.7) | 721 | 256 | 0 | 465 | 0 |
| guard_mark_edge_z | strike_straight | 13.2 % (11.2–15.4) | 888 | 65 | 62 | 761 | 0 |
| guard_mark_edge_z | strike_flank | 54.9 % (51.8–58.0) | 451 | 27 | 25 | 399 | 0 |
| guard_mark_edge_z | strike_high | 29.9 % (27.1–32.8) | 710 | 1 | 0 | 709 | 0 |
| guard_mark_edge_z | strike_low | 29.7 % (26.9–32.6) | 720 | 0 | 0 | 720 | 0 |
| guard_mark_edge_z | strike_sacrifice | 54.9 % (51.8–58.0) | 454 | 37 | 45 | 372 | 0 |
| guard_mark_edge_z | strike_converge | 89.1 % (87.0–90.9) | 114 | 3 | 3 | 106 | 2 |
| guard_mark_edge_z | strike_late_low | 28.7 % (26.0–31.6) | 731 | 0 | 340 | 391 | 0 |
| guard_mark_edge_z | strike_late_high | 30.3 % (27.5–33.2) | 719 | 262 | 0 | 457 | 0 |
| guard_field_z | strike_straight | 39.4 % (36.4–42.5) | 623 | 31 | 29 | 563 | 0 |
| guard_field_z | strike_flank | 80.9 % (78.3–83.2) | 211 | 59 | 59 | 93 | 0 |
| guard_field_z | strike_high | 43.7 % (40.7–46.8) | 563 | 3 | 0 | 560 | 0 |
| guard_field_z | strike_low | 43.7 % (40.7–46.8) | 563 | 0 | 11 | 552 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 247 | 220 | 550 | 0 |
| guard_field_z | strike_converge | 94.0 % (92.4–95.3) | 60 | 0 | 0 | 5 | 55 |
| guard_field_z | strike_late_low | 43.6 % (40.6–46.7) | 565 | 0 | 475 | 90 | 0 |
| guard_field_z | strike_late_high | 44.9 % (41.8–48.0) | 551 | 483 | 0 | 68 | 0 |

### 5v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1012 | 100 | 93 | 819 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1005 | 192 | 182 | 631 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1069 | 1069 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1114 | 0 | 1114 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 104 | 98 | 807 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1087 | 167 | 161 | 759 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1121 | 0 | 1121 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1070 | 1070 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1010 | 239 | 248 | 523 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1011 | 336 | 343 | 332 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1056 | 1056 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1097 | 0 | 1097 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 295 | 202 | 507 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1044 | 300 | 268 | 476 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1117 | 0 | 1117 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1006 | 206 | 232 | 568 | 0 |
| guard_mark_edge | strike_flank | 11.2 % (9.4–13.3) | 888 | 264 | 233 | 391 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1015 | 996 | 0 | 18 | 1 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 1019 | 21 | 2 |
| guard_mark_edge | strike_sacrifice | 4.8 % (3.6–6.3) | 954 | 312 | 306 | 336 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1002 | 362 | 309 | 302 | 29 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1041 | 0 | 1021 | 19 | 1 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1019 | 1003 | 0 | 16 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1008 | 235 | 222 | 551 | 0 |
| guard_mark_inside | strike_flank | 2.5 % (1.7–3.7) | 976 | 326 | 340 | 310 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1045 | 1044 | 0 | 1 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 1062 | 3 | 0 |
| guard_mark_inside | strike_sacrifice | 2.4 % (1.6–3.5) | 980 | 309 | 327 | 344 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1002 | 435 | 342 | 203 | 22 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1076 | 0 | 1075 | 1 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 1050 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1006 | 185 | 197 | 624 | 0 |
| guard_mirror | strike_flank | 8.7 % (7.1–10.6) | 913 | 285 | 241 | 387 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1016 | 991 | 0 | 23 | 2 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1043 | 0 | 1013 | 26 | 4 |
| guard_mirror | strike_sacrifice | 0.3 % (0.1–0.9) | 997 | 259 | 221 | 517 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1066 | 354 | 328 | 353 | 31 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1050 | 0 | 1015 | 30 | 5 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1025 | 996 | 0 | 27 | 2 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1011 | 348 | 382 | 281 | 0 |
| guard_field | strike_flank | 14.1 % (12.1–16.4) | 859 | 213 | 198 | 448 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1029 | 1019 | 0 | 10 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1058 | 0 | 1047 | 11 | 0 |
| guard_field | strike_sacrifice | 0.2 % (0.1–0.7) | 1000 | 347 | 353 | 300 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1056 | 296 | 247 | 498 | 15 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1051 | 0 | 1040 | 11 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1030 | 1020 | 0 | 10 | 0 |
| guard_mirror_z | strike_straight | 12.9 % (11.0–15.1) | 873 | 56 | 71 | 746 | 0 |
| guard_mirror_z | strike_flank | 57.8 % (54.7–60.8) | 422 | 64 | 69 | 289 | 0 |
| guard_mirror_z | strike_high | 17.5 % (15.3–20.0) | 827 | 7 | 1 | 819 | 0 |
| guard_mirror_z | strike_low | 16.3 % (14.1–18.7) | 837 | 0 | 7 | 830 | 0 |
| guard_mirror_z | strike_sacrifice | 19.6 % (17.3–22.2) | 804 | 116 | 104 | 584 | 0 |
| guard_mirror_z | strike_converge | 93.0 % (91.2–94.4) | 70 | 0 | 0 | 38 | 32 |
| guard_mirror_z | strike_late_low | 15.1 % (13.0–17.5) | 849 | 0 | 506 | 343 | 0 |
| guard_mirror_z | strike_late_high | 16.1 % (14.0–18.5) | 839 | 474 | 0 | 365 | 0 |
| guard_mark_edge_z | strike_straight | 14.5 % (12.5–16.8) | 857 | 70 | 68 | 719 | 0 |
| guard_mark_edge_z | strike_flank | 67.3 % (64.3–70.1) | 327 | 36 | 34 | 257 | 0 |
| guard_mark_edge_z | strike_high | 21.2 % (18.8–23.8) | 789 | 4 | 1 | 784 | 0 |
| guard_mark_edge_z | strike_low | 22.1 % (19.6–24.8) | 780 | 1 | 9 | 770 | 0 |
| guard_mark_edge_z | strike_sacrifice | 47.1 % (44.0–50.2) | 529 | 68 | 53 | 408 | 0 |
| guard_mark_edge_z | strike_converge | 91.3 % (89.4–92.9) | 87 | 2 | 1 | 59 | 25 |
| guard_mark_edge_z | strike_late_low | 20.6 % (18.2–23.2) | 795 | 0 | 490 | 305 | 0 |
| guard_mark_edge_z | strike_late_high | 20.4 % (18.0–23.0) | 797 | 437 | 0 | 360 | 0 |
| guard_field_z | strike_straight | 55.6 % (52.5–58.7) | 464 | 61 | 72 | 331 | 0 |
| guard_field_z | strike_flank | 87.3 % (85.1–89.2) | 130 | 55 | 62 | 13 | 0 |
| guard_field_z | strike_high | 78.9 % (76.3–81.3) | 211 | 10 | 0 | 201 | 0 |
| guard_field_z | strike_low | 77.1 % (74.4–79.6) | 229 | 0 | 13 | 216 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1022 | 364 | 311 | 347 | 0 |
| guard_field_z | strike_converge | 98.2 % (97.2–98.9) | 18 | 0 | 0 | 4 | 14 |
| guard_field_z | strike_late_low | 77.1 % (74.4–79.6) | 229 | 0 | 178 | 51 | 0 |
| guard_field_z | strike_late_high | 77.6 % (74.9–80.1) | 224 | 188 | 0 | 36 | 0 |

## Clips (videos/)

- videos/ratio_1v1_guard_parked_centre_v_strike_straight_reach.gif: 1v1 guard_parked_centre v strike_straight, clip game 0, reach at 3.8 s (0.06 MB)
- 1v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v1_guard_field_z_v_strike_flank_hold.gif: 2v1 guard_field_z v strike_flank, clip game 0, hold at 120.0 s (1.18 MB)
- 2v1 guard_field_z v strike_flank: no reach among the 4 clip games (23 s)
- videos/ratio_3v1_guard_mirror_z_v_strike_straight_hold.gif: 3v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.03 MB)
- 3v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (26 s)
- videos/ratio_4v1_guard_mirror_z_v_strike_straight_hold.gif: 4v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.06 MB)
- 4v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (32 s)
- videos/ratio_5v1_guard_mirror_z_v_strike_straight_hold.gif: 5v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.30 MB)
- 5v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (35 s)
- videos/ratio_1v2_guard_parked_centre_v_strike_straight_reach.gif: 1v2 guard_parked_centre v strike_straight, clip game 0, reach at 3.9 s (0.06 MB)
- 1v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_reach.gif: 2v2 guard_field_z v strike_late_low, clip game 0, reach at 28.2 s (0.28 MB)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_hold.gif: 2v2 guard_field_z v strike_late_low, clip game 1, hold at 120.0 s (1.07 MB)
- videos/ratio_3v2_guard_field_z_v_strike_late_low_hold.gif: 3v2 guard_field_z v strike_late_low, clip game 0, hold at 120.0 s (1.49 MB)
- 3v2 guard_field_z v strike_late_low: no reach among the 4 clip games (28 s)
- videos/ratio_4v2_guard_field_z_v_strike_straight_hold.gif: 4v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.51 MB)
- videos/ratio_4v2_guard_field_z_v_strike_straight_reach.gif: 4v2 guard_field_z v strike_straight, clip game 2, reach at 34.6 s (0.44 MB)
- videos/ratio_5v2_guard_field_z_v_strike_straight_hold.gif: 5v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.25 MB)
- 5v2 guard_field_z v strike_straight: no reach among the 4 clip games (30 s)
- videos/ratio_1v3_guard_parked_centre_v_strike_straight_reach.gif: 1v3 guard_parked_centre v strike_straight, clip game 0, reach at 3.9 s (0.06 MB)
- 1v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_2v3_guard_parked_centre_v_strike_straight_reach.gif: 2v3 guard_parked_centre v strike_straight, clip game 0, reach at 3.9 s (0.06 MB)
- 2v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_3v3_guard_mirror_z_v_strike_sacrifice_reach.gif: 3v3 guard_mirror_z v strike_sacrifice, clip game 0, reach at 8.6 s (0.13 MB)
- 3v3 guard_mirror_z v strike_sacrifice: no hold among the 4 clip games (6 s)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_reach.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 3.9 s (0.07 MB)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_hold.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 1, hold at 120.0 s (1.51 MB)
- videos/ratio_5v3_guard_mark_edge_z_v_strike_straight_reach.gif: 5v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 5.2 s (0.09 MB)
- 5v3 guard_mark_edge_z v strike_straight: no hold among the 4 clip games (3 s)

## Figures

- figures/ratio_heatmap.png

