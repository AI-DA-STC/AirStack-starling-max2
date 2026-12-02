# L2.11 strike-dwell comparison (all checks)

Spec `ste_learning/drafts/L2_11_SPEC.md` (frozen). Runs: N = 1: `/home/jeremychia/AirStack-starling-max2-dev/svg_training/runs/2026-12-02_ste_l29_main`, N = 10: `/home/jeremychia/AirStack-starling-max2-dev/svg_training/runs/2026-12-03_ste_l211_n10`, N = 20: `/home/jeremychia/AirStack-starling-max2-dev/svg_training/runs/2026-12-03_ste_l211_n20`, N = 40: `/home/jeremychia/AirStack-starling-max2-dev/svg_training/runs/2026-12-02_ste_l211_n40`. Observed in the training simulator, tier 1.

## Checks

| Check | Status | Detail |
|---|---|---|
| C-code | PASS | N1-REPRO EQUAL at 19d825fb6500; every N > 1 run's code.json at 19d825fb6500, no diff |
| C-pair N=10 | PASS | 15 batch(es): cells and starts equal |
| C-mono N=10 | PASS | 0 nesting violation(s) in 990 cells (none over 1%); 2669 games won at N = 1 held at N |
| C-pair N=20 | PASS | 15 batch(es): cells and starts equal |
| C-mono N=20 | PASS | 1 nesting violation(s) in 990 cells (none over 1%); 5414 games won at N = 1 held at N |
| C-pair N=40 | PASS | 15 batch(es): cells and starts equal |
| C-mono N=40 | PASS | 2 nesting violation(s) in 990 cells (none over 1%); 8387 games won at N = 1 held at N |
| C-dwell N=10 | PASS | reach fires: 2000 games, every delay >= 9, 100% exactly 9; sweep: 799836 games won at both, 7 early (none of the cells over 1%; R76) |
| H2 N=10 | PASS | silent at N = 10 |
| C-dwell N=20 | PASS | reach fires: 2000 games, every delay >= 19, 100% exactly 19; sweep: 797091 games won at both, 11 early (none of the cells over 1%; R76) |
| H2 N=20 | PASS | silent at N = 20 |
| C-dwell N=40 | PASS | reach fires: 2000 games, every delay >= 39, 100% exactly 39; sweep: 794118 games won at both, 14 early (none of the cells over 1%; R76) |
| H2 N=40 | PASS | silent at N = 40 |

## 1. Best Guard script's worst-cell hold per size and N (reading 1; readings 2, 3 beside)

