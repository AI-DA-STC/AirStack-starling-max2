Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); blocking game, tag off (R68, R69); position noise on (R70)

# HG-I B12x held-12 matrix, 4v3: every teacher candidate, the Guard command held 12 ticks

1000 games a cell on L2.9 (T123)'s starts, device cuda, position noise on; of record: True. Control: PASS (hold 1 in the band around the reference cell). Wilson 95 % intervals. Scripts only: no clips (spec section 6).

## Candidates (spec section 2, the inclusion rule)

1. guard_mirror_z (height): height script (always a candidate)
2. guard_mark_edge_z (height): height script (always a candidate)
3. guard_field_z (height): height script (always a candidate)

| Guard script | Strike script | Closed loop (reference) | Hold 1 (band) | Held | Held - closed |
|---|---|---|---|---|---|
| guard_mirror_z | strike_straight | 170/1000 (14.8-19.5 %) | 166/1000 (14.4-19.0 %) (+/- 59, PASS) | 146/1000 (12.5-16.9 %) | -0.024 |
| guard_mirror_z | strike_flank | 414/1000 (38.4-44.5 %) | 418/1000 (38.8-44.9 %) (+/- 78, PASS) | 424/1000 (39.4-45.5 %) | +0.010 |
| guard_mirror_z | strike_high | 280/1000 (25.3-30.9 %) | 267/1000 (24.1-29.5 %) (+/- 71, PASS) | 216/1000 (19.2-24.3 %) | -0.064 |
| guard_mirror_z | strike_low | 266/1000 (24.0-29.4 %) | 275/1000 (24.8-30.3 %) (+/- 70, PASS) | 202/1000 (17.8-22.8 %) | -0.064 |
| guard_mirror_z | strike_sacrifice | 52/1000 (4.0-6.8 %) | 49/1000 (3.7-6.4 %) (+/- 35, PASS) | 8/1000 (0.4-1.6 %) | -0.044 |
| guard_mirror_z | strike_converge | 864/1000 (84.1-88.4 %) | 867/1000 (84.5-88.7 %) (+/- 54, PASS) | 863/1000 (84.0-88.3 %) | -0.001 |
| guard_mark_edge_z | strike_straight | 128/1000 (10.9-15.0 %) | 136/1000 (11.6-15.9 %) (+/- 53, PASS) | 122/1000 (10.3-14.4 %) | -0.006 |
| guard_mark_edge_z | strike_flank | 516/1000 (48.5-54.7 %) | 519/1000 (48.8-55.0 %) (+/- 79, PASS) | 512/1000 (48.1-54.3 %) | -0.004 |
| guard_mark_edge_z | strike_high | 288/1000 (26.1-31.7 %) | 288/1000 (26.1-31.7 %) (+/- 71, PASS) | 244/1000 (21.8-27.2 %) | -0.044 |
| guard_mark_edge_z | strike_low | 280/1000 (25.3-30.9 %) | 284/1000 (25.7-31.3 %) (+/- 71, PASS) | 229/1000 (20.4-25.6 %) | -0.051 |
| guard_mark_edge_z | strike_sacrifice | 510/1000 (47.9-54.1 %) | 520/1000 (48.9-55.1 %) (+/- 79, PASS) | 380/1000 (35.0-41.0 %) | -0.130 |
| guard_mark_edge_z | strike_converge | 885/1000 (86.4-90.3 %) | 882/1000 (86.1-90.1 %) (+/- 50, PASS) | 885/1000 (86.4-90.3 %) | +0.000 |
| guard_field_z | strike_straight | 394/1000 (36.4-42.5 %) | 393/1000 (36.3-42.4 %) (+/- 77, PASS) | 388/1000 (35.8-41.9 %) | -0.006 |
| guard_field_z | strike_flank | 809/1000 (78.3-83.2 %) | 812/1000 (78.7-83.5 %) (+/- 62, PASS) | 824/1000 (79.9-84.6 %) | +0.015 |
| guard_field_z | strike_high | 434/1000 (40.4-46.5 %) | 440/1000 (41.0-47.1 %) (+/- 78, PASS) | 408/1000 (37.8-43.9 %) | -0.026 |
| guard_field_z | strike_low | 434/1000 (40.4-46.5 %) | 431/1000 (40.1-46.2 %) (+/- 78, PASS) | 399/1000 (36.9-43.0 %) | -0.035 |
| guard_field_z | strike_sacrifice | 0/1000 (0.0-0.4 %) | 0/1000 (0.0-0.4 %) (+/- 10, PASS) | 1/1000 (0.0-0.6 %) | +0.001 |
| guard_field_z | strike_converge | 940/1000 (92.4-95.3 %) | 941/1000 (92.5-95.4 %) (+/- 38, PASS) | 910/1000 (89.1-92.6 %) | -0.030 |

## Teachers (computed by code from the held counts; spec section 2)

- Maximin (S rule): guard_mark_edge_z, worst 122/1000 v strike_straight.
- Per cell (M rule): strike_straight guard_field_z 388/1000; strike_flank guard_field_z 824/1000; strike_high guard_field_z 408/1000; strike_low guard_field_z 399/1000; strike_sacrifice guard_mark_edge_z 380/1000; strike_converge guard_field_z 910/1000.
- M is S: False.
- Arms: s4v3 guard_mark_edge_z; m4v3 strike_straight guard_field_z, strike_flank guard_field_z, strike_high guard_field_z, strike_low guard_field_z, strike_sacrifice guard_mark_edge_z, strike_converge guard_field_z.
- Worst held cell of each candidate (INFO): guard_mirror_z 8/1000 v strike_sacrifice; guard_mark_edge_z 122/1000 v strike_straight; guard_field_z 1/1000 v strike_sacrifice.
