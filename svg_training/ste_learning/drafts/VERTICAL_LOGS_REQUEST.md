INTERNAL · what real flight logs the vertical-response fit (L1.3, R69 item 3) needs, for the owner who flies; it authorises no flight · links: [HEIGHT_GUARD_DESIGN.md](HEIGHT_GUARD_DESIGN.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R33, R69; [S1_RESULTS, what to record](../../docs/S1_RESULTS.md#what-the-owner-needs-to-do-next)

# Vertical flight logs for the drone model: request (DRAFT, 1 Dec 2026)

**This page does not authorise a flight.** Flights are the owner's (R69), outside `svg_training/`, under
`docs/PREFLIGHT.md`, `docs/RUNBOOK.md` and the repository's iron rules. Labels: FIXED, MEASURED, PROPOSED, OPEN, UNVERIFIED.

## Why
Tier 1's vertical channel is not fitted: `params/real_exploratory_v0.toml:30-38` (`kp_z` 5.0 MEASURED from the drone's
parameter file; `tau_z_s` 0.125 s and no acceleration limit, PROPOSED). The horizontal fit is 1.65 s lag and 1.72 m/s²
(`:16-19`). So tier 1 climbs and descends roughly ten times faster than it moves sideways (MEASURED from the file, not from
flight). Every height result (strike_high, strike_low, and the height-covering Guards of the design note) rests on that
unfitted response: the ratio test labels them `z_up_info` (`configs/s2b.toml:38`; record T114).

## Already in hand (no flight needed)
- `log103.ulg` (drone_2, gamepad, 13 Nov) has **5 vertical setpoint legs**, up to 0.6 m/s, setpoint logged at 5 Hz and
  position at 10 Hz (`docs/notes/s1_real_logs_survey.md:43`, `:92`); some are take-off and landing ramps (UNVERIFIED how
  many). An EXPLORATORY vertical fit from it can be done now on the CPU (0 GPU-h); 5 legs give fewer than the 8 held-out
  steps the stage 1 limits ask (`configs/s1.toml:8`), so it cannot be a fit of record. The copy is on the laptop, not on
  the RTX 5090 (checked 1 Dec 2026).
- The AirStack simulator's z steps (L1.4, T68; L1.5, T69) describe the simulator, SIM-ONLY (iron rule 9), not the drone.

## Manoeuvres (PROPOSED, for the owner's flight plan)
One drone alone, filter on, the other disarmed on the ground outside the filter's 0.55 m radius (R33,
`DISCUSSION:743`); gamepad (left stick up and down = climb and descend, RUNBOOK B9 step 19, `docs/RUNBOOK.md:497-503`).
Today's vertical stick cap is 0.5 m/s (`max_climb_speed_mps`, `teleop_real_ours.yaml:152`), which covers the game's speeds
(Strike 0.5, Guard 0.333 m/s); faster vertical steps would need that config changed, the owner's call, and are not asked.

| # | Manoeuvre | Sizes | Repeats | Why |
|---|---|---|---|---|
| 1 | Vertical step from rest: stick held 1.0–1.5 s, then released, 3 s still | up and down, half and full stick (about 0.25 and 0.5 m/s) | **8 per direction per size** (32 steps) | even steps train, odd held out: 8 held-out per direction (`s1.toml:8`); up and down fitted apart (PX4 limits differ: 2.0 up, 0.6 down, `real_exploratory_v0.toml:33-34`) |
| 2 | Hold 5 s near the band edges | about 0.6 m and 1.7 m | 3 each | the heights strike_low and strike_high fly (`scripted.py:244`, `:350-368`); hover error near the floor (ground effect: UNKNOWN) |
| 3 | Combined push: right and left stick together | 0.5 m/s horizontal + full climb, and + full descent | 4 each | whether the commander caps the 3-D speed as tier 1 does (`core/game.py:289-292`): UNVERIFIED |
| 4 | NEAR-962's horizontal pushes in the same session | as HANDOFF §0 lists them (0.25–1.0 m/s, fast pushes and turns) | as listed there | one session gives the horizontal run of record too |

