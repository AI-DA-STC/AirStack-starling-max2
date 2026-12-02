# L2.11.4 Blocking game team-size ratio test (INFO): readings

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); the blocking game (tag off). Observed in the training simulator; nothing here is a flight result. Spec `ste_learning/drafts/RATIO_TEST_SPEC.md`; gate file sha256 `bb2a0cbfe5057f35b223e49725d3a5a4b9b38006c352b34fd8332ba5a807585d`; device cuda; 1000 games per cell.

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
| 2v1 | guard_mirror_z | strike_late_low | 79.7 % (77.1–82.1) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_low, 97.2 % (96.0–98.1), defended |
| 3v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 4v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 5v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 1v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v2 | guard_field_z | strike_late_low | 26.1 % (23.5–28.9) | not defended | not defended | guard_field_z, strike_straight, 34.0 % (31.1–37.0), not defended | guard_field_z, strike_low, 26.4 % (23.8–29.2), not defended |
| 3v2 | guard_field_z | strike_late_low | 69.6 % (66.7–72.4) | defended | defended | guard_field_z, strike_straight, 70.4 % (67.5–73.1), defended | guard_field_z, strike_straight, 70.4 % (67.5–73.1), defended |
| 4v2 | guard_field_z | strike_straight | 85.1 % (82.8–87.2) | defended | defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended |
| 5v2 | guard_field_z | strike_straight | 88.9 % (86.8–90.7) | defended | defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended |
| 1v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 3v3 | guard_mirror_z | strike_sacrifice | 4.5 % (3.4–6.0) | not defended | not defended | guard_mirror_z, strike_sacrifice, 4.5 % (3.4–6.0), not defended | guard_mirror_z, strike_sacrifice, 4.5 % (3.4–6.0), not defended |
| 4v3 | guard_mark_edge_z | strike_straight | 12.9 % (11.0–15.1) | not defended | not defended | guard_mark_edge_z, strike_straight, 12.9 % (11.0–15.1), not defended | guard_mark_edge_z, strike_straight, 12.9 % (11.0–15.1), not defended |
| 5v3 | guard_mark_edge_z | strike_straight | 13.9 % (11.9–16.2) | not defended | not defended | guard_mark_edge_z, strike_straight, 13.9 % (11.9–16.2), not defended | guard_mark_edge_z, strike_straight, 13.9 % (11.9–16.2), not defended |

## How the Strike drones got through

Each Strike drone that reached, at its closest 3-D approach to any Guard drone in its game: **clear** = no Guard drone within 1.10 + 0.5 m; **over** / **under** = in plan view inside the filter distance (1.10 m) of that Guard drone and at least 0.05 m above / below it; **around** = every other reach. Counts of reaching drones (share of them).

