# LS1 distillation, strike team (LS1.1)

Training simulator, tier 1; observed in the training simulator. of_record: True.

- gate file: configs/ste_ls1/distil_gates_1p15.toml (sha256 6563b24bcc6b98d1464cbcc17c33ae0f120dd58839490d1f33ae02b5fbd5c24d)
- network: runs/2026-11-30_ste_ls11r_distil_1p15_strike/skill_net_strike.pt (sha256 959fb42ff0f077e163a456a565f7fa4e0e06c3160afd34abc2d6a12723882b14), device cuda
- sizes and last-round epochs per skill: strike_straight 128x128x128 / 62, strike_flank 128x128x128 / 62, strike_high 128x128x128 / 62, strike_low 128x128x128 / 62, strike_sacrifice 128x128x128 / 62, strike_converge 256x256x256 / 123
- sizes: {'games': 4096, 'ticks': 600, 'script_share': [1.0, 0.5, 0.25, 0.0], 'report_games': 1024, 'report_ticks': 600}

## Rounds

| round | rows | kept | uniform / mix / random | absent | near switch | prev net RMSE | last loss | s |
|---|---|---|---|---|---|---|---|---|
| 0 | 6475762 | 2000000 | 0.494 / 0.2 / 0.306 | 0.2 | 0.331 | - | 0.006561 | 107.0 |
| 1 | 6483487 | 2000000 | 0.493 / 0.204 / 0.303 | 0.2 | 0.477 | 0.0225 | 0.005855 | 179.9 |
| 2 | 6472783 | 2000000 | 0.493 / 0.204 / 0.303 | 0.2 | 0.459 | 0.01505 | 0.004903 | 258.8 |
| 3 | 6470274 | 2000000 | 0.494 / 0.204 / 0.301 | 0.2 | 0.454 | 0.01241 | 0.002525 | 726.0 |

## Final read (fresh, unweighted, net-flown)

| skill | RMSE per channel (active *) | p99 abs |
|---|---|---|
| strike_straight | 3.586e-05*, 3.532e-05*, 0, 0 | 0.0001181, 0.0001178, 0, 0 |
| strike_flank | 0.02053*, 0.02249*, 0, 0 | 0.03078, 0.02961, 0, 0 |
| strike_high | 0.0005492*, 0.0005565*, 0.0004585*, 0 | 0.001167, 0.001154, 0.001422, 0 |
| strike_low | 0.0006059*, 0.0005963*, 0.0003738*, 0 | 0.0009317, 0.0009249, 0.001141, 0 |
| strike_sacrifice | 0.01966*, 0.01875*, 0, 0 | 0.02153, 0.0212, 0, 0 |
| strike_converge | 0.01422*, 0.01404*, 0, 0 | 0.02133, 0.02058, 0, 0 |

- zero-command skill: None
- RMSE by live drones: {'1': 0.011666039061412566, '2': 0.014459473821430197, '3': 0.011866362014831844}
- RMSE by hold bin (ticks): {'0-12': 0.013207074398952417, '12-60': 0.012352337456359299, '60-240': 0.01631915372477579, '240-600': 0.0170678093967126}
- mean tick-to-tick command change: {'net': 0.01250884594785247, 'scripts': 0.012378880284055892}
- game-steps per second (the report's collection): 3.149e+04

## Row marks (the report's fresh net-flown rows, each skill on its own rows; design 3.7)

The screen r7 here is not comparable with the 1.15 m check's 0.10 eligibility cut: these are the report's net-flown rows, with no 2 cm switch-margin filter (the check read held-out rows of its own rounds); no cut is applied. It ranks the fix round's candidates.

| skill | rows | bias (active) | turn deg | speed ratio | debiased RMSE | screen r7 |
|---|---|---|---|---|---|---|
| strike_straight | 202906 | -2.951e-06, 1.206e-06 | 0.000308 | 1 | 3.229e-05, 3.138e-05 | 3.242e-05 |
| strike_flank | 234542 | -7.098e-05, 5.702e-05 | 0.005708 | 0.9983 | 0.02319, 0.02371 | 0.02371 |
| strike_high | 231321 | -4.492e-06, -1.052e-05, 0.0002183 | 0.001976 | 1 | 0.0005027, 0.0005376, 0.0006234 | 0.0006605 |
| strike_low | 246299 | 4.03e-06, 5.888e-06, 5.866e-05 | 0.004444 | 1 | 0.0008152, 0.0007678, 0.0006379 | 0.0008152 |
| strike_sacrifice | 293098 | 2.258e-06, -7.46e-06 | 0.004739 | 1 | 0.01715, 0.018 | 0.018 |
| strike_converge | 411600 | -5.059e-05, -1.462e-05 | 0.007283 | 0.9993 | 0.01623, 0.01593 | 0.01623 |

## Clips

- strike_sacrifice v guard_field: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
- strike_converge v guard_field: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
- strike_flank v guard_field: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
- strike_straight v guard_field: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
