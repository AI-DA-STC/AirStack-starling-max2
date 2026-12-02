Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); blocking game, tag off (R68, R69); position noise on (R70)

# HG-I B12x held-12 matrix, 2v1: every teacher candidate, the Guard command held 12 ticks

1000 games a cell on L2.9 (T123)'s starts, device cuda, position noise on; of record: True. Control: PASS (hold 1 in the band around the reference cell). Wilson 95 % intervals. Scripts only: no clips (spec section 6).

## Candidates (spec section 2, the inclusion rule)

1. guard_mirror_z (height): height script (always a candidate)
2. guard_mark_edge_z (height): height script (always a candidate)
3. guard_field_z (height): height script (always a candidate)
4. guard_mirror (parent): parent within 50 games of the best: strike_flank 987 v best 1000
5. guard_mark_edge (parent): parent within 50 games of the best: strike_flank 998 v best 1000
6. guard_field (parent): parent within 50 games of the best: strike_flank 990 v best 1000

| Guard script | Strike script | Closed loop (reference) | Hold 1 (band) | Held | Held - closed |
|---|---|---|---|---|---|
| guard_mirror_z | strike_straight | 1000/1000 (99.6-100.0 %) | 1000/1000 (99.6-100.0 %) (+/- 10, PASS) | 1000/1000 (99.6-100.0 %) | +0.000 |
| guard_mirror_z | strike_flank | 1000/1000 (99.6-100.0 %) | 1000/1000 (99.6-100.0 %) (+/- 10, PASS) | 1000/1000 (99.6-100.0 %) | +0.000 |
| guard_mirror_z | strike_high | 926/1000 (90.8-94.1 %) | 929/1000 (91.1-94.3 %) (+/- 41, PASS) | 637/1000 (60.7-66.6 %) | -0.289 |
| guard_mirror_z | strike_low | 830/1000 (80.5-85.2 %) | 835/1000 (81.1-85.7 %) (+/- 59, PASS) | 545/1000 (51.4-57.6 %) | -0.285 |
| guard_mark_edge_z | strike_straight | 996/1000 (99.0-99.8 %) | 997/1000 (99.1-99.9 %) (+/- 10, PASS) | 998/1000 (99.3-99.9 %) | +0.002 |
| guard_mark_edge_z | strike_flank | 993/1000 (98.6-99.7 %) | 987/1000 (97.8-99.2 %) (+/- 14, PASS) | 974/1000 (96.2-98.2 %) | -0.019 |
| guard_mark_edge_z | strike_high | 840/1000 (81.6-86.1 %) | 835/1000 (81.1-85.7 %) (+/- 58, PASS) | 609/1000 (57.8-63.9 %) | -0.231 |
| guard_mark_edge_z | strike_low | 735/1000 (70.7-76.1 %) | 745/1000 (71.7-77.1 %) (+/- 70, PASS) | 549/1000 (51.8-58.0 %) | -0.186 |
| guard_field_z | strike_straight | 998/1000 (99.3-99.9 %) | 997/1000 (99.1-99.9 %) (+/- 10, PASS) | 997/1000 (99.1-99.9 %) | -0.001 |
| guard_field_z | strike_flank | 995/1000 (98.8-99.8 %) | 991/1000 (98.3-99.5 %) (+/- 12, PASS) | 986/1000 (97.7-99.2 %) | -0.009 |
| guard_field_z | strike_high | 840/1000 (81.6-86.1 %) | 840/1000 (81.6-86.1 %) (+/- 58, PASS) | 611/1000 (58.0-64.1 %) | -0.229 |
| guard_field_z | strike_low | 738/1000 (71.0-76.4 %) | 762/1000 (73.5-78.7 %) (+/- 69, PASS) | 549/1000 (51.8-58.0 %) | -0.189 |
| guard_mirror | strike_straight | 10/1000 (0.5-1.8 %) | 6/1000 (0.3-1.3 %) (+/- 16, PASS) | 7/1000 (0.3-1.4 %) | -0.003 |
| guard_mirror | strike_flank | 987/1000 (97.8-99.2 %) | 984/1000 (97.4-99.0 %) (+/- 18, PASS) | 997/1000 (99.1-99.9 %) | +0.010 |
| guard_mirror | strike_high | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 0/1000 (0.0-0.4 %) | +0.000 |
| guard_mirror | strike_low | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 0/1000 (0.0-0.4 %) | +0.000 |
| guard_mark_edge | strike_straight | 35/1000 (2.5-4.8 %) | 36/1000 (2.6-4.9 %) (+/- 29, PASS) | 38/1000 (2.8-5.2 %) | +0.003 |
| guard_mark_edge | strike_flank | 998/1000 (99.3-99.9 %) | 998/1000 (99.3-99.9 %) (+/- 10, PASS) | 993/1000 (98.6-99.7 %) | -0.005 |
| guard_mark_edge | strike_high | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 0/1000 (0.0-0.4 %) | +0.000 |
| guard_mark_edge | strike_low | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 0/1000 (0.0-0.4 %) | +0.000 |
| guard_field | strike_straight | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 0/1000 (0.0-0.4 %) | +0.000 |
| guard_field | strike_flank | 990/1000 (98.2-99.5 %) | 994/1000 (98.7-99.7 %) (+/- 16, PASS) | 983/1000 (97.3-98.9 %) | -0.007 |
| guard_field | strike_high | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 0/1000 (0.0-0.4 %) | +0.000 |
| guard_field | strike_low | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 0/1000 (0.0-0.4 %) | +0.000 |

## Teachers (computed by code from the held counts; spec section 2)

- Maximin (S rule): guard_mark_edge_z, worst 549/1000 v strike_low.
- Per cell (M rule): strike_straight guard_mirror_z 1000/1000; strike_flank guard_mirror_z 1000/1000; strike_high guard_mirror_z 637/1000; strike_low guard_mark_edge_z 549/1000.
- M is S: False.
- Arms: c2v1 guard_mark_edge_z.
- Worst held cell of each candidate (INFO): guard_mirror_z 545/1000 v strike_low; guard_mark_edge_z 549/1000 v strike_low; guard_field_z 549/1000 v strike_low; guard_mirror 0/1000 v strike_high; guard_mark_edge 0/1000 v strike_high; guard_field 0/1000 v strike_straight.
