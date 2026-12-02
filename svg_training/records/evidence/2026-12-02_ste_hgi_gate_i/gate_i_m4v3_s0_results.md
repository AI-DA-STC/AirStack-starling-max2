Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); blocking game, tag off (R68, R69); position noise on (R70)

# HG-I gate I, seed digit 0: arm M (4v3)

Read: 1000 games a cell on starts 171501 (first read), device cuda, position noise on. Teachers (B12x matrix 44ffd81a43eb): {'strike_straight': 'guard_field_z', 'strike_flank': 'guard_field_z', 'strike_high': 'guard_field_z', 'strike_low': 'guard_field_z', 'strike_sacrifice': 'guard_mark_edge_z', 'strike_converge': 'guard_field_z'}.

| Strike script | copy | teacher | oracle | zero |
|---|---|---|---|---|
| strike_straight | 78 | 390 | 399 | 0 |
| strike_flank | 658 | 823 | 825 | 0 |
| strike_high | 481 | 391 | 388 | 0 |
| strike_low | 475 | 373 | 376 | 0 |
| strike_sacrifice | 210 | 397 | 397 | 0 |
| strike_converge | 861 | 910 | 909 | 0 |

**Gate I: FAIL** (FAIL: imitation failed at the run 0 seed: the diagnosis read (cells, axes, where in the game), then one announced fix round (a new version of the arm's I gate file) and the second read on fresh starts 171606).

| Strike script | copy | teacher | TOL | line | pass |
|---|---|---|---|---|---|
| strike_straight | 78 | 390 | 66 | 324 | False |
| strike_flank | 658 | 823 | 52 | 771 | False |
| strike_high | 481 | 391 | 66 | 325 | True |
| strike_low | 475 | 373 | 65 | 308 | True |
| strike_sacrifice | 210 | 397 | 66 | 331 | False |
| strike_converge | 861 | 910 | 50 | 860 | True |

Reasons: strike_straight: copy 78 < teacher 390 - TOL 66 = 324; strike_flank: copy 658 < teacher 823 - TOL 52 = 771; strike_sacrifice: copy 210 < teacher 397 - TOL 66 = 331

Controls: ctl_reference_replay PASS, ctl_k1h PASS, ctl_untrained_is_still PASS, ctl_paired_starts PASS, tags_one_for_one PASS, no_nonfinite_actions PASS, ctl_i_labels PASS, ctl_i_load PASS, ctl_i_oracle PASS, ctl_i_zero PASS, ctl_paired_starts_read PASS, tags_one_for_one_read PASS, no_nonfinite_actions_read PASS

Clips (the same game index for every player):
- strike_straight game 7: copy videos/strike_straight_game7_copy_hold.gif, teacher videos/strike_straight_game7_teacher_hold.gif
- strike_straight game 0: copy videos/strike_straight_game0_copy_reach.gif, teacher videos/strike_straight_game0_teacher_hold.gif
- strike_straight game 1: copy videos/strike_straight_game1_copy_reach.gif, teacher videos/strike_straight_game1_teacher_reach.gif
- strike_sacrifice game 5: copy videos/strike_sacrifice_game5_copy_hold.gif, teacher videos/strike_sacrifice_game5_teacher_hold.gif
- strike_sacrifice game 0: copy videos/strike_sacrifice_game0_copy_reach.gif, teacher videos/strike_sacrifice_game0_teacher_reach.gif
- strike_sacrifice game 2: copy videos/strike_sacrifice_game2_copy_reach.gif, teacher videos/strike_sacrifice_game2_teacher_hold.gif
