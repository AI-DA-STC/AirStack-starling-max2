# Section 2 check at 1.15 m, judged (LS1R_BUILD_1P15_PLAN.md; scratch, not of record)

Training simulator, tier 1 (fast engine; Starling layer), CPU. Observed in the training simulator; not a flight result.

**Rule** (section 2, written before the run): gate file `configs/ste_ls1/distil_gates_1p15.toml` (`d5fdd013…`, R52): flips_max_games 31, cell margin 0.045, pooled 0.01, command error 0.05 / 0.05 / 0.005; headroom median ≤ 9 and ≤ 5 gated cells over 20; worse of two seeds; controls: script-oracle arm 0 changed games, the C4 analogue and the permuted-code analogue each ≥ 15 of 30 fixed cells missed (either failing voids the read).

## Controls

| Team | Script-oracle (changed games) | C4 analogue (missed of 30) | Permuted s1 | Permuted s2 | Controls |
|---|---|---|---|---|---|
| guard | 0 in 150 cells: PASS | 25 of 30: PASS | 24 of 30: PASS | 24 of 30: PASS | PASS |
| strike | 0 in 130 cells: PASS | 30 of 30: PASS | 25 of 30: PASS | 25 of 30: PASS | PASS |

## Assemblies

| Assembly | Seed | Result | Gated | Over 31 | Max | Median | Over 20 | Pooled CI | Misses | Failed keys | Lopsided cells (median) | Trigger set |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G_s1 | 150003 | **FAIL** | 150 | 4 | 51 | 2 | 6 | [-0.0015, -0.0006] | 4 | flips_max_games | 22 (0.0) | guard_mark_edge, guard_mirror |
| G_s2 | 151003 | **FAIL** | 150 | 3 | 42 | 2 | 7 | [-0.0011, -0.0002] | 3 | flips_max_games | 22 (0.0) | guard_mark_edge, guard_mirror |
| S_s1 | 150003 | **FAIL** | 130 | 1 | 41 | 1 | 3 | [-0.0018, -0.0009] | 1 | flips_max_games | 30 (0.0) | strike_converge |
| S_s2 | 151003 | **PASS** | 130 | 0 | 29 | 1 | 3 | [-0.0020, -0.0012] | 0 | — | 30 (0.0) | — |

## Command error per skill (largest active-channel RMSE; limit 0.05) and the fit screen

| Assembly | Skill | Rung | Fit | RMSE in play | Screen r7 (held-out rows) |
|---|---|---|---|---|---|
| G_s1 | guard_parked_ring | R2 | `P4s1_guard_parked_ring` | 0.002 | 0.0101 |
| G_s1 | guard_mark_edge | R2 | `P4s1_guard_mark_edge` | 0.009 | 0.0104 |
| G_s1 | guard_mirror | R2 | `P4s1_guard_mirror` | 0.028 | 0.0297 |
| G_s1 | guard_field | R2 | `P4s1_guard_field` | 0.010 | 0.0148 |
| G_s2 | guard_parked_ring | R2 | `P4s2_guard_parked_ring` | 0.002 | 0.0099 |
| G_s2 | guard_mark_edge | R2 | `P4s2_guard_mark_edge` | 0.009 | 0.0100 |
| G_s2 | guard_mirror | R2 | `P4s2_guard_mirror` | 0.027 | 0.0292 |
| G_s2 | guard_field | R2 | `P4s2_guard_field` | 0.009 | 0.0148 |
| S_s1 | strike_straight | R2 | `P4s1_strike_straight` | 0.000 | 0.0001 |
| S_s1 | strike_flank | R2 | `P4s1_strike_flank` | 0.030 | 0.0436 |
| S_s1 | strike_high | R2 | `P4s1_strike_high` | 0.001 | 0.0010 |
| S_s1 | strike_low | R2 | `P4s1_strike_low` | 0.001 | 0.0019 |
| S_s1 | strike_sacrifice | R3 | `P4s1_strike_sacrifice` | 0.020 | 0.0318 |
| S_s1 | strike_converge | R3 | `P4s1_strike_converge` | 0.033 | 0.0460 |
| S_s2 | strike_straight | R2 | `P4s2_strike_straight` | 0.000 | 0.0001 |
| S_s2 | strike_flank | R2 | `P4s2_strike_flank` | 0.030 | 0.0428 |
| S_s2 | strike_high | R2 | `P4s2_strike_high` | 0.001 | 0.0009 |
| S_s2 | strike_low | R2 | `P4s2_strike_low` | 0.001 | 0.0018 |
| S_s2 | strike_sacrifice | R3 | `P4s2_strike_sacrifice` | 0.020 | 0.0312 |
| S_s2 | strike_converge | R3 | `P4s2_strike_converge` | 0.031 | 0.0428 |

