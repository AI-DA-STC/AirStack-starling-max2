# L2.11.2 Blocking game team-size ratio test (INFO): readings

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); the blocking game (tag off). Observed in the training simulator; nothing here is a flight result. Spec `ste_learning/drafts/RATIO_TEST_SPEC.md`; gate file sha256 `a33850ce577bf5aae781c3ab335ebe1f81d52d3ae075b2ef7871e3451ca0015e`; device cuda; 1000 games per cell.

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
| 2v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 3v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 4v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 5v1 | guard_mirror_z | strike_straight | 100.0 % (99.6–100.0) | defended | defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended | guard_mirror_z, strike_straight, 100.0 % (99.6–100.0), defended |
| 1v2 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v2 | guard_field_z | strike_late_low | 26.1 % (23.5–28.9) | not defended | not defended | guard_field_z, strike_straight, 34.0 % (31.1–37.0), not defended | guard_mirror_z, strike_low, 26.7 % (24.1–29.5), not defended |
| 3v2 | guard_field_z | strike_straight | 70.5 % (67.6–73.2) | defended | defended | guard_field_z, strike_straight, 70.5 % (67.6–73.2), defended | guard_field_z, strike_straight, 70.5 % (67.6–73.2), defended |
| 4v2 | guard_field_z | strike_straight | 85.1 % (82.8–87.2) | defended | defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended | guard_field_z, strike_straight, 85.1 % (82.8–87.2), defended |
| 5v2 | guard_field_z | strike_straight | 88.9 % (86.8–90.7) | defended | defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended | guard_field_z, strike_straight, 88.9 % (86.8–90.7), defended |
| 1v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 2v3 | guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | not defended | not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended | guard_parked_centre, strike_straight, 0.0 % (0.0–0.4), not defended |
| 3v3 | guard_mirror_z | strike_sacrifice | 6.1 % (4.8–7.8) | not defended | not defended | guard_mirror_z, strike_sacrifice, 6.1 % (4.8–7.8), not defended | guard_mirror_z, strike_sacrifice, 6.1 % (4.8–7.8), not defended |
| 4v3 | guard_mark_edge_z | strike_straight | 13.6 % (11.6–15.9) | not defended | not defended | guard_mark_edge_z, strike_straight, 13.6 % (11.6–15.9), not defended | guard_mark_edge_z, strike_straight, 13.6 % (11.6–15.9), not defended |
| 5v3 | guard_mark_edge_z | strike_straight | 15.4 % (13.3–17.8) | not defended | not defended | guard_mark_edge_z, strike_straight, 15.4 % (13.3–17.8), not defended | guard_mark_edge_z, strike_straight, 15.4 % (13.3–17.8), not defended |

## How the Strike drones got through

Each Strike drone that reached, at its closest 3-D approach to any Guard drone in its game: **clear** = no Guard drone within 1.10 + 0.5 m; **over** / **under** = in plan view inside the filter distance (1.10 m) of that Guard drone and at least 0.05 m above / below it; **around** = every other reach. Counts of reaching drones (share of them).