| Size | reaching drones, all cells | over | under | around | clear | best Guard's cells: over / under / around / clear of reaching |
|---|---|---|---|---|---|---|
| 1v1 | 51501 | 10867 (21.1 %) | 11184 (21.7 %) | 26336 (51.1 %) | 3114 (6.0 %) | 0 / 0 / 6000 / 0 of 6000 |
| 2v1 | 33464 | 11630 (34.8 %) | 11704 (35.0 %) | 9851 (29.4 %) | 279 (0.8 %) | 25 / 140 / 118 / 0 of 283 |
| 3v1 | 32465 | 13376 (41.2 %) | 13473 (41.5 %) | 5616 (17.3 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 4v1 | 29435 | 12424 (42.2 %) | 13225 (44.9 %) | 3786 (12.9 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 5v1 | 27079 | 10860 (40.1 %) | 13021 (48.1 %) | 3198 (11.8 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 1v2 | 77358 | 3173 (4.1 %) | 3297 (4.3 %) | 31674 (40.9 %) | 39214 (50.7 %) | 0 / 0 / 10070 / 0 of 10070 |
| 2v2 | 67791 | 14574 (21.5 %) | 14975 (22.1 %) | 37443 (55.2 %) | 799 (1.2 %) | 327 / 448 / 2982 / 125 of 3882 |
| 3v2 | 59992 | 16509 (27.5 %) | 16537 (27.6 %) | 26716 (44.5 %) | 230 (0.4 %) | 254 / 275 / 1038 / 2 of 1569 |
| 4v2 | 53784 | 17810 (33.1 %) | 18254 (33.9 %) | 17720 (32.9 %) | 0 (0.0 %) | 70 / 93 / 46 / 0 of 209 |
| 5v2 | 51366 | 18355 (35.7 %) | 18462 (35.9 %) | 14546 (28.3 %) | 3 (0.0 %) | 49 / 60 / 28 / 0 of 137 |
| 1v3 | 89163 | 2621 (2.9 %) | 2831 (3.2 %) | 32276 (36.2 %) | 51435 (57.7 %) | 0 / 0 / 11361 / 0 of 11361 |
| 2v3 | 80362 | 8508 (10.6 %) | 8837 (11.0 %) | 44820 (55.8 %) | 18197 (22.6 %) | 1495 / 1590 / 7014 / 186 of 10285 |
| 3v3 | 73142 | 17751 (24.3 %) | 18275 (25.0 %) | 35960 (49.2 %) | 1156 (1.6 %) | 431 / 528 / 4913 / 1 of 5873 |
| 4v3 | 65905 | 18836 (28.6 %) | 19403 (29.4 %) | 27442 (41.6 %) | 224 (0.3 %) | 416 / 504 / 3953 / 6 of 4879 |
| 5v3 | 62481 | 20254 (32.4 %) | 20257 (32.4 %) | 21740 (34.8 %) | 230 (0.4 %) | 616 / 689 / 3731 / 29 of 5065 |

## How often the safety filter was busy

Over the finished games of all cells of a size: ticks on which the filter corrected any drone (busy), did not converge within its sweeps, or used its push-apart emergency action; and the games with at least one such tick.

| Size | games | busy ticks (share of game ticks) | games busy | unconverged ticks | games unconverged | emergency ticks | games with emergency |
|---|---|---|---|---|---|---|---|
| 1v1 | 54000 | 8421478 (68.8 %) | 44227 | 0 | 0 | 0 | 0 |
| 2v1 | 54000 | 50811280 (95.8 %) | 50458 | 0 | 0 | 0 | 0 |
| 3v1 | 54000 | 54183340 (97.3 %) | 53384 | 0 | 0 | 0 | 0 |
| 4v1 | 54000 | 61706483 (98.8 %) | 54000 | 0 | 0 | 0 | 0 |
| 5v1 | 54000 | 68121980 (99.0 %) | 54000 | 0 | 0 | 0 | 0 |
| 1v2 | 72000 | 2598560 (36.9 %) | 62294 | 0 | 0 | 0 | 0 |
| 2v2 | 72000 | 29354391 (88.8 %) | 70308 | 0 | 0 | 0 | 0 |
| 3v2 | 72000 | 42615285 (95.4 %) | 71935 | 0 | 0 | 0 | 0 |
| 4v2 | 72000 | 55308000 (97.9 %) | 72000 | 0 | 0 | 0 | 0 |
| 5v2 | 72000 | 59287719 (98.3 %) | 72000 | 32 | 26 | 0 | 0 |
| 1v3 | 72000 | 2555851 (37.7 %) | 65669 | 0 | 0 | 0 | 0 |
| 2v3 | 72000 | 4857685 (60.6 %) | 71810 | 0 | 0 | 0 | 0 |
| 3v3 | 72000 | 23548007 (89.8 %) | 71772 | 0 | 0 | 0 | 0 |
| 4v3 | 72000 | 33632337 (96.3 %) | 72000 | 0 | 0 | 0 | 0 |
| 5v3 | 72000 | 38253636 (97.5 %) | 72000 | 4 | 3 | 0 | 0 |

## T70's tag-off cells (INFO, not a control)

Not compared: no [read] t70_reference.

## Every cell

### 1v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 3 | 507 | 489 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 47 | 32 | 433 | 488 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 306 | 0 | 165 | 529 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 309 | 144 | 547 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 306 | 153 | 541 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 310 | 0 | 170 | 520 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1000 | 70 | 71 | 859 | 0 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1000 | 73 | 65 | 862 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1000 | 47 | 52 | 901 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1000 | 44 | 61 | 895 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1000 | 65 | 70 | 865 | 0 |
| guard_mirror | strike_flank | 0.8 % (0.4–1.6) | 992 | 34 | 36 | 922 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 70 | 52 | 878 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 49 | 74 | 877 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mirror_z | strike_flank | 76.5 % (73.8–79.0) | 235 | 0 | 0 | 235 | 0 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 2 | 0 | 998 | 0 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 2 | 998 | 0 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 685 | 315 | 0 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 612 | 0 | 388 | 0 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mark_edge_z | strike_flank | 85.9 % (83.6–87.9) | 141 | 0 | 0 | 141 | 0 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 694 | 306 | 0 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 567 | 0 | 433 | 0 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field_z | strike_flank | 86.7 % (84.5–88.7) | 133 | 0 | 0 | 133 | 0 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1 | 999 | 0 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 671 | 329 | 0 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 567 | 0 | 433 | 0 |

### 2v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 6 | 6 | 988 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 13 | 10 | 977 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 591 | 0 | 398 | 11 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 594 | 377 | 29 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 599 | 380 | 21 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 604 | 0 | 390 | 6 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 17 | 19 | 964 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 143 | 161 | 696 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 598 | 0 | 363 | 39 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 599 | 326 | 75 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 608 | 326 | 66 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 607 | 0 | 361 | 32 |
| guard_mark_edge | strike_straight | 3.5 % (2.5–4.8) | 965 | 197 | 139 | 629 | 0 |
| guard_mark_edge | strike_flank | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.4 % (0.2–1.0) | 996 | 157 | 120 | 719 | 0 |
| guard_mark_inside | strike_flank | 80.1 % (77.5–82.5) | 199 | 39 | 36 | 124 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 1.0 % (0.5–1.8) | 990 | 291 | 192 | 507 | 0 |
| guard_mirror | strike_flank | 98.7 % (97.8–99.2) | 13 | 2 | 4 | 7 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 220 | 170 | 610 | 0 |
| guard_field | strike_flank | 99.0 % (98.2–99.5) | 10 | 1 | 1 | 8 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_high | 99.7 % (99.1–99.9) | 3 | 0 | 0 | 3 | 0 |
| guard_mirror_z | strike_low | 97.2 % (96.0–98.1) | 28 | 0 | 0 | 28 | 0 |
| guard_mirror_z | strike_late_low | 79.7 % (77.1–82.1) | 203 | 0 | 140 | 63 | 0 |
| guard_mirror_z | strike_late_high | 95.1 % (93.6–96.3) | 49 | 25 | 0 | 24 | 0 |
| guard_mark_edge_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_flank | 99.5 % (98.8–99.8) | 5 | 0 | 0 | 5 | 0 |
| guard_mark_edge_z | strike_high | 97.2 % (96.0–98.1) | 28 | 0 | 0 | 28 | 0 |
| guard_mark_edge_z | strike_low | 91.2 % (89.3–92.8) | 88 | 0 | 0 | 88 | 0 |
| guard_mark_edge_z | strike_late_low | 73.4 % (70.6–76.0) | 266 | 0 | 155 | 111 | 0 |
| guard_mark_edge_z | strike_late_high | 87.7 % (85.5–89.6) | 123 | 56 | 0 | 67 | 0 |
| guard_field_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_flank | 99.7 % (99.1–99.9) | 3 | 0 | 0 | 3 | 0 |
| guard_field_z | strike_high | 97.6 % (96.5–98.4) | 24 | 0 | 0 | 24 | 0 |
| guard_field_z | strike_low | 90.2 % (88.2–91.9) | 98 | 0 | 0 | 98 | 0 |
| guard_field_z | strike_late_low | 74.7 % (71.9–77.3) | 253 | 0 | 151 | 102 | 0 |
| guard_field_z | strike_late_high | 88.1 % (85.9–90.0) | 119 | 63 | 0 | 56 | 0 |

### 3v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 15 | 11 | 974 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 18 | 21 | 961 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 899 | 0 | 101 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 902 | 98 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 916 | 84 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 930 | 0 | 70 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 35 | 28 | 937 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 198 | 190 | 612 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 902 | 0 | 98 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 909 | 91 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 922 | 78 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 930 | 0 | 70 | 0 |
| guard_mark_edge | strike_straight | 6.2 % (4.9–7.9) | 938 | 361 | 343 | 234 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 6.3 % (5.0–8.0) | 937 | 214 | 246 | 477 | 0 |
| guard_mark_inside | strike_flank | 38.3 % (35.3–41.4) | 617 | 151 | 209 | 257 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 2.7 % (1.9–3.9) | 973 | 381 | 414 | 178 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 342 | 362 | 296 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 44 | 30 | 926 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 43 | 41 | 916 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 42 | 50 | 908 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 226 | 194 | 580 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 70.9 % (68.0–73.6) | 291 | 135 | 126 | 30 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 33.0 % (30.2–36.0) | 670 | 670 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 31.3 % (28.5–34.2) | 687 | 687 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 48.7 % (45.6–51.8) | 513 | 152 | 184 | 177 | 0 |
| guard_mark_inside | strike_flank | 96.2 % (94.8–97.2) | 38 | 11 | 9 | 18 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 51.5 % (48.4–54.6) | 485 | 241 | 227 | 17 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 5.7 % (4.4–7.3) | 943 | 943 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 14.6 % (12.5–16.9) | 854 | 854 | 0 | 0 | 0 |
| guard_field | strike_straight | 4.6 % (3.5–6.1) | 954 | 376 | 364 | 214 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 91 | 84 | 825 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 61 | 80 | 859 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 159 | 183 | 658 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 233 | 212 | 555 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 97.4 % (96.2–98.2) | 26 | 8 | 16 | 2 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 80.1 % (77.5–82.5) | 199 | 199 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 22.1 % (19.6–24.8) | 779 | 0 | 779 | 0 | 0 |
| guard_mark_edge | strike_late_low | 12.8 % (10.9–15.0) | 872 | 0 | 872 | 0 | 0 |
| guard_mark_edge | strike_late_high | 76.3 % (73.6–78.8) | 237 | 237 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 21.1 % (18.7–23.7) | 789 | 330 | 314 | 145 | 0 |
| guard_mark_inside | strike_flank | 99.6 % (99.0–99.8) | 4 | 1 | 2 | 1 | 0 |
| guard_mark_inside | strike_high | 0.1 % (0.0–0.6) | 999 | 982 | 17 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 4 | 996 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 3 | 997 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.7 % (0.3–1.4) | 993 | 961 | 32 | 0 | 0 |
| guard_mirror | strike_straight | 82.7 % (80.2–84.9) | 173 | 62 | 105 | 6 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 41.3 % (38.3–44.4) | 587 | 587 | 0 | 0 | 0 |
| guard_mirror | strike_low | 3.1 % (2.2–4.4) | 969 | 0 | 969 | 0 | 0 |
| guard_mirror | strike_late_low | 3.4 % (2.4–4.7) | 966 | 0 | 966 | 0 | 0 |
| guard_mirror | strike_late_high | 45.7 % (42.6–48.8) | 543 | 543 | 0 | 0 | 0 |
| guard_field | strike_straight | 5.7 % (4.4–7.3) | 943 | 399 | 397 | 147 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1385 | 0 | 0 | 1385 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1121 | 0 | 0 | 1121 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1224 | 0 | 0 | 1224 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1227 | 0 | 0 | 1227 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1030 | 0 | 0 | 1030 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1565 | 0 | 0 | 1565 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 0 | 1243 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1275 | 0 | 0 | 1275 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1241 | 1 | 2 | 537 | 701 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1068 | 14 | 12 | 261 | 781 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1190 | 241 | 0 | 242 | 707 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1225 | 0 | 306 | 217 | 702 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 5 | 5 | 474 | 532 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1323 | 2 | 1 | 421 | 899 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1216 | 0 | 303 | 217 | 696 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 270 | 0 | 231 | 681 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1075 | 5 | 4 | 545 | 521 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1007 | 24 | 14 | 490 | 479 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1053 | 270 | 0 | 145 | 638 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1040 | 0 | 272 | 104 | 664 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 58 | 44 | 670 | 230 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 9 | 998 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1045 | 0 | 274 | 110 | 661 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1052 | 289 | 0 | 132 | 631 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1068 | 9 | 3 | 568 | 488 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1007 | 16 | 14 | 516 | 461 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1046 | 279 | 0 | 166 | 601 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1046 | 0 | 283 | 142 | 621 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 47 | 44 | 789 | 120 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1010 | 0 | 0 | 11 | 999 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 309 | 138 | 609 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1058 | 302 | 0 | 167 | 589 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1078 | 6 | 1 | 548 | 523 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1006 | 23 | 43 | 469 | 471 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1050 | 266 | 0 | 147 | 637 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 243 | 130 | 669 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 37 | 50 | 687 | 228 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1015 | 3 | 0 | 20 | 992 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1061 | 0 | 275 | 134 | 652 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 286 | 0 | 140 | 624 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1024 | 3 | 2 | 375 | 644 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 19 | 21 | 337 | 623 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1005 | 154 | 0 | 123 | 728 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1008 | 0 | 151 | 103 | 754 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 41 | 37 | 491 | 432 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1008 | 0 | 152 | 105 | 751 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1019 | 175 | 0 | 122 | 722 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1078 | 4 | 2 | 548 | 524 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1010 | 35 | 31 | 472 | 472 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1074 | 0 | 0 | 568 | 506 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1083 | 0 | 0 | 580 | 503 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 4 | 0 | 756 | 241 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1005 | 0 | 0 | 7 | 998 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1079 | 0 | 142 | 466 | 471 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1071 | 90 | 0 | 485 | 496 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1076 | 4 | 2 | 537 | 533 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1006 | 17 | 20 | 490 | 479 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1067 | 0 | 0 | 555 | 512 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1066 | 0 | 0 | 572 | 494 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 0 | 2 | 739 | 259 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1008 | 0 | 0 | 8 | 1000 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1066 | 0 | 128 | 459 | 479 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1074 | 102 | 0 | 474 | 498 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1015 | 2 | 2 | 365 | 646 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1004 | 12 | 12 | 356 | 624 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1016 | 0 | 0 | 374 | 642 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1022 | 0 | 0 | 382 | 640 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 0 | 2 | 528 | 470 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1033 | 0 | 89 | 310 | 634 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1032 | 58 | 0 | 340 | 634 |

### 2v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1192 | 8 | 8 | 1176 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1012 | 75 | 81 | 856 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1203 | 652 | 0 | 529 | 22 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 715 | 469 | 57 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 4 | 11 | 1002 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1369 | 11 | 11 | 1333 | 14 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1223 | 0 | 718 | 461 | 44 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1215 | 695 | 0 | 511 | 9 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1134 | 5 | 5 | 1123 | 1 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1007 | 125 | 132 | 750 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1138 | 565 | 0 | 480 | 93 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1192 | 0 | 633 | 439 | 120 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 26 | 30 | 947 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1372 | 21 | 25 | 1295 | 31 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1183 | 0 | 658 | 419 | 106 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1133 | 587 | 0 | 491 | 55 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1058 | 81 | 92 | 885 | 0 |
| guard_mark_edge | strike_flank | 1.2 % (0.7–2.1) | 997 | 188 | 185 | 624 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1066 | 956 | 0 | 110 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1068 | 0 | 983 | 83 | 2 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1008 | 139 | 132 | 737 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1375 | 324 | 331 | 720 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 966 | 90 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1064 | 971 | 0 | 93 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1064 | 89 | 63 | 912 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1018 | 101 | 112 | 805 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1091 | 954 | 0 | 135 | 2 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1102 | 0 | 968 | 129 | 5 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 141 | 95 | 773 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1217 | 390 | 327 | 500 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1090 | 0 | 963 | 123 | 4 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1085 | 953 | 0 | 131 | 1 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1058 | 90 | 82 | 886 | 0 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1010 | 131 | 151 | 728 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1041 | 957 | 0 | 84 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1063 | 0 | 977 | 84 | 2 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1013 | 139 | 135 | 739 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1301 | 277 | 313 | 711 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1059 | 0 | 977 | 81 | 1 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 957 | 0 | 93 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1006 | 142 | 138 | 726 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1002 | 207 | 179 | 616 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1028 | 1028 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1044 | 0 | 1044 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 204 | 175 | 525 | 99 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1404 | 304 | 250 | 844 | 6 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1036 | 0 | 1036 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 1036 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 27.6 % (24.9–30.5) | 785 | 10 | 2 | 773 | 0 |
| guard_mirror_z | strike_flank | 36.6 % (33.7–39.6) | 641 | 98 | 57 | 486 | 0 |
| guard_mirror_z | strike_high | 24.8 % (22.2–27.6) | 783 | 0 | 0 | 783 | 0 |
| guard_mirror_z | strike_low | 24.0 % (21.5–26.7) | 795 | 0 | 0 | 795 | 0 |
| guard_mirror_z | strike_sacrifice | 30.9 % (28.1–33.8) | 703 | 11 | 7 | 685 | 0 |
| guard_mirror_z | strike_converge | 91.2 % (89.3–92.8) | 110 | 1 | 1 | 108 | 0 |
| guard_mirror_z | strike_late_low | 22.2 % (19.7–24.9) | 830 | 0 | 324 | 506 | 0 |
| guard_mirror_z | strike_late_high | 23.4 % (20.9–26.1) | 808 | 247 | 0 | 561 | 0 |
| guard_mark_edge_z | strike_straight | 18.0 % (15.7–20.5) | 873 | 6 | 8 | 859 | 0 |
| guard_mark_edge_z | strike_flank | 75.3 % (72.5–77.9) | 259 | 12 | 10 | 237 | 0 |
| guard_mark_edge_z | strike_high | 14.9 % (12.8–17.2) | 889 | 0 | 0 | 889 | 0 |
| guard_mark_edge_z | strike_low | 14.1 % (12.1–16.4) | 906 | 0 | 1 | 905 | 0 |
| guard_mark_edge_z | strike_sacrifice | 55.2 % (52.1–58.3) | 454 | 8 | 16 | 430 | 0 |
| guard_mark_edge_z | strike_converge | 90.9 % (89.0–92.5) | 121 | 0 | 1 | 120 | 0 |
| guard_mark_edge_z | strike_late_low | 13.6 % (11.6–15.9) | 910 | 0 | 399 | 511 | 0 |
| guard_mark_edge_z | strike_late_high | 14.4 % (12.4–16.7) | 886 | 321 | 0 | 565 | 0 |
| guard_field_z | strike_straight | 34.0 % (31.1–37.0) | 660 | 1 | 0 | 659 | 0 |
| guard_field_z | strike_flank | 95.4 % (93.9–96.5) | 50 | 6 | 6 | 38 | 0 |
| guard_field_z | strike_high | 28.2 % (25.5–31.1) | 718 | 0 | 0 | 718 | 0 |
| guard_field_z | strike_low | 26.4 % (23.8–29.2) | 737 | 0 | 0 | 737 | 0 |
| guard_field_z | strike_sacrifice | 76.6 % (73.9–79.1) | 234 | 0 | 0 | 117 | 117 |
| guard_field_z | strike_converge | 98.3 % (97.3–98.9) | 18 | 0 | 0 | 10 | 8 |
| guard_field_z | strike_late_low | 26.1 % (23.5–28.9) | 739 | 0 | 442 | 297 | 0 |
| guard_field_z | strike_late_high | 27.4 % (24.7–30.2) | 726 | 320 | 0 | 406 | 0 |

### 3v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1092 | 10 | 12 | 1070 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 177 | 152 | 681 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1162 | 1004 | 0 | 158 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1193 | 0 | 1059 | 134 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 8 | 19 | 980 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1025 | 7 | 0 | 1018 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1209 | 0 | 1097 | 112 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1178 | 1059 | 0 | 119 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1079 | 13 | 13 | 1053 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1009 | 238 | 212 | 559 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1118 | 974 | 0 | 144 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1149 | 0 | 1004 | 145 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 30 | 31 | 944 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1019 | 6 | 6 | 1007 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1186 | 0 | 1069 | 117 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1116 | 995 | 0 | 121 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1004 | 136 | 136 | 732 | 0 |
| guard_mark_edge | strike_flank | 7.8 % (6.3–9.6) | 922 | 175 | 157 | 590 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1013 | 881 | 0 | 128 | 4 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1019 | 0 | 880 | 130 | 9 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 248 | 259 | 494 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1020 | 296 | 269 | 429 | 26 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1021 | 0 | 887 | 125 | 9 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 893 | 0 | 117 | 4 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1008 | 145 | 124 | 739 | 0 |
| guard_mark_inside | strike_flank | 0.2 % (0.1–0.7) | 998 | 169 | 153 | 676 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1034 | 909 | 0 | 123 | 2 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1057 | 0 | 926 | 125 | 6 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 171 | 180 | 649 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1000 | 315 | 286 | 386 | 13 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1057 | 0 | 930 | 120 | 7 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1035 | 925 | 0 | 109 | 1 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1006 | 184 | 153 | 669 | 0 |
| guard_mirror | strike_flank | 5.8 % (4.5–7.4) | 942 | 210 | 216 | 516 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1031 | 903 | 0 | 121 | 7 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 906 | 128 | 8 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 226 | 197 | 571 | 7 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1061 | 302 | 264 | 464 | 31 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1034 | 0 | 908 | 115 | 11 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1027 | 915 | 0 | 109 | 3 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1005 | 261 | 252 | 492 | 0 |
| guard_field | strike_flank | 0.2 % (0.1–0.7) | 998 | 242 | 199 | 557 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1008 | 1008 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1024 | 0 | 1024 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 314 | 308 | 375 | 3 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1074 | 241 | 193 | 640 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1012 | 0 | 1012 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 33.0 % (30.2–36.0) | 670 | 24 | 23 | 623 | 0 |
| guard_mirror_z | strike_flank | 73.1 % (70.3–75.8) | 269 | 30 | 26 | 213 | 0 |
| guard_mirror_z | strike_high | 37.2 % (34.3–40.2) | 635 | 2 | 0 | 633 | 0 |
| guard_mirror_z | strike_low | 36.3 % (33.4–39.3) | 641 | 0 | 2 | 639 | 0 |
| guard_mirror_z | strike_sacrifice | 56.2 % (53.1–59.2) | 438 | 8 | 8 | 412 | 10 |
| guard_mirror_z | strike_converge | 87.1 % (84.9–89.0) | 130 | 0 | 1 | 93 | 36 |
| guard_mirror_z | strike_late_low | 35.7 % (32.8–38.7) | 649 | 0 | 304 | 345 | 0 |
| guard_mirror_z | strike_late_high | 36.6 % (33.7–39.6) | 643 | 254 | 0 | 389 | 0 |
| guard_mark_edge_z | strike_straight | 28.2 % (25.5–31.1) | 722 | 26 | 23 | 673 | 0 |
| guard_mark_edge_z | strike_flank | 66.6 % (63.6–69.5) | 334 | 18 | 16 | 300 | 0 |
| guard_mark_edge_z | strike_high | 29.5 % (26.8–32.4) | 710 | 0 | 0 | 710 | 0 |
| guard_mark_edge_z | strike_low | 28.7 % (26.0–31.6) | 718 | 0 | 1 | 717 | 0 |
| guard_mark_edge_z | strike_sacrifice | 72.5 % (69.7–75.2) | 276 | 11 | 9 | 255 | 1 |
| guard_mark_edge_z | strike_converge | 87.4 % (85.2–89.3) | 126 | 0 | 0 | 96 | 30 |
| guard_mark_edge_z | strike_late_low | 28.8 % (26.1–31.7) | 719 | 0 | 356 | 363 | 0 |
| guard_mark_edge_z | strike_late_high | 29.5 % (26.8–32.4) | 711 | 285 | 0 | 426 | 0 |
| guard_field_z | strike_straight | 70.4 % (67.5–73.1) | 307 | 14 | 16 | 277 | 0 |
| guard_field_z | strike_flank | 95.7 % (94.3–96.8) | 49 | 18 | 17 | 14 | 0 |
| guard_field_z | strike_high | 72.4 % (69.5–75.1) | 276 | 0 | 0 | 276 | 0 |
| guard_field_z | strike_low | 70.7 % (67.8–73.4) | 293 | 0 | 0 | 293 | 0 |
| guard_field_z | strike_sacrifice | 94.5 % (92.9–95.8) | 55 | 2 | 1 | 50 | 2 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 69.6 % (66.7–72.4) | 304 | 0 | 241 | 63 | 0 |
| guard_field_z | strike_late_high | 71.5 % (68.6–74.2) | 285 | 220 | 0 | 65 | 0 |

### 4v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1026 | 21 | 17 | 988 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 201 | 197 | 612 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1085 | 1085 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1161 | 0 | 1161 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 52 | 41 | 909 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1144 | 53 | 51 | 1040 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1170 | 0 | 1170 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1096 | 1096 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1022 | 28 | 27 | 967 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1012 | 245 | 253 | 514 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1072 | 1072 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1143 | 0 | 1143 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 72 | 82 | 846 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1186 | 68 | 60 | 1058 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1164 | 0 | 1164 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1101 | 1101 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 1.4 % (0.8–2.3) | 986 | 212 | 237 | 537 | 0 |
| guard_mark_edge | strike_flank | 58.5 % (55.4–61.5) | 415 | 90 | 99 | 226 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1020 | 1020 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1025 | 0 | 1025 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 25.6 % (23.0–28.4) | 744 | 235 | 214 | 295 | 0 |
| guard_mark_edge | strike_converge | 69.4 % (66.5–72.2) | 341 | 134 | 122 | 85 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1028 | 0 | 1028 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1013 | 1013 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.6 % (0.3–1.3) | 999 | 255 | 242 | 502 | 0 |
| guard_mark_inside | strike_flank | 27.2 % (24.5–30.0) | 731 | 199 | 260 | 272 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1023 | 1023 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1041 | 0 | 1041 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 8.0 % (6.5–9.8) | 920 | 280 | 295 | 345 | 0 |
| guard_mark_inside | strike_converge | 84.1 % (81.7–86.2) | 163 | 59 | 66 | 38 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1049 | 0 | 1049 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1020 | 1020 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.2 % (0.1–0.7) | 1000 | 234 | 264 | 502 | 0 |
| guard_mirror | strike_flank | 52.5 % (49.4–55.6) | 475 | 89 | 79 | 307 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1012 | 1012 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1014 | 0 | 1013 | 1 | 0 |
| guard_mirror | strike_sacrifice | 8.0 % (6.5–9.8) | 920 | 267 | 223 | 430 | 0 |
| guard_mirror | strike_converge | 18.7 % (16.4–21.2) | 933 | 365 | 331 | 237 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1022 | 0 | 1021 | 1 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1008 | 287 | 326 | 395 | 0 |
| guard_field | strike_flank | 96.3 % (94.9–97.3) | 37 | 18 | 12 | 7 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1025 | 1025 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1048 | 0 | 1048 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 332 | 306 | 362 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1157 | 334 | 295 | 528 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1047 | 0 | 1047 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1024 | 1024 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 32.4 % (29.6–35.4) | 676 | 48 | 37 | 591 | 0 |
| guard_mirror_z | strike_flank | 71.6 % (68.7–74.3) | 284 | 1 | 4 | 279 | 0 |
| guard_mirror_z | strike_high | 34.3 % (31.4–37.3) | 657 | 6 | 0 | 651 | 0 |
| guard_mirror_z | strike_low | 33.5 % (30.6–36.5) | 665 | 1 | 3 | 661 | 0 |
| guard_mirror_z | strike_sacrifice | 54.1 % (51.0–57.2) | 459 | 19 | 19 | 421 | 0 |
| guard_mirror_z | strike_converge | 98.4 % (97.4–99.0) | 17 | 1 | 0 | 16 | 0 |
| guard_mirror_z | strike_late_low | 30.9 % (28.1–33.8) | 691 | 0 | 511 | 180 | 0 |
| guard_mirror_z | strike_late_high | 31.3 % (28.5–34.2) | 687 | 499 | 0 | 188 | 0 |
| guard_mark_edge_z | strike_straight | 32.2 % (29.4–35.2) | 678 | 28 | 42 | 608 | 0 |
| guard_mark_edge_z | strike_flank | 71.7 % (68.8–74.4) | 283 | 15 | 8 | 260 | 0 |
| guard_mark_edge_z | strike_high | 39.9 % (36.9–43.0) | 601 | 2 | 1 | 598 | 0 |
| guard_mark_edge_z | strike_low | 39.4 % (36.4–42.5) | 606 | 1 | 6 | 599 | 0 |
| guard_mark_edge_z | strike_sacrifice | 62.8 % (59.8–65.7) | 372 | 28 | 20 | 324 | 0 |
| guard_mark_edge_z | strike_converge | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_mark_edge_z | strike_late_low | 36.2 % (33.3–39.2) | 638 | 1 | 501 | 136 | 0 |
| guard_mark_edge_z | strike_late_high | 38.1 % (35.1–41.2) | 619 | 462 | 0 | 157 | 0 |
| guard_field_z | strike_straight | 85.1 % (82.8–87.2) | 154 | 47 | 68 | 39 | 0 |
| guard_field_z | strike_flank | 95.5 % (94.0–96.6) | 49 | 22 | 24 | 3 | 0 |
| guard_field_z | strike_high | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_field_z | strike_low | 99.8 % (99.3–99.9) | 2 | 0 | 0 | 2 | 0 |
| guard_field_z | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 99.9 % (99.4–100.0) | 1 | 0 | 1 | 0 | 0 |
| guard_field_z | strike_late_high | 99.8 % (99.3–99.9) | 2 | 1 | 0 | 1 | 0 |

### 5v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1021 | 86 | 76 | 859 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1008 | 224 | 213 | 571 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1077 | 0 | 1077 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 110 | 114 | 781 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1063 | 116 | 127 | 820 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1081 | 0 | 1081 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1045 | 1045 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1014 | 228 | 234 | 552 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1001 | 277 | 276 | 448 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1044 | 1044 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1055 | 0 | 1055 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 246 | 200 | 555 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1046 | 255 | 252 | 539 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1066 | 0 | 1066 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1033 | 1033 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 1.8 % (1.1–2.8) | 985 | 243 | 239 | 503 | 0 |
| guard_mark_edge | strike_flank | 76.9 % (74.2–79.4) | 231 | 53 | 46 | 132 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1011 | 1011 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 1015 | 1 | 0 |
| guard_mark_edge | strike_sacrifice | 36.0 % (33.1–39.0) | 640 | 191 | 198 | 251 | 0 |
| guard_mark_edge | strike_converge | 76.4 % (73.7–78.9) | 255 | 103 | 94 | 58 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1020 | 0 | 1017 | 3 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1012 | 1012 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 1.3 % (0.8–2.2) | 993 | 264 | 256 | 473 | 0 |
| guard_mark_inside | strike_flank | 32.4 % (29.6–35.4) | 676 | 214 | 249 | 213 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1018 | 1017 | 0 | 1 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1034 | 0 | 1034 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 6.0 % (4.7–7.6) | 940 | 297 | 295 | 348 | 0 |
| guard_mark_inside | strike_converge | 75.5 % (72.7–78.1) | 247 | 93 | 84 | 70 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1029 | 0 | 1028 | 1 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1017 | 1017 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.4 % (0.2–1.0) | 996 | 262 | 248 | 486 | 0 |
| guard_mirror | strike_flank | 65.9 % (62.9–68.8) | 341 | 73 | 70 | 198 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1010 | 1008 | 0 | 2 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 1012 | 4 | 0 |
| guard_mirror | strike_sacrifice | 10.7 % (8.9–12.8) | 893 | 214 | 217 | 459 | 3 |
| guard_mirror | strike_converge | 28.1 % (25.4–31.0) | 787 | 340 | 289 | 158 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1018 | 0 | 1016 | 2 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1006 | 0 | 1 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1013 | 365 | 379 | 269 | 0 |
| guard_field | strike_flank | 99.3 % (98.6–99.7) | 7 | 2 | 4 | 1 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1019 | 1019 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_sacrifice | 3.4 % (2.4–4.7) | 966 | 386 | 379 | 201 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1111 | 410 | 355 | 346 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 1014 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 42.0 % (39.0–45.1) | 580 | 41 | 33 | 506 | 0 |
| guard_mirror_z | strike_flank | 76.0 % (73.3–78.5) | 240 | 18 | 23 | 199 | 0 |
| guard_mirror_z | strike_high | 39.5 % (36.5–42.6) | 605 | 7 | 0 | 598 | 0 |
| guard_mirror_z | strike_low | 39.1 % (36.1–42.2) | 609 | 0 | 8 | 601 | 0 |
| guard_mirror_z | strike_sacrifice | 61.2 % (58.1–64.2) | 388 | 16 | 20 | 352 | 0 |
| guard_mirror_z | strike_converge | 97.1 % (95.9–98.0) | 29 | 0 | 0 | 29 | 0 |
| guard_mirror_z | strike_late_low | 34.7 % (31.8–37.7) | 653 | 1 | 430 | 222 | 0 |
| guard_mirror_z | strike_late_high | 35.4 % (32.5–38.4) | 646 | 398 | 0 | 248 | 0 |
| guard_mark_edge_z | strike_straight | 43.4 % (40.4–46.5) | 566 | 42 | 41 | 483 | 0 |
| guard_mark_edge_z | strike_flank | 83.6 % (81.2–85.8) | 164 | 7 | 5 | 152 | 0 |
| guard_mark_edge_z | strike_high | 42.0 % (39.0–45.1) | 580 | 6 | 0 | 574 | 0 |
| guard_mark_edge_z | strike_low | 41.1 % (38.1–44.2) | 589 | 0 | 9 | 580 | 0 |
| guard_mark_edge_z | strike_sacrifice | 69.5 % (66.6–72.3) | 305 | 24 | 25 | 256 | 0 |
| guard_mark_edge_z | strike_converge | 97.1 % (95.9–98.0) | 29 | 0 | 0 | 29 | 0 |
| guard_mark_edge_z | strike_late_low | 37.1 % (34.2–40.1) | 629 | 0 | 451 | 178 | 0 |
| guard_mark_edge_z | strike_late_high | 38.8 % (35.8–41.9) | 612 | 407 | 0 | 205 | 0 |
| guard_field_z | strike_straight | 88.9 % (86.8–90.7) | 117 | 41 | 49 | 27 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1541 | 0 | 0 | 1541 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1167 | 0 | 0 | 1167 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1380 | 0 | 0 | 1380 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1344 | 0 | 0 | 1344 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1029 | 0 | 0 | 1029 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 2118 | 0 | 0 | 2118 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1374 | 0 | 0 | 1374 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1408 | 0 | 0 | 1408 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1452 | 1 | 2 | 613 | 836 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1193 | 2 | 1 | 142 | 1048 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1312 | 248 | 0 | 250 | 814 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1347 | 0 | 313 | 236 | 798 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1029 | 2 | 7 | 387 | 633 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1657 | 1 | 0 | 608 | 1048 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1359 | 0 | 339 | 201 | 819 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1317 | 265 | 0 | 237 | 815 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1367 | 2 | 6 | 618 | 741 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1088 | 8 | 7 | 310 | 763 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1242 | 217 | 0 | 196 | 829 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 239 | 153 | 849 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 33 | 36 | 579 | 357 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1112 | 0 | 0 | 0 | 1112 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 233 | 166 | 844 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1263 | 245 | 0 | 194 | 824 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1383 | 6 | 2 | 673 | 702 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1071 | 9 | 9 | 330 | 723 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1287 | 259 | 0 | 251 | 777 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1239 | 0 | 246 | 193 | 800 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 23 | 40 | 710 | 228 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1260 | 0 | 0 | 0 | 1260 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1257 | 0 | 262 | 194 | 801 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1267 | 277 | 0 | 230 | 760 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1352 | 3 | 4 | 599 | 746 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1098 | 8 | 6 | 278 | 806 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1246 | 218 | 0 | 211 | 817 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1261 | 0 | 231 | 165 | 865 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 27 | 40 | 588 | 351 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1127 | 2 | 3 | 8 | 1114 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1246 | 0 | 217 | 161 | 868 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1253 | 235 | 0 | 199 | 819 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1332 | 0 | 5 | 365 | 962 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1121 | 4 | 3 | 99 | 1015 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1251 | 139 | 0 | 143 | 969 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1229 | 0 | 120 | 111 | 998 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 18 | 28 | 313 | 648 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1085 | 0 | 0 | 17 | 1068 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1245 | 0 | 121 | 127 | 997 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1257 | 143 | 0 | 148 | 966 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1357 | 2 | 3 | 601 | 751 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1085 | 5 | 3 | 285 | 792 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1292 | 0 | 0 | 609 | 683 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1242 | 0 | 0 | 610 | 632 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 644 | 360 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1079 | 0 | 0 | 0 | 1079 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1285 | 0 | 105 | 541 | 639 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1243 | 75 | 0 | 528 | 640 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1368 | 1 | 0 | 629 | 738 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1061 | 6 | 8 | 300 | 747 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1249 | 0 | 0 | 597 | 652 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 0 | 619 | 622 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 0 | 0 | 631 | 371 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1102 | 0 | 0 | 0 | 1102 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1282 | 0 | 117 | 543 | 622 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1280 | 66 | 0 | 558 | 656 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1345 | 3 | 0 | 368 | 974 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1126 | 3 | 4 | 105 | 1014 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1248 | 0 | 0 | 369 | 879 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1229 | 0 | 1 | 367 | 861 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 0 | 0 | 340 | 666 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1091 | 0 | 0 | 14 | 1077 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1242 | 0 | 70 | 319 | 853 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1235 | 65 | 0 | 335 | 835 |

### 2v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1358 | 7 | 8 | 1343 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1016 | 28 | 23 | 965 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1335 | 701 | 0 | 609 | 25 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1340 | 0 | 740 | 540 | 60 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1032 | 10 | 5 | 1017 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1462 | 1 | 2 | 1435 | 24 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1395 | 0 | 812 | 523 | 60 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1347 | 748 | 0 | 582 | 17 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1258 | 5 | 3 | 1249 | 1 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1008 | 86 | 77 | 845 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1246 | 548 | 0 | 604 | 94 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1290 | 0 | 632 | 498 | 160 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 30 | 13 | 962 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1277 | 0 | 1 | 1077 | 199 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1292 | 0 | 689 | 468 | 135 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1278 | 611 | 0 | 603 | 64 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1182 | 6 | 16 | 1005 | 155 |
| guard_mark_edge | strike_flank | 0.2 % (0.1–0.7) | 1012 | 43 | 57 | 709 | 203 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1145 | 522 | 0 | 314 | 309 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 534 | 248 | 363 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 91 | 92 | 768 | 66 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1025 | 4 | 5 | 73 | 943 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 547 | 254 | 364 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1158 | 550 | 0 | 319 | 289 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1198 | 11 | 18 | 1071 | 98 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1018 | 61 | 50 | 802 | 105 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1156 | 586 | 0 | 358 | 212 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1147 | 0 | 597 | 302 | 248 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1018 | 84 | 67 | 851 | 16 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1040 | 11 | 5 | 62 | 962 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 615 | 311 | 239 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1188 | 638 | 0 | 364 | 186 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1171 | 12 | 13 | 993 | 153 |
| guard_mirror | strike_flank | 0.4 % (0.2–1.0) | 1012 | 87 | 85 | 630 | 210 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1134 | 486 | 0 | 331 | 317 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1128 | 0 | 507 | 247 | 374 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1012 | 65 | 73 | 839 | 35 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1042 | 12 | 7 | 131 | 892 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1129 | 0 | 515 | 247 | 367 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1166 | 550 | 0 | 317 | 299 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1013 | 4 | 4 | 677 | 328 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1001 | 146 | 145 | 605 | 105 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1010 | 323 | 0 | 215 | 472 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1011 | 0 | 314 | 155 | 542 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 169 | 173 | 515 | 146 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1010 | 0 | 313 | 170 | 527 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1010 | 335 | 0 | 222 | 453 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1195 | 8 | 3 | 1025 | 159 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1017 | 78 | 87 | 646 | 206 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1131 | 0 | 0 | 983 | 148 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1138 | 0 | 0 | 1003 | 135 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1013 | 47 | 38 | 899 | 29 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1020 | 0 | 0 | 109 | 911 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1164 | 0 | 252 | 786 | 126 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1159 | 186 | 0 | 841 | 132 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1174 | 2 | 7 | 1002 | 163 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1019 | 68 | 63 | 689 | 199 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1136 | 0 | 0 | 991 | 145 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1135 | 0 | 0 | 991 | 144 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 47 | 55 | 831 | 77 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1023 | 0 | 0 | 78 | 945 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1139 | 0 | 211 | 805 | 123 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1149 | 168 | 0 | 856 | 125 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1017 | 4 | 2 | 683 | 328 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1055 | 56 | 67 | 827 | 105 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1025 | 0 | 0 | 713 | 312 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1020 | 0 | 0 | 717 | 303 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 67 | 61 | 724 | 149 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1024 | 0 | 234 | 525 | 265 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1028 | 206 | 0 | 539 | 283 |

### 3v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1180 | 8 | 12 | 1160 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1011 | 162 | 149 | 700 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1258 | 1092 | 0 | 166 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1304 | 0 | 1148 | 156 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 14 | 13 | 989 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1512 | 34 | 28 | 1450 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1370 | 0 | 1244 | 126 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1299 | 1181 | 0 | 118 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1149 | 8 | 10 | 1131 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1022 | 237 | 272 | 513 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1223 | 1049 | 0 | 174 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1264 | 0 | 1088 | 176 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 20 | 16 | 974 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1532 | 32 | 48 | 1452 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1277 | 0 | 1154 | 123 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1224 | 1086 | 0 | 138 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1047 | 107 | 102 | 838 | 0 |
| guard_mark_edge | strike_flank | 0.1 % (0.0–0.6) | 1015 | 173 | 156 | 686 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1090 | 1032 | 0 | 58 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1111 | 0 | 1051 | 60 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 137 | 132 | 736 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1640 | 415 | 426 | 799 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1111 | 0 | 1061 | 50 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1099 | 1049 | 0 | 50 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1077 | 92 | 93 | 892 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1025 | 111 | 111 | 803 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1100 | 1029 | 0 | 71 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 1081 | 64 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 116 | 138 | 753 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1277 | 417 | 471 | 389 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1152 | 0 | 1088 | 64 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1144 | 1072 | 0 | 72 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1051 | 107 | 113 | 831 | 0 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1017 | 151 | 147 | 719 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1085 | 1023 | 0 | 62 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1112 | 0 | 1055 | 57 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 146 | 131 | 725 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1451 | 376 | 337 | 737 | 1 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1107 | 0 | 1054 | 53 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1103 | 1052 | 0 | 51 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1012 | 151 | 148 | 682 | 31 |
| guard_field | strike_flank | 0.3 % (0.1–0.9) | 1000 | 244 | 241 | 515 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1012 | 821 | 0 | 93 | 98 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 822 | 74 | 135 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 269 | 226 | 503 | 7 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1460 | 245 | 212 | 736 | 267 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1038 | 0 | 830 | 81 | 127 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1009 | 823 | 0 | 94 | 92 |
| guard_mirror_z | strike_straight | 12.8 % (10.9–15.0) | 922 | 34 | 40 | 848 | 0 |
| guard_mirror_z | strike_flank | 45.4 % (42.3–48.5) | 556 | 48 | 52 | 456 | 0 |
| guard_mirror_z | strike_high | 20.7 % (18.3–23.3) | 836 | 1 | 0 | 835 | 0 |
| guard_mirror_z | strike_low | 20.8 % (18.4–23.4) | 822 | 0 | 0 | 822 | 0 |
| guard_mirror_z | strike_sacrifice | 4.5 % (3.4–6.0) | 958 | 49 | 53 | 856 | 0 |
| guard_mirror_z | strike_converge | 92.8 % (91.0–94.2) | 87 | 0 | 0 | 86 | 1 |
| guard_mirror_z | strike_late_low | 19.3 % (17.0–21.9) | 850 | 0 | 383 | 467 | 0 |
| guard_mirror_z | strike_late_high | 21.8 % (19.4–24.5) | 842 | 299 | 0 | 543 | 0 |
| guard_mark_edge_z | strike_straight | 7.5 % (6.0–9.3) | 977 | 32 | 36 | 909 | 0 |
| guard_mark_edge_z | strike_flank | 54.8 % (51.7–57.9) | 468 | 21 | 11 | 436 | 0 |
| guard_mark_edge_z | strike_high | 17.1 % (14.9–19.6) | 868 | 3 | 0 | 865 | 0 |
| guard_mark_edge_z | strike_low | 16.7 % (14.5–19.1) | 878 | 0 | 0 | 878 | 0 |
| guard_mark_edge_z | strike_sacrifice | 2.6 % (1.8–3.8) | 978 | 126 | 105 | 747 | 0 |
| guard_mark_edge_z | strike_converge | 92.8 % (91.0–94.2) | 107 | 2 | 0 | 105 | 0 |
| guard_mark_edge_z | strike_late_low | 14.7 % (12.6–17.0) | 902 | 0 | 423 | 479 | 0 |
| guard_mark_edge_z | strike_late_high | 17.1 % (14.9–19.6) | 883 | 326 | 0 | 557 | 0 |
| guard_field_z | strike_straight | 16.1 % (14.0–18.5) | 846 | 5 | 11 | 796 | 34 |
| guard_field_z | strike_flank | 63.2 % (60.2–66.1) | 405 | 78 | 68 | 259 | 0 |
| guard_field_z | strike_high | 13.6 % (11.6–15.9) | 864 | 2 | 0 | 833 | 29 |
| guard_field_z | strike_low | 13.5 % (11.5–15.8) | 866 | 0 | 0 | 840 | 26 |
| guard_field_z | strike_sacrifice | 0.4 % (0.2–1.0) | 1003 | 91 | 79 | 826 | 7 |
| guard_field_z | strike_converge | 69.6 % (66.7–72.4) | 304 | 0 | 0 | 38 | 266 |
| guard_field_z | strike_late_low | 13.4 % (11.4–15.7) | 867 | 0 | 606 | 247 | 14 |
| guard_field_z | strike_late_high | 13.9 % (11.9–16.2) | 862 | 553 | 0 | 288 | 21 |

### 4v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1051 | 19 | 22 | 1010 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 178 | 172 | 660 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1151 | 1151 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1219 | 0 | 1219 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 45 | 43 | 918 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1061 | 48 | 50 | 963 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1270 | 0 | 1270 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 1182 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1054 | 23 | 24 | 1007 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1016 | 268 | 298 | 450 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1146 | 1146 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1242 | 0 | 1242 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 88 | 91 | 823 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1025 | 51 | 41 | 933 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1235 | 0 | 1235 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1168 | 1168 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1030 | 155 | 151 | 724 | 0 |
| guard_mark_edge | strike_flank | 2.0 % (1.3–3.1) | 982 | 182 | 168 | 632 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1056 | 979 | 0 | 77 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1081 | 0 | 993 | 88 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 241 | 245 | 517 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1036 | 336 | 319 | 374 | 7 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1075 | 0 | 1002 | 73 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1058 | 1008 | 0 | 50 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1025 | 176 | 161 | 688 | 0 |
| guard_mark_inside | strike_flank | 0.2 % (0.1–0.7) | 1000 | 161 | 173 | 666 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1074 | 1032 | 0 | 42 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1106 | 0 | 1060 | 46 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 211 | 253 | 540 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1025 | 279 | 390 | 351 | 5 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1126 | 0 | 1087 | 39 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1085 | 1058 | 0 | 27 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1025 | 153 | 154 | 718 | 0 |
| guard_mirror | strike_flank | 0.2 % (0.1–0.7) | 999 | 211 | 165 | 623 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1057 | 975 | 0 | 82 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 964 | 101 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 235 | 220 | 551 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1129 | 284 | 302 | 514 | 29 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1072 | 0 | 985 | 87 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1054 | 991 | 0 | 63 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1010 | 296 | 310 | 404 | 0 |
| guard_field | strike_flank | 3.2 % (2.3–4.5) | 969 | 235 | 214 | 520 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1021 | 974 | 0 | 43 | 4 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1047 | 0 | 989 | 40 | 18 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 283 | 288 | 433 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1249 | 262 | 248 | 684 | 55 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1053 | 0 | 1000 | 41 | 12 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 993 | 0 | 40 | 3 |
| guard_mirror_z | strike_straight | 17.4 % (15.2–19.9) | 845 | 55 | 44 | 746 | 0 |
| guard_mirror_z | strike_flank | 41.9 % (38.9–45.0) | 584 | 58 | 59 | 466 | 1 |
| guard_mirror_z | strike_high | 28.2 % (25.5–31.1) | 732 | 0 | 1 | 731 | 0 |
| guard_mirror_z | strike_low | 27.0 % (24.3–29.8) | 746 | 1 | 0 | 745 | 0 |
| guard_mirror_z | strike_sacrifice | 5.7 % (4.4–7.3) | 950 | 170 | 128 | 652 | 0 |
| guard_mirror_z | strike_converge | 87.1 % (84.9–89.0) | 134 | 0 | 0 | 105 | 29 |
| guard_mirror_z | strike_late_low | 27.9 % (25.2–30.8) | 744 | 1 | 380 | 363 | 0 |
| guard_mirror_z | strike_late_high | 28.8 % (26.1–31.7) | 731 | 292 | 0 | 439 | 0 |
| guard_mark_edge_z | strike_straight | 12.9 % (11.0–15.1) | 891 | 64 | 49 | 778 | 0 |
| guard_mark_edge_z | strike_flank | 52.1 % (49.0–55.2) | 479 | 21 | 25 | 433 | 0 |
| guard_mark_edge_z | strike_high | 29.3 % (26.6–32.2) | 717 | 0 | 0 | 717 | 0 |
| guard_mark_edge_z | strike_low | 29.0 % (26.3–31.9) | 729 | 0 | 0 | 729 | 0 |
| guard_mark_edge_z | strike_sacrifice | 52.2 % (49.1–55.3) | 481 | 40 | 43 | 398 | 0 |
| guard_mark_edge_z | strike_converge | 88.5 % (86.4–90.3) | 121 | 1 | 2 | 112 | 6 |
| guard_mark_edge_z | strike_late_low | 28.3 % (25.6–31.2) | 736 | 0 | 385 | 351 | 0 |
| guard_mark_edge_z | strike_late_high | 29.9 % (27.1–32.8) | 725 | 290 | 0 | 435 | 0 |
| guard_field_z | strike_straight | 39.4 % (36.4–42.5) | 623 | 26 | 25 | 572 | 0 |
| guard_field_z | strike_flank | 80.9 % (78.3–83.2) | 211 | 56 | 53 | 102 | 0 |
| guard_field_z | strike_high | 43.6 % (40.6–46.7) | 564 | 3 | 0 | 561 | 0 |
| guard_field_z | strike_low | 43.5 % (40.5–46.6) | 565 | 0 | 11 | 554 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 194 | 170 | 653 | 0 |
| guard_field_z | strike_converge | 94.0 % (92.4–95.3) | 60 | 0 | 0 | 5 | 55 |
| guard_field_z | strike_late_low | 43.5 % (40.5–46.6) | 566 | 0 | 480 | 86 | 0 |
| guard_field_z | strike_late_high | 44.6 % (41.5–47.7) | 554 | 487 | 0 | 67 | 0 |

### 5v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1012 | 81 | 75 | 856 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1009 | 182 | 160 | 667 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1069 | 1069 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1114 | 0 | 1114 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 99 | 90 | 820 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1093 | 163 | 134 | 796 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1121 | 0 | 1121 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1070 | 1070 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1010 | 226 | 242 | 542 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1011 | 305 | 336 | 370 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1056 | 1056 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1097 | 0 | 1097 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 250 | 192 | 562 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1047 | 264 | 248 | 535 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1117 | 0 | 1117 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1006 | 194 | 217 | 595 | 0 |
| guard_mark_edge | strike_flank | 10.9 % (9.1–13.0) | 891 | 241 | 223 | 427 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1015 | 961 | 0 | 50 | 4 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 979 | 58 | 5 |
| guard_mark_edge | strike_sacrifice | 4.4 % (3.3–5.9) | 958 | 298 | 298 | 362 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1003 | 358 | 299 | 312 | 34 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1041 | 0 | 981 | 53 | 7 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1020 | 967 | 0 | 49 | 4 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1008 | 219 | 206 | 583 | 0 |
| guard_mark_inside | strike_flank | 1.9 % (1.2–2.9) | 982 | 301 | 307 | 374 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1045 | 1007 | 0 | 38 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 1016 | 49 | 0 |
| guard_mark_inside | strike_sacrifice | 1.2 % (0.7–2.1) | 993 | 283 | 312 | 398 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1003 | 417 | 336 | 225 | 25 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1076 | 0 | 1026 | 50 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 1019 | 0 | 31 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1006 | 176 | 178 | 652 | 0 |
| guard_mirror | strike_flank | 8.6 % (7.0–10.5) | 914 | 271 | 232 | 411 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1016 | 965 | 0 | 46 | 5 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1043 | 0 | 981 | 55 | 7 |
| guard_mirror | strike_sacrifice | 0.3 % (0.1–0.9) | 997 | 250 | 210 | 537 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1070 | 338 | 328 | 370 | 34 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1050 | 0 | 992 | 51 | 7 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1025 | 978 | 0 | 42 | 5 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1011 | 346 | 374 | 291 | 0 |
| guard_field | strike_flank | 13.7 % (11.7–16.0) | 863 | 214 | 196 | 453 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1029 | 1015 | 0 | 14 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1058 | 0 | 1043 | 15 | 0 |
| guard_field | strike_sacrifice | 0.2 % (0.1–0.7) | 1002 | 348 | 325 | 329 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1066 | 294 | 239 | 518 | 15 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1051 | 0 | 1035 | 16 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1030 | 1020 | 0 | 10 | 0 |
| guard_mirror_z | strike_straight | 12.7 % (10.8–14.9) | 875 | 49 | 60 | 766 | 0 |
| guard_mirror_z | strike_flank | 56.9 % (53.8–59.9) | 431 | 62 | 62 | 307 | 0 |
| guard_mirror_z | strike_high | 17.3 % (15.1–19.8) | 829 | 6 | 1 | 822 | 0 |
| guard_mirror_z | strike_low | 16.2 % (14.0–18.6) | 838 | 0 | 7 | 831 | 0 |
| guard_mirror_z | strike_sacrifice | 19.2 % (16.9–21.8) | 808 | 112 | 97 | 599 | 0 |
| guard_mirror_z | strike_converge | 92.7 % (90.9–94.2) | 73 | 0 | 0 | 38 | 35 |
| guard_mirror_z | strike_late_low | 15.0 % (12.9–17.3) | 850 | 0 | 537 | 313 | 0 |
| guard_mirror_z | strike_late_high | 15.8 % (13.7–18.2) | 842 | 501 | 0 | 341 | 0 |
| guard_mark_edge_z | strike_straight | 13.9 % (11.9–16.2) | 863 | 61 | 58 | 744 | 0 |
| guard_mark_edge_z | strike_flank | 63.2 % (60.2–66.1) | 368 | 31 | 33 | 304 | 0 |
| guard_mark_edge_z | strike_high | 20.4 % (18.0–23.0) | 797 | 4 | 0 | 793 | 0 |
| guard_mark_edge_z | strike_low | 20.9 % (18.5–23.5) | 792 | 0 | 12 | 780 | 0 |
| guard_mark_edge_z | strike_sacrifice | 45.4 % (42.3–48.5) | 546 | 64 | 55 | 426 | 1 |
| guard_mark_edge_z | strike_converge | 90.7 % (88.7–92.3) | 93 | 0 | 2 | 63 | 28 |
| guard_mark_edge_z | strike_late_low | 19.6 % (17.3–22.2) | 806 | 0 | 529 | 277 | 0 |
| guard_mark_edge_z | strike_late_high | 20.1 % (17.7–22.7) | 800 | 456 | 0 | 344 | 0 |
| guard_field_z | strike_straight | 55.6 % (52.5–58.7) | 464 | 45 | 54 | 365 | 0 |
| guard_field_z | strike_flank | 87.3 % (85.1–89.2) | 130 | 54 | 62 | 14 | 0 |
| guard_field_z | strike_high | 78.5 % (75.8–80.9) | 215 | 10 | 0 | 205 | 0 |
| guard_field_z | strike_low | 76.9 % (74.2–79.4) | 231 | 0 | 14 | 217 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1022 | 300 | 234 | 488 | 0 |
| guard_field_z | strike_converge | 98.2 % (97.2–98.9) | 18 | 0 | 0 | 4 | 14 |
| guard_field_z | strike_late_low | 76.8 % (74.1–79.3) | 232 | 0 | 181 | 51 | 0 |
| guard_field_z | strike_late_high | 77.1 % (74.4–79.6) | 229 | 193 | 0 | 36 | 0 |

## Clips (videos/)

- videos/ratio_1v1_guard_parked_centre_v_strike_straight_reach.gif: 1v1 guard_parked_centre v strike_straight, clip game 0, reach at 3.3 s (0.05 MB)
- 1v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v1_guard_mirror_z_v_strike_late_low_hold.gif: 2v1 guard_mirror_z v strike_late_low, clip game 0, hold at 120.0 s (0.97 MB)
- 2v1 guard_mirror_z v strike_late_low: no reach among the 4 clip games (21 s)
- videos/ratio_3v1_guard_mirror_z_v_strike_straight_hold.gif: 3v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.03 MB)
- 3v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (26 s)
- videos/ratio_4v1_guard_mirror_z_v_strike_straight_hold.gif: 4v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.06 MB)
- 4v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (32 s)
- videos/ratio_5v1_guard_mirror_z_v_strike_straight_hold.gif: 5v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.30 MB)
- 5v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (34 s)
- videos/ratio_1v2_guard_parked_centre_v_strike_straight_reach.gif: 1v2 guard_parked_centre v strike_straight, clip game 0, reach at 3.4 s (0.06 MB)
- 1v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_reach.gif: 2v2 guard_field_z v strike_late_low, clip game 0, reach at 27.7 s (0.28 MB)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_hold.gif: 2v2 guard_field_z v strike_late_low, clip game 1, hold at 120.0 s (1.07 MB)
- videos/ratio_3v2_guard_field_z_v_strike_late_low_hold.gif: 3v2 guard_field_z v strike_late_low, clip game 0, hold at 120.0 s (1.49 MB)
- 3v2 guard_field_z v strike_late_low: no reach among the 4 clip games (28 s)
- videos/ratio_4v2_guard_field_z_v_strike_straight_hold.gif: 4v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.51 MB)
- videos/ratio_4v2_guard_field_z_v_strike_straight_reach.gif: 4v2 guard_field_z v strike_straight, clip game 2, reach at 34.1 s (0.43 MB)
- videos/ratio_5v2_guard_field_z_v_strike_straight_hold.gif: 5v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.25 MB)
- 5v2 guard_field_z v strike_straight: no reach among the 4 clip games (30 s)
- videos/ratio_1v3_guard_parked_centre_v_strike_straight_reach.gif: 1v3 guard_parked_centre v strike_straight, clip game 0, reach at 3.4 s (0.06 MB)
- 1v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_2v3_guard_parked_centre_v_strike_straight_reach.gif: 2v3 guard_parked_centre v strike_straight, clip game 0, reach at 3.4 s (0.06 MB)
- 2v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_3v3_guard_mirror_z_v_strike_sacrifice_reach.gif: 3v3 guard_mirror_z v strike_sacrifice, clip game 0, reach at 8.1 s (0.13 MB)
- 3v3 guard_mirror_z v strike_sacrifice: no hold among the 4 clip games (6 s)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_reach.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 3.4 s (0.07 MB)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_hold.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 1, hold at 120.0 s (1.51 MB)
- videos/ratio_5v3_guard_mark_edge_z_v_strike_straight_reach.gif: 5v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 4.8 s (0.08 MB)
- 5v3 guard_mark_edge_z v strike_straight: no hold among the 4 clip games (3 s)

## Figures

- figures/ratio_heatmap.png