## Team results

- **guard**: FAIL (assembly S1 (all R2), worse of G_s1, G_s2: FAIL; controls PASS)
- **strike**: FAIL (assembly S2 (R3 on sacrifice and converge), worse of S_s1, S_s2: FAIL; controls PASS)

## Worst cells and failures

**G_s1**: guard_mirror+guard_mirror+guard_mirror@strike_converge 51; guard_mark_edge+guard_mirror+guard_mark_edge@strike_converge 37; guard_mark_edge+guard_mirror+guard_mirror@strike_converge 36; guard_mirror+guard_mirror+guard_mark_edge@strike_converge 34; guard_mark_edge+guard_mark_edge+guard_mirror@strike_converge 22; guard_mirror+guard_mirror+guard_mirror@strike_sacrifice 21; guard_mirror+guard_mirror+guard_mirror@strike_flank 18; guard_mirror+guard_mark_edge+guard_mark_edge@strike_converge 18; guard_mirror+guard_mark_edge+guard_mark_edge@strike_flank 16; guard_mirror+guard_mirror+guard_parked_centre@strike_flank 15
- flips_max_games: guard_mirror+guard_mirror+guard_mirror@strike_converge changed 51 games > 31
- flips_max_games: guard_mark_edge+guard_mirror+guard_mirror@strike_converge changed 36 games > 31
- flips_max_games: guard_mirror+guard_mirror+guard_mark_edge@strike_converge changed 34 games > 31
- flips_max_games: guard_mark_edge+guard_mirror+guard_mark_edge@strike_converge changed 37 games > 31

**G_s2**: guard_mirror+guard_mirror+guard_mirror@strike_converge 42; guard_mark_edge+guard_mirror+guard_mirror@strike_converge 34; guard_mirror+guard_mirror+guard_mark_edge@strike_converge 32; guard_mark_edge+guard_mirror+guard_mark_edge@strike_converge 29; guard_mirror+guard_mirror+guard_mirror@strike_flank 22; guard_mirror+guard_parked_centre+guard_mirror@strike_flank 21; guard_mark_edge+guard_mark_edge+guard_mirror@strike_converge 21; guard_mirror+guard_mirror+guard_mark_edge@strike_flank 19; guard_mirror+guard_mark_edge+guard_mark_edge@strike_flank 17; guard_mirror+guard_mark_edge+guard_mark_edge@strike_converge 15
- flips_max_games: guard_mirror+guard_mirror+guard_mirror@strike_converge changed 42 games > 31
- flips_max_games: guard_mark_edge+guard_mirror+guard_mirror@strike_converge changed 34 games > 31
- flips_max_games: guard_mirror+guard_mirror+guard_mark_edge@strike_converge changed 32 games > 31

**S_s1**: strike_converge+strike_converge+strike_converge@guard_mirror 41; strike_converge+strike_converge+strike_converge@guard_mark_edge 27; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_ring 21; strike_straight+strike_straight+strike_flank@guard_mirror 17; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_centre 14; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_mirror 14; strike_high+strike_straight+strike_flank@guard_mirror 14; strike_flank+strike_low+strike_flank@guard_mirror 14; strike_flank+strike_flank+strike_flank@guard_mark_edge 13; strike_flank+strike_flank+strike_low@guard_mirror 13
- flips_max_games: strike_converge+strike_converge+strike_converge@guard_mirror changed 41 games > 31

**S_s2**: strike_converge+strike_converge+strike_converge@guard_mirror 29; strike_converge+strike_converge+strike_converge@guard_mark_edge 27; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_ring 25; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_centre 20; strike_flank+strike_flank+strike_flank@guard_mark_edge 18; strike_straight+strike_straight+strike_flank@guard_mirror 16; strike_flank+strike_flank+strike_flank@guard_mirror 15; strike_high+strike_straight+strike_flank@guard_mirror 14; strike_flank+strike_low+strike_flank@guard_mirror 13; strike_straight+strike_straight+strike_flank@guard_field 12

