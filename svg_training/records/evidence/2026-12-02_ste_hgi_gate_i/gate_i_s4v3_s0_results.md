Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); blocking game, tag off (R68, R69); position noise on (R70)

# HG-I gate I, seed digit 0: arm S (4v3)

Read: 1000 games a cell on starts 171501 (first read), device cuda, position noise on. Teachers (B12x matrix 44ffd81a43eb): {'strike_straight': 'guard_mark_edge_z', 'strike_flank': 'guard_mark_edge_z', 'strike_high': 'guard_mark_edge_z', 'strike_low': 'guard_mark_edge_z', 'strike_sacrifice': 'guard_mark_edge_z', 'strike_converge': 'guard_mark_edge_z'}.

| Strike script | copy | teacher | oracle | zero |
|---|---|---|---|---|
| strike_straight | 101 | 100 | 102 | 0 |
| strike_flank | 541 | 551 | 541 | 0 |
| strike_high | 233 | 236 | 234 | 0 |
| strike_low | 224 | 218 | 223 | 0 |
| strike_sacrifice | 417 | 397 | 396 | 0 |
| strike_converge | 902 | 902 | 904 | 0 |

**Gate I: PASS** (PASS: the copy of record; this seed's F job may start (once B-F1 is built)).

| Strike script | copy | teacher | TOL | line | pass |
|---|---|---|---|---|---|
| strike_straight | 101 | 100 | 50 | 50 | True |
| strike_flank | 541 | 551 | 67 | 484 | True |
| strike_high | 233 | 236 | 57 | 179 | True |
| strike_low | 224 | 218 | 56 | 162 | True |
| strike_sacrifice | 417 | 397 | 66 | 331 | True |
| strike_converge | 902 | 902 | 50 | 852 | True |

Controls: ctl_reference_replay PASS, ctl_k1h PASS, ctl_untrained_is_still PASS, ctl_paired_starts PASS, tags_one_for_one PASS, no_nonfinite_actions PASS, ctl_i_labels PASS, ctl_i_load PASS, ctl_i_oracle PASS, ctl_i_zero PASS, ctl_paired_starts_read PASS, tags_one_for_one_read PASS, no_nonfinite_actions_read PASS

Clips (the same game index for every player):
- strike_straight game 7: copy videos/strike_straight_game7_copy_hold.gif, teacher videos/strike_straight_game7_teacher_hold.gif
- strike_straight game 0: copy videos/strike_straight_game0_copy_reach.gif, teacher videos/strike_straight_game0_teacher_reach.gif
- strike_sacrifice game 1: copy videos/strike_sacrifice_game1_copy_hold.gif, teacher videos/strike_sacrifice_game1_teacher_reach.gif
- strike_sacrifice game 0: copy videos/strike_sacrifice_game0_copy_reach.gif, teacher videos/strike_sacrifice_game0_teacher_reach.gif
- strike_sacrifice game 2: copy videos/strike_sacrifice_game2_copy_hold.gif, teacher videos/strike_sacrifice_game2_teacher_hold.gif