| Size | N | Script | Hardest Strike script | Hold | Wilson 95 % | Word | Readings 2, 3 |
|---|---|---|---|---|---|---|---|
| 1v1 | 1 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v1 | 10 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v1 | 20 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v1 | 40 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 2v1 | 1 | guard_field_z | strike_late_low | 603/1000 | 0.572-0.633 | defended | defended, defended |
| 2v1 | 10 | guard_mirror_z | strike_late_low | 797/1000 | 0.771-0.821 | defended | defended, defended |
| 2v1 | 20 | guard_field_z | strike_flank | 997/1000 | 0.991-0.999 | defended | defended, defended |
| 2v1 | 40 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 3v1 | 1 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 3v1 | 10 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 3v1 | 20 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 3v1 | 40 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 4v1 | 1 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 4v1 | 10 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 4v1 | 20 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 4v1 | 40 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 5v1 | 1 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 5v1 | 10 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 5v1 | 20 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 5v1 | 40 | guard_mirror_z | strike_straight | 1000/1000 | 0.996-1.000 | defended | defended, defended |
| 1v2 | 1 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v2 | 10 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v2 | 20 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v2 | 40 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 2v2 | 1 | guard_field_z | strike_late_low | 260/1000 | 0.234-0.288 | not defended | not defended, not defended |
| 2v2 | 10 | guard_field_z | strike_late_low | 261/1000 | 0.235-0.289 | not defended | not defended, not defended |
| 2v2 | 20 | guard_field_z | strike_late_low | 261/1000 | 0.235-0.289 | not defended | not defended, not defended |
| 2v2 | 40 | guard_field_z | strike_late_low | 261/1000 | 0.235-0.289 | not defended | not defended, not defended |
| 3v2 | 1 | guard_field_z | strike_late_low | 693/1000 | 0.664-0.721 | defended | defended, defended |
| 3v2 | 10 | guard_field_z | strike_late_low | 696/1000 | 0.667-0.724 | defended | defended, defended |
| 3v2 | 20 | guard_field_z | strike_late_low | 697/1000 | 0.668-0.725 | defended | defended, defended |
| 3v2 | 40 | guard_field_z | strike_straight | 705/1000 | 0.676-0.732 | defended | defended, defended |
| 4v2 | 1 | guard_field_z | strike_straight | 851/1000 | 0.828-0.872 | defended | defended, defended |
| 4v2 | 10 | guard_field_z | strike_straight | 851/1000 | 0.828-0.872 | defended | defended, defended |
| 4v2 | 20 | guard_field_z | strike_straight | 851/1000 | 0.828-0.872 | defended | defended, defended |
| 4v2 | 40 | guard_field_z | strike_straight | 851/1000 | 0.828-0.872 | defended | defended, defended |
| 5v2 | 1 | guard_field_z | strike_straight | 889/1000 | 0.868-0.907 | defended | defended, defended |
| 5v2 | 10 | guard_field_z | strike_straight | 889/1000 | 0.868-0.907 | defended | defended, defended |
| 5v2 | 20 | guard_field_z | strike_straight | 889/1000 | 0.868-0.907 | defended | defended, defended |
| 5v2 | 40 | guard_field_z | strike_straight | 889/1000 | 0.868-0.907 | defended | defended, defended |
| 1v3 | 1 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v3 | 10 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v3 | 20 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 1v3 | 40 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 2v3 | 1 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 2v3 | 10 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 2v3 | 20 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 2v3 | 40 | guard_parked_centre | strike_straight | 0/1000 | 0.000-0.004 | not defended | not defended, not defended |
| 3v3 | 1 | guard_mirror_z | strike_sacrifice | 43/1000 | 0.032-0.057 | not defended | not defended, not defended |
| 3v3 | 10 | guard_mirror_z | strike_sacrifice | 45/1000 | 0.034-0.060 | not defended | not defended, not defended |
| 3v3 | 20 | guard_mirror_z | strike_sacrifice | 49/1000 | 0.037-0.064 | not defended | not defended, not defended |
| 3v3 | 40 | guard_mirror_z | strike_sacrifice | 61/1000 | 0.048-0.078 | not defended | not defended, not defended |
| 4v3 | 1 | guard_mark_edge_z | strike_straight | 128/1000 | 0.109-0.150 | not defended | not defended, not defended |
| 4v3 | 10 | guard_mark_edge_z | strike_straight | 129/1000 | 0.110-0.151 | not defended | not defended, not defended |
| 4v3 | 20 | guard_mark_edge_z | strike_straight | 132/1000 | 0.112-0.154 | not defended | not defended, not defended |
| 4v3 | 40 | guard_mark_edge_z | strike_straight | 136/1000 | 0.116-0.159 | not defended | not defended, not defended |
| 5v3 | 1 | guard_mark_edge_z | strike_straight | 136/1000 | 0.116-0.159 | not defended | not defended, not defended |
| 5v3 | 10 | guard_mark_edge_z | strike_straight | 139/1000 | 0.119-0.162 | not defended | not defended, not defended |
| 5v3 | 20 | guard_mark_edge_z | strike_straight | 145/1000 | 0.125-0.168 | not defended | not defended, not defended |
| 5v3 | 40 | guard_mark_edge_z | strike_straight | 154/1000 | 0.133-0.178 | not defended | not defended, not defended |

## 2. Defended map (D defended, - not defended, ? cannot tell; rows Strike drones, columns Guard drones)

N = 1:

| x \ n | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | - | D | D | D | D |
| 2 | - | - | D | D | D |
| 3 | - | - | - | - | - |

Smallest defended n per x: x = 1: 2, x = 2: 3, x = 3: None

N = 10:

| x \ n | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | - | D | D | D | D |
| 2 | - | - | D | D | D |
| 3 | - | - | - | - | - |

