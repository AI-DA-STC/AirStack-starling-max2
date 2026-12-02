Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); blocking game, tag off (R68, R69); position noise on (R70)

# HG-I I pilot: arm S (4v3)

Read: 1000 games a cell on starts 171603 (first read), device cuda, position noise on. Teachers (B12x matrix 44ffd81a43eb): {'strike_straight': 'guard_mark_edge_z', 'strike_flank': 'guard_mark_edge_z', 'strike_high': 'guard_mark_edge_z', 'strike_low': 'guard_mark_edge_z', 'strike_sacrifice': 'guard_mark_edge_z', 'strike_converge': 'guard_mark_edge_z'}.

| Strike script | copy_128x128 | copy_256x256 | teacher |
|---|---|---|---|
| strike_straight | 102 | 89 | 104 |
| strike_flank | 499 | 503 | 502 |
| strike_high | 218 | 221 | 222 |
| strike_low | 200 | 199 | 203 |
| strike_sacrifice | 429 | 411 | 394 |
| strike_converge | 881 | 886 | 885 |

Epoch rule: validation RMSE {'10': 0.03540420472226698, '20': 0.025961256827634817, '40': 0.01975618085178101} -> E = 40.
Size rule (gate I's cell rule only): {'[128, 128]': {'pass': True, 'worst_margin': 46}, '[256, 256]': {'pass': True, 'worst_margin': 35}} -> [128, 128].

Controls: ctl_reference_replay PASS, ctl_k1h PASS, ctl_untrained_is_still PASS, ctl_paired_starts PASS, tags_one_for_one PASS, no_nonfinite_actions PASS, ctl_i_labels PASS, ctl_i_load PASS, ctl_paired_starts_read PASS, tags_one_for_one_read PASS, no_nonfinite_actions_read PASS

Clips (the same game index for every player):
- strike_straight game 7: copy_128x128 videos/strike_straight_game7_copy_128x128_hold.gif, copy_256x256 videos/strike_straight_game7_copy_256x256_hold.gif, teacher videos/strike_straight_game7_teacher_hold.gif
- strike_straight game 0: copy_128x128 videos/strike_straight_game0_copy_128x128_reach.gif, copy_256x256 videos/strike_straight_game0_copy_256x256_reach.gif, teacher videos/strike_straight_game0_teacher_reach.gif
- strike_sacrifice game 1: copy_128x128 videos/strike_sacrifice_game1_copy_128x128_hold.gif, copy_256x256 videos/strike_sacrifice_game1_copy_256x256_hold.gif, teacher videos/strike_sacrifice_game1_teacher_reach.gif
- strike_sacrifice game 0: copy_128x128 videos/strike_sacrifice_game0_copy_128x128_reach.gif, copy_256x256 videos/strike_sacrifice_game0_copy_256x256_reach.gif, teacher videos/strike_sacrifice_game0_teacher_reach.gif
- strike_sacrifice game 2: copy_128x128 videos/strike_sacrifice_game2_copy_128x128_hold.gif, copy_256x256 videos/strike_sacrifice_game2_copy_256x256_hold.gif, teacher videos/strike_sacrifice_game2_teacher_hold.gif