| Size | reaching drones, all cells | over | under | around | clear | best Guard's cells: over / under / around / clear of reaching |
|---|---|---|---|---|---|---|
| 1v1 | 51273 | 13445 (26.2 %) | 13669 (26.7 %) | 24159 (47.1 %) | 0 (0.0 %) | 2025 / 2028 / 1947 / 0 of 6000 |
| 2v1 | 32015 | 13192 (41.2 %) | 12978 (40.5 %) | 5845 (18.3 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 3v1 | 32298 | 13861 (42.9 %) | 13949 (43.2 %) | 4488 (13.9 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 4v1 | 29360 | 12550 (42.7 %) | 13399 (45.6 %) | 3411 (11.6 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 5v1 | 27052 | 11226 (41.5 %) | 13096 (48.4 %) | 2730 (10.1 %) | 0 (0.0 %) | 0 / 0 / 0 / 0 of 0 |
| 1v2 | 76816 | 7757 (10.1 %) | 7428 (9.7 %) | 42657 (55.5 %) | 18974 (24.7 %) | 2568 / 2539 / 4954 / 0 of 10061 |
| 2v2 | 67201 | 17930 (26.7 %) | 17938 (26.7 %) | 31255 (46.5 %) | 78 (0.1 %) | 286 / 356 / 3167 / 40 of 3849 |
| 3v2 | 59353 | 18458 (31.1 %) | 18386 (31.0 %) | 22440 (37.8 %) | 69 (0.1 %) | 253 / 278 / 969 / 1 of 1501 |
| 4v2 | 53126 | 18155 (34.2 %) | 18476 (34.8 %) | 16495 (31.0 %) | 0 (0.0 %) | 78 / 103 / 24 / 0 of 205 |
| 5v2 | 50483 | 19004 (37.6 %) | 18817 (37.3 %) | 12662 (25.1 %) | 0 (0.0 %) | 53 / 61 / 23 / 0 of 137 |
| 1v3 | 88819 | 7900 (8.9 %) | 7631 (8.6 %) | 43132 (48.6 %) | 30156 (34.0 %) | 2858 / 2800 / 5702 / 0 of 11360 |
| 2v3 | 79687 | 14007 (17.6 %) | 13680 (17.2 %) | 40867 (51.3 %) | 11133 (14.0 %) | 2803 / 2860 / 4607 / 0 of 10270 |
| 3v3 | 72245 | 19375 (26.8 %) | 19836 (27.5 %) | 32199 (44.6 %) | 835 (1.2 %) | 378 / 432 / 4697 / 0 of 5507 |
| 4v3 | 65235 | 20093 (30.8 %) | 20741 (31.8 %) | 24257 (37.2 %) | 144 (0.2 %) | 412 / 454 / 3741 / 0 of 4607 |
| 5v3 | 61861 | 21535 (34.8 %) | 21374 (34.6 %) | 18811 (30.4 %) | 141 (0.2 %) | 591 / 614 / 3545 / 19 of 4769 |

## How often the safety filter was busy

Over the finished games of all cells of a size: ticks on which the filter corrected any drone (busy), did not converge within its sweeps, or used its push-apart emergency action; and the games with at least one such tick.

| Size | games | busy ticks (share of game ticks) | games busy | unconverged ticks | games unconverged | emergency ticks | games with emergency |
|---|---|---|---|---|---|---|---|
| 1v1 | 54000 | 10202501 (70.4 %) | 52272 | 0 | 0 | 0 | 0 |
| 2v1 | 54000 | 55083694 (96.1 %) | 54000 | 0 | 0 | 0 | 0 |
| 3v1 | 54000 | 55509841 (97.4 %) | 54000 | 0 | 0 | 0 | 0 |
| 4v1 | 54000 | 62759899 (98.8 %) | 54000 | 0 | 0 | 0 | 0 |
| 5v1 | 54000 | 69156850 (99.0 %) | 54000 | 0 | 0 | 0 | 0 |
| 1v2 | 72000 | 4643603 (50.3 %) | 71461 | 0 | 0 | 0 | 0 |
| 2v2 | 72000 | 32022883 (89.0 %) | 71697 | 0 | 0 | 0 | 0 |
| 3v2 | 72000 | 45858367 (95.7 %) | 72000 | 0 | 0 | 0 | 0 |
| 4v2 | 72000 | 58112968 (98.0 %) | 72000 | 0 | 0 | 0 | 0 |
| 5v2 | 72000 | 62433893 (98.4 %) | 72000 | 32 | 26 | 0 | 0 |
| 1v3 | 72000 | 4666676 (52.0 %) | 71570 | 0 | 0 | 0 | 0 |
| 2v3 | 72000 | 7127020 (69.2 %) | 71914 | 0 | 0 | 0 | 0 |
| 3v3 | 72000 | 26991362 (90.6 %) | 72000 | 0 | 0 | 0 | 0 |
| 4v3 | 72000 | 37039145 (96.6 %) | 72000 | 0 | 0 | 0 | 0 |
| 5v3 | 72000 | 41460946 (97.7 %) | 72000 | 4 | 3 | 0 | 0 |

## T70's tag-off cells (INFO, not a control)

Not compared: no [read] t70_reference.

## Every cell

### 1v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 13 | 14 | 973 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 12 | 14 | 974 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 4 | 8 | 988 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 51 | 34 | 915 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 573 | 0 | 427 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 574 | 426 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 571 | 429 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 589 | 0 | 411 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1000 | 77 | 75 | 848 | 0 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1000 | 74 | 64 | 862 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1000 | 63 | 61 | 876 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1000 | 48 | 64 | 888 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1000 | 73 | 75 | 852 | 0 |
| guard_mirror | strike_flank | 0.9 % (0.5–1.7) | 991 | 35 | 38 | 918 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 77 | 58 | 865 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 54 | 78 | 868 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mirror_z | strike_flank | 82.6 % (80.1–84.8) | 174 | 0 | 0 | 174 | 0 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 2 | 0 | 998 | 0 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 3 | 997 | 0 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 651 | 349 | 0 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 592 | 0 | 408 | 0 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mark_edge_z | strike_flank | 94.6 % (93.0–95.8) | 54 | 0 | 0 | 54 | 0 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 1 | 0 | 999 | 0 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 652 | 348 | 0 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 554 | 0 | 446 | 0 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field_z | strike_flank | 94.6 % (93.0–95.8) | 54 | 0 | 0 | 54 | 0 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1000 | 0 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1 | 999 | 0 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 634 | 366 | 0 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 551 | 0 | 449 | 0 |

### 2v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 16 | 14 | 970 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 29 | 27 | 944 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 31 | 26 | 943 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 165 | 179 | 656 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 3.5 % (2.5–4.8) | 965 | 223 | 180 | 562 | 0 |
| guard_mark_edge | strike_flank | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 1.4 % (0.8–2.3) | 986 | 175 | 129 | 682 | 0 |
| guard_mark_inside | strike_flank | 95.1 % (93.6–96.3) | 49 | 4 | 14 | 31 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 1.0 % (0.5–1.8) | 990 | 296 | 203 | 491 | 0 |
| guard_mirror | strike_flank | 98.7 % (97.8–99.2) | 13 | 2 | 4 | 7 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 250 | 201 | 549 | 0 |
| guard_field | strike_flank | 99.2 % (98.4–99.6) | 8 | 1 | 1 | 6 | 0 |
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
| guard_mark_edge_z | strike_flank | 99.7 % (99.1–99.9) | 3 | 0 | 0 | 3 | 0 |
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

### 3v1

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 27 | 23 | 950 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 41 | 37 | 922 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 56 | 41 | 903 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 232 | 196 | 572 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 6.2 % (4.9–7.9) | 938 | 394 | 397 | 147 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 6.8 % (5.4–8.5) | 932 | 232 | 254 | 446 | 0 |
| guard_mark_inside | strike_flank | 54.5 % (51.4–57.6) | 455 | 108 | 156 | 191 | 0 |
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
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1000 | 390 | 428 | 182 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 58 | 54 | 888 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 80 | 76 | 844 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 75 | 76 | 849 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 232 | 199 | 569 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 70.9 % (68.0–73.6) | 291 | 142 | 138 | 11 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 33.0 % (30.2–36.0) | 670 | 670 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_edge | strike_late_high | 31.3 % (28.5–34.2) | 687 | 687 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 52.9 % (49.8–56.0) | 471 | 141 | 183 | 147 | 0 |
| guard_mark_inside | strike_flank | 99.4 % (98.7–99.7) | 6 | 3 | 2 | 1 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.1 % (0.0–0.6) | 999 | 999 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 51.5 % (48.4–54.6) | 485 | 242 | 229 | 14 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 5.7 % (4.4–7.3) | 943 | 943 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_mirror | strike_late_high | 14.6 % (12.5–16.9) | 854 | 854 | 0 | 0 | 0 |
| guard_field | strike_straight | 4.6 % (3.5–6.1) | 954 | 424 | 442 | 88 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1000 | 120 | 112 | 768 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1000 | 97 | 110 | 793 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1000 | 318 | 199 | 483 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1000 | 302 | 222 | 476 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1000 | 0 | 1000 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1000 | 1000 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 97.4 % (96.2–98.2) | 26 | 10 | 16 | 0 | 0 |
| guard_mark_edge | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | strike_high | 80.1 % (77.5–82.5) | 199 | 199 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 22.1 % (19.6–24.8) | 779 | 0 | 779 | 0 | 0 |
| guard_mark_edge | strike_late_low | 12.8 % (10.9–15.0) | 872 | 0 | 872 | 0 | 0 |
| guard_mark_edge | strike_late_high | 76.4 % (73.7–78.9) | 236 | 236 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 21.5 % (19.1–24.2) | 785 | 369 | 331 | 85 | 0 |
| guard_mark_inside | strike_flank | 99.8 % (99.3–99.9) | 2 | 0 | 2 | 0 | 0 |
| guard_mark_inside | strike_high | 0.2 % (0.1–0.7) | 998 | 976 | 22 | 0 | 0 |
| guard_mark_inside | strike_low | 0.4 % (0.2–1.0) | 996 | 8 | 988 | 0 | 0 |
| guard_mark_inside | strike_late_low | 1.3 % (0.8–2.2) | 987 | 28 | 959 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.9 % (0.5–1.7) | 991 | 951 | 39 | 1 | 0 |
| guard_mirror | strike_straight | 82.7 % (80.2–84.9) | 173 | 62 | 105 | 6 | 0 |
| guard_mirror | strike_flank | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | strike_high | 41.3 % (38.3–44.4) | 587 | 587 | 0 | 0 | 0 |
| guard_mirror | strike_low | 3.1 % (2.2–4.4) | 969 | 0 | 969 | 0 | 0 |
| guard_mirror | strike_late_low | 3.4 % (2.4–4.7) | 966 | 0 | 966 | 0 | 0 |
| guard_mirror | strike_late_high | 45.7 % (42.6–48.8) | 543 | 543 | 0 | 0 | 0 |
| guard_field | strike_straight | 5.7 % (4.4–7.3) | 943 | 420 | 405 | 118 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1385 | 23 | 32 | 1330 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1121 | 23 | 16 | 1082 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1224 | 1224 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1227 | 0 | 1227 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1021 | 22 | 17 | 982 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1565 | 1 | 4 | 1560 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 1243 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1275 | 1275 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1241 | 11 | 14 | 1202 | 14 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1067 | 27 | 16 | 1018 | 6 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1190 | 620 | 0 | 463 | 107 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1225 | 0 | 663 | 384 | 178 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1016 | 18 | 11 | 966 | 21 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1323 | 4 | 4 | 646 | 669 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1216 | 0 | 661 | 372 | 183 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 643 | 0 | 443 | 96 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1031 | 20 | 12 | 999 | 0 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1004 | 29 | 23 | 814 | 138 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1052 | 366 | 0 | 125 | 561 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1040 | 0 | 312 | 92 | 636 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 62 | 48 | 870 | 20 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1 | 999 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1045 | 0 | 321 | 89 | 635 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 382 | 0 | 124 | 544 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1031 | 18 | 14 | 999 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1006 | 29 | 28 | 949 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1045 | 554 | 0 | 232 | 259 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1046 | 0 | 523 | 134 | 389 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 63 | 57 | 872 | 8 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 534 | 142 | 380 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1056 | 580 | 0 | 245 | 231 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1035 | 14 | 14 | 1006 | 1 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1003 | 28 | 50 | 654 | 271 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1050 | 366 | 0 | 127 | 557 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 296 | 106 | 640 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 46 | 57 | 832 | 66 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1009 | 6 | 3 | 26 | 974 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1061 | 0 | 327 | 116 | 618 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1049 | 382 | 0 | 133 | 534 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1024 | 12 | 14 | 997 | 1 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1000 | 30 | 30 | 703 | 237 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1005 | 232 | 0 | 88 | 685 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1008 | 0 | 192 | 74 | 742 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 48 | 56 | 760 | 137 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1008 | 0 | 191 | 81 | 736 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1019 | 250 | 0 | 96 | 673 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1039 | 11 | 7 | 1021 | 0 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1006 | 43 | 41 | 655 | 267 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1037 | 1 | 0 | 1017 | 19 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1053 | 0 | 0 | 1044 | 9 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 5 | 0 | 933 | 62 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1 | 999 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1046 | 0 | 107 | 938 | 1 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1040 | 84 | 0 | 956 | 0 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1036 | 9 | 7 | 1019 | 1 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1004 | 22 | 23 | 830 | 129 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1035 | 0 | 0 | 1009 | 26 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1037 | 0 | 0 | 1022 | 15 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 0 | 2 | 968 | 30 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 1 | 999 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1043 | 0 | 114 | 928 | 1 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1043 | 85 | 0 | 958 | 0 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1011 | 4 | 6 | 998 | 3 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1005 | 17 | 16 | 727 | 245 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1015 | 0 | 0 | 970 | 45 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1017 | 0 | 0 | 983 | 34 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 0 | 3 | 859 | 138 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 0 | 1000 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1025 | 0 | 92 | 929 | 4 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1026 | 68 | 0 | 957 | 1 |

### 2v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1192 | 26 | 27 | 1139 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1011 | 125 | 130 | 756 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1203 | 1203 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 1241 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 12 | 26 | 971 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1364 | 16 | 15 | 1333 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1223 | 0 | 1223 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1215 | 1215 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1134 | 25 | 19 | 1090 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1004 | 168 | 166 | 670 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1138 | 1138 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1192 | 0 | 1192 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 82 | 48 | 871 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1364 | 33 | 37 | 1294 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1183 | 0 | 1183 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1133 | 1133 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1056 | 101 | 117 | 838 | 0 |
| guard_mark_edge | strike_flank | 1.2 % (0.7–2.1) | 995 | 200 | 206 | 589 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1066 | 1066 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1068 | 0 | 1068 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 162 | 169 | 675 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1357 | 326 | 338 | 693 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1056 | 0 | 1056 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1064 | 1064 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1057 | 183 | 107 | 767 | 0 |
| guard_mark_inside | strike_flank | 0.3 % (0.1–0.9) | 1009 | 147 | 148 | 714 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1092 | 1092 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1102 | 0 | 1102 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 263 | 131 | 612 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1160 | 431 | 373 | 356 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1090 | 0 | 1090 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1083 | 1083 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1055 | 115 | 111 | 829 | 0 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1004 | 167 | 177 | 660 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1041 | 1041 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1063 | 0 | 1063 | 0 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 194 | 179 | 637 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1284 | 283 | 326 | 675 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1059 | 0 | 1059 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 1050 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1006 | 151 | 148 | 707 | 0 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1002 | 210 | 183 | 609 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1029 | 1029 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1044 | 0 | 1044 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 212 | 185 | 574 | 32 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1392 | 308 | 248 | 830 | 6 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1036 | 0 | 1036 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 1036 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 30.3 % (27.5–33.2) | 756 | 12 | 7 | 737 | 0 |
| guard_mirror_z | strike_flank | 37.1 % (34.2–40.1) | 635 | 115 | 68 | 452 | 0 |
| guard_mirror_z | strike_high | 27.6 % (24.9–30.5) | 753 | 1 | 0 | 752 | 0 |
| guard_mirror_z | strike_low | 26.7 % (24.1–29.5) | 764 | 0 | 0 | 764 | 0 |
| guard_mirror_z | strike_sacrifice | 37.3 % (34.4–40.3) | 637 | 15 | 12 | 610 | 0 |
| guard_mirror_z | strike_converge | 92.8 % (91.0–94.2) | 87 | 1 | 1 | 85 | 0 |
| guard_mirror_z | strike_late_low | 25.2 % (22.6–28.0) | 792 | 0 | 192 | 600 | 0 |
| guard_mirror_z | strike_late_high | 26.6 % (24.0–29.4) | 772 | 144 | 0 | 628 | 0 |
| guard_mark_edge_z | strike_straight | 18.0 % (15.7–20.5) | 871 | 11 | 7 | 853 | 0 |
| guard_mark_edge_z | strike_flank | 77.8 % (75.1–80.3) | 233 | 15 | 15 | 203 | 0 |
| guard_mark_edge_z | strike_high | 15.3 % (13.2–17.7) | 880 | 3 | 0 | 877 | 0 |
| guard_mark_edge_z | strike_low | 14.3 % (12.3–16.6) | 900 | 0 | 1 | 899 | 0 |
| guard_mark_edge_z | strike_sacrifice | 59.4 % (56.3–62.4) | 412 | 10 | 15 | 387 | 0 |
| guard_mark_edge_z | strike_converge | 93.5 % (91.8–94.9) | 87 | 0 | 0 | 87 | 0 |
| guard_mark_edge_z | strike_late_low | 13.6 % (11.6–15.9) | 905 | 0 | 293 | 612 | 0 |
| guard_mark_edge_z | strike_late_high | 14.6 % (12.5–16.9) | 880 | 227 | 0 | 653 | 0 |
| guard_field_z | strike_straight | 34.0 % (31.1–37.0) | 660 | 1 | 2 | 657 | 0 |
| guard_field_z | strike_flank | 95.5 % (94.0–96.6) | 49 | 10 | 13 | 26 | 0 |
| guard_field_z | strike_high | 28.2 % (25.5–31.1) | 718 | 0 | 0 | 718 | 0 |
| guard_field_z | strike_low | 26.4 % (23.8–29.2) | 736 | 0 | 0 | 736 | 0 |
| guard_field_z | strike_sacrifice | 78.8 % (76.2–81.2) | 212 | 0 | 0 | 172 | 40 |
| guard_field_z | strike_converge | 99.2 % (98.4–99.6) | 8 | 0 | 0 | 8 | 0 |
| guard_field_z | strike_late_low | 26.1 % (23.5–28.9) | 739 | 0 | 341 | 398 | 0 |
| guard_field_z | strike_late_high | 27.4 % (24.7–30.2) | 727 | 275 | 0 | 452 | 0 |

### 3v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1092 | 23 | 20 | 1049 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1010 | 212 | 193 | 605 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1162 | 1162 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1193 | 0 | 1193 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1007 | 24 | 34 | 949 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1024 | 11 | 8 | 1005 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1209 | 0 | 1209 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1178 | 1178 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1079 | 29 | 27 | 1023 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1009 | 281 | 238 | 490 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1118 | 1118 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1149 | 0 | 1149 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 64 | 53 | 887 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1004 | 11 | 10 | 983 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1186 | 0 | 1186 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1116 | 1116 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1002 | 182 | 166 | 654 | 0 |
| guard_mark_edge | strike_flank | 8.5 % (6.9–10.4) | 915 | 208 | 195 | 512 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1013 | 1010 | 0 | 3 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1019 | 0 | 1016 | 3 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 301 | 315 | 384 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1018 | 327 | 300 | 379 | 12 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1021 | 0 | 1018 | 3 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 1012 | 0 | 2 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1004 | 197 | 168 | 639 | 0 |
| guard_mark_inside | strike_flank | 0.9 % (0.5–1.7) | 991 | 222 | 209 | 560 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1034 | 1034 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1057 | 0 | 1057 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 239 | 247 | 515 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1000 | 336 | 324 | 333 | 7 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1057 | 0 | 1057 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1035 | 1035 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1005 | 226 | 184 | 595 | 0 |
| guard_mirror | strike_flank | 6.5 % (5.1–8.2) | 935 | 233 | 236 | 466 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1031 | 1025 | 0 | 6 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 1037 | 5 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 271 | 243 | 487 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1052 | 350 | 283 | 405 | 14 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1034 | 0 | 1026 | 8 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1027 | 1024 | 0 | 3 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1005 | 272 | 270 | 463 | 0 |
| guard_field | strike_flank | 0.3 % (0.1–0.9) | 997 | 252 | 209 | 536 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1008 | 1008 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1024 | 0 | 1024 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 335 | 327 | 336 | 2 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1061 | 245 | 200 | 616 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1012 | 0 | 1012 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 35.8 % (32.9–38.8) | 642 | 36 | 42 | 564 | 0 |
| guard_mirror_z | strike_flank | 78.0 % (75.3–80.5) | 220 | 44 | 22 | 154 | 0 |
| guard_mirror_z | strike_high | 39.6 % (36.6–42.7) | 609 | 2 | 0 | 607 | 0 |
| guard_mirror_z | strike_low | 39.9 % (36.9–43.0) | 603 | 0 | 2 | 601 | 0 |
| guard_mirror_z | strike_sacrifice | 65.1 % (62.1–68.0) | 349 | 14 | 13 | 321 | 1 |
| guard_mirror_z | strike_converge | 88.7 % (86.6–90.5) | 113 | 0 | 2 | 90 | 21 |
| guard_mirror_z | strike_late_low | 38.9 % (35.9–42.0) | 617 | 0 | 230 | 387 | 0 |
| guard_mirror_z | strike_late_high | 39.6 % (36.6–42.7) | 609 | 202 | 0 | 407 | 0 |
| guard_mark_edge_z | strike_straight | 28.9 % (26.2–31.8) | 714 | 44 | 36 | 634 | 0 |
| guard_mark_edge_z | strike_flank | 72.3 % (69.4–75.0) | 277 | 23 | 24 | 230 | 0 |
| guard_mark_edge_z | strike_high | 30.4 % (27.6–33.3) | 698 | 0 | 0 | 698 | 0 |
| guard_mark_edge_z | strike_low | 30.4 % (27.6–33.3) | 699 | 0 | 1 | 698 | 0 |
| guard_mark_edge_z | strike_sacrifice | 76.2 % (73.5–78.7) | 239 | 22 | 14 | 202 | 1 |
| guard_mark_edge_z | strike_converge | 89.9 % (87.9–91.6) | 101 | 1 | 0 | 90 | 10 |
| guard_mark_edge_z | strike_late_low | 30.0 % (27.2–32.9) | 704 | 0 | 278 | 426 | 0 |
| guard_mark_edge_z | strike_late_high | 30.7 % (27.9–33.6) | 696 | 237 | 1 | 458 | 0 |
| guard_field_z | strike_straight | 70.5 % (67.6–73.2) | 306 | 34 | 35 | 237 | 0 |
| guard_field_z | strike_flank | 95.7 % (94.3–96.8) | 49 | 19 | 19 | 11 | 0 |
| guard_field_z | strike_high | 73.6 % (70.8–76.2) | 264 | 0 | 0 | 264 | 0 |
| guard_field_z | strike_low | 72.3 % (69.4–75.0) | 277 | 0 | 0 | 277 | 0 |
| guard_field_z | strike_sacrifice | 94.9 % (93.4–96.1) | 51 | 3 | 3 | 44 | 1 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 71.5 % (68.6–74.2) | 285 | 0 | 221 | 64 | 0 |
| guard_field_z | strike_late_high | 73.1 % (70.3–75.8) | 269 | 197 | 0 | 72 | 0 |

### 4v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1026 | 44 | 45 | 937 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1011 | 232 | 222 | 557 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1085 | 1085 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1161 | 0 | 1161 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 80 | 58 | 864 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1134 | 66 | 69 | 999 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1170 | 0 | 1170 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1096 | 1096 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1022 | 61 | 49 | 912 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1012 | 272 | 277 | 463 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1072 | 1072 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1143 | 0 | 1143 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 170 | 105 | 725 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1164 | 82 | 67 | 1015 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1164 | 0 | 1164 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1101 | 1101 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 1.5 % (0.9–2.5) | 985 | 244 | 256 | 485 | 0 |
| guard_mark_edge | strike_flank | 67.7 % (64.7–70.5) | 323 | 89 | 110 | 124 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1020 | 1020 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1025 | 0 | 1025 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 33.5 % (30.6–36.5) | 665 | 218 | 205 | 242 | 0 |
| guard_mark_edge | strike_converge | 70.2 % (67.3–73.0) | 308 | 139 | 125 | 44 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1028 | 0 | 1028 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1013 | 1013 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 2.2 % (1.5–3.3) | 984 | 288 | 262 | 434 | 0 |
| guard_mark_inside | strike_flank | 29.5 % (26.8–32.4) | 708 | 205 | 274 | 229 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1023 | 1023 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1041 | 0 | 1041 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 11.6 % (9.8–13.7) | 884 | 306 | 310 | 268 | 0 |
| guard_mark_inside | strike_converge | 89.6 % (87.6–91.3) | 105 | 41 | 44 | 20 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1049 | 0 | 1049 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1020 | 1020 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.2 % (0.1–0.7) | 1000 | 254 | 263 | 483 | 0 |
| guard_mirror | strike_flank | 53.6 % (50.5–56.7) | 464 | 96 | 81 | 287 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1012 | 1012 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1014 | 0 | 1014 | 0 | 0 |
| guard_mirror | strike_sacrifice | 8.3 % (6.7–10.2) | 917 | 272 | 233 | 412 | 0 |
| guard_mirror | strike_converge | 18.7 % (16.4–21.2) | 917 | 392 | 332 | 193 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1022 | 0 | 1022 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1008 | 306 | 356 | 346 | 0 |
| guard_field | strike_flank | 96.3 % (94.9–97.3) | 37 | 20 | 12 | 5 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1025 | 1025 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1048 | 0 | 1048 | 0 | 0 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 346 | 322 | 332 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1123 | 326 | 333 | 464 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1047 | 0 | 1047 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1024 | 1024 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 32.5 % (29.7–35.5) | 675 | 46 | 40 | 589 | 0 |
| guard_mirror_z | strike_flank | 73.5 % (70.7–76.1) | 265 | 0 | 3 | 262 | 0 |
| guard_mirror_z | strike_high | 34.6 % (31.7–37.6) | 654 | 6 | 0 | 648 | 0 |
| guard_mirror_z | strike_low | 34.1 % (31.2–37.1) | 659 | 1 | 2 | 656 | 0 |
| guard_mirror_z | strike_sacrifice | 55.9 % (52.8–58.9) | 441 | 18 | 19 | 404 | 0 |
| guard_mirror_z | strike_converge | 99.1 % (98.3–99.5) | 10 | 1 | 0 | 9 | 0 |
| guard_mirror_z | strike_late_low | 30.9 % (28.1–33.8) | 691 | 0 | 477 | 214 | 0 |
| guard_mirror_z | strike_late_high | 31.4 % (28.6–34.3) | 686 | 477 | 0 | 209 | 0 |
| guard_mark_edge_z | strike_straight | 33.8 % (30.9–36.8) | 662 | 29 | 41 | 592 | 0 |
| guard_mark_edge_z | strike_flank | 79.6 % (77.0–82.0) | 204 | 8 | 4 | 192 | 0 |
| guard_mark_edge_z | strike_high | 41.6 % (38.6–44.7) | 584 | 2 | 1 | 581 | 0 |
| guard_mark_edge_z | strike_low | 40.6 % (37.6–43.7) | 594 | 0 | 3 | 591 | 0 |
| guard_mark_edge_z | strike_sacrifice | 65.3 % (62.3–68.2) | 347 | 21 | 20 | 306 | 0 |
| guard_mark_edge_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge_z | strike_late_low | 37.0 % (34.1–40.0) | 630 | 1 | 441 | 188 | 0 |
| guard_mark_edge_z | strike_late_high | 39.0 % (36.0–42.1) | 610 | 420 | 0 | 190 | 0 |
| guard_field_z | strike_straight | 85.1 % (82.8–87.2) | 153 | 54 | 79 | 20 | 0 |
| guard_field_z | strike_flank | 95.5 % (94.0–96.6) | 49 | 23 | 24 | 2 | 0 |
| guard_field_z | strike_high | 99.9 % (99.4–100.0) | 1 | 0 | 0 | 1 | 0 |
| guard_field_z | strike_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_sacrifice | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_converge | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_low | 100.0 % (99.6–100.0) | 0 | 0 | 0 | 0 | 0 |
| guard_field_z | strike_late_high | 99.8 % (99.3–99.9) | 2 | 1 | 0 | 1 | 0 |

### 5v2

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1020 | 125 | 104 | 791 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1008 | 246 | 236 | 526 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1077 | 0 | 1077 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 134 | 135 | 736 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1019 | 116 | 138 | 765 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1081 | 0 | 1081 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1045 | 1045 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1014 | 390 | 256 | 368 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1001 | 336 | 288 | 377 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1044 | 1044 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1055 | 0 | 1055 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 418 | 249 | 334 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1014 | 304 | 302 | 408 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1066 | 0 | 1066 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1033 | 1033 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 1.9 % (1.2–2.9) | 984 | 277 | 282 | 425 | 0 |
| guard_mark_edge | strike_flank | 84.9 % (82.5–87.0) | 151 | 39 | 48 | 64 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1011 | 1011 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 1016 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 39.6 % (36.6–42.7) | 604 | 205 | 218 | 181 | 0 |
| guard_mark_edge | strike_converge | 77.5 % (74.8–80.0) | 227 | 100 | 89 | 38 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1020 | 0 | 1020 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1012 | 1012 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 1.9 % (1.2–2.9) | 987 | 285 | 287 | 415 | 0 |
| guard_mark_inside | strike_flank | 39.0 % (36.0–42.1) | 610 | 220 | 256 | 134 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1018 | 1018 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1034 | 0 | 1034 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 11.5 % (9.7–13.6) | 885 | 314 | 293 | 278 | 0 |
| guard_mark_inside | strike_converge | 85.6 % (83.3–87.6) | 145 | 55 | 54 | 36 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1029 | 0 | 1029 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1017 | 1017 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.4 % (0.2–1.0) | 996 | 275 | 280 | 441 | 0 |
| guard_mirror | strike_flank | 68.4 % (65.5–71.2) | 316 | 80 | 74 | 162 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1010 | 1010 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1016 | 0 | 1016 | 0 | 0 |
| guard_mirror | strike_sacrifice | 11.4 % (9.6–13.5) | 886 | 248 | 248 | 390 | 0 |
| guard_mirror | strike_converge | 28.3 % (25.6–31.2) | 769 | 347 | 319 | 103 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1018 | 0 | 1018 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1007 | 1007 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1013 | 386 | 409 | 218 | 0 |
| guard_field | strike_flank | 99.4 % (98.7–99.7) | 6 | 2 | 3 | 1 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1019 | 1019 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_sacrifice | 3.5 % (2.5–4.8) | 965 | 408 | 384 | 173 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1026 | 436 | 373 | 217 | 0 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1031 | 0 | 1031 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1014 | 1014 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 42.3 % (39.3–45.4) | 577 | 50 | 49 | 478 | 0 |
| guard_mirror_z | strike_flank | 78.7 % (76.1–81.1) | 213 | 24 | 23 | 166 | 0 |
| guard_mirror_z | strike_high | 39.9 % (36.9–43.0) | 601 | 8 | 0 | 593 | 0 |
| guard_mirror_z | strike_low | 39.3 % (36.3–42.4) | 607 | 0 | 8 | 599 | 0 |
| guard_mirror_z | strike_sacrifice | 63.2 % (60.2–66.1) | 368 | 26 | 30 | 312 | 0 |
| guard_mirror_z | strike_converge | 97.2 % (96.0–98.1) | 28 | 0 | 0 | 28 | 0 |
| guard_mirror_z | strike_late_low | 35.0 % (32.1–38.0) | 650 | 1 | 382 | 267 | 0 |
| guard_mirror_z | strike_late_high | 35.6 % (32.7–38.6) | 644 | 370 | 0 | 274 | 0 |
| guard_mark_edge_z | strike_straight | 45.3 % (42.2–48.4) | 547 | 48 | 52 | 447 | 0 |
| guard_mark_edge_z | strike_flank | 90.1 % (88.1–91.8) | 99 | 8 | 1 | 90 | 0 |
| guard_mark_edge_z | strike_high | 44.5 % (41.4–47.6) | 555 | 5 | 1 | 549 | 0 |
| guard_mark_edge_z | strike_low | 43.3 % (40.3–46.4) | 567 | 0 | 8 | 559 | 0 |
| guard_mark_edge_z | strike_sacrifice | 73.9 % (71.1–76.5) | 261 | 26 | 26 | 209 | 0 |
| guard_mark_edge_z | strike_converge | 98.3 % (97.3–98.9) | 17 | 0 | 0 | 17 | 0 |
| guard_mark_edge_z | strike_late_low | 39.4 % (36.4–42.5) | 606 | 0 | 377 | 229 | 0 |
| guard_mark_edge_z | strike_late_high | 41.1 % (38.1–44.2) | 589 | 348 | 0 | 241 | 0 |
| guard_field_z | strike_straight | 88.9 % (86.8–90.7) | 117 | 45 | 50 | 22 | 0 |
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
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1541 | 30 | 43 | 1468 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1167 | 21 | 17 | 1129 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1380 | 1380 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1344 | 0 | 1343 | 1 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1028 | 17 | 17 | 994 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 2118 | 2 | 6 | 2110 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1374 | 0 | 1374 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1408 | 1408 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1452 | 34 | 32 | 1297 | 89 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1193 | 12 | 9 | 1143 | 29 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1312 | 630 | 0 | 362 | 320 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1347 | 0 | 692 | 288 | 367 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1029 | 9 | 14 | 970 | 36 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1657 | 3 | 2 | 818 | 834 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1359 | 0 | 702 | 284 | 373 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1317 | 635 | 0 | 382 | 300 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1349 | 27 | 36 | 1042 | 244 |
| guard_mark_edge | strike_flank | 0.0 % (0.0–0.4) | 1082 | 14 | 13 | 794 | 261 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1239 | 343 | 0 | 182 | 714 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1241 | 0 | 314 | 116 | 811 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 41 | 42 | 877 | 43 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1112 | 0 | 0 | 0 | 1112 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 306 | 134 | 803 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1261 | 361 | 0 | 186 | 714 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1361 | 37 | 38 | 1213 | 73 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1071 | 27 | 19 | 999 | 26 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1283 | 616 | 0 | 210 | 457 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1239 | 0 | 555 | 136 | 548 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 34 | 45 | 901 | 21 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1260 | 0 | 0 | 0 | 1260 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1257 | 0 | 565 | 154 | 538 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1265 | 608 | 0 | 217 | 440 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1332 | 25 | 26 | 1048 | 233 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1090 | 15 | 12 | 649 | 414 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1244 | 370 | 0 | 162 | 712 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1261 | 0 | 307 | 132 | 822 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 29 | 46 | 846 | 82 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1126 | 2 | 3 | 18 | 1103 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1246 | 0 | 294 | 132 | 820 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1251 | 365 | 0 | 185 | 701 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1333 | 12 | 27 | 853 | 441 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1121 | 8 | 12 | 626 | 475 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1251 | 203 | 0 | 124 | 924 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1229 | 0 | 148 | 101 | 980 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 27 | 42 | 693 | 243 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1085 | 0 | 0 | 17 | 1068 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1245 | 0 | 146 | 116 | 983 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1256 | 210 | 0 | 117 | 929 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1332 | 20 | 15 | 1079 | 218 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1079 | 13 | 7 | 648 | 411 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1263 | 3 | 0 | 1017 | 243 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1224 | 0 | 2 | 1025 | 197 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 0 | 0 | 932 | 72 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1075 | 0 | 0 | 0 | 1075 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1252 | 0 | 111 | 985 | 156 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1225 | 84 | 0 | 981 | 160 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1332 | 18 | 10 | 1057 | 247 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1060 | 19 | 25 | 777 | 239 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1243 | 3 | 0 | 996 | 244 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1228 | 0 | 5 | 984 | 239 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1000 | 4 | 0 | 954 | 42 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1102 | 0 | 0 | 0 | 1102 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1249 | 0 | 111 | 952 | 186 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1269 | 81 | 0 | 980 | 208 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1345 | 9 | 4 | 887 | 445 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1125 | 8 | 9 | 634 | 474 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1246 | 3 | 0 | 805 | 438 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1225 | 0 | 0 | 825 | 400 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 0 | 0 | 748 | 257 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1091 | 0 | 0 | 14 | 1077 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1243 | 0 | 85 | 832 | 326 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1231 | 80 | 0 | 794 | 357 |

### 2v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1358 | 34 | 36 | 1288 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1007 | 64 | 69 | 874 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1335 | 1333 | 0 | 2 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1340 | 0 | 1338 | 2 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1026 | 20 | 24 | 982 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1462 | 5 | 2 | 1455 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1395 | 0 | 1391 | 4 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1347 | 1347 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1258 | 31 | 27 | 1200 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1008 | 141 | 122 | 745 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1246 | 1241 | 0 | 5 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1290 | 0 | 1287 | 3 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 68 | 34 | 902 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1247 | 1 | 4 | 1242 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1292 | 0 | 1290 | 2 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1278 | 1278 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1127 | 49 | 44 | 1026 | 8 |
| guard_mark_edge | strike_flank | 0.4 % (0.2–1.0) | 1008 | 72 | 110 | 808 | 18 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1145 | 792 | 0 | 174 | 179 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 746 | 139 | 260 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1013 | 127 | 142 | 726 | 18 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1017 | 7 | 11 | 61 | 938 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 773 | 147 | 245 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1156 | 830 | 0 | 158 | 168 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1153 | 90 | 72 | 991 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1015 | 101 | 104 | 810 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1154 | 1034 | 0 | 108 | 12 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1147 | 0 | 1011 | 93 | 43 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1014 | 161 | 132 | 721 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1029 | 12 | 14 | 49 | 954 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1165 | 0 | 1038 | 83 | 44 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1183 | 1098 | 0 | 74 | 11 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1125 | 53 | 53 | 1007 | 12 |
| guard_mirror | strike_flank | 0.4 % (0.2–1.0) | 1011 | 118 | 126 | 757 | 10 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1131 | 791 | 0 | 167 | 173 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1128 | 0 | 710 | 165 | 253 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1011 | 98 | 97 | 789 | 27 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1046 | 24 | 19 | 147 | 856 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1129 | 0 | 704 | 182 | 243 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1166 | 859 | 0 | 137 | 170 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1007 | 20 | 18 | 905 | 64 |
| guard_field | strike_flank | 0.0 % (0.0–0.4) | 1001 | 159 | 165 | 606 | 71 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1009 | 375 | 0 | 184 | 450 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1011 | 0 | 339 | 136 | 536 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 197 | 203 | 543 | 60 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1010 | 0 | 343 | 145 | 522 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1010 | 383 | 0 | 190 | 437 |
| guard_mirror_z | strike_straight | 0.0 % (0.0–0.4) | 1132 | 32 | 23 | 1067 | 10 |
| guard_mirror_z | strike_flank | 0.0 % (0.0–0.4) | 1013 | 106 | 120 | 776 | 11 |
| guard_mirror_z | strike_high | 0.0 % (0.0–0.4) | 1099 | 2 | 1 | 1080 | 16 |
| guard_mirror_z | strike_low | 0.0 % (0.0–0.4) | 1114 | 0 | 0 | 1102 | 12 |
| guard_mirror_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 52 | 57 | 876 | 25 |
| guard_mirror_z | strike_converge | 0.0 % (0.0–0.4) | 1014 | 0 | 0 | 107 | 907 |
| guard_mirror_z | strike_late_low | 0.0 % (0.0–0.4) | 1139 | 0 | 179 | 953 | 7 |
| guard_mirror_z | strike_late_high | 0.0 % (0.0–0.4) | 1113 | 134 | 0 | 971 | 8 |
| guard_mark_edge_z | strike_straight | 0.0 % (0.0–0.4) | 1131 | 18 | 29 | 1074 | 10 |
| guard_mark_edge_z | strike_flank | 0.0 % (0.0–0.4) | 1015 | 92 | 83 | 825 | 15 |
| guard_mark_edge_z | strike_high | 0.0 % (0.0–0.4) | 1106 | 0 | 0 | 1092 | 14 |
| guard_mark_edge_z | strike_low | 0.0 % (0.0–0.4) | 1094 | 0 | 0 | 1086 | 8 |
| guard_mark_edge_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1010 | 70 | 75 | 842 | 23 |
| guard_mark_edge_z | strike_converge | 0.0 % (0.0–0.4) | 1016 | 0 | 0 | 81 | 935 |
| guard_mark_edge_z | strike_late_low | 0.0 % (0.0–0.4) | 1107 | 0 | 157 | 944 | 6 |
| guard_mark_edge_z | strike_late_high | 0.0 % (0.0–0.4) | 1112 | 137 | 0 | 968 | 7 |
| guard_field_z | strike_straight | 0.0 % (0.0–0.4) | 1012 | 6 | 6 | 939 | 61 |
| guard_field_z | strike_flank | 0.0 % (0.0–0.4) | 1057 | 99 | 94 | 794 | 70 |
| guard_field_z | strike_high | 0.0 % (0.0–0.4) | 1017 | 0 | 0 | 927 | 90 |
| guard_field_z | strike_low | 0.0 % (0.0–0.4) | 1015 | 0 | 1 | 941 | 73 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 64 | 54 | 833 | 52 |
| guard_field_z | strike_converge | 0.0 % (0.0–0.4) | 1000 | 0 | 0 | 66 | 934 |
| guard_field_z | strike_late_low | 0.0 % (0.0–0.4) | 1015 | 0 | 203 | 756 | 56 |
| guard_field_z | strike_late_high | 0.0 % (0.0–0.4) | 1016 | 182 | 0 | 767 | 67 |

### 3v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1180 | 27 | 41 | 1112 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1009 | 215 | 191 | 603 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1258 | 1258 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1304 | 0 | 1304 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1015 | 21 | 30 | 964 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1492 | 35 | 26 | 1431 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1370 | 0 | 1370 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1299 | 1299 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1140 | 30 | 33 | 1077 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1021 | 304 | 307 | 410 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1223 | 1223 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1264 | 0 | 1264 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1006 | 39 | 34 | 933 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1524 | 35 | 50 | 1439 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1277 | 0 | 1277 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1224 | 1224 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1039 | 132 | 142 | 765 | 0 |
| guard_mark_edge | strike_flank | 0.1 % (0.0–0.6) | 1005 | 217 | 216 | 572 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1090 | 1090 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1111 | 0 | 1111 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 181 | 163 | 660 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1623 | 417 | 445 | 761 | 0 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1111 | 0 | 1111 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1099 | 1099 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1056 | 146 | 155 | 755 | 0 |
| guard_mark_inside | strike_flank | 0.0 % (0.0–0.4) | 1021 | 166 | 162 | 693 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1100 | 1100 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1145 | 0 | 1145 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 174 | 201 | 628 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1214 | 461 | 501 | 252 | 0 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1152 | 0 | 1152 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1144 | 1144 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1032 | 148 | 150 | 734 | 0 |
| guard_mirror | strike_flank | 0.0 % (0.0–0.4) | 1013 | 178 | 189 | 646 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1085 | 1085 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1112 | 0 | 1112 | 0 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 178 | 170 | 653 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1450 | 388 | 353 | 709 | 0 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1107 | 0 | 1107 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1103 | 1103 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1012 | 163 | 156 | 693 | 0 |
| guard_field | strike_flank | 0.3 % (0.1–0.9) | 998 | 242 | 249 | 507 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1012 | 859 | 0 | 89 | 64 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1031 | 0 | 878 | 63 | 90 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 283 | 229 | 493 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1458 | 243 | 212 | 736 | 267 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1038 | 0 | 882 | 72 | 84 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1009 | 856 | 0 | 91 | 62 |
| guard_mirror_z | strike_straight | 16.2 % (14.0–18.6) | 874 | 44 | 51 | 779 | 0 |
| guard_mirror_z | strike_flank | 49.4 % (46.3–52.5) | 516 | 61 | 74 | 381 | 0 |
| guard_mirror_z | strike_high | 25.0 % (22.4–27.8) | 779 | 2 | 0 | 777 | 0 |
| guard_mirror_z | strike_low | 24.8 % (22.2–27.6) | 776 | 1 | 4 | 771 | 0 |
| guard_mirror_z | strike_sacrifice | 6.1 % (4.8–7.8) | 941 | 68 | 64 | 809 | 0 |
| guard_mirror_z | strike_converge | 94.6 % (93.0–95.8) | 62 | 2 | 1 | 59 | 0 |
| guard_mirror_z | strike_late_low | 24.4 % (21.8–27.2) | 788 | 0 | 237 | 551 | 0 |
| guard_mirror_z | strike_late_high | 26.6 % (24.0–29.4) | 771 | 200 | 1 | 570 | 0 |
| guard_mark_edge_z | strike_straight | 7.9 % (6.4–9.7) | 959 | 56 | 39 | 864 | 0 |
| guard_mark_edge_z | strike_flank | 66.0 % (63.0–68.9) | 353 | 21 | 17 | 315 | 0 |
| guard_mark_edge_z | strike_high | 18.9 % (16.6–21.4) | 841 | 2 | 2 | 837 | 0 |
| guard_mark_edge_z | strike_low | 18.6 % (16.3–21.1) | 849 | 0 | 1 | 848 | 0 |
| guard_mark_edge_z | strike_sacrifice | 4.0 % (3.0–5.4) | 961 | 157 | 136 | 668 | 0 |
| guard_mark_edge_z | strike_converge | 94.9 % (93.4–96.1) | 66 | 2 | 0 | 64 | 0 |
| guard_mark_edge_z | strike_late_low | 17.1 % (14.9–19.6) | 869 | 0 | 318 | 551 | 0 |
| guard_mark_edge_z | strike_late_high | 19.7 % (17.4–22.3) | 836 | 242 | 3 | 591 | 0 |
| guard_field_z | strike_straight | 16.1 % (14.0–18.5) | 846 | 7 | 13 | 826 | 0 |
| guard_field_z | strike_flank | 63.2 % (60.2–66.1) | 405 | 111 | 94 | 200 | 0 |
| guard_field_z | strike_high | 13.6 % (11.6–15.9) | 864 | 2 | 0 | 861 | 1 |
| guard_field_z | strike_low | 13.5 % (11.5–15.8) | 865 | 0 | 0 | 864 | 1 |
| guard_field_z | strike_sacrifice | 0.4 % (0.2–1.0) | 1003 | 117 | 101 | 785 | 0 |
| guard_field_z | strike_converge | 69.7 % (66.8–72.5) | 303 | 0 | 0 | 37 | 266 |
| guard_field_z | strike_late_low | 13.4 % (11.4–15.7) | 867 | 0 | 562 | 305 | 0 |
| guard_field_z | strike_late_high | 13.9 % (11.9–16.2) | 862 | 517 | 0 | 345 | 0 |

### 4v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1051 | 51 | 46 | 954 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1011 | 218 | 217 | 576 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1151 | 1151 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1219 | 0 | 1219 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1005 | 61 | 72 | 872 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1049 | 67 | 63 | 919 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1270 | 0 | 1270 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1182 | 1182 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1053 | 57 | 60 | 936 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1016 | 299 | 343 | 374 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1146 | 1146 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1242 | 0 | 1242 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 174 | 128 | 702 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1034 | 83 | 85 | 866 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1235 | 0 | 1235 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1168 | 1168 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1028 | 183 | 184 | 661 | 0 |
| guard_mark_edge | strike_flank | 3.0 % (2.1–4.3) | 971 | 235 | 208 | 528 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1056 | 1056 | 0 | 0 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1081 | 0 | 1081 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 0.0 % (0.0–0.4) | 1003 | 272 | 286 | 445 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1035 | 350 | 335 | 347 | 3 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1075 | 0 | 1075 | 0 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1058 | 1058 | 0 | 0 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1021 | 222 | 209 | 590 | 0 |
| guard_mark_inside | strike_flank | 1.1 % (0.6–2.0) | 990 | 223 | 239 | 528 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1074 | 1074 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1106 | 0 | 1106 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 0.0 % (0.0–0.4) | 1001 | 244 | 307 | 450 | 0 |
| guard_mark_inside | strike_converge | 0.0 % (0.0–0.4) | 1023 | 310 | 446 | 265 | 2 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1126 | 0 | 1126 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1085 | 1085 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1026 | 191 | 206 | 629 | 0 |
| guard_mirror | strike_flank | 0.4 % (0.2–1.0) | 997 | 274 | 210 | 513 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1057 | 1057 | 0 | 0 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 1065 | 0 | 0 |
| guard_mirror | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 265 | 250 | 487 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1102 | 308 | 319 | 464 | 11 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1072 | 0 | 1072 | 0 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1054 | 1054 | 0 | 0 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1010 | 310 | 336 | 364 | 0 |
| guard_field | strike_flank | 4.5 % (3.4–6.0) | 956 | 234 | 219 | 503 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1021 | 995 | 0 | 26 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1047 | 0 | 1014 | 28 | 5 |
| guard_field | strike_sacrifice | 0.0 % (0.0–0.4) | 1002 | 318 | 313 | 371 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1192 | 256 | 239 | 642 | 55 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1053 | 0 | 1027 | 23 | 3 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1036 | 1015 | 0 | 20 | 1 |
| guard_mirror_z | strike_straight | 18.6 % (16.3–21.1) | 831 | 70 | 65 | 696 | 0 |
| guard_mirror_z | strike_flank | 47.5 % (44.4–50.6) | 527 | 83 | 80 | 364 | 0 |
| guard_mirror_z | strike_high | 29.6 % (26.9–32.5) | 716 | 0 | 1 | 715 | 0 |
| guard_mirror_z | strike_low | 29.2 % (26.5–32.1) | 724 | 2 | 2 | 720 | 0 |
| guard_mirror_z | strike_sacrifice | 10.3 % (8.6–12.3) | 899 | 171 | 159 | 569 | 0 |
| guard_mirror_z | strike_converge | 90.0 % (88.0–91.7) | 103 | 3 | 1 | 90 | 9 |
| guard_mirror_z | strike_late_low | 30.0 % (27.2–32.9) | 720 | 1 | 301 | 418 | 0 |
| guard_mirror_z | strike_late_high | 30.8 % (28.0–33.7) | 711 | 233 | 0 | 478 | 0 |
| guard_mark_edge_z | strike_straight | 13.6 % (11.6–15.9) | 884 | 82 | 70 | 732 | 0 |
| guard_mark_edge_z | strike_flank | 59.3 % (56.2–62.3) | 407 | 37 | 34 | 336 | 0 |
| guard_mark_edge_z | strike_high | 31.4 % (28.6–34.3) | 693 | 3 | 0 | 690 | 0 |
| guard_mark_edge_z | strike_low | 30.9 % (28.1–33.8) | 704 | 0 | 1 | 703 | 0 |
| guard_mark_edge_z | strike_sacrifice | 60.5 % (57.4–63.5) | 396 | 41 | 41 | 314 | 0 |
| guard_mark_edge_z | strike_converge | 90.7 % (88.7–92.3) | 98 | 4 | 2 | 92 | 0 |
| guard_mark_edge_z | strike_late_low | 30.0 % (27.2–32.9) | 718 | 1 | 306 | 411 | 0 |
| guard_mark_edge_z | strike_late_high | 31.4 % (28.6–34.3) | 707 | 244 | 0 | 463 | 0 |
| guard_field_z | strike_straight | 39.5 % (36.5–42.6) | 622 | 42 | 45 | 535 | 0 |
| guard_field_z | strike_flank | 80.9 % (78.3–83.2) | 211 | 71 | 66 | 74 | 0 |
| guard_field_z | strike_high | 44.2 % (41.1–47.3) | 558 | 3 | 0 | 555 | 0 |
| guard_field_z | strike_low | 44.1 % (41.1–47.2) | 559 | 0 | 9 | 550 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1017 | 320 | 274 | 423 | 0 |
| guard_field_z | strike_converge | 94.0 % (92.4–95.3) | 60 | 0 | 0 | 5 | 55 |
| guard_field_z | strike_late_low | 44.1 % (41.1–47.2) | 560 | 0 | 432 | 128 | 0 |
| guard_field_z | strike_late_high | 45.1 % (42.0–48.2) | 549 | 436 | 0 | 113 | 0 |

### 5v3

| Guard | Strike | hold (95 %) | reaching drones | over | under | around | clear |
|---|---|---|---|---|---|---|---|
| guard_parked_centre | strike_straight | 0.0 % (0.0–0.4) | 1012 | 123 | 113 | 776 | 0 |
| guard_parked_centre | strike_flank | 0.0 % (0.0–0.4) | 1005 | 222 | 208 | 575 | 0 |
| guard_parked_centre | strike_high | 0.0 % (0.0–0.4) | 1069 | 1069 | 0 | 0 | 0 |
| guard_parked_centre | strike_low | 0.0 % (0.0–0.4) | 1114 | 0 | 1114 | 0 | 0 |
| guard_parked_centre | strike_sacrifice | 0.0 % (0.0–0.4) | 1009 | 123 | 112 | 774 | 0 |
| guard_parked_centre | strike_converge | 0.0 % (0.0–0.4) | 1048 | 170 | 181 | 697 | 0 |
| guard_parked_centre | strike_late_low | 0.0 % (0.0–0.4) | 1121 | 0 | 1121 | 0 | 0 |
| guard_parked_centre | strike_late_high | 0.0 % (0.0–0.4) | 1070 | 1070 | 0 | 0 | 0 |
| guard_parked_ring | strike_straight | 0.0 % (0.0–0.4) | 1010 | 349 | 267 | 394 | 0 |
| guard_parked_ring | strike_flank | 0.0 % (0.0–0.4) | 1011 | 361 | 356 | 294 | 0 |
| guard_parked_ring | strike_high | 0.0 % (0.0–0.4) | 1056 | 1056 | 0 | 0 | 0 |
| guard_parked_ring | strike_low | 0.0 % (0.0–0.4) | 1097 | 0 | 1097 | 0 | 0 |
| guard_parked_ring | strike_sacrifice | 0.0 % (0.0–0.4) | 1004 | 398 | 231 | 375 | 0 |
| guard_parked_ring | strike_converge | 0.0 % (0.0–0.4) | 1028 | 314 | 288 | 426 | 0 |
| guard_parked_ring | strike_late_low | 0.0 % (0.0–0.4) | 1117 | 0 | 1117 | 0 | 0 |
| guard_parked_ring | strike_late_high | 0.0 % (0.0–0.4) | 1061 | 1061 | 0 | 0 | 0 |
| guard_mark_edge | strike_straight | 0.0 % (0.0–0.4) | 1005 | 240 | 265 | 500 | 0 |
| guard_mark_edge | strike_flank | 13.7 % (11.7–16.0) | 863 | 265 | 249 | 349 | 0 |
| guard_mark_edge | strike_high | 0.0 % (0.0–0.4) | 1015 | 1014 | 0 | 1 | 0 |
| guard_mark_edge | strike_low | 0.0 % (0.0–0.4) | 1042 | 0 | 1042 | 0 | 0 |
| guard_mark_edge | strike_sacrifice | 5.9 % (4.6–7.5) | 943 | 320 | 321 | 302 | 0 |
| guard_mark_edge | strike_converge | 0.0 % (0.0–0.4) | 1003 | 371 | 315 | 296 | 21 |
| guard_mark_edge | strike_late_low | 0.0 % (0.0–0.4) | 1041 | 0 | 1040 | 1 | 0 |
| guard_mark_edge | strike_late_high | 0.0 % (0.0–0.4) | 1019 | 1018 | 0 | 1 | 0 |
| guard_mark_inside | strike_straight | 0.0 % (0.0–0.4) | 1008 | 256 | 239 | 513 | 0 |
| guard_mark_inside | strike_flank | 3.6 % (2.6–4.9) | 965 | 359 | 364 | 242 | 0 |
| guard_mark_inside | strike_high | 0.0 % (0.0–0.4) | 1045 | 1045 | 0 | 0 | 0 |
| guard_mark_inside | strike_low | 0.0 % (0.0–0.4) | 1065 | 0 | 1065 | 0 | 0 |
| guard_mark_inside | strike_sacrifice | 3.9 % (2.9–5.3) | 965 | 326 | 336 | 303 | 0 |
| guard_mark_inside | strike_converge | 0.1 % (0.0–0.6) | 1001 | 449 | 358 | 178 | 16 |
| guard_mark_inside | strike_late_low | 0.0 % (0.0–0.4) | 1076 | 0 | 1076 | 0 | 0 |
| guard_mark_inside | strike_late_high | 0.0 % (0.0–0.4) | 1050 | 1050 | 0 | 0 | 0 |
| guard_mirror | strike_straight | 0.0 % (0.0–0.4) | 1006 | 205 | 216 | 585 | 0 |
| guard_mirror | strike_flank | 8.8 % (7.2–10.7) | 912 | 300 | 251 | 361 | 0 |
| guard_mirror | strike_high | 0.0 % (0.0–0.4) | 1016 | 1009 | 0 | 7 | 0 |
| guard_mirror | strike_low | 0.0 % (0.0–0.4) | 1043 | 0 | 1040 | 3 | 0 |
| guard_mirror | strike_sacrifice | 0.4 % (0.2–1.0) | 996 | 273 | 235 | 488 | 0 |
| guard_mirror | strike_converge | 0.0 % (0.0–0.4) | 1069 | 369 | 351 | 322 | 27 |
| guard_mirror | strike_late_low | 0.0 % (0.0–0.4) | 1050 | 0 | 1044 | 6 | 0 |
| guard_mirror | strike_late_high | 0.0 % (0.0–0.4) | 1025 | 1018 | 0 | 7 | 0 |
| guard_field | strike_straight | 0.0 % (0.0–0.4) | 1011 | 354 | 388 | 269 | 0 |
| guard_field | strike_flank | 15.0 % (12.9–17.3) | 850 | 223 | 203 | 424 | 0 |
| guard_field | strike_high | 0.0 % (0.0–0.4) | 1029 | 1029 | 0 | 0 | 0 |
| guard_field | strike_low | 0.0 % (0.0–0.4) | 1058 | 0 | 1057 | 1 | 0 |
| guard_field | strike_sacrifice | 0.2 % (0.1–0.7) | 1000 | 370 | 368 | 262 | 0 |
| guard_field | strike_converge | 0.0 % (0.0–0.4) | 1058 | 312 | 254 | 477 | 15 |
| guard_field | strike_late_low | 0.0 % (0.0–0.4) | 1051 | 0 | 1051 | 0 | 0 |
| guard_field | strike_late_high | 0.0 % (0.0–0.4) | 1030 | 1030 | 0 | 0 | 0 |
| guard_mirror_z | strike_straight | 12.9 % (11.0–15.1) | 873 | 70 | 95 | 708 | 0 |
| guard_mirror_z | strike_flank | 59.6 % (56.5–62.6) | 404 | 75 | 74 | 255 | 0 |
| guard_mirror_z | strike_high | 17.8 % (15.6–20.3) | 824 | 8 | 1 | 815 | 0 |
| guard_mirror_z | strike_low | 16.5 % (14.3–18.9) | 835 | 0 | 7 | 828 | 0 |
| guard_mirror_z | strike_sacrifice | 21.0 % (18.6–23.6) | 790 | 120 | 108 | 562 | 0 |
| guard_mirror_z | strike_converge | 94.0 % (92.4–95.3) | 60 | 0 | 1 | 30 | 29 |
| guard_mirror_z | strike_late_low | 15.4 % (13.3–17.8) | 846 | 0 | 470 | 376 | 0 |
| guard_mirror_z | strike_late_high | 16.3 % (14.1–18.7) | 837 | 448 | 0 | 389 | 0 |
| guard_mark_edge_z | strike_straight | 15.4 % (13.3–17.8) | 847 | 86 | 87 | 674 | 0 |
| guard_mark_edge_z | strike_flank | 71.3 % (68.4–74.0) | 287 | 40 | 37 | 210 | 0 |
| guard_mark_edge_z | strike_high | 22.8 % (20.3–25.5) | 772 | 5 | 2 | 765 | 0 |
| guard_mark_edge_z | strike_low | 23.1 % (20.6–25.8) | 770 | 0 | 7 | 763 | 0 |
| guard_mark_edge_z | strike_sacrifice | 52.5 % (49.4–55.6) | 475 | 64 | 59 | 352 | 0 |
| guard_mark_edge_z | strike_converge | 93.7 % (92.0–95.0) | 63 | 2 | 1 | 41 | 19 |
| guard_mark_edge_z | strike_late_low | 22.3 % (19.8–25.0) | 778 | 0 | 421 | 357 | 0 |
| guard_mark_edge_z | strike_late_high | 22.4 % (19.9–25.1) | 777 | 394 | 0 | 383 | 0 |
| guard_field_z | strike_straight | 55.6 % (52.5–58.7) | 464 | 94 | 97 | 273 | 0 |
| guard_field_z | strike_flank | 87.3 % (85.1–89.2) | 130 | 54 | 65 | 11 | 0 |
| guard_field_z | strike_high | 80.1 % (77.5–82.5) | 199 | 9 | 0 | 190 | 0 |
| guard_field_z | strike_low | 78.1 % (75.4–80.6) | 219 | 0 | 10 | 209 | 0 |
| guard_field_z | strike_sacrifice | 0.0 % (0.0–0.4) | 1022 | 387 | 354 | 281 | 0 |
| guard_field_z | strike_converge | 98.2 % (97.2–98.9) | 18 | 0 | 0 | 4 | 14 |
| guard_field_z | strike_late_low | 78.3 % (75.6–80.7) | 217 | 0 | 145 | 72 | 0 |
| guard_field_z | strike_late_high | 78.8 % (76.2–81.2) | 212 | 158 | 0 | 54 | 0 |

## Clips (videos/)

- videos/ratio_1v1_guard_parked_centre_v_strike_straight_reach.gif: 1v1 guard_parked_centre v strike_straight, clip game 0, reach at 4.8 s (0.07 MB)
- 1v1 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_2v1_guard_mirror_z_v_strike_straight_hold.gif: 2v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (0.98 MB)
- 2v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (21 s)
- videos/ratio_3v1_guard_mirror_z_v_strike_straight_hold.gif: 3v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.03 MB)
- 3v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (25 s)
- videos/ratio_4v1_guard_mirror_z_v_strike_straight_hold.gif: 4v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.06 MB)
- 4v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (32 s)
- videos/ratio_5v1_guard_mirror_z_v_strike_straight_hold.gif: 5v1 guard_mirror_z v strike_straight, clip game 0, hold at 120.0 s (1.30 MB)
- 5v1 guard_mirror_z v strike_straight: no reach among the 4 clip games (34 s)
- videos/ratio_1v2_guard_parked_centre_v_strike_straight_reach.gif: 1v2 guard_parked_centre v strike_straight, clip game 0, reach at 4.9 s (0.08 MB)
- 1v2 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_reach.gif: 2v2 guard_field_z v strike_late_low, clip game 0, reach at 29.2 s (0.29 MB)
- videos/ratio_2v2_guard_field_z_v_strike_late_low_hold.gif: 2v2 guard_field_z v strike_late_low, clip game 1, hold at 120.0 s (1.07 MB)
- videos/ratio_3v2_guard_field_z_v_strike_straight_hold.gif: 3v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.30 MB)
- videos/ratio_3v2_guard_field_z_v_strike_straight_reach.gif: 3v2 guard_field_z v strike_straight, clip game 2, reach at 17.7 s (0.26 MB)
- videos/ratio_4v2_guard_field_z_v_strike_straight_hold.gif: 4v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.51 MB)
- videos/ratio_4v2_guard_field_z_v_strike_straight_reach.gif: 4v2 guard_field_z v strike_straight, clip game 2, reach at 35.6 s (0.46 MB)
- videos/ratio_5v2_guard_field_z_v_strike_straight_hold.gif: 5v2 guard_field_z v strike_straight, clip game 0, hold at 120.0 s (1.25 MB)
- 5v2 guard_field_z v strike_straight: no reach among the 4 clip games (30 s)
- videos/ratio_1v3_guard_parked_centre_v_strike_straight_reach.gif: 1v3 guard_parked_centre v strike_straight, clip game 0, reach at 4.9 s (0.07 MB)
- 1v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_2v3_guard_parked_centre_v_strike_straight_reach.gif: 2v3 guard_parked_centre v strike_straight, clip game 0, reach at 4.9 s (0.08 MB)
- 2v3 guard_parked_centre v strike_straight: no hold among the 4 clip games (2 s)
- videos/ratio_3v3_guard_mirror_z_v_strike_sacrifice_reach.gif: 3v3 guard_mirror_z v strike_sacrifice, clip game 0, reach at 9.6 s (0.14 MB)
- videos/ratio_3v3_guard_mirror_z_v_strike_sacrifice_hold.gif: 3v3 guard_mirror_z v strike_sacrifice, clip game 2, hold at 120.0 s (1.30 MB)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_reach.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 4.9 s (0.08 MB)
- videos/ratio_4v3_guard_mark_edge_z_v_strike_straight_hold.gif: 4v3 guard_mark_edge_z v strike_straight, clip game 1, hold at 120.0 s (1.51 MB)
- videos/ratio_5v3_guard_mark_edge_z_v_strike_straight_reach.gif: 5v3 guard_mark_edge_z v strike_straight, clip game 0, reach at 6.2 s (0.11 MB)
- 5v3 guard_mark_edge_z v strike_straight: no hold among the 4 clip games (3 s)

## Figures

- figures/ratio_heatmap.png