Smallest defended n per x: x = 1: 2, x = 2: 3, x = 3: None

Sizes whose word changes from N = 1: none

N = 20:

| x \ n | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | - | D | D | D | D |
| 2 | - | - | D | D | D |
| 3 | - | - | - | - | - |

Smallest defended n per x: x = 1: 2, x = 2: 3, x = 3: None

Sizes whose word changes from N = 1: none

N = 40:

| x \ n | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | - | D | D | D | D |
| 2 | - | - | D | D | D |
| 3 | - | - | - | - | - |

Smallest defended n per x: x = 1: 2, x = 2: 3, x = 3: None

Sizes whose word changes from N = 1: none

## 3. 4v3 in detail

N = 1: guard_parked_centre 0/1000 (v strike_straight); guard_parked_ring 0/1000 (v strike_straight); guard_mark_edge 0/1000 (v strike_straight); guard_mark_inside 0/1000 (v strike_straight); guard_mirror 0/1000 (v strike_straight); guard_field 0/1000 (v strike_straight); guard_mirror_z 52/1000 (v strike_sacrifice); guard_mark_edge_z 128/1000 (v strike_straight); guard_field_z 0/1000 (v strike_sacrifice)
N = 10: guard_parked_centre 0/1000 (v strike_straight); guard_parked_ring 0/1000 (v strike_straight); guard_mark_edge 0/1000 (v strike_straight); guard_mark_inside 0/1000 (v strike_straight); guard_mirror 0/1000 (v strike_straight); guard_field 0/1000 (v strike_straight); guard_mirror_z 57/1000 (v strike_sacrifice); guard_mark_edge_z 129/1000 (v strike_straight); guard_field_z 0/1000 (v strike_sacrifice)
  hardest cell guard_mark_edge_z v strike_straight: 1 games won at N = 1 held at N; 0 the reverse
N = 20: guard_parked_centre 0/1000 (v strike_straight); guard_parked_ring 0/1000 (v strike_straight); guard_mark_edge 0/1000 (v strike_straight); guard_mark_inside 0/1000 (v strike_straight); guard_mirror 0/1000 (v strike_straight); guard_field 0/1000 (v strike_straight); guard_mirror_z 67/1000 (v strike_sacrifice); guard_mark_edge_z 132/1000 (v strike_straight); guard_field_z 0/1000 (v strike_sacrifice)
  hardest cell guard_mark_edge_z v strike_straight: 4 games won at N = 1 held at N; 0 the reverse
N = 40: guard_parked_centre 0/1000 (v strike_straight); guard_parked_ring 0/1000 (v strike_straight); guard_mark_edge 0/1000 (v strike_straight); guard_mark_inside 0/1000 (v strike_straight); guard_mirror 0/1000 (v strike_straight); guard_field 0/1000 (v strike_straight); guard_mirror_z 103/1000 (v strike_sacrifice); guard_mark_edge_z 136/1000 (v strike_straight); guard_field_z 0/1000 (v strike_sacrifice)
  hardest cell guard_mark_edge_z v strike_straight: 8 games won at N = 1 held at N; 0 the reverse

Cell table, N = 1 (games held by the Guard team per cell; rows Guard scripts, columns Strike scripts):

| Guard \ Strike | strike_straight | strike_flank | strike_high | strike_low | strike_sacrifice | strike_converge | strike_late_low | strike_late_high |
|---|---|---|---|---|---|---|---|---|
| guard_parked_centre | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | 0 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_field | 0 | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | 170 | 414 | 280 | 266 | 52 | 864 | 277 | 284 |
| guard_mark_edge_z | 128 | 516 | 288 | 280 | 510 | 885 | 273 | 290 |
| guard_field_z | 394 | 809 | 434 | 434 | 0 | 940 | 435 | 442 |

Cell table, N = 40 (games held by the Guard team per cell; rows Guard scripts, columns Strike scripts):

| Guard \ Strike | strike_straight | strike_flank | strike_high | strike_low | strike_sacrifice | strike_converge | strike_late_low | strike_late_high |
|---|---|---|---|---|---|---|---|---|
| guard_parked_centre | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_parked_ring | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_edge | 0 | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mark_inside | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_field | 0 | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| guard_mirror_z | 186 | 475 | 296 | 292 | 103 | 900 | 300 | 308 |
| guard_mark_edge_z | 136 | 593 | 314 | 309 | 605 | 907 | 300 | 314 |
| guard_field_z | 395 | 809 | 442 | 441 | 0 | 940 | 441 | 451 |

