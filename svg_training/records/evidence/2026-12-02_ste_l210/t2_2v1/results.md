Simulator: training simulator, tier 2 (the same command chain driving the Isaac Lab 2.3.2 rigid-body Starling in PhysX, PX4 1.14 cascade copy, SIM-ONLY yaw gains; state error of the nominal parameter file, EXPLORATORY); tag off. Observed in the training simulator; nothing here is a flight result. State-error values: EXPLORATORY (T63).

# L2.10: height scripts on tier 2, 2v1 (INFO)

## Controls (read these first; any control not PASS or INFO: no number is reported)

| Control | Status | Detail |
|---|---|---|
| tier1_run_ok | **PASS** | the tier-1 run is complete, every control PASS, gate file 3024cc98c7fa, one start set for 2v1 (bacc3155c072) |
| condition_2v1 | **PASS** | tier 2 v the blocking file: ['starling.backend', 'starling.physics_params']; the main file v the blocking file: ['estimate_error.enabled', 'estimate_error.pos_sigma_m', 'estimate_error.pos_tau_s', 'estimate_error.vel_sigma_mps', 'estimate_error.vel_tau_s', 'estimate_error.commander_reads']; the parameter file differs from the off file besides state_error_* in []; flies its file (position error on) |
| c1a_reach_2v1_launch1 | **PASS** | 11000 games x 3 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01484 m (limit 0.02 m) |
| starts_reach_2v1 | **PASS** | 1 start set(s) over 11 cells; starts.npz bacc3155c072 |
| memory_reach_2v1 | **INFO** | device-wide 3.76 GiB after the batch <= 10.5 GB (INFO: run of record) |
| reach_fires_2v1 | **PASS** | 11000 reaches in 11000 games; ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| c1a_stand_2v1_launch1 | **PASS** | 11000 games x 3 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01459 m (limit 0.02 m) |
| starts_stand_2v1 | **PASS** | 1 start set(s) over 11 cells; starts.npz bacc3155c072 |
| memory_stand_2v1 | **INFO** | device-wide 3.76 GiB after the batch <= 10.5 GB (INFO: run of record) |
| stand_still_2v1 | **PASS** | 0 reaches in 11000 games; ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| c1a_main_2v1_launch1 | **PASS** | 11000 games x 3 drones x 20 ticks on isaaclab-2.3.2: largest gap 0.01459 m (limit 0.02 m) |
| starts_main_2v1 | **PASS** | 1 start set(s) over 11 cells; starts.npz bacc3155c072 |
| memory_main_2v1 | **INFO** | device-wide 3.76 GiB after the batch <= 10.5 GB (INFO: run of record) |
| tier2_2v1 | **PASS** | 11000 games (0 unfinished at 2400 ticks); ran physics/isaaclab-2.3.2 (tier 2, want 2); non-finite wrench or setpoint 0; non-finite actions 0; tags 0 (tag off: 0); upset games 0 (INFO) |
| repeat_2v1 | **INFO** | guard_mirror_z v strike_straight: holds 1000 / 1000 (repeat), 0 games end otherwise (INFO: each copy draws its own state error) |

## Holds per cell (1000 games a cell, the tier-1 run's starts; Wilson 95 %)

| Guard | Strike | holds | finished | interval | reaches | unfinished | closest 3-D min (m) | length median (s) |
|---|---|---|---|---|---|---|---|---|
| guard_mirror_z | strike_straight | 1000 | 1000 | 0.996-1.000 | 0 | 0 | 1.0339316129684448 | 120.0 |
| guard_mirror_z | strike_high | 1000 | 1000 | 0.996-1.000 | 0 | 0 | 1.0536487102508545 | 120.0 |
| guard_mirror_z | strike_low | 1000 | 1000 | 0.996-1.000 | 0 | 0 | 1.0543758869171143 | 120.0 |
| guard_mirror_z | strike_late_low | 997 | 1000 | 0.991-0.999 | 3 | 0 | 1.033652663230896 | 120.0 |
| guard_mirror_z | strike_late_high | 1000 | 1000 | 0.996-1.000 | 0 | 0 | 1.053934097290039 | 120.0 |
| guard_mirror | strike_straight | 4 | 1000 | 0.002-0.010 | 996 | 0 | 1.0144866704940796 | 10.05 |
| guard_mirror | strike_high | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.049214243888855 | 4.4 |
| guard_mirror | strike_low | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.0557184219360352 | 4.1000000000000005 |
| guard_mirror | strike_late_low | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.037493348121643 | 4.1000000000000005 |
| guard_mirror | strike_late_high | 0 | 1000 | 0.000-0.004 | 1000 | 0 | 1.0477828979492188 | 4.4 |
| guard_mirror_z (repeat) | strike_straight | 1000 | 1000 | 0.996-1.000 | 0 | 0 | 1.037750005722046 | 120.0 |

## Batches (speed and memory)

| Batch | ticks | s | s per tick | torch peak reserved (GiB) | device-wide (GiB) | peak RSS (MB) | host |
|---|---|---|---|---|---|---|---|
| reach_2v1 | 100 | 5.8 | 0.0583 | 0.18 | 3.76 | 3875 | host-omitted |
| stand_2v1 | 600 | 40.8 | 0.0681 | 0.18 | 3.76 | 3879 | host-omitted |
| main_2v1 | 2400 | 173.0 | 0.0721 | 0.18 | 3.76 | 3953 | host-omitted |

Tier 2 is another drone model, not a correction of tier 1. The reading (tier 1 against tier 2) is scripts/ste_l210_read.py's.
