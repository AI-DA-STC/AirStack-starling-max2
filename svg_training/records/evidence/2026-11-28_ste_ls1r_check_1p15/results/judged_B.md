# Section 2 check at 1.15 m, judged (LS1R_BUILD_1P15_PLAN.md; scratch, not of record) — B test, 3x256 for guard_mirror, guard_mark_edge, strike_converge (owner R61; replay set 6; the oracle and C4 analogue reused from the first read)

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
| G6_s1 | 150003 | **PASS** | 150 | 0 | 18 | 1 | 0 | [-0.0004, +0.0001] | 0 | — | 22 (0.0) | — |
| G6_s2 | 151003 | **PASS** | 150 | 0 | 16 | 0 | 0 | [-0.0003, +0.0003] | 0 | — | 22 (0.0) | — |
| S6_s1 | 150003 | **PASS** | 130 | 0 | 24 | 1 | 2 | [-0.0018, -0.0009] | 0 | — | 30 (0.0) | — |
| S6_s2 | 151003 | **PASS** | 130 | 0 | 25 | 1 | 3 | [-0.0020, -0.0012] | 0 | — | 30 (0.0) | — |

## Command error per skill (largest active-channel RMSE; limit 0.05) and the fit screen

| Assembly | Skill | Rung | Fit | RMSE in play | Screen r7 (held-out rows) |
|---|---|---|---|---|---|
| G6_s1 | guard_parked_ring | R2 | `P4s1_guard_parked_ring` | 0.002 | 0.0101 |
| G6_s1 | guard_mark_edge | R2 | `P6s1_guard_mark_edge` | 0.003 | 0.0033 |
| G6_s1 | guard_mirror | R2 | `P6s1_guard_mirror` | 0.009 | 0.0095 |
| G6_s1 | guard_field | R2 | `P4s1_guard_field` | 0.010 | 0.0148 |
| G6_s2 | guard_parked_ring | R2 | `P4s2_guard_parked_ring` | 0.002 | 0.0099 |
| G6_s2 | guard_mark_edge | R2 | `P6s2_guard_mark_edge` | 0.003 | 0.0033 |
| G6_s2 | guard_mirror | R2 | `P6s2_guard_mirror` | 0.009 | 0.0097 |
| G6_s2 | guard_field | R2 | `P4s2_guard_field` | 0.009 | 0.0148 |
| S6_s1 | strike_straight | R2 | `P4s1_strike_straight` | 0.000 | 0.0001 |
| S6_s1 | strike_flank | R2 | `P4s1_strike_flank` | 0.030 | 0.0436 |
| S6_s1 | strike_high | R2 | `P4s1_strike_high` | 0.001 | 0.0010 |
| S6_s1 | strike_low | R2 | `P4s1_strike_low` | 0.001 | 0.0019 |
| S6_s1 | strike_sacrifice | R3 | `P4s1_strike_sacrifice` | 0.020 | 0.0318 |
| S6_s1 | strike_converge | R3 | `P6s1_strike_converge` | 0.020 | 0.0305 |
| S6_s2 | strike_straight | R2 | `P4s2_strike_straight` | 0.000 | 0.0001 |
| S6_s2 | strike_flank | R2 | `P4s2_strike_flank` | 0.030 | 0.0428 |
| S6_s2 | strike_high | R2 | `P4s2_strike_high` | 0.001 | 0.0009 |
| S6_s2 | strike_low | R2 | `P4s2_strike_low` | 0.001 | 0.0018 |
| S6_s2 | strike_sacrifice | R3 | `P4s2_strike_sacrifice` | 0.020 | 0.0312 |
| S6_s2 | strike_converge | R3 | `P6s2_strike_converge` | 0.019 | 0.0304 |

## Team results

- **guard**: PASS (assembly S1 (all R2), worse of G6_s1, G6_s2: PASS; controls PASS)
- **strike**: PASS (assembly S2 (R3 on sacrifice and converge), worse of S6_s1, S6_s2: PASS; controls PASS)

## Worst cells and failures

**G6_s1**: guard_mirror+guard_mirror+guard_mirror@strike_converge 18; guard_mark_edge+guard_mark_edge+guard_mirror@strike_converge 11; guard_mirror+guard_mirror+guard_parked_centre@strike_flank 9; guard_mirror+guard_mark_edge+guard_mark_edge@strike_converge 9; guard_mirror+guard_parked_centre+guard_mirror@strike_flank 8; guard_mirror+guard_mirror+guard_mirror@strike_sacrifice 8; guard_mark_edge+guard_mirror+guard_mirror@strike_converge 8; guard_mirror+guard_mirror+guard_mark_edge@strike_converge 8; guard_mark_edge+guard_mirror+guard_mark_edge@strike_converge 8; guard_mirror+guard_mirror+guard_mirror@strike_flank 7

**G6_s2**: guard_mirror+guard_mirror+guard_mirror@strike_converge 16; guard_mirror+guard_mirror+guard_mark_edge@strike_converge 11; guard_mirror+guard_mirror+guard_parked_centre@strike_flank 10; guard_mirror+guard_parked_centre+guard_mirror@strike_flank 10; guard_mark_edge+guard_mirror+guard_mark_edge@strike_converge 10; guard_mirror+guard_mirror+guard_mirror@strike_flank 9; guard_mark_edge+guard_mirror+guard_mirror@strike_converge 9; guard_mirror+guard_mark_edge+guard_mark_edge@strike_sacrifice 8; guard_parked_centre+guard_mirror+guard_mirror@strike_flank 7; guard_mark_edge+guard_mark_edge+guard_mirror@strike_converge 7

**S6_s1**: strike_converge+strike_converge+strike_converge@guard_mark_edge 24; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_ring 21; strike_converge+strike_converge+strike_converge@guard_mirror 20; strike_straight+strike_straight+strike_flank@guard_mirror 17; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_centre 14; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_mirror 14; strike_high+strike_straight+strike_flank@guard_mirror 14; strike_flank+strike_low+strike_flank@guard_mirror 14; strike_flank+strike_flank+strike_flank@guard_mark_edge 13; strike_flank+strike_flank+strike_low@guard_mirror 13

**S6_s2**: strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_ring 25; strike_converge+strike_converge+strike_converge@guard_mirror 25; strike_converge+strike_converge+strike_converge@guard_mark_edge 22; strike_sacrifice+strike_sacrifice+strike_sacrifice@guard_parked_centre 20; strike_flank+strike_flank+strike_flank@guard_mark_edge 18; strike_straight+strike_straight+strike_flank@guard_mirror 16; strike_flank+strike_flank+strike_flank@guard_mirror 15; strike_high+strike_straight+strike_flank@guard_mirror 14; strike_flank+strike_low+strike_flank@guard_mirror 13; strike_straight+strike_straight+strike_flank@guard_field 12