## 4. Reach times at 4v3 (s; tick 0.05 s)

| N | Hardest cell wins | median | p10-p90 | Pooled wins | median | p10-p90 | Delay v N = 1 (ticks) median | Clipped N = 1 wins |
|---|---|---|---|---|---|---|---|---|
| 1 | 872 | 3.5 | 2.9-23.6 | 62280 | 4.2 | 3.4-19.9 | 0.0 | 0 |
| 10 | 871 | 4.0 | 3.4-24.1 | 62187 | 4.7 | 3.8-20.4 | 9.0 | 4 |
| 20 | 868 | 4.5 | 3.9-24.6 | 62020 | 5.2 | 4.3-21.1 | 19.0 | 8 |
| 40 | 864 | 5.6 | 4.9-26.5 | 61653 | 6.2 | 5.4-22.5 | 39.0 | 10 |

## 5. Passes and filter (best Guard script's cells, reading 1)

Note: at N > 1 games run longer, so reaching-drone counts and closest-approach labels are not like-for-like with N = 1.

| Size | N | Reaching drones | over | under | around | clear | Busy games |
|---|---|---|---|---|---|---|---|
| 1v1 | 1 | 6000 | 0 | 0 | 1415 | 4585 | 0/6000 |
| 1v1 | 10 | 6000 | 0 | 0 | 6000 | 0 | 108/6000 |
| 1v1 | 20 | 6000 | 1667 | 1560 | 2773 | 0 | 5905/6000 |
| 1v1 | 40 | 6000 | 2025 | 2028 | 1947 | 0 | 6000/6000 |
| 2v1 | 1 | 1120 | 265 | 364 | 491 | 0 | 6000/6000 |
| 2v1 | 10 | 283 | 25 | 140 | 118 | 0 | 6000/6000 |
| 2v1 | 20 | 5 | 0 | 1 | 4 | 0 | 6000/6000 |
| 2v1 | 40 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 3v1 | 1 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 3v1 | 10 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 3v1 | 20 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 3v1 | 40 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 4v1 | 1 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 4v1 | 10 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 4v1 | 20 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 4v1 | 40 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 5v1 | 1 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 5v1 | 10 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 5v1 | 20 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 5v1 | 40 | 0 | 0 | 0 | 0 | 0 | 6000/6000 |
| 1v2 | 1 | 10070 | 0 | 0 | 4028 | 6042 | 921/8000 |
| 1v2 | 10 | 10070 | 0 | 0 | 10070 | 0 | 1528/8000 |
| 1v2 | 20 | 10070 | 1708 | 1636 | 6726 | 0 | 6967/8000 |
| 1v2 | 40 | 10061 | 2568 | 2539 | 4954 | 0 | 7992/8000 |
| 2v2 | 1 | 3896 | 338 | 368 | 3067 | 123 | 7999/8000 |
| 2v2 | 10 | 3882 | 327 | 448 | 2982 | 125 | 8000/8000 |
| 2v2 | 20 | 3874 | 287 | 364 | 3173 | 50 | 8000/8000 |
| 2v2 | 40 | 3849 | 286 | 356 | 3167 | 40 | 8000/8000 |
| 3v2 | 1 | 1578 | 257 | 288 | 1031 | 2 | 8000/8000 |
| 3v2 | 10 | 1569 | 254 | 275 | 1038 | 2 | 8000/8000 |
| 3v2 | 20 | 1553 | 252 | 275 | 1025 | 1 | 8000/8000 |
| 3v2 | 40 | 1501 | 253 | 278 | 969 | 1 | 8000/8000 |
| 4v2 | 1 | 210 | 70 | 93 | 47 | 0 | 8000/8000 |
| 4v2 | 10 | 209 | 70 | 93 | 46 | 0 | 8000/8000 |
| 4v2 | 20 | 206 | 72 | 96 | 38 | 0 | 8000/8000 |
| 4v2 | 40 | 205 | 78 | 103 | 24 | 0 | 8000/8000 |
| 5v2 | 1 | 137 | 48 | 58 | 31 | 0 | 8000/8000 |
| 5v2 | 10 | 137 | 49 | 60 | 28 | 0 | 8000/8000 |
| 5v2 | 20 | 137 | 52 | 61 | 24 | 0 | 8000/8000 |
| 5v2 | 40 | 137 | 53 | 61 | 23 | 0 | 8000/8000 |
| 1v3 | 1 | 11361 | 0 | 0 | 4720 | 6641 | 2450/8000 |
| 1v3 | 10 | 11361 | 0 | 0 | 11361 | 0 | 3525/8000 |
| 1v3 | 20 | 11361 | 1707 | 1604 | 8050 | 0 | 6991/8000 |
| 1v3 | 40 | 11360 | 2858 | 2800 | 5702 | 0 | 8000/8000 |
| 2v3 | 1 | 10288 | 726 | 897 | 6650 | 2015 | 7382/8000 |
| 2v3 | 10 | 10285 | 1495 | 1590 | 7014 | 186 | 7959/8000 |
| 2v3 | 20 | 10277 | 2230 | 2253 | 5794 | 0 | 8000/8000 |
| 2v3 | 40 | 10270 | 2803 | 2860 | 4607 | 0 | 8000/8000 |
| 3v3 | 1 | 5930 | 429 | 449 | 5047 | 5 | 8000/8000 |
| 3v3 | 10 | 5873 | 431 | 528 | 4913 | 1 | 8000/8000 |
| 3v3 | 20 | 5766 | 378 | 454 | 4934 | 0 | 8000/8000 |
| 3v3 | 40 | 5507 | 378 | 432 | 4697 | 0 | 8000/8000 |
| 4v3 | 1 | 4930 | 450 | 489 | 3973 | 18 | 8000/8000 |
| 4v3 | 10 | 4879 | 416 | 504 | 3953 | 6 | 8000/8000 |
| 4v3 | 20 | 4787 | 395 | 475 | 3915 | 2 | 8000/8000 |
| 4v3 | 40 | 4607 | 412 | 454 | 3741 | 0 | 8000/8000 |
| 5v3 | 1 | 5119 | 648 | 703 | 3736 | 32 | 8000/8000 |
| 5v3 | 10 | 5065 | 616 | 689 | 3731 | 29 | 8000/8000 |
| 5v3 | 20 | 4961 | 618 | 656 | 3662 | 25 | 8000/8000 |
| 5v3 | 40 | 4769 | 591 | 614 | 3545 | 19 | 8000/8000 |

