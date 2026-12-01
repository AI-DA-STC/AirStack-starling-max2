# L2.9 Blocking game team-size ratio test (INFO): readings

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); the blocking game (tag off). Observed in the training simulator; nothing here is a flight result. Spec `ste_learning/drafts/RATIO_TEST_SPEC.md`; gate file sha256 `5e06cce74acd107908e0ca28e3ee4bb7a54186a4d776d33e37e676045a35f254`; device cuda; 1000 games per cell.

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
| no_tags | global | **PASS** | 0 tags in 1216000 games |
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
| 2v1 | guard_field_z | strike_late_low | 60.3 % (57.2–63.3) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_low, 83.0 % (80.5–85.2), defended |
| 3v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 4v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 5v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 1v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v2 | guard_field_z | strike_late_low | 26.0 % (23.4–28.8) | not defended | not defended | guard_field_z, strike_straight, 34.0 % (31.1–37.0), not defended | guard_field_z, strike_low, 26.4 % (23.8–29.2), not defended |
| 3v2 | guard_field_z | strike_late_low | 69.3 % (66.4–72.1) | defended | defended | guard_field_z, strike_straight, 70.4 % (67.5–73.1), defended | guard_field_z, strike_straight, 70.4 % (67.5–73.1), defended |
| 4v2 | guard_field_z | strike_straight | 85.1 % (82.8–87.2) | defended | defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended |
| 5v2 | guard_field_z | strike_straight | 88.9 % (86.8–90.7) | defended | defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended |
| 1v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 3v3 | guard_mirror_z | strike_sacrifice | 4.3 % (3.2–5.7) | not defended | not defended | guard_mirror_z, strike_sacrifice, 4.3 % (3.2–5.7), not defended | guard_mirror_z, strike_sacrifice, 4.3 % (3.2–5.7), not defended |
| 4v3 | guard_mark_edge_z | strike_straight | 12.8 % (10.9–15.0) | not defended | not defended | guard_mark_edge_z, strike_straight, 12.8 % (10.9–15.0), not defended | guard_mark_edge_z, strike_straight, 12.8 % (10.9–15.0), not defended |
| 5v3 | guard_mark_edge_z | strike_straight | 13.6 % (11.6–15.9) | not defended | not defended | guard_mark_edge_z, strike_straight, 13.6 % (11.6–15.9), not defended | guard_mark_edge_z, strike_straight, 13.6 % (11.6–15.9), not defended |

## How the Strike drones got through

Each Strike drone that reached, at its closest 3-D approach to any Guard drone in its game: **clear** = no Guard drone within 1.10 + 0.5 m; **over** / **under** = in plan view inside the filter distance (1.10 m) of that Guard drone and at least 0.05 m above / below it; **around** = every other reach. Counts of reaching drones (share of them).

