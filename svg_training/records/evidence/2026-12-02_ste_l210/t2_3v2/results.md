Simulator: training simulator, tier 2 (the same command chain driving the Isaac Lab 2.3.2 rigid-body Starling in PhysX, PX4 1.14 cascade copy, SIM-ONLY yaw gains; state error of the nominal parameter file, EXPLORATORY); tag off. Observed in the training simulator; nothing here is a flight result. State-error values: EXPLORATORY (T63).

# L2.10: height scripts on tier 2, 3v2 (INFO)

## Controls (read these first; any control not PASS or INFO: no number is reported)

| Control | Status | Detail |
|---|---|---|
| tier1_run_ok | **PASS** | the tier-1 run is complete, every control PASS, gate file 3024cc98c7fa, one start set for 3v2 (5d387515416d) |
| condition_3v2 | **PASS** | tier 2 v the blocking file: ['starling.backend', 'starling.physics_params']; the main file v the blocking file: ['estimate_error.enabled', 'estimate_error.pos_sigma_m', 'estimate_error.pos_tau_s', 'estimate_error.vel_sigma_mps', 'estimate_error.vel_tau_s', 'estimate_error.commander_reads']; the parameter file differs from the off file besides state_error_* in []; flies its file (position error on) |
| c1a_reach_3v2_launch1 | **PASS** | 11000 games x 5 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01506 m (limit 0.02 m) |
| starts_reach_3v2 | **PASS** | 1 start set(s) over 11 cells; starts.npz 5d387515416d |
| memory_reach_3v2 | **INFO** | device-wide 3.95 GiB after the batch <= 10.5 GB (INFO: run of record) |
| reach_fires_3v2 | **PASS** | 11000 reaches in 11000 games; ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| c1a_stand_3v2_launch1 | **PASS** | 11000 games x 5 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01474 m (limit 0.02 m) |
| starts_stand_3v2 | **PASS** | 1 start set(s) over 11 cells; starts.npz 5d387515416d |
| memory_stand_3v2 | **INFO** | device-wide 3.95 GiB after the batch <= 10.5 GB (INFO: run of record) |
| stand_still_3v2 | **PASS** | 0 reaches in 11000 games; ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| c1a_main_3v2_launch1 | **PASS** | 11000 games x 5 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01474 m (limit 0.02 m) |
| starts_main_3v2 | **PASS** | 1 start set(s) over 11 cells; starts.npz 5d387515416d |
| memory_main_3v2 | **INFO** | device-wide 3.94 GiB after the batch <= 10.5 GB (INFO: run of record) |
| tier2_3v2 | **PASS** | 11000 games (0 unfinished at 2400 ticks); ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| repeat_3v2 | **INFO** | guard_field_z v strike_straight: holds 689 / 682 (repeat), 39 games end otherwise (INFO: each copy draws its own state error) |

## Holds per cell (1000 games a cell, the tier-1 run's starts; Wilson 95 %)

| Guard | Strike | holds | finished | interval | reaches | unfinished | closest 3-D min (m) | length median (s) |
|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 689 | 1000 | 0.660-0.717 | 311 | 0 | 1.0131489038467407 | 120.0 |
| guard_field_z | strike_high | 834 | 1000 | 0.810-0.856 | 166 | 0 | 1.0533937215805054 | 120.0 |
| guard_field_z | strike_low | 820 | 1000 | 0.795-0.843 | 180 | 0 | 1.0541479587554932 | 120.0 |
| guard_field_z | strike_late_low | 821 | 1000 | 0.796-0.844 | 179 | 0 | 1.0227837562561035 | 120.0 |
| guard_field_z | strike_late_high | 845 | 1000 | 0.821-0.866 | 155 | 0 | 1.0492533445358276 | 120.0 |
| guard_field | strike_straight | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 0.9996201992034912 | 9.15 |
| guard_field | strike_high | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.02852463722229 | 4.3 |
| guard_field | strike_low | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.040861964225769 | 4.05 |
| guard_field | strike_late_low | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.040136456489563 | 4.05 |
| guard_field | strike_late_high | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.0323399305343628 | 4.3500000000000005 |
| guard_field_z (repeat) | strike_straight | 682 | 1000 | 0.652-0.710 | 318 | 0 | 1.0157499313354492 | 120.0 |

## Batches (speed and memory)

| Batch | ticks | s | s per tick | torch peak reserved (GiB) | device-wide (GiB) | peak RSS (MB) | host |
|---|---|---|---|---|---|---|---|
| reach_3v2 | 100 | 6.3 | 0.0632 | 0.30 | 3.95 | 4188 | host-omitted |
| stand_3v2 | 600 | 46.5 | 0.0775 | 0.30 | 3.95 | 4191 | host-omitted |
| main_3v2 | 2400 | 210.0 | 0.0875 | 0.30 | 3.94 | 4306 | host-omitted |

Tier 2 is another drone model, not a correction of tier 1. The reading (tier 1 against tier 2) is scripts/ste_l210_read.py's.
