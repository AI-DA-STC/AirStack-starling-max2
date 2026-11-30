# LS1 distillation, guard team (LS1.1)

Training simulator, tier 1; observed in the training simulator. of_record: True.

- gate file: configs/ste_ls1/distil_gates_1p15.toml (sha256 6563b24bcc6b98d1464cbcc17c33ae0f120dd58839490d1f33ae02b5fbd5c24d)
- network: runs/2026-11-30_ste_ls11r_distil_1p15_guard_b/skill_net_guard.pt (sha256 363088883b088fd1c40dadf893f9e160821b3e9548b5147c9f645ccf233b91a3), device cuda
- sizes and last-round epochs per skill: guard_parked_centre 128x128x128 / 62, guard_parked_ring 128x128x128 / 62, guard_mark_edge 256x256x256 / 123, guard_mirror 256x256x256 / 123, guard_field 128x128x128 / 62
- sizes: {'games': 4096, 'ticks': 600, 'script_share': [1.0, 0.5, 0.25, 0.0], 'report_games': 1024, 'report_ticks': 600}

## Rounds

| round | rows | kept | uniform / mix / random | absent | near switch | prev net RMSE | last loss | s |
|---|---|---|---|---|---|---|---|---|
| 0 | 6474026 | 2000000 | 0.485 / 0.258 / 0.257 | 0.2 | 0.144 | - | 0.005074 | 82.2 |
| 1 | 6478360 | 2000000 | 0.474 / 0.272 / 0.254 | 0.2 | 0.169 | 0.02108 | 0.002525 | 143.4 |
| 2 | 6465310 | 2000000 | 0.466 / 0.28 / 0.254 | 0.2 | 0.169 | 0.01197 | 0.00183 | 203.9 |
| 3 | 6467706 | 2000000 | 0.465 / 0.282 / 0.253 | 0.2 | 0.166 | 0.009474 | 0.001151 | 581.6 |

## Final read (fresh, unweighted, net-flown)

| skill | RMSE per channel (active *) | p99 abs |
|---|---|---|
| guard_parked_centre | 0, 0, 0, 0 | 0, 0, 0, 0 |
| guard_parked_ring | 0.01353*, 0.01416*, 0, 0 | 0.03114, 0.03136, 0, 0 |
| guard_mark_edge | 0.00161*, 0.001614*, 0, 0 | 0.005363, 0.00543, 0, 0 |
| guard_mirror | 0.005772*, 0.005767*, 0, 0 | 0.0208, 0.02056, 0, 0 |
| guard_field | 0.0157*, 0.01511*, 0, 0 | 0.01886, 0.01876, 0, 0 |

- zero-command skill: {'name': 'guard_parked_centre', 'max_abs': 0.0}
- RMSE by live drones: {'1': 0.00485533749883404, '2': 0.01892667543318552, '3': 0.009407404618740857}
- RMSE by hold bin (ticks): {'0-12': 0.00653085881351919, '12-60': 0.0038027145854065266, '60-240': 0.005191237227316153, '240-600': 0.006584336511956894}
- mean tick-to-tick command change: {'net': 0.008541848308161437, 'scripts': 0.008515744199476984}
- game-steps per second (the report's collection): 3.234e+04

## Row marks (the report's fresh net-flown rows, each skill on its own rows; design 3.7)

The screen r7 here is not comparable with the 1.15 m check's 0.10 eligibility cut: these are the report's net-flown rows, with no 2 cm switch-margin filter (the check read held-out rows of its own rounds); no cut is applied. It ranks the fix round's candidates.

| skill | rows | bias (active) | turn deg | speed ratio | debiased RMSE | screen r7 |
|---|---|---|---|---|---|---|
| guard_parked_centre | 367642 | - | - | - | - | - |
| guard_parked_ring | 322336 | -0.0001683, -3.253e-05 | 0.05444 | 1 | 0.0053, 0.00552 | 0.00552 |
| guard_mark_edge | 343281 | 4.452e-06, -1.968e-06 | -0.005277 | 1 | 0.001793, 0.001678 | 0.001793 |
| guard_mirror | 319645 | -2.873e-05, 7.904e-05 | -0.001575 | 1 | 0.006202, 0.006104 | 0.006203 |
| guard_field | 266759 | 4.21e-05, 5.784e-05 | 0.004945 | 0.9994 | 0.006842, 0.005993 | 0.006842 |

## Clips

- guard_parked_ring v strike_straight: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
- guard_field v strike_straight: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
- guard_mark_edge v strike_straight: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
- guard_mirror v strike_straight: 4 of 4 starts finished in both arms within 2400 ticks; kept g0