## 6. H2: the parked scripts' worst hold per size and N (reading 1)

| Size | N | Script | Worst hold | Word |
|---|---|---|---|---|
| 1v1 | 1 | guard_parked_centre | 0/1000 | not defended |
| 1v1 | 1 | guard_parked_ring | 0/1000 | not defended |
| 2v1 | 1 | guard_parked_centre | 0/1000 | not defended |
| 2v1 | 1 | guard_parked_ring | 0/1000 | not defended |
| 3v1 | 1 | guard_parked_centre | 0/1000 | not defended |
| 3v1 | 1 | guard_parked_ring | 0/1000 | not defended |
| 4v1 | 1 | guard_parked_centre | 0/1000 | not defended |
| 4v1 | 1 | guard_parked_ring | 0/1000 | not defended |
| 5v1 | 1 | guard_parked_centre | 0/1000 | not defended |
| 5v1 | 1 | guard_parked_ring | 0/1000 | not defended |
| 1v2 | 1 | guard_parked_centre | 0/1000 | not defended |
| 1v2 | 1 | guard_parked_ring | 0/1000 | not defended |
| 2v2 | 1 | guard_parked_centre | 0/1000 | not defended |
| 2v2 | 1 | guard_parked_ring | 0/1000 | not defended |
| 3v2 | 1 | guard_parked_centre | 0/1000 | not defended |
| 3v2 | 1 | guard_parked_ring | 0/1000 | not defended |
| 4v2 | 1 | guard_parked_centre | 0/1000 | not defended |
| 4v2 | 1 | guard_parked_ring | 0/1000 | not defended |
| 5v2 | 1 | guard_parked_centre | 0/1000 | not defended |
| 5v2 | 1 | guard_parked_ring | 0/1000 | not defended |
| 1v3 | 1 | guard_parked_centre | 0/1000 | not defended |
| 1v3 | 1 | guard_parked_ring | 0/1000 | not defended |
| 2v3 | 1 | guard_parked_centre | 0/1000 | not defended |
| 2v3 | 1 | guard_parked_ring | 0/1000 | not defended |
| 3v3 | 1 | guard_parked_centre | 0/1000 | not defended |
| 3v3 | 1 | guard_parked_ring | 0/1000 | not defended |
| 4v3 | 1 | guard_parked_centre | 0/1000 | not defended |
| 4v3 | 1 | guard_parked_ring | 0/1000 | not defended |
| 5v3 | 1 | guard_parked_centre | 0/1000 | not defended |
| 5v3 | 1 | guard_parked_ring | 0/1000 | not defended |
| 1v1 | 10 | guard_parked_centre | 0/1000 | not defended |
| 1v1 | 10 | guard_parked_ring | 0/1000 | not defended |
| 2v1 | 10 | guard_parked_centre | 0/1000 | not defended |
| 2v1 | 10 | guard_parked_ring | 0/1000 | not defended |
| 3v1 | 10 | guard_parked_centre | 0/1000 | not defended |
| 3v1 | 10 | guard_parked_ring | 0/1000 | not defended |
| 4v1 | 10 | guard_parked_centre | 0/1000 | not defended |
| 4v1 | 10 | guard_parked_ring | 0/1000 | not defended |
| 5v1 | 10 | guard_parked_centre | 0/1000 | not defended |
| 5v1 | 10 | guard_parked_ring | 0/1000 | not defended |
| 1v2 | 10 | guard_parked_centre | 0/1000 | not defended |
| 1v2 | 10 | guard_parked_ring | 0/1000 | not defended |
| 2v2 | 10 | guard_parked_centre | 0/1000 | not defended |
| 2v2 | 10 | guard_parked_ring | 0/1000 | not defended |
| 3v2 | 10 | guard_parked_centre | 0/1000 | not defended |
| 3v2 | 10 | guard_parked_ring | 0/1000 | not defended |
| 4v2 | 10 | guard_parked_centre | 0/1000 | not defended |
| 4v2 | 10 | guard_parked_ring | 0/1000 | not defended |
| 5v2 | 10 | guard_parked_centre | 0/1000 | not defended |
| 5v2 | 10 | guard_parked_ring | 0/1000 | not defended |
| 1v3 | 10 | guard_parked_centre | 0/1000 | not defended |
| 1v3 | 10 | guard_parked_ring | 0/1000 | not defended |
| 2v3 | 10 | guard_parked_centre | 0/1000 | not defended |
| 2v3 | 10 | guard_parked_ring | 0/1000 | not defended |
| 3v3 | 10 | guard_parked_centre | 0/1000 | not defended |
| 3v3 | 10 | guard_parked_ring | 0/1000 | not defended |
| 4v3 | 10 | guard_parked_centre | 0/1000 | not defended |
| 4v3 | 10 | guard_parked_ring | 0/1000 | not defended |
| 5v3 | 10 | guard_parked_centre | 0/1000 | not defended |
| 5v3 | 10 | guard_parked_ring | 0/1000 | not defended |
| 1v1 | 20 | guard_parked_centre | 0/1000 | not defended |
| 1v1 | 20 | guard_parked_ring | 0/1000 | not defended |
| 2v1 | 20 | guard_parked_centre | 0/1000 | not defended |
| 2v1 | 20 | guard_parked_ring | 0/1000 | not defended |
| 3v1 | 20 | guard_parked_centre | 0/1000 | not defended |
| 3v1 | 20 | guard_parked_ring | 0/1000 | not defended |
| 4v1 | 20 | guard_parked_centre | 0/1000 | not defended |
| 4v1 | 20 | guard_parked_ring | 0/1000 | not defended |
| 5v1 | 20 | guard_parked_centre | 0/1000 | not defended |
| 5v1 | 20 | guard_parked_ring | 0/1000 | not defended |
| 1v2 | 20 | guard_parked_centre | 0/1000 | not defended |
| 1v2 | 20 | guard_parked_ring | 0/1000 | not defended |
| 2v2 | 20 | guard_parked_centre | 0/1000 | not defended |
| 2v2 | 20 | guard_parked_ring | 0/1000 | not defended |
| 3v2 | 20 | guard_parked_centre | 0/1000 | not defended |
| 3v2 | 20 | guard_parked_ring | 0/1000 | not defended |
| 4v2 | 20 | guard_parked_centre | 0/1000 | not defended |
| 4v2 | 20 | guard_parked_ring | 0/1000 | not defended |
| 5v2 | 20 | guard_parked_centre | 0/1000 | not defended |
| 5v2 | 20 | guard_parked_ring | 0/1000 | not defended |
| 1v3 | 20 | guard_parked_centre | 0/1000 | not defended |
| 1v3 | 20 | guard_parked_ring | 0/1000 | not defended |
| 2v3 | 20 | guard_parked_centre | 0/1000 | not defended |
| 2v3 | 20 | guard_parked_ring | 0/1000 | not defended |
| 3v3 | 20 | guard_parked_centre | 0/1000 | not defended |
| 3v3 | 20 | guard_parked_ring | 0/1000 | not defended |
| 4v3 | 20 | guard_parked_centre | 0/1000 | not defended |
| 4v3 | 20 | guard_parked_ring | 0/1000 | not defended |
| 5v3 | 20 | guard_parked_centre | 0/1000 | not defended |
| 5v3 | 20 | guard_parked_ring | 0/1000 | not defended |
| 1v1 | 40 | guard_parked_centre | 0/1000 | not defended |
| 1v1 | 40 | guard_parked_ring | 0/1000 | not defended |
| 2v1 | 40 | guard_parked_centre | 0/1000 | not defended |
| 2v1 | 40 | guard_parked_ring | 0/1000 | not defended |
| 3v1 | 40 | guard_parked_centre | 0/1000 | not defended |
| 3v1 | 40 | guard_parked_ring | 0/1000 | not defended |
| 4v1 | 40 | guard_parked_centre | 0/1000 | not defended |
| 4v1 | 40 | guard_parked_ring | 0/1000 | not defended |
| 5v1 | 40 | guard_parked_centre | 0/1000 | not defended |
| 5v1 | 40 | guard_parked_ring | 0/1000 | not defended |
| 1v2 | 40 | guard_parked_centre | 0/1000 | not defended |
| 1v2 | 40 | guard_parked_ring | 0/1000 | not defended |
| 2v2 | 40 | guard_parked_centre | 0/1000 | not defended |
| 2v2 | 40 | guard_parked_ring | 0/1000 | not defended |
| 3v2 | 40 | guard_parked_centre | 0/1000 | not defended |
| 3v2 | 40 | guard_parked_ring | 0/1000 | not defended |
| 4v2 | 40 | guard_parked_centre | 0/1000 | not defended |
| 4v2 | 40 | guard_parked_ring | 0/1000 | not defended |
| 5v2 | 40 | guard_parked_centre | 0/1000 | not defended |
| 5v2 | 40 | guard_parked_ring | 0/1000 | not defended |
| 1v3 | 40 | guard_parked_centre | 0/1000 | not defended |
| 1v3 | 40 | guard_parked_ring | 0/1000 | not defended |
| 2v3 | 40 | guard_parked_centre | 0/1000 | not defended |
| 2v3 | 40 | guard_parked_ring | 0/1000 | not defended |
| 3v3 | 40 | guard_parked_centre | 0/1000 | not defended |
| 3v3 | 40 | guard_parked_ring | 0/1000 | not defended |
| 4v3 | 40 | guard_parked_centre | 0/1000 | not defended |
| 4v3 | 40 | guard_parked_ring | 0/1000 | not defended |
| 5v3 | 40 | guard_parked_centre | 0/1000 | not defended |
| 5v3 | 40 | guard_parked_ring | 0/1000 | not defended |

Neither team's scripts are dwell-aware (spec Limits): the direction of the bias is unknown.
