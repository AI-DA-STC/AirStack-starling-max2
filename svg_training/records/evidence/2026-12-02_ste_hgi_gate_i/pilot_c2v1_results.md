Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory); blocking game, tag off (R68, R69); position noise on (R70)

# HG-I I pilot: arm C (2v1)

Read: 1000 games a cell on starts 171603 (first read), device cuda, position noise on. Teachers (B12x matrix 1e742506fcb7): {'strike_straight': 'guard_mark_edge_z', 'strike_flank': 'guard_mark_edge_z', 'strike_high': 'guard_mark_edge_z', 'strike_low': 'guard_mark_edge_z'}.

| Strike script | copy_128x128 | copy_256x256 | teacher |
|---|---|---|---|
| strike_straight | 995 | 994 | 997 |
| strike_flank | 968 | 973 | 974 |
| strike_high | 619 | 625 | 631 |
| strike_low | 581 | 586 | 587 |

Epoch rule: validation RMSE {'10': 0.03512380051378228, '20': 0.026035923777554384, '40': 0.019535653191269167} -> E = 40.
Size rule (gate I's cell rule only): {'[128, 128]': {'pass': True, 'worst_margin': 44}, '[256, 256]': {'pass': True, 'worst_margin': 47}} -> [128, 128].

INFO, not applied by the size rule: C's no-drop line 515 of 1000; worst cell per copy {'[128, 128]': {'strike': 'strike_low', 'k': 581}, '[256, 256]': {'strike': 'strike_low', 'k': 586}}.

Controls: ctl_reference_replay PASS, ctl_k1h PASS, ctl_untrained_is_still PASS, ctl_untrained_holds_at_most PASS, ctl_paired_starts PASS, tags_one_for_one PASS, no_nonfinite_actions PASS, ctl_i_labels PASS, ctl_i_load PASS, ctl_paired_starts_read PASS, tags_one_for_one_read PASS, no_nonfinite_actions_read PASS

Clips (the same game index for every player):
- strike_low game 0: copy_128x128 videos/strike_low_game0_copy_128x128_hold.gif, copy_256x256 videos/strike_low_game0_copy_256x256_hold.gif, teacher videos/strike_low_game0_teacher_hold.gif
- strike_low game 1: copy_128x128 videos/strike_low_game1_copy_128x128_reach.gif, copy_256x256 videos/strike_low_game1_copy_256x256_reach.gif, teacher videos/strike_low_game1_teacher_reach.gif
- strike_high game 0: copy_128x128 videos/strike_high_game0_copy_128x128_hold.gif, copy_256x256 videos/strike_high_game0_copy_256x256_hold.gif, teacher videos/strike_high_game0_teacher_hold.gif
- strike_high game 1: copy_128x128 videos/strike_high_game1_copy_128x128_reach.gif, copy_256x256 videos/strike_high_game1_copy_256x256_reach.gif, teacher videos/strike_high_game1_teacher_reach.gif