| Size | reaching drones, all cells | over | under | around | clear | best Guard's cells: over / under / around / clear of reaching |
|---|---|---|---|---|---|---|
| 1v1 | 51522 | 10173 (19.7 %) | 10554 (20.5 %) | 22546 (43.8 %) | 8249 (16.0 %) | 0 / 0 / 1415 / 4585 of 6000 |
| 2v1 | 35358 | 11356 (32.1 %) | 11575 (32.7 %) | 10475 (29.6 %) | 1952 (5.5 %) | 265 / 364 / 491 / 0 of 1120 |
| 3v1 | 32505 | 12268 (37.7 %) | 12314 (37.9 %) | 7923 (24.4 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 4v1 | 29473 | 11934 (40.5 %) | 12734 (43.2 %) | 4805 (16.3 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 5v1 | 27084 | 10824 (40.0 %) | 12957 (47.8 %) | 3303 (12.2 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 1v2 | 77423 | 1724 (2.2 %) | 1988 (2.6 %) | 24547 (31.7 %) | 49164 (63.5 %) | 0 / 0 / 4028 / 6042 of 10070 |
| 2v2 | 67898 | 11449 (16.9 %) | 12061 (17.8 %) | 39794 (58.6 %) | 4594 (6.8 %) | 338 / 368 / 3067 / 123 of 3896 |
| 3v2 | 60117 | 13834 (23.0 %) | 14057 (23.4 %) | 31354 (52.2 %) | 872 (1.5 %) | 257 / 288 / 1031 / 2 of 1578 |
| 4v2 | 53901 | 16783 (31.1 %) | 17282 (32.1 %) | 19836 (36.8 %) | 0 (0.0 %) | 70 / 93 / 47 / 0 of 210 |
| 5v2 | 51549 | 17837 (34.6 %) | 17919 (34.8 %) | 15784 (30.6 %) | 9 (0.0 %) | 48 / 58 / 31 / 0 of 137 |
| 1v3 | 89213 | 1185 (1.3 %) | 1488 (1.7 %) | 22786 (25.5 %) | 63754 (71.5 %) | 0 / 0 / 4720 / 6641 of 11361 |
| 2v3 | 80399 | 4897 (6.1 %) | 5543 (6.9 %) | 43879 (54.6 %) | 26080 (32.4 %) | 726 / 897 / 6650 / 2015 of 10288 |
| 3v3 | 73259 | 13568 (18.5 %) | 14517 (19.8 %) | 43786 (59.8 %) | 1388 (1.9 %) | 429 / 449 / 5047 / 5 of 5930 |
| 4v3 | 66002 | 16069 (24.3 %) | 16845 (25.5 %) | 32785 (49.7 %) | 303 (0.5 %) | 450 / 489 / 3973 / 18 of 4930 |
| 5v3 | 62576 | 19367 (30.9 %) | 19409 (31.0 %) | 23526 (37.6 %) | 274 (0.4 %) | 648 / 703 / 3736 / 32 of 5119 |

## How often the safety filter was busy

Over the finished games of all cells of a size: ticks on which the filter corrected any drone (busy), did not converge within its sweeps, or used its push-apart emergency action; and the games with at least one such tick.

| Size | games | busy ticks (share of game ticks) | games busy | unconverged ticks | games unconverged | emergency ticks | games with emergency |
|---|---|---|---|---|---|---|---|
| 1v1 | 54000 | 8019118 (68.5 %) | 42492 | 0 | 0 | 0 | 0 |
| 2v1 | 54000 | 46158511 (95.5 %) | 48487 | 0 | 0 | 0 | 0 |
| 3v1 | 54000 | 53818193 (97.3 %) | 51195 | 0 | 0 | 0 | 0 |
| 4v1 | 54000 | 61353961 (98.7 %) | 53523 | 0 | 0 | 0 | 0 |
| 5v1 | 54000 | 67849522 (99.0 %) | 54000 | 0 | 0 | 0 | 0 |
| 1v2 | 72000 | 2048614 (32.0 %) | 59207 | 0 | 0 | 0 | 0 |
| 2v2 | 72000 | 28639247 (88.8 %) | 68479 | 0 | 0 | 0 | 0 |
| 3v2 | 72000 | 41845862 (95.3 %) | 71096 | 0 | 0 | 0 | 0 |
| 4v2 | 72000 | 54657605 (97.8 %) | 71935 | 0 | 0 | 0 | 0 |
| 5v2 | 72000 | 58505150 (98.3 %) | 72000 | 32 | 26 | 0 | 0 |
| 1v3 | 72000 | 1979126 (32.2 %) | 62409 | 0 | 0 | 0 | 0 |
| 2v3 | 72000 | 4199461 (57.1 %) | 70763 | 0 | 0 | 0 | 0 |
| 3v3 | 72000 | 22741275 (89.6 %) | 71588 | 0 | 0 | 0 | 0 |
| 4v3 | 72000 | 32809655 (96.2 %) | 71988 | 0 | 0 | 0 | 0 |
| 5v3 | 72000 | 37435604 (97.4 %) | 72000 | 4 | 3 | 0 | 0 |

## T70's tag-off cells (INFO, not a control)

Not compared: no [read] t70_reference.

## Every cell

### 1v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 831 | 169 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 584 | 416 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 420 | 579 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 43 | 32 | 419 | 506 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 235 | 0 | 162 | 603 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 232 | 152 | 616 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 229 | 154 | 617 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 228 | 0 | 167 | 605 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1000 | 64 | 64 | 872 | 0 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1000 | 71 | 62 | 867 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 934 | 0 | 66 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 964 | 36 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 961 | 39 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 927 | 0 | 73 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1000 | 35 | 44 | 921 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1000 | 44 | 61 | 895 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 928 | 0 | 72 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 965 | 35 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 954 | 46 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 923 | 0 | 77 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1000 | 58 | 63 | 879 | 0 |
| guard_mirror | strike_flank | 0.8 % (0.4–1.6) | 992 | 33 | 34 | 925 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 929 | 0 | 71 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 970 | 30 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 959 | 41 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 923 | 0 | 77 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 65 | 48 | 887 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 50 | 71 | 879 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 929 | 0 | 71 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 963 | 37 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 959 | 41 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 931 | 0 | 69 | 0 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mirror_z | strike_flank | 76.0 % (73.3–78.5) | 240 | 0 | 0 | 240 | 0 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 991 | 8 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 3 | 984 | 13 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 642 | 342 | 16 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 627 | 0 | 365 | 8 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_mark_edge_z | strike_flank | 85.4 % (83.1–87.5) | 146 | 0 | 0 | 146 | 0 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 988 | 11 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 988 | 12 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 643 | 342 | 15 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 599 | 0 | 393 | 8 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field_z | strike_flank | 85.6 % (83.3–87.6) | 144 | 0 | 0 | 144 | 0 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 991 | 9 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1 | 988 | 11 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 630 | 355 | 15 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 593 | 0 | 395 | 12 |

### 2v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 4 | 2 | 870 | 124 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 9 | 8 | 983 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 364 | 0 | 451 | 185 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 375 | 403 | 222 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 384 | 391 | 225 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 376 | 0 | 439 | 185 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 11 | 15 | 834 | 140 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 137 | 160 | 703 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 433 | 0 | 363 | 204 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 436 | 327 | 237 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 432 | 340 | 228 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 434 | 0 | 364 | 202 |
| guard_mark_edge | strike_straight | 3.5 % (2.5–4.8) | 965 | 171 | 139 | 655 | 0 |
| guard_mark_edge | strike_flank | 99.8 % (99.3–99.9) | 2 | 1 | 0 | 1 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.3 % (0.1–0.9) | 997 | 144 | 117 | 736 | 0 |
| guard_mark_inside | strike_flank | 74.9 % (72.1–77.5) | 251 | 46 | 41 | 164 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 1.0 % (0.5–1.8) | 990 | 285 | 181 | 524 | 0 |
| guard_mirror | strike_flank | 98.7 % (97.8–99.2) | 13 | 2 | 4 | 7 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 207 | 165 | 628 | 0 |
| guard_field | strike_flank | 99.0 % (98.2–99.5) | 10 | 1 | 1 | 8 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | strike_high | 92.6 % (90.8–94.1) | 74 | 0 | 0 | 74 | 0 |
| guard_mirror_z | strike_low | 83.0 % (80.5–85.2) | 170 | 0 | 0 | 170 | 0 |
| guard_mirror_z | strike_late_low | 60.0 % (56.9–63.0) | 400 | 0 | 374 | 26 | 0 |
| guard_mirror_z | strike_late_high | 77.7 % (75.0–80.2) | 223 | 192 | 0 | 31 | 0 |
| guard_mark_edge_z | strike_straight | 99.6 % (99.0–99.8) | 4 | 0 | 0 | 4 | 0 |
| guard_mark_edge_z | strike_flank | 99.3 % (98.6–99.7) | 7 | 0 | 0 | 7 | 0 |
| guard_mark_edge_z | strike_high | 84.0 % (81.6–86.1) | 160 | 0 | 0 | 160 | 0 |
| guard_mark_edge_z | strike_low | 73.5 % (70.7–76.1) | 265 | 0 | 0 | 265 | 0 |
| guard_mark_edge_z | strike_late_low | 59.7 % (56.6–62.7) | 403 | 0 | 377 | 26 | 0 |
| guard_mark_edge_z | strike_late_high | 69.6 % (66.7–72.4) | 304 | 274 | 0 | 30 | 0 |
| guard_field_z | strike_straight | 99.8 % (99.3–99.9) | 2 | 0 | 0 | 2 | 0 |
| guard_field_z | strike_flank | 99.5 % (98.8–99.8) | 5 | 0 | 0 | 5 | 0 |
| guard_field_z | strike_high | 84.0 % (81.6–86.1) | 160 | 0 | 0 | 160 | 0 |
| guard_field_z | strike_low | 73.8 % (71.0–76.4) | 262 | 0 | 0 | 262 | 0 |
| guard_field_z | strike_late_low | 60.3 % (57.2–63.3) | 397 | 0 | 364 | 33 | 0 |
| guard_field_z | strike_late_high | 70.6 % (67.7–73.3) | 294 | 265 | 0 | 29 | 0 |

### 3v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 7 | 6 | 987 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 12 | 17 | 971 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 639 | 0 | 361 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 645 | 355 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 645 | 355 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 636 | 0 | 364 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 32 | 23 | 945 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 195 | 186 | 619 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 680 | 0 | 320 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 681 | 319 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 676 | 324 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 681 | 0 | 319 | 0 |
| guard_mark_edge | strike_straight | 6.2 % (4.9–7.9) | 938 | 336 | 301 | 301 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 6.3 % (5.0–8.0) | 937 | 211 | 226 | 500 | 0 |
| guard_mark_inside | strike_flank | 34.3 % (31.4–37.3) | 657 | 152 | 216 | 289 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 2.7 % (1.9–3.9) | 973 | 370 | 398 | 205 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 317 | 294 | 389 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 30 | 22 | 948 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 30 | 33 | 937 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 896 | 0 | 104 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 904 | 96 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 898 | 102 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 903 | 0 | 97 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 39 | 47 | 914 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 226 | 192 | 582 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 899 | 0 | 101 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 895 | 105 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 904 | 96 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 902 | 0 | 98 | 0 |
| guard_mark_edge | strike_straight | 70.9 % (68.0–73.6) | 291 | 121 | 101 | 69 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 33.0 % (30.2–36.0) | 670 | 670 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 31.3 % (28.5–34.2) | 687 | 687 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 45.6 % (42.5–48.7) | 544 | 164 | 187 | 193 | 0 |
| guard_mark_inside | strike_flank | 95.5 % (94.0–96.6) | 45 | 12 | 11 | 22 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 51.5 % (48.4–54.6) | 485 | 239 | 215 | 31 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 5.7 % (4.4–7.3) | 943 | 943 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 14.6 % (12.5–16.9) | 854 | 854 | 0 | 0 | 0 |
| guard_field | strike_straight | 4.6 % (3.5–6.1) | 954 | 319 | 325 | 310 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 78 | 61 | 861 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 57 | 68 | 875 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 147 | 173 | 680 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 232 | 207 | 561 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 97.4 % (96.2–98.2) | 26 | 8 | 16 | 2 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 80.1 % (77.5–82.5) | 199 | 199 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 22.1 % (19.6–24.8) | 779 | 0 | 779 | 0 | 0 |
| guard_mark_edge | strike_late_low | 12.8 % (10.9–15.0) | 872 | 0 | 872 | 0 | 0 |
| guard_mark_edge | strike_late_high | 76.2 % (73.5–78.7) | 238 | 238 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 21.0 % (18.6–23.6) | 790 | 326 | 304 | 160 | 0 |
| guard_mark_inside | strike_flank | 99.6 % (99.0–99.8) | 4 | 1 | 2 | 1 | 0 |
| guard_mark_inside | strike_high | 0.1 % (0.0–0.6) | 999 | 985 | 14 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 3 | 997 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.4 % (0.2–1.0) | 996 | 966 | 30 | 0 | 0 |
| guard_mirror | strike_straight | 82.7 % (80.2–84.9) | 173 | 60 | 104 | 9 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 41.3 % (38.3–44.4) | 587 | 587 | 0 | 0 | 0 |
| guard_mirror | strike_low | 3.1 % (2.2–4.4) | 969 | 0 | 969 | 0 | 0 |
| guard_mirror | strike_late_low | 3.4 % (2.4–4.7) | 966 | 0 | 966 | 0 | 0 |
| guard_mirror | strike_late_high | 45.7 % (42.6–48.8) | 543 | 543 | 0 | 0 | 0 |
| guard_field | strike_straight | 5.7 % (4.4–7.3) | 943 | 394 | 395 | 154 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1385 | 0 | 0 | 1106 | 279 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1121 | 0 | 0 | 794 | 327 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1224 | 0 | 0 | 0 | 1224 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1227 | 0 | 0 | 0 | 1227 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1030 | 0 | 0 | 835 | 195 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1565 | 0 | 0 | 1293 | 272 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 0 | 0 | 1243 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1275 | 0 | 0 | 0 | 1275 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1241 | 0 | 0 | 368 | 873 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1068 | 12 | 8 | 221 | 827 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1190 | 122 | 0 | 242 | 826 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1225 | 0 | 179 | 229 | 817 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 1 | 3 | 400 | 612 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1323 | 0 | 0 | 329 | 994 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1216 | 0 | 171 | 223 | 822 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 145 | 0 | 231 | 806 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1075 | 2 | 1 | 455 | 617 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1008 | 20 | 13 | 463 | 512 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1053 | 150 | 0 | 219 | 684 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1040 | 0 | 161 | 184 | 695 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 51 | 43 | 685 | 227 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1008 | 0 | 0 | 10 | 998 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1045 | 0 | 171 | 174 | 700 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1052 | 146 | 0 | 230 | 676 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1070 | 2 | 0 | 461 | 607 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1008 | 13 | 11 | 464 | 520 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1046 | 121 | 0 | 258 | 667 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1046 | 0 | 163 | 195 | 688 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 37 | 39 | 809 | 116 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1013 | 0 | 0 | 14 | 999 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 177 | 205 | 674 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1058 | 141 | 0 | 247 | 670 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1079 | 1 | 1 | 451 | 626 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1007 | 19 | 38 | 448 | 502 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1050 | 130 | 0 | 237 | 683 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 162 | 171 | 709 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 28 | 41 | 706 | 228 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1016 | 3 | 0 | 21 | 992 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1061 | 0 | 172 | 195 | 694 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 148 | 0 | 233 | 669 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1024 | 1 | 0 | 288 | 735 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 18 | 20 | 296 | 666 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1005 | 73 | 0 | 158 | 774 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1008 | 0 | 87 | 128 | 793 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 36 | 34 | 461 | 473 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1008 | 0 | 82 | 139 | 787 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1019 | 94 | 0 | 156 | 769 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1080 | 2 | 0 | 447 | 631 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1011 | 34 | 25 | 446 | 506 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1078 | 0 | 0 | 479 | 599 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1087 | 0 | 0 | 480 | 607 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 3 | 0 | 760 | 238 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1007 | 0 | 0 | 9 | 998 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1082 | 0 | 56 | 432 | 594 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1075 | 58 | 0 | 416 | 601 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1078 | 1 | 0 | 447 | 630 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1006 | 14 | 20 | 459 | 513 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1069 | 0 | 0 | 472 | 597 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1071 | 0 | 0 | 486 | 585 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 0 | 2 | 750 | 250 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1009 | 0 | 0 | 9 | 1000 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1074 | 0 | 60 | 421 | 593 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1074 | 59 | 0 | 417 | 598 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1015 | 1 | 0 | 275 | 739 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1004 | 11 | 12 | 316 | 665 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1016 | 0 | 0 | 281 | 735 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1022 | 0 | 0 | 291 | 731 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 0 | 1 | 492 | 510 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1035 | 0 | 35 | 262 | 738 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1032 | 27 | 0 | 268 | 737 |

### 2v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1192 | 0 | 3 | 954 | 235 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1013 | 53 | 57 | 903 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1203 | 318 | 0 | 604 | 281 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 406 | 528 | 307 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1018 | 2 | 3 | 1000 | 13 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1368 | 8 | 6 | 1166 | 188 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1223 | 0 | 406 | 511 | 306 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1215 | 362 | 0 | 597 | 256 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1134 | 3 | 1 | 859 | 271 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1007 | 119 | 123 | 765 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1138 | 298 | 0 | 516 | 324 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1192 | 0 | 377 | 476 | 339 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 22 | 19 | 945 | 17 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1375 | 17 | 16 | 1102 | 240 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1183 | 0 | 384 | 471 | 328 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1133 | 320 | 0 | 501 | 312 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1058 | 69 | 77 | 895 | 17 |
| guard_mark_edge | strike_flank | 1.2 % (0.7–2.1) | 999 | 181 | 178 | 631 | 9 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1066 | 729 | 0 | 288 | 49 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1068 | 0 | 783 | 242 | 43 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1008 | 131 | 123 | 738 | 16 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1378 | 316 | 320 | 731 | 11 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 768 | 244 | 44 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1064 | 731 | 0 | 301 | 32 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1064 | 56 | 45 | 929 | 34 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1018 | 89 | 89 | 833 | 7 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1091 | 691 | 0 | 356 | 44 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1102 | 0 | 747 | 298 | 57 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 77 | 87 | 826 | 20 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1232 | 303 | 297 | 614 | 18 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1090 | 0 | 740 | 286 | 64 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1085 | 693 | 0 | 341 | 51 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1058 | 73 | 71 | 901 | 13 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1010 | 126 | 144 | 738 | 2 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1041 | 742 | 0 | 272 | 27 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1063 | 0 | 788 | 229 | 46 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1014 | 124 | 129 | 750 | 11 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1303 | 269 | 310 | 712 | 12 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1059 | 0 | 782 | 231 | 46 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 727 | 0 | 290 | 33 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1006 | 137 | 124 | 745 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1002 | 204 | 178 | 620 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1028 | 978 | 0 | 50 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1044 | 0 | 1032 | 12 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 201 | 173 | 533 | 96 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1407 | 301 | 247 | 853 | 6 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1036 | 0 | 1018 | 18 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 984 | 0 | 52 | 0 |
| guard_mirror_z | strike_straight | 27.0 % (24.3–29.8) | 791 | 4 | 1 | 773 | 13 |
| guard_mirror_z | strike_flank | 36.5 % (33.6–39.5) | 643 | 97 | 55 | 489 | 2 |
| guard_mirror_z | strike_high | 24.4 % (21.8–27.2) | 787 | 0 | 0 | 769 | 18 |
| guard_mirror_z | strike_low | 22.9 % (20.4–25.6) | 806 | 0 | 0 | 785 | 21 |
| guard_mirror_z | strike_sacrifice | 30.1 % (27.3–33.0) | 711 | 8 | 6 | 688 | 9 |
| guard_mirror_z | strike_converge | 90.7 % (88.7–92.3) | 115 | 0 | 1 | 98 | 16 |
| guard_mirror_z | strike_late_low | 21.7 % (19.3–24.4) | 835 | 0 | 246 | 572 | 17 |
| guard_mirror_z | strike_late_high | 22.9 % (20.4–25.6) | 813 | 230 | 0 | 568 | 15 |
| guard_mark_edge_z | strike_straight | 18.0 % (15.7–20.5) | 873 | 6 | 4 | 847 | 16 |
| guard_mark_edge_z | strike_flank | 75.0 % (72.2–77.6) | 262 | 7 | 10 | 235 | 10 |
| guard_mark_edge_z | strike_high | 14.9 % (12.8–17.2) | 889 | 0 | 0 | 867 | 22 |
| guard_mark_edge_z | strike_low | 14.0 % (12.0–16.3) | 908 | 0 | 0 | 886 | 22 |
| guard_mark_edge_z | strike_sacrifice | 54.6 % (51.5–57.7) | 460 | 6 | 10 | 429 | 15 |
| guard_mark_edge_z | strike_converge | 90.8 % (88.8–92.4) | 123 | 0 | 0 | 110 | 13 |
| guard_mark_edge_z | strike_late_low | 13.6 % (11.6–15.9) | 910 | 0 | 309 | 579 | 22 |
| guard_mark_edge_z | strike_late_high | 14.3 % (12.3–16.6) | 889 | 299 | 0 | 575 | 15 |
| guard_field_z | strike_straight | 34.0 % (31.1–37.0) | 660 | 1 | 2 | 657 | 0 |
| guard_field_z | strike_flank | 95.4 % (93.9–96.5) | 50 | 5 | 5 | 40 | 0 |
| guard_field_z | strike_high | 28.1 % (25.4–31.0) | 719 | 0 | 0 | 719 | 0 |
| guard_field_z | strike_low | 26.4 % (23.8–29.2) | 737 | 0 | 0 | 737 | 0 |
| guard_field_z | strike_sacrifice | 75.5 % (72.7–78.1) | 245 | 0 | 0 | 130 | 115 |
| guard_field_z | strike_converge | 98.3 % (97.3–98.9) | 19 | 0 | 0 | 11 | 8 |
| guard_field_z | strike_late_low | 26.0 % (23.4–28.8) | 740 | 0 | 361 | 379 | 0 |
| guard_field_z | strike_late_high | 27.4 % (24.7–30.2) | 726 | 332 | 0 | 394 | 0 |

### 3v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1092 | 6 | 2 | 1084 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 159 | 126 | 725 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1162 | 551 | 0 | 611 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1193 | 0 | 634 | 559 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 3 | 11 | 993 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1025 | 3 | 1 | 1021 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1209 | 0 | 635 | 574 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1178 | 587 | 0 | 591 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1079 | 9 | 12 | 1058 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1009 | 234 | 208 | 567 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1118 | 554 | 0 | 564 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1149 | 0 | 616 | 533 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 21 | 20 | 964 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1021 | 1 | 3 | 1017 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1186 | 0 | 657 | 529 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1116 | 562 | 0 | 554 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1004 | 126 | 127 | 744 | 7 |
| guard_mark_edge | strike_flank | 7.8 % (6.3–9.6) | 922 | 166 | 153 | 601 | 2 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1013 | 782 | 0 | 190 | 41 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1019 | 0 | 778 | 182 | 59 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 240 | 255 | 499 | 7 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1023 | 285 | 264 | 438 | 36 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1021 | 0 | 788 | 179 | 54 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 776 | 0 | 201 | 37 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1007 | 99 | 104 | 800 | 4 |
| guard_mark_inside | strike_flank | 0.1 % (0.0–0.6) | 999 | 145 | 151 | 701 | 2 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1034 | 774 | 0 | 232 | 28 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1057 | 0 | 808 | 201 | 48 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 151 | 168 | 679 | 2 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1000 | 303 | 279 | 395 | 23 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1057 | 0 | 809 | 202 | 46 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1035 | 773 | 0 | 231 | 31 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1006 | 172 | 137 | 692 | 5 |
| guard_mirror | strike_flank | 5.7 % (4.4–7.3) | 943 | 208 | 213 | 518 | 4 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1031 | 805 | 0 | 188 | 38 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 824 | 161 | 57 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 220 | 192 | 558 | 31 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1065 | 282 | 246 | 496 | 41 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1034 | 0 | 810 | 168 | 56 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1027 | 791 | 0 | 203 | 33 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1005 | 259 | 241 | 505 | 0 |
| guard_field | strike_flank | 0.2 % (0.1–0.7) | 998 | 242 | 197 | 559 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1008 | 1008 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1024 | 0 | 1024 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 317 | 302 | 378 | 3 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1079 | 242 | 206 | 631 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1012 | 0 | 1012 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 32.1 % (29.3–35.1) | 679 | 18 | 18 | 635 | 8 |
| guard_mirror_z | strike_flank | 72.4 % (69.5–75.1) | 276 | 30 | 25 | 218 | 3 |
| guard_mirror_z | strike_high | 36.4 % (33.5–39.4) | 644 | 2 | 0 | 635 | 7 |
| guard_mirror_z | strike_low | 35.7 % (32.8–38.7) | 647 | 0 | 3 | 637 | 7 |
| guard_mirror_z | strike_sacrifice | 53.3 % (50.2–56.4) | 467 | 9 | 10 | 421 | 27 |
| guard_mirror_z | strike_converge | 86.8 % (84.6–88.8) | 133 | 0 | 0 | 87 | 46 |
| guard_mirror_z | strike_late_low | 35.3 % (32.4–38.3) | 653 | 0 | 309 | 342 | 2 |
| guard_mirror_z | strike_late_high | 35.8 % (32.9–38.8) | 651 | 291 | 0 | 355 | 5 |
| guard_mark_edge_z | strike_straight | 28.1 % (25.4–31.0) | 723 | 18 | 17 | 682 | 6 |
| guard_mark_edge_z | strike_flank | 65.9 % (62.9–68.8) | 341 | 16 | 16 | 308 | 1 |
| guard_mark_edge_z | strike_high | 29.2 % (26.5–32.1) | 713 | 0 | 0 | 709 | 4 |
| guard_mark_edge_z | strike_low | 28.6 % (25.9–31.5) | 719 | 0 | 2 | 713 | 4 |
| guard_mark_edge_z | strike_sacrifice | 71.8 % (68.9–74.5) | 283 | 13 | 8 | 250 | 12 |
| guard_mark_edge_z | strike_converge | 87.0 % (84.8–88.9) | 130 | 0 | 0 | 89 | 41 |
| guard_mark_edge_z | strike_late_low | 28.6 % (25.9–31.5) | 721 | 0 | 348 | 372 | 1 |
| guard_mark_edge_z | strike_late_high | 29.4 % (26.7–32.3) | 712 | 317 | 0 | 394 | 1 |
| guard_field_z | strike_straight | 70.4 % (67.5–73.1) | 307 | 11 | 16 | 280 | 0 |
| guard_field_z | strike_flank | 95.7 % (94.3–96.8) | 49 | 17 | 17 | 15 | 0 |
| guard_field_z | strike_high | 72.3 % (69.4–75.0) | 277 | 0 | 0 | 277 | 0 |
| guard_field_z | strike_low | 70.4 % (67.5–73.1) | 296 | 0 | 0 | 296 | 0 |
| guard_field_z | strike_sacrifice | 94.5 % (92.9–95.8) | 55 | 2 | 1 | 50 | 2 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 69.3 % (66.4–72.1) | 307 | 0 | 254 | 53 | 0 |
| guard_field_z | strike_late_high | 71.3 % (68.4–74.0) | 287 | 227 | 0 | 60 | 0 |

### 4v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1026 | 16 | 13 | 997 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 183 | 180 | 647 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1085 | 880 | 0 | 205 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1161 | 0 | 964 | 197 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 44 | 34 | 924 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1149 | 37 | 42 | 1070 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1170 | 0 | 993 | 177 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1096 | 901 | 0 | 195 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1022 | 17 | 23 | 982 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1012 | 235 | 246 | 531 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1072 | 868 | 0 | 204 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1143 | 0 | 951 | 192 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 62 | 72 | 866 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1197 | 58 | 55 | 1084 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1164 | 0 | 971 | 193 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1101 | 895 | 0 | 206 | 0 |
| guard_mark_edge | strike_straight | 1.4 % (0.8–2.3) | 986 | 206 | 227 | 553 | 0 |
| guard_mark_edge | strike_flank | 58.0 % (54.9–61.0) | 420 | 90 | 93 | 237 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1020 | 1005 | 0 | 15 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1025 | 0 | 1006 | 19 | 0 |
| guard_mark_edge | strike_sacrifice | 24.2 % (21.6–27.0) | 758 | 235 | 211 | 312 | 0 |
| guard_mark_edge | strike_converge | 69.3 % (66.4–72.1) | 345 | 116 | 111 | 118 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1028 | 0 | 1019 | 9 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1013 | 1003 | 0 | 10 | 0 |
| guard_mark_inside | strike_straight | 0.5 % (0.2–1.2) | 1000 | 265 | 239 | 496 | 0 |
| guard_mark_inside | strike_flank | 27.1 % (24.4–29.9) | 732 | 199 | 245 | 288 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1023 | 1016 | 0 | 7 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1041 | 0 | 1032 | 9 | 0 |
| guard_mark_inside | strike_sacrifice | 7.2 % (5.8–9.0) | 928 | 244 | 279 | 405 | 0 |
| guard_mark_inside | strike_converge | 81.7 % (79.2–84.0) | 187 | 69 | 71 | 47 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1049 | 0 | 1048 | 1 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1020 | 1020 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.2 % (0.1–0.7) | 1000 | 225 | 249 | 526 | 0 |
| guard_mirror | strike_flank | 52.3 % (49.2–55.4) | 477 | 89 | 71 | 317 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1012 | 990 | 0 | 22 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1014 | 0 | 987 | 27 | 0 |
| guard_mirror | strike_sacrifice | 8.0 % (6.5–9.8) | 920 | 255 | 214 | 451 | 0 |
| guard_mirror | strike_converge | 18.7 % (16.4–21.2) | 936 | 333 | 299 | 304 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1022 | 0 | 1001 | 21 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 984 | 0 | 23 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1008 | 283 | 316 | 409 | 0 |
| guard_field | strike_flank | 96.3 % (94.9–97.3) | 37 | 17 | 12 | 8 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1025 | 1025 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1048 | 0 | 1048 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 335 | 308 | 357 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1176 | 327 | 300 | 549 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1047 | 0 | 1047 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1024 | 1024 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 32.3 % (29.5–35.3) | 677 | 51 | 38 | 588 | 0 |
| guard_mirror_z | strike_flank | 71.5 % (68.6–74.2) | 285 | 0 | 2 | 283 | 0 |
| guard_mirror_z | strike_high | 34.3 % (31.4–37.3) | 657 | 6 | 0 | 651 | 0 |
| guard_mirror_z | strike_low | 33.4 % (30.5–36.4) | 666 | 1 | 3 | 662 | 0 |
| guard_mirror_z | strike_sacrifice | 53.9 % (50.8–57.0) | 461 | 19 | 20 | 422 | 0 |
| guard_mirror_z | strike_converge | 98.2 % (97.2–98.9) | 19 | 1 | 0 | 18 | 0 |
| guard_mirror_z | strike_late_low | 30.9 % (28.1–33.8) | 691 | 0 | 545 | 146 | 0 |
| guard_mirror_z | strike_late_high | 31.3 % (28.5–34.2) | 687 | 522 | 0 | 165 | 0 |
| guard_mark_edge_z | strike_straight | 32.0 % (29.2–35.0) | 680 | 29 | 42 | 609 | 0 |
| guard_mark_edge_z | strike_flank | 71.2 % (68.3–73.9) | 288 | 18 | 8 | 262 | 0 |
| guard_mark_edge_z | strike_high | 39.9 % (36.9–43.0) | 601 | 1 | 1 | 599 | 0 |
| guard_mark_edge_z | strike_low | 39.4 % (36.4–42.5) | 606 | 0 | 6 | 600 | 0 |
| guard_mark_edge_z | strike_sacrifice | 62.6 % (59.6–65.5) | 374 | 27 | 21 | 326 | 0 |
| guard_mark_edge_z | strike_converge | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_mark_edge_z | strike_late_low | 36.1 % (33.2–39.1) | 639 | 1 | 526 | 112 | 0 |
| guard_mark_edge_z | strike_late_high | 37.9 % (34.9–40.9) | 621 | 486 | 0 | 135 | 0 |
| guard_field_z | strike_straight | 85.1 % (82.8–87.2) | 154 | 47 | 68 | 39 | 0 |
| guard_field_z | strike_flank | 95.5 % (94.0–96.6) | 49 | 22 | 24 | 3 | 0 |
| guard_field_z | strike_high | 99.8 % (99.3–99.9) | 2 | 0 | 0 | 2 | 0 |
| guard_field_z | strike_low | 99.8 % (99.3–99.9) | 2 | 0 | 0 | 2 | 0 |
| guard_field_z | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 99.9 % (99.4–100.0) | 1 | 0 | 1 | 0 | 0 |
| guard_field_z | strike_late_high | 99.8 % (99.3–99.9) | 2 | 1 | 0 | 1 | 0 |

### 5v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1022 | 64 | 64 | 894 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1008 | 210 | 208 | 590 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1077 | 0 | 1077 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 99 | 97 | 809 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1069 | 105 | 105 | 859 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1081 | 0 | 1081 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1045 | 1045 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1014 | 211 | 225 | 578 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1001 | 271 | 272 | 458 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1044 | 1044 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1055 | 0 | 1055 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 191 | 196 | 614 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1045 | 254 | 225 | 566 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1066 | 0 | 1066 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1033 | 1033 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 1.8 % (1.1–2.8) | 985 | 235 | 222 | 528 | 0 |
| guard_mark_edge | strike_flank | 74.6 % (71.8–77.2) | 254 | 41 | 49 | 164 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1011 | 955 | 0 | 56 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 961 | 55 | 0 |
| guard_mark_edge | strike_sacrifice | 35.3 % (32.4–38.3) | 647 | 185 | 180 | 282 | 0 |
| guard_mark_edge | strike_converge | 76.4 % (73.7–78.9) | 261 | 97 | 92 | 72 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1020 | 0 | 963 | 57 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1011 | 959 | 0 | 52 | 0 |
| guard_mark_inside | strike_straight | 1.0 % (0.5–1.8) | 996 | 247 | 239 | 510 | 0 |
| guard_mark_inside | strike_flank | 30.9 % (28.1–33.8) | 691 | 201 | 223 | 267 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1018 | 968 | 0 | 50 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1034 | 0 | 962 | 72 | 0 |
| guard_mark_inside | strike_sacrifice | 5.7 % (4.4–7.3) | 943 | 289 | 275 | 379 | 0 |
| guard_mark_inside | strike_converge | 71.8 % (68.9–74.5) | 285 | 104 | 100 | 81 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1029 | 0 | 955 | 74 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1017 | 965 | 0 | 52 | 0 |
| guard_mirror | strike_straight | 0.4 % (0.2–1.0) | 996 | 253 | 233 | 510 | 0 |
| guard_mirror | strike_flank | 65.1 % (62.1–68.0) | 349 | 70 | 65 | 214 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1010 | 973 | 0 | 37 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 973 | 43 | 0 |
| guard_mirror | strike_sacrifice | 10.6 % (8.8–12.7) | 894 | 201 | 197 | 491 | 5 |
| guard_mirror | strike_converge | 28.1 % (25.4–31.0) | 792 | 334 | 280 | 178 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1018 | 0 | 977 | 41 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 972 | 0 | 35 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1013 | 357 | 363 | 293 | 0 |
| guard_field | strike_flank | 99.3 % (98.6–99.7) | 7 | 2 | 4 | 1 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1018 | 1018 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_sacrifice | 3.4 % (2.4–4.7) | 966 | 380 | 378 | 208 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1139 | 356 | 336 | 447 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 1014 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 42.0 % (39.0–45.1) | 580 | 37 | 33 | 510 | 0 |
| guard_mirror_z | strike_flank | 75.4 % (72.6–78.0) | 246 | 18 | 20 | 208 | 0 |
| guard_mirror_z | strike_high | 39.5 % (36.5–42.6) | 605 | 8 | 0 | 597 | 0 |
| guard_mirror_z | strike_low | 39.1 % (36.1–42.2) | 609 | 0 | 9 | 600 | 0 |
| guard_mirror_z | strike_sacrifice | 61.2 % (58.1–64.2) | 388 | 16 | 18 | 350 | 4 |
| guard_mirror_z | strike_converge | 97.0 % (95.7–97.9) | 30 | 0 | 0 | 30 | 0 |
| guard_mirror_z | strike_late_low | 34.7 % (31.8–37.7) | 653 | 1 | 459 | 193 | 0 |
| guard_mirror_z | strike_late_high | 35.4 % (32.5–38.4) | 646 | 426 | 0 | 220 | 0 |
| guard_mark_edge_z | strike_straight | 43.1 % (40.1–46.2) | 569 | 39 | 37 | 493 | 0 |
| guard_mark_edge_z | strike_flank | 81.7 % (79.2–84.0) | 183 | 6 | 5 | 172 | 0 |
| guard_mark_edge_z | strike_high | 41.5 % (38.5–44.6) | 585 | 6 | 0 | 579 | 0 |
| guard_mark_edge_z | strike_low | 40.9 % (37.9–44.0) | 591 | 0 | 10 | 581 | 0 |
| guard_mark_edge_z | strike_sacrifice | 69.1 % (66.2–71.9) | 309 | 21 | 17 | 271 | 0 |
| guard_mark_edge_z | strike_converge | 97.0 % (95.7–97.9) | 30 | 0 | 0 | 30 | 0 |
| guard_mark_edge_z | strike_late_low | 37.0 % (34.1–40.0) | 630 | 0 | 493 | 137 | 0 |
| guard_mark_edge_z | strike_late_high | 38.8 % (35.8–41.9) | 612 | 447 | 0 | 165 | 0 |
| guard_field_z | strike_straight | 88.9 % (86.8–90.7) | 117 | 40 | 47 | 30 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1541 | 0 | 0 | 1253 | 288 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1167 | 0 | 0 | 943 | 224 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1380 | 0 | 0 | 0 | 1380 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1344 | 0 | 0 | 0 | 1344 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1029 | 0 | 0 | 833 | 196 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 2118 | 0 | 0 | 1691 | 427 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1374 | 0 | 0 | 0 | 1374 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1408 | 0 | 0 | 0 | 1408 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1452 | 0 | 1 | 408 | 1043 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1193 | 1 | 1 | 71 | 1120 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1312 | 116 | 0 | 257 | 939 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1347 | 0 | 172 | 242 | 933 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1029 | 1 | 3 | 308 | 717 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1657 | 0 | 0 | 424 | 1233 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1359 | 0 | 203 | 214 | 942 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1317 | 137 | 0 | 233 | 947 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1367 | 0 | 0 | 460 | 907 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1088 | 4 | 6 | 243 | 835 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1242 | 88 | 0 | 256 | 898 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 128 | 203 | 910 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1011 | 27 | 31 | 601 | 352 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1112 | 0 | 0 | 0 | 1112 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 127 | 194 | 922 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1263 | 97 | 0 | 270 | 896 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1385 | 0 | 0 | 469 | 916 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1070 | 8 | 8 | 262 | 792 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1287 | 95 | 0 | 307 | 885 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1239 | 0 | 110 | 237 | 892 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 17 | 31 | 731 | 224 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1260 | 0 | 0 | 0 | 1260 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1257 | 0 | 120 | 237 | 900 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1267 | 103 | 0 | 297 | 867 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1355 | 0 | 0 | 419 | 936 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1099 | 7 | 1 | 221 | 870 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1246 | 82 | 0 | 260 | 904 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1261 | 0 | 124 | 204 | 933 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1008 | 19 | 33 | 608 | 348 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1127 | 2 | 2 | 8 | 1115 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1246 | 0 | 115 | 194 | 937 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1253 | 102 | 0 | 240 | 911 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1332 | 1 | 1 | 246 | 1084 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1121 | 3 | 3 | 75 | 1040 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1251 | 91 | 0 | 140 | 1020 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1229 | 0 | 86 | 110 | 1033 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1008 | 15 | 21 | 271 | 701 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1085 | 0 | 0 | 17 | 1068 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1245 | 0 | 77 | 119 | 1049 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1257 | 81 | 0 | 161 | 1015 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1358 | 0 | 0 | 423 | 935 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1086 | 5 | 3 | 228 | 850 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1296 | 0 | 0 | 445 | 851 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1244 | 0 | 0 | 450 | 794 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 650 | 354 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1079 | 0 | 0 | 0 | 1079 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1289 | 0 | 29 | 450 | 810 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1244 | 30 | 0 | 411 | 803 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1368 | 0 | 0 | 437 | 931 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1063 | 5 | 7 | 238 | 813 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1251 | 0 | 0 | 443 | 808 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1244 | 0 | 0 | 453 | 791 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 0 | 1 | 644 | 361 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1102 | 0 | 0 | 0 | 1102 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1288 | 0 | 28 | 472 | 788 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1280 | 28 | 0 | 417 | 835 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1346 | 0 | 0 | 246 | 1100 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1126 | 2 | 2 | 81 | 1041 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1248 | 0 | 0 | 265 | 983 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1229 | 0 | 0 | 256 | 973 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1008 | 0 | 0 | 298 | 710 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1091 | 0 | 0 | 14 | 1077 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1242 | 0 | 14 | 263 | 965 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1236 | 18 | 0 | 265 | 953 |

### 2v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1358 | 0 | 2 | 1095 | 261 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1019 | 15 | 13 | 991 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1335 | 329 | 0 | 661 | 345 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1340 | 0 | 415 | 554 | 371 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1032 | 5 | 3 | 1004 | 20 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1462 | 0 | 1 | 1131 | 330 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1395 | 0 | 463 | 569 | 363 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1347 | 377 | 0 | 645 | 325 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1258 | 1 | 1 | 931 | 325 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1008 | 73 | 67 | 868 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1246 | 252 | 0 | 601 | 393 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1290 | 0 | 365 | 500 | 425 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 21 | 11 | 953 | 20 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1277 | 0 | 0 | 862 | 415 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1292 | 0 | 424 | 456 | 412 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1278 | 310 | 0 | 570 | 398 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1183 | 1 | 4 | 880 | 298 |
| guard_mark_edge | strike_flank | 0.2 % (0.1–0.7) | 1013 | 39 | 48 | 653 | 273 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1145 | 293 | 0 | 449 | 403 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 334 | 339 | 472 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 69 | 74 | 768 | 105 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1025 | 0 | 0 | 70 | 955 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 346 | 355 | 464 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1158 | 296 | 0 | 452 | 410 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1201 | 3 | 3 | 921 | 274 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1019 | 46 | 47 | 728 | 198 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1156 | 267 | 0 | 544 | 345 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1147 | 0 | 296 | 467 | 384 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1019 | 52 | 48 | 868 | 51 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1040 | 5 | 2 | 60 | 973 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 312 | 458 | 395 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1188 | 292 | 0 | 556 | 340 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1172 | 1 | 3 | 876 | 292 |
| guard_mirror | strike_flank | 0.4 % (0.2–1.0) | 1014 | 78 | 83 | 561 | 292 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1134 | 261 | 0 | 445 | 428 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1128 | 0 | 316 | 347 | 465 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1012 | 53 | 57 | 848 | 54 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1042 | 8 | 4 | 132 | 898 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1129 | 0 | 316 | 354 | 459 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1166 | 311 | 0 | 430 | 425 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1014 | 0 | 1 | 611 | 402 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1001 | 140 | 141 | 608 | 112 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1010 | 234 | 0 | 271 | 505 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1011 | 0 | 243 | 207 | 561 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 156 | 166 | 516 | 165 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1010 | 0 | 250 | 213 | 547 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1010 | 233 | 0 | 278 | 499 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1197 | 2 | 1 | 891 | 303 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1017 | 72 | 85 | 562 | 298 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1132 | 0 | 0 | 878 | 254 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1139 | 0 | 0 | 894 | 245 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1013 | 39 | 34 | 892 | 48 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1020 | 0 | 0 | 104 | 916 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1164 | 0 | 104 | 822 | 238 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1162 | 122 | 0 | 794 | 246 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1176 | 1 | 1 | 868 | 306 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1020 | 60 | 52 | 638 | 270 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1140 | 0 | 0 | 885 | 255 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1137 | 0 | 0 | 894 | 243 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 29 | 45 | 825 | 111 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1023 | 0 | 0 | 68 | 955 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1141 | 0 | 104 | 806 | 231 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1151 | 114 | 0 | 783 | 254 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1017 | 2 | 0 | 610 | 405 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1055 | 43 | 59 | 843 | 110 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1026 | 0 | 0 | 644 | 382 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1021 | 0 | 0 | 646 | 375 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 49 | 63 | 713 | 175 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1025 | 0 | 136 | 527 | 362 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1030 | 143 | 0 | 504 | 383 |

### 3v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1180 | 3 | 5 | 1172 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1012 | 144 | 134 | 734 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1258 | 563 | 0 | 695 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1304 | 0 | 661 | 643 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 6 | 5 | 1005 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1509 | 28 | 25 | 1456 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1370 | 0 | 743 | 627 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1299 | 640 | 0 | 659 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1149 | 2 | 2 | 1145 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1022 | 225 | 265 | 532 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1223 | 518 | 0 | 705 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1264 | 0 | 642 | 622 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 11 | 8 | 991 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1542 | 38 | 44 | 1460 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1277 | 0 | 706 | 571 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1224 | 559 | 0 | 665 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1047 | 89 | 80 | 878 | 0 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1016 | 166 | 144 | 706 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1090 | 779 | 0 | 306 | 5 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1111 | 0 | 846 | 259 | 6 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 128 | 120 | 757 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1636 | 396 | 414 | 826 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1111 | 0 | 840 | 259 | 12 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1099 | 795 | 0 | 301 | 3 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1080 | 49 | 56 | 975 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1026 | 100 | 99 | 827 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1100 | 733 | 0 | 366 | 1 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 800 | 333 | 12 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 78 | 112 | 817 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1282 | 305 | 443 | 534 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1152 | 0 | 810 | 333 | 9 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1144 | 753 | 0 | 387 | 4 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1053 | 92 | 87 | 874 | 0 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1017 | 136 | 141 | 738 | 2 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1085 | 778 | 0 | 302 | 5 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1112 | 0 | 864 | 238 | 10 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 138 | 117 | 749 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1450 | 370 | 332 | 742 | 6 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1107 | 0 | 856 | 241 | 10 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1103 | 810 | 0 | 290 | 3 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1012 | 147 | 144 | 671 | 50 |
| guard_field | strike_flank | 0.3 % (0.1–0.9) | 1000 | 243 | 238 | 519 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1012 | 803 | 0 | 99 | 110 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 816 | 79 | 136 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 266 | 218 | 504 | 17 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1461 | 239 | 212 | 743 | 267 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1038 | 0 | 824 | 81 | 133 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1009 | 799 | 0 | 104 | 106 |
| guard_mirror_z | strike_straight | 12.5 % (10.6–14.7) | 927 | 18 | 32 | 877 | 0 |
| guard_mirror_z | strike_flank | 44.9 % (41.8–48.0) | 561 | 42 | 47 | 471 | 1 |
| guard_mirror_z | strike_high | 20.1 % (17.7–22.7) | 844 | 1 | 0 | 843 | 0 |
| guard_mirror_z | strike_low | 20.1 % (17.7–22.7) | 829 | 0 | 0 | 829 | 0 |
| guard_mirror_z | strike_sacrifice | 4.3 % (3.2–5.7) | 961 | 43 | 41 | 877 | 0 |
| guard_mirror_z | strike_converge | 92.4 % (90.6–93.9) | 93 | 0 | 0 | 89 | 4 |
| guard_mirror_z | strike_late_low | 18.4 % (16.1–20.9) | 861 | 0 | 329 | 532 | 0 |
| guard_mirror_z | strike_late_high | 21.0 % (18.6–23.6) | 854 | 325 | 0 | 529 | 0 |
| guard_mark_edge_z | strike_straight | 7.5 % (6.0–9.3) | 978 | 25 | 30 | 923 | 0 |
| guard_mark_edge_z | strike_flank | 54.3 % (51.2–57.4) | 474 | 17 | 7 | 450 | 0 |
| guard_mark_edge_z | strike_high | 16.8 % (14.6–19.2) | 873 | 1 | 0 | 872 | 0 |
| guard_mark_edge_z | strike_low | 16.0 % (13.9–18.4) | 885 | 0 | 0 | 885 | 0 |
| guard_mark_edge_z | strike_sacrifice | 2.1 % (1.4–3.2) | 983 | 113 | 97 | 773 | 0 |
| guard_mark_edge_z | strike_converge | 92.1 % (90.3–93.6) | 113 | 2 | 0 | 111 | 0 |
| guard_mark_edge_z | strike_late_low | 14.5 % (12.5–16.8) | 905 | 0 | 345 | 560 | 0 |
| guard_mark_edge_z | strike_late_high | 16.4 % (14.2–18.8) | 893 | 342 | 0 | 551 | 0 |
| guard_field_z | strike_straight | 16.1 % (14.0–18.5) | 846 | 5 | 8 | 782 | 51 |
| guard_field_z | strike_flank | 63.2 % (60.2–66.1) | 405 | 68 | 61 | 276 | 0 |
| guard_field_z | strike_high | 13.6 % (11.6–15.9) | 864 | 2 | 0 | 823 | 39 |
| guard_field_z | strike_low | 13.5 % (11.5–15.8) | 866 | 0 | 0 | 829 | 37 |
| guard_field_z | strike_sacrifice | 0.4 % (0.2–1.0) | 1002 | 87 | 74 | 825 | 16 |
| guard_field_z | strike_converge | 69.6 % (66.7–72.4) | 304 | 0 | 0 | 38 | 266 |
| guard_field_z | strike_late_low | 13.4 % (11.4–15.7) | 867 | 0 | 593 | 243 | 31 |
| guard_field_z | strike_late_high | 13.9 % (11.9–16.2) | 862 | 548 | 0 | 278 | 36 |

### 4v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1051 | 8 | 9 | 1034 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1011 | 160 | 163 | 688 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1151 | 887 | 0 | 264 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1219 | 0 | 979 | 240 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 33 | 34 | 939 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1050 | 23 | 27 | 1000 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1270 | 0 | 1033 | 237 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 910 | 0 | 272 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1054 | 17 | 17 | 1020 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1015 | 260 | 289 | 466 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1146 | 870 | 0 | 276 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1242 | 0 | 983 | 259 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 75 | 71 | 855 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1033 | 29 | 13 | 991 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1235 | 0 | 1001 | 234 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1168 | 931 | 0 | 237 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1030 | 128 | 138 | 764 | 0 |
| guard_mark_edge | strike_flank | 2.0 % (1.3–3.1) | 982 | 172 | 160 | 650 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1056 | 769 | 0 | 286 | 1 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1081 | 0 | 812 | 267 | 2 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 218 | 227 | 557 | 1 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1037 | 335 | 309 | 377 | 16 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1075 | 0 | 801 | 273 | 1 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1058 | 778 | 0 | 280 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1024 | 133 | 121 | 770 | 0 |
| guard_mark_inside | strike_flank | 0.1 % (0.0–0.6) | 1001 | 149 | 145 | 707 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1074 | 765 | 0 | 309 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1106 | 0 | 829 | 275 | 2 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 193 | 236 | 575 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1026 | 270 | 373 | 365 | 18 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1126 | 0 | 854 | 272 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1085 | 796 | 0 | 289 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1025 | 132 | 131 | 762 | 0 |
| guard_mirror | strike_flank | 0.2 % (0.1–0.7) | 1000 | 198 | 156 | 644 | 2 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1057 | 768 | 0 | 288 | 1 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 794 | 268 | 3 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 220 | 206 | 580 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1126 | 273 | 296 | 518 | 39 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1072 | 0 | 800 | 268 | 4 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1054 | 780 | 0 | 274 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1010 | 292 | 309 | 409 | 0 |
| guard_field | strike_flank | 3.2 % (2.3–4.5) | 969 | 227 | 213 | 529 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1021 | 972 | 0 | 44 | 5 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1047 | 0 | 989 | 40 | 18 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 276 | 281 | 448 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1255 | 260 | 242 | 698 | 55 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1053 | 0 | 1000 | 40 | 13 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 991 | 0 | 40 | 5 |
| guard_mirror_z | strike_straight | 17.0 % (14.8–19.5) | 850 | 45 | 36 | 769 | 0 |
| guard_mirror_z | strike_flank | 41.4 % (38.4–44.5) | 589 | 49 | 54 | 484 | 2 |
| guard_mirror_z | strike_high | 28.0 % (25.3–30.9) | 734 | 0 | 1 | 733 | 0 |
| guard_mirror_z | strike_low | 26.6 % (24.0–29.4) | 751 | 1 | 1 | 749 | 0 |
| guard_mirror_z | strike_sacrifice | 5.2 % (4.0–6.8) | 955 | 160 | 121 | 674 | 0 |
| guard_mirror_z | strike_converge | 86.4 % (84.1–88.4) | 141 | 0 | 0 | 99 | 42 |
| guard_mirror_z | strike_late_low | 27.7 % (25.0–30.6) | 746 | 1 | 401 | 344 | 0 |
| guard_mirror_z | strike_late_high | 28.4 % (25.7–31.3) | 736 | 338 | 0 | 398 | 0 |
| guard_mark_edge_z | strike_straight | 12.8 % (10.9–15.0) | 892 | 49 | 38 | 805 | 0 |
| guard_mark_edge_z | strike_flank | 51.6 % (48.5–54.7) | 484 | 21 | 23 | 440 | 0 |
| guard_mark_edge_z | strike_high | 28.8 % (26.1–31.7) | 722 | 0 | 1 | 721 | 0 |
| guard_mark_edge_z | strike_low | 28.0 % (25.3–30.9) | 738 | 0 | 0 | 738 | 0 |
| guard_mark_edge_z | strike_sacrifice | 51.0 % (47.9–54.1) | 493 | 32 | 38 | 421 | 2 |
| guard_mark_edge_z | strike_converge | 88.5 % (86.4–90.3) | 121 | 1 | 0 | 104 | 16 |
| guard_mark_edge_z | strike_late_low | 27.3 % (24.6–30.1) | 746 | 0 | 389 | 357 | 0 |
| guard_mark_edge_z | strike_late_high | 29.0 % (26.3–31.9) | 734 | 347 | 0 | 387 | 0 |
| guard_field_z | strike_straight | 39.4 % (36.4–42.5) | 623 | 22 | 22 | 579 | 0 |
| guard_field_z | strike_flank | 80.9 % (78.3–83.2) | 211 | 54 | 51 | 106 | 0 |
| guard_field_z | strike_high | 43.4 % (40.4–46.5) | 566 | 3 | 0 | 563 | 0 |
| guard_field_z | strike_low | 43.4 % (40.4–46.5) | 566 | 0 | 11 | 555 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 163 | 142 | 712 | 0 |
| guard_field_z | strike_converge | 94.0 % (92.4–95.3) | 60 | 0 | 0 | 5 | 55 |
| guard_field_z | strike_late_low | 43.5 % (40.5–46.6) | 566 | 0 | 475 | 91 | 0 |
| guard_field_z | strike_late_high | 44.2 % (41.1–47.3) | 558 | 485 | 0 | 73 | 0 |

### 5v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1012 | 65 | 63 | 884 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 170 | 153 | 687 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1069 | 1069 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1114 | 0 | 1114 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 87 | 80 | 842 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1096 | 177 | 136 | 783 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1121 | 0 | 1121 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1070 | 1070 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1010 | 220 | 241 | 549 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1012 | 290 | 331 | 391 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1056 | 1056 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1097 | 0 | 1097 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 211 | 186 | 607 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1030 | 266 | 257 | 507 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1117 | 0 | 1117 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1006 | 178 | 202 | 626 | 0 |
| guard_mark_edge | strike_flank | 10.4 % (8.7–12.4) | 896 | 223 | 200 | 473 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1015 | 871 | 0 | 138 | 6 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 884 | 149 | 9 |
| guard_mark_edge | strike_sacrifice | 3.9 % (2.9–5.3) | 964 | 268 | 293 | 402 | 1 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1006 | 355 | 291 | 323 | 37 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1041 | 0 | 892 | 141 | 8 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1021 | 871 | 0 | 144 | 6 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1008 | 203 | 187 | 618 | 0 |
| guard_mark_inside | strike_flank | 1.8 % (1.1–2.8) | 983 | 263 | 274 | 446 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1045 | 898 | 0 | 147 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 902 | 163 | 0 |
| guard_mark_inside | strike_sacrifice | 0.8 % (0.4–1.6) | 997 | 275 | 277 | 445 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1003 | 410 | 325 | 239 | 29 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1076 | 0 | 930 | 146 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 916 | 0 | 134 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1006 | 166 | 166 | 674 | 0 |
| guard_mirror | strike_flank | 8.5 % (6.9–10.4) | 915 | 259 | 223 | 433 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1016 | 868 | 0 | 141 | 7 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1043 | 0 | 900 | 128 | 15 |
| guard_mirror | strike_sacrifice | 0.3 % (0.1–0.9) | 997 | 237 | 200 | 560 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1067 | 326 | 318 | 387 | 36 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1050 | 0 | 901 | 133 | 16 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1025 | 888 | 0 | 129 | 8 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1011 | 343 | 373 | 295 | 0 |
| guard_field | strike_flank | 13.4 % (11.4–15.7) | 866 | 214 | 196 | 456 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1029 | 1014 | 0 | 15 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1058 | 0 | 1043 | 15 | 0 |
| guard_field | strike_sacrifice | 0.2 % (0.1–0.7) | 1002 | 339 | 317 | 346 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1068 | 300 | 226 | 527 | 15 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1051 | 0 | 1035 | 16 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1030 | 1015 | 0 | 15 | 0 |
| guard_mirror_z | strike_straight | 12.7 % (10.8–14.9) | 875 | 43 | 54 | 778 | 0 |
| guard_mirror_z | strike_flank | 56.5 % (53.4–59.5) | 435 | 56 | 57 | 322 | 0 |
| guard_mirror_z | strike_high | 17.1 % (14.9–19.6) | 831 | 5 | 1 | 825 | 0 |
| guard_mirror_z | strike_low | 16.2 % (14.0–18.6) | 838 | 0 | 7 | 831 | 0 |
| guard_mirror_z | strike_sacrifice | 18.9 % (16.6–21.4) | 811 | 104 | 95 | 612 | 0 |
| guard_mirror_z | strike_converge | 92.4 % (90.6–93.9) | 76 | 0 | 1 | 40 | 35 |
| guard_mirror_z | strike_late_low | 14.8 % (12.7–17.1) | 852 | 0 | 577 | 275 | 0 |
| guard_mirror_z | strike_late_high | 15.6 % (13.5–18.0) | 844 | 532 | 0 | 312 | 0 |
| guard_mark_edge_z | strike_straight | 13.6 % (11.6–15.9) | 866 | 52 | 51 | 763 | 0 |
| guard_mark_edge_z | strike_flank | 61.1 % (58.0–64.1) | 389 | 30 | 24 | 335 | 0 |
| guard_mark_edge_z | strike_high | 20.3 % (17.9–22.9) | 799 | 4 | 0 | 795 | 0 |
| guard_mark_edge_z | strike_low | 20.6 % (18.2–23.2) | 796 | 0 | 10 | 786 | 0 |
| guard_mark_edge_z | strike_sacrifice | 44.2 % (41.1–47.3) | 558 | 59 | 52 | 446 | 1 |
| guard_mark_edge_z | strike_converge | 90.1 % (88.1–91.8) | 99 | 0 | 0 | 68 | 31 |
| guard_mark_edge_z | strike_late_low | 19.3 % (17.0–21.9) | 809 | 0 | 566 | 243 | 0 |
| guard_mark_edge_z | strike_late_high | 19.8 % (17.4–22.4) | 803 | 503 | 0 | 300 | 0 |
| guard_field_z | strike_straight | 55.6 % (52.5–58.7) | 464 | 38 | 40 | 386 | 0 |
| guard_field_z | strike_flank | 87.3 % (85.1–89.2) | 130 | 55 | 60 | 15 | 0 |
| guard_field_z | strike_high | 78.1 % (75.4–80.6) | 219 | 10 | 0 | 209 | 0 |
| guard_field_z | strike_low | 76.4 % (73.7–78.9) | 236 | 0 | 14 | 222 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1022 | 239 | 168 | 615 | 0 |
| guard_field_z | strike_converge | 98.2 % (97.2–98.9) | 18 | 0 | 0 | 4 | 14 |
| guard_field_z | strike_late_low | 76.5 % (73.8–79.0) | 235 | 0 | 181 | 54 | 0 |
| guard_field_z | strike_late_high | 76.9 % (74.2–79.4) | 231 | 195 | 0 | 36 | 0 |

## Clips (videos/)

- videos/ratio_1v1_guard_parked_centre_v_strike_straight_reach.gif: 1v1 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 1v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v1_guard_field_z_v_strike_late_low_reach.gif: 2v1 guard_field_z v strike_late_low, clip game 0, reach at 4.3 s (0.07 MB)
- videos/ratio_2v1_guard_field_z_v_strike_late_low_hold.gif: 2v1 guard_field_z v strike_late_low, clip game 3, hold at 120.0 s (1.02 MB)
- videos/ratio_3v1_guard_mirror_z_v_strike_straight_hold.gif: 3v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.03 MB)
- 3v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (25 s)
- videos/ratio_4v1_guard_mirror_z_v_strike_straight_hold.gif: 4v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.06 MB)
- 4v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (31 s)
- videos/ratio_5v1_guard_mirror_z_v_strike_straight_hold.gif: 5v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.30 MB)
- 5v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (33 s)
- videos/ratio_1v2_guard_parked_centre_v_strike_straight_reach.gif: 1v2 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 1v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_reach.gif: 2v2 guard_field_z v strike_late_low, clip game 0, reach at 27.2 s (0.27 MB)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_hold.gif: 2v2 guard_field_z v strike_late_low, clip game 1, hold at 120.0 s (1.07 MB)
- videos/ratio_3v2_guard_field_z_v_strike_late_low_hold.gif: 3v2 guard_field_z v strike_late_low, clip game 0, hold at 120.0 s (1.49 MB)
- 3v2 guard_field_z v strike_late_low: no reach among the 4 clip games (27 s)
- videos/ratio_4v2_guard_field_z_v_strike_straight_hold.gif: 4v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.51 MB)
- videos/ratio_4v2_guard_field_z_v_strike_straight_reach.gif: 4v2 guard_field_z v strike_straight, clip game 2, reach at 33.6 s (0.42 MB)
- videos/ratio_5v2_guard_field_z_v_strike_straight_hold.gif: 5v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.25 MB)
- 5v2 guard_field_z v strike_straight: no reach among the 4 clip games (29 s)
- videos/ratio_1v3_guard_parked_centre_v_strike_straight_reach.gif: 1v3 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.05 MB)
- 1v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_2v3_guard_parked_centre_v_strike_straight_reach.gif: 2v3 guard_parked_centre v strike_straight, clip game 0, reach at 2.9 s (0.06 MB)
- 2v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (1 s)
- videos/ratio_3v3_guard_mirror_z_v_strike_sacrifice_reach.gif: 3v3 guard_mirror_z v strike_sacrifice, clip game 0, reach at 7.6 s (0.12 MB)
- 3v3 guard_mirror_z v strike_sacrifice: no hold among the 4 clip games (6 s)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_reach.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 3.0 s (0.06 MB)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_hold.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 1, hold at 120.0 s (1.51 MB)
- videos/ratio_5v3_guard_mark_edge_z_v_strike_straight_reach.gif: 5v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 4.3 s (0.08 MB)
- 5v3 guard_mark_edge_z v strike_straight: no hold among the 4 clip games (2 s)

## Figures

- figures/ratio_heatmap.png

