Simulator: training simulator, tier 2 (the same command chain driving the Isaac Lab 2.3.2 rigid-body Starling in PhysX, PX4 1.14 cascade copy, SIM-ONLY yaw gains; state error of the nominal parameter file, EXPLORATORY); tag off. Observed in the training simulator; nothing here is a flight result. State-error values: EXPLORATORY (T63).

# L2.10: height scripts on tier 2, 4v3 (INFO)

## Controls (read these first; any control not PASS or INFO: no number is reported)

| Control | Status | Detail |
|---|---|---|
| tier1_run_ok | **PASS** | the tier-1 run is complete, every control PASS, gate file 3024cc98c7fa, one start set for 4v3 (689dacd84f41) |
| condition_4v3 | **PASS** | tier 2 v the blocking file: ['starling.backend', 'starling.physics_params']; the main file v the blocking file: ['estimate_error.enabled', 'estimate_error.pos_sigma_m', 'estimate_error.pos_tau_s', 'estimate_error.vel_sigma_mps', 'estimate_error.vel_tau_s', 'estimate_error.commander_reads']; the parameter file differs from the off file besides state_error_* in []; flies its file (position error on) |
| c1a_reach_4v3_launch1 | **PASS** | 11000 games x 7 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01587 m (limit 0.02 m) |
| starts_reach_4v3 | **PASS** | 1 start set(s) over 11 cells; starts.npz 689dacd84f41 |
| memory_reach_4v3 | **PASS** | device-wide 4.13 GiB after the batch + 0.5 GB margin <= 10.5 GB (gated: smoke) |
| reach_fires_4v3 | **PASS** | 11000 reaches in 11000 games; ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| c1a_stand_4v3_launch1 | **PASS** | 11000 games x 7 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01607 m (limit 0.02 m) |
| starts_stand_4v3 | **PASS** | 1 start set(s) over 11 cells; starts.npz 689dacd84f41 |
| memory_stand_4v3 | **PASS** | device-wide 4.13 GiB after the batch + 0.5 GB margin <= 10.5 GB (gated: smoke) |
| stand_still_4v3 | **PASS** | 0 reaches in 11000 games; ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| c1a_main_4v3_launch1 | **PASS** | 11000 games x 7 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01607 m (limit 0.02 m) |
| starts_main_4v3 | **PASS** | 1 start set(s) over 11 cells; starts.npz 689dacd84f41 |
| memory_main_4v3 | **PASS** | device-wide 4.13 GiB after the batch + 0.5 GB margin <= 10.5 GB (gated: smoke) |
| tier2_4v3 | **PASS** | 11000 games (6015 unfinished at 100 ticks); ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| repeat_4v3 | **INFO** | guard_field_z v strike_straight: holds 0 / 0 (repeat), 21 games end otherwise (INFO: each copy draws its own state error) |

## Holds per cell (1000 games a cell, the tier-1 run's starts; Wilson 95 %)

| Guard | Strike | holds | finished | interval | reaches | unfinished | closest 3-D min (m) | length median (s) |
|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 0 | 172 | 0.000-0.022 | 172 | 828 | 1.0327248573303223 | 2.5500000000000003 |
| guard_field_z | strike_high | 0 | 158 | 0.000-0.024 | 158 | 842 | 1.0584768056869507 | 3.2 |
| guard_field_z | strike_low | 0 | 154 | 0.000-0.024 | 154 | 846 | 1.060808539390564 | 3.45 |
| guard_field_z | strike_late_low | 0 | 126 | 0.000-0.030 | 126 | 874 | 1.0204373598098755 | 3.45 |
| guard_field_z | strike_late_high | 0 | 162 | 0.000-0.023 | 162 | 838 | 1.0428388118743896 | 3.25 |
| guard_field | strike_straight | 0 | 165 | 0.000-0.023 | 165 | 835 | 1.0273358821868896 | 2.5500000000000003 |
| guard_field | strike_high | 0 | 948 | 0.000-0.004 | 948 | 52 | 1.03834068775177 | 4.3 |
| guard_field | strike_low | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.0428664684295654 | 4.05 |
| guard_field | strike_late_low | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.0291048288345337 | 4.05 |
| guard_field | strike_late_high | 0 | 929 | 0.000-0.004 | 929 | 71 | 1.0378942489624023 | 4.25 |
| guard_field_z (repeat) | strike_straight | 0 | 171 | 0.000-0.022 | 171 | 829 | 1.0338969230651855 | 2.5500000000000003 |

## Batches (speed and memory)

| Batch | ticks | s | s per tick | torch peak reserved (GiB) | device-wide (GiB) | peak RSS (MB) | host |
|---|---|---|---|---|---|---|---|
| reach_4v3 | 100 | 7.1 | 0.0707 | 0.42 | 4.13 | 4328 | host-omitted |
| stand_4v3 | 100 | 8.0 | 0.0802 | 0.42 | 4.13 | 4328 | host-omitted |
| main_4v3 | 100 | 9.4 | 0.0936 | 0.42 | 4.13 | 4336 | host-omitted |

Tier 2 is another drone model, not a correction of tier 1. The reading (tier 1 against tier 2) is scripts/ste_l210_read.py's.
