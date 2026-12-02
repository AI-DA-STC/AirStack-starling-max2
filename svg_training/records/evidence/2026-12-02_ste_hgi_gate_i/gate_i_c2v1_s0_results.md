Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); blocking game, tag off (R68, R69); position noise on (R70)

# HG-I gate I, seed digit 0: arm C (2v1)

Read: 1000 games a cell on starts 171501 (first read), device cuda, position noise on. Teachers (B12x matrix 1e742506fcb7): {'strike_straight': 'guard_mark_edge_z', 'strike_flank': 'guard_mark_edge_z', 'strike_high': 'guard_mark_edge_z', 'strike_low': 'guard_mark_edge_z'}.

| Strike script | copy | teacher | oracle | zero |
|---|---|---|---|---|
| strike_straight | 995 | 997 | 996 | 0 |
| strike_flank | 971 | 984 | 980 | 0 |
| strike_high | 640 | 652 | 646 | 0 |
| strike_low | 596 | 597 | 594 | 0 |

**Gate I: PASS** (PASS: the copy of record; this seed's F job may start (once B-F1 is built)).

| Strike script | copy | teacher | TOL | line | pass |
|---|---|---|---|---|---|
| strike_straight | 995 | 997 | 50 | 947 | True |
| strike_flank | 971 | 984 | 50 | 934 | True |
| strike_high | 640 | 652 | 64 | 588 | True |
| strike_low | 596 | 597 | 66 | 531 | True |

C no-drop: worst cell strike_low 596 >= 515 (103/200 of the games): True.

Controls: ctl_reference_replay PASS, ctl_k1h PASS, ctl_untrained_is_still PASS, ctl_untrained_holds_at_most PASS, ctl_paired_starts PASS, tags_one_for_one PASS, no_nonfinite_actions PASS, ctl_i_labels PASS, ctl_i_load PASS, ctl_i_oracle PASS, ctl_i_zero PASS, ctl_paired_starts_read PASS, tags_one_for_one_read PASS, no_nonfinite_actions_read PASS

Clips (the same game index for every player):
- strike_low game 0: copy videos/strike_low_game0_copy_hold.gif, teacher videos/strike_low_game0_teacher_hold.gif
- strike_low game 1: copy videos/strike_low_game1_copy_reach.gif, teacher videos/strike_low_game1_teacher_reach.gif
- strike_high game 0: copy videos/strike_high_game0_copy_hold.gif, teacher videos/strike_high_game0_teacher_hold.gif
- strike_high game 1: copy videos/strike_high_game1_copy_reach.gif, teacher videos/strike_high_game1_teacher_reach.gif