About 6 to 8 minutes of stick time (estimate); fly both drones if the session allows (drone_1 tilt limit 30°, drone_2 45°,
`docs/S1_RESULTS.md` item 5); drone_2 at least (log103's drone).

## Safety notes from the flight stack's own documents (not new rules)
- `docs/PREFLIGHT.md` "Before EVERY session" in full, including the gamepad-only lines: `teleop_max_speed_mps` ≤ 0.5 and
  the overshoot of about a third (`:27`); QGC visible (iron rule 5); RC takeover MANUAL or KILL, never Position or
  Altitude (iron rule 1); a landing ends only at DISARMED (iron rule 2); `land` once after any takeover (iron rule 3); own
  takeoff point and the drone_1 motor watcher (iron rule 10). First vertical inputs "slow and low, thumb on KILL" (RUNBOOK `:497`).
- Vertical room: geofence z 0–2 m and teleop fence z 0.3–1.8 m (`teleop_real_ours.yaml:111-112`, `:118-119`; fence z is
  height above the mocap origin, `:26-29`). A 0.5 m/s step for 1.5 s plus a third overshoot moves about 1 m: start up-steps
  at or below 0.8 m and down-steps at or above 1.3 m (PROPOSED margin; the AirStack-simulator session skipped a down step its
  floor guard predicted too low, T68). Windows where the fence braked (`keep_in`) or `/svg/cbf_active` is not empty are
  dropped by the fit (R33).

## Logging (owner decisions marked)
- A bag of every flight with `/svg/drone_N/teleop_command`, `/drone_N/fmu/trajectory_command`,
  `/drone_N/fmu/in/trajectory_setpoint`, `/drone_N/fmu/out/vehicle_odometry`, `/drone_N/pose` (mocap), `/svg/cbf_active`,
  `/svg/commander_status` (topics as in `docs/notes/s1_real_logs_survey.md:22-32`).
- The ULog at full rate: `trajectory_setpoint` 20 Hz, `vehicle_local_position(_setpoint)` ≥ 50 Hz (`SDLOG_PROFILE` is 129
  today; changing it is the owner's decision, `records/2026-11-15_s1_real_px4_exploratory.md:206`).
- Written down: the commander config file, PX4 build, `MPC_Z_P`, `MPC_Z_VEL_P_ACC`, `MPC_Z_VEL_I_ACC`,
  `MPC_Z_VEL_MAX_UP/DN`, `MPC_THR_HOVER`, battery voltage at take-off, time-sync state, flight ledger number.

## How the logs reach svg_training, and what the fit gives
1. Copies (git-ignored) under `svg_training/data/flight_logs/<date>/` (`scripts/fit_real_px4.py:51`), sha256 in the record.
2. Build first (CPU, tests first with a synthetic log from the torch world, WORK_BREAKDOWN L1.3): `fit_real_px4.py` finds
   horizontal legs only (`:20`; `models/px4_trajectory.py:205-207`) and fits `[px4]` only. `models/fit.py` already has
   `tau_z_s` and `acc_max_z_mps2` as free parameters (`:39`, `:240`). Needed: a vertical leg finder and a vertical mode that
   writes a PROPOSED `[px4_vertical]` block (delay shared with `[px4]` or fitted, OPEN). `tools/sim.sh` and
   `scripts/record_steps.sh` are the AirStack-simulator route (hard rule 1's one exception), not this one.
3. The fit is read against the stage 1 limits (held-out RMS ≤ 0.10 m/s, t63 error ≤ 0.10 s, delay 0–0.40 s, ≥ 8 held-out
   steps; `configs/s1.toml:5-8`, FIXED). It gives a new parameter file version (old one kept, numbers flow drone → trainer).
4. Then the owner may lift the `z_up_info` label; the ratio test's height cells and the height-Guard results are re-scored
   on the new file (design note, section 5).

## Unknown
How many of log103's five z legs are clean steps; whether the stick's vertical response is linear; ground effect at 0.5–0.6 m;
battery sag on climbs; whether the commander caps the 3-D norm; whether the drones' PX4 build matches v1.14.0 (HANDOFF
"Not verified"); whether one session's data is enough or a second is needed (decided by the held-out count).
