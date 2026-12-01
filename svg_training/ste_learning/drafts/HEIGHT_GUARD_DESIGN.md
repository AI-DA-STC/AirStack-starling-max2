INTERNAL · design note for the next training target (R69 item 2): Guard teams that cover height in the blocking game at 2v1, 3v2 and 4v3, brought to the owner before any build or run · links: [RATIO_TEST_SPEC.md](RATIO_TEST_SPEC.md), [record T114](../../records/2026-12-01_ste_ratio_test_record.md), [VERTICAL_LOGS_REQUEST.md](VERTICAL_LOGS_REQUEST.md), [LS2_DESIGN.md](LS2_DESIGN.md), [DISCUSSION](../DISCUSSION_2026-11-19_20.md) R68, R69

# Height-covering Guard teams: design note (blocking game)

**Status: DRAFT, 1 Dec 2026.** Written by the architect (Opus 5.5, read-only role; no advisor, owner rule); not yet
reviewed. Training simulator, tier 1 (fast engine, Starling layer on) unless said. Nothing here is built, run of record
or flown. Labels: FIXED (a ruling), MEASURED (a record, run file or named probe), PROPOSED (with a reason), OPEN (the
owner's), UNVERIFIED. Paths from `svg_training/`; `ste/` = `source/svg_training/ste/`; `T114` = the ratio test
(`runs/2026-12-01_ste_ratio_test/ratio_readings.md`, cited as `RR:line`; run folders are on the RTX 5090 only).

## In plain words
- In the blocking game a Guard drone stops an attacker by being in its way: the safety filter will not let them come
  closer than 1.10 m. With attackers flying level, n = x + 1 Guards already defend with today's scripts.
- Attackers that climb or dive first beat every scripted Guard team at every size, because no Guard script ever changes
  height: all of them hold 1.2 m. A tiny height difference is enough for the filter to slide the attacker past.
- A quick scratch test (not of record) gave the existing scripts one extra rule, "fly at the height of the attacker you
  mark". At 2v1 that team held 193 of 200 games against high attackers (was 0 of 1,000) and 139 of 200 against low ones;
  at 3v2 and 4v3 the best such script held 156 and 125 of 200 in its worst cell. So a script may already defend.
- Plan: first make that rule proper scripts and measure them (cheap, gives a known answer), then train Guard teams
  with the velocity route (it already commands height) at 2v1, 3v2, 4v3 and require them to defend against every attacker
  script, including high and low. Learned skills (route 3) come later.
- Caveat: tier 1's up-and-down response is not fitted to the real drone, so every height result stays labelled until
  the vertical flight logs are fitted ([request](VERTICAL_LOGS_REQUEST.md)); a tier 2 (Isaac Lab) check is proposed.
- Cost (estimate): about 1–2 days of build, about 6.7 GPU-h of runs, a cap of 8 asked. Seven owner decisions in section 7.

## 1. The problem in numbers, and why the scripts fail

**MEASURED (T114, 1,000 games a cell, Wilson 95 %).** With every Strike script, no size up to 5 Guard drones is defended
(best worst-hold 0.0 % at 14 sizes, 24.5 % (21.9–27.3) at 5v1, `RR:65`). Without strike_high and strike_low, n = x + 1
defends: 2v1 guard_mirror 100.0 %, 3v2 guard_field 81.8 % (79.3–84.1), 4v3 guard_field 64.9 % (61.9–67.8) (`RR:62`, `:68`,
`:74`). The same best scripts against high and low: 0.0 % in every cell (2v1 `RR:222-223`; 3v2 `RR:405-406`; 4v3
`RR:651-652`); the reaching drones pass "over" or "under" in plan view inside the filter distance (`RR:405-406`: 1,012 of
1,012 over; 1,005 of 1,005 under).

**Why (FIXED from code).** Every Guard script returns through `_pack`, which sets the vertical and yaw channels to zero
(`opponents/scripted.py:32-35`; returns at `:112`, `:145`, `:161`, `:299`, `:347`), so a Guard drone holds its 1.2 m start.
Only `_StrikeHeight` commands height: it climbs or descends to 0.1 m inside the band edge first (1.7 or 0.6 m), vertical
before horizontal (`:244`, `:350-368`). A reach is horizontal, at any height (`core/game.py:315`); the command is a 3-D
vector capped at the team speed (`core/game.py:289-292`); the filter works on 3-D centres (`core/safety_filter.py:1-10`).

**Mechanism (likely; the controls below test it).** A Strike drone cannot clear a Guard drone straight over or under
inside the 0.5–1.8 m band (it would need a 1.10 m gap; spec "Geometry", `RATIO_TEST_SPEC.md`). But once the two are at
different heights the filter's correction has a vertical part, and the attacker slides past instead of being turned
aside. Evidence that equal heights carry the block: on tier 1 a Strike start only 1 mm higher dropped mark-edge holds
from 97.5 % to 0.0 % (S2b's game, 2v1 v straight, 40 games, `docs/notes/2026-11-17_s2b_vertical_pass_note.md:48`, `:60`); on tier 2 drones never stay
level and Guards held 0 % (T13). The asymmetry high v low (5v1 mark_edge 96.1 % v high, 24.5 % v low, `RR:272-273`) fits
the start height 1.2 m sitting 0.05 m above the band centre (gap 0.5 m to 1.7, 0.6 m to 0.6); not tested.

**The vertical response tier 1 flies (MEASURED from the file, not from flight).** `params/real_exploratory_v0.toml:30-38`:
"NOT FITTED"; `tau_z_s` 0.125 s, no acceleration limit (PROPOSED there), against the horizontal fit's 1.65 s lag and
1.72 m/s² (`:17`, `:19`). Height moves are about ten times quicker than sideways ones in tier 1, for both teams.

### Scratch probe (1 Dec 2026, CPU, not of record, no gate)
Scripts in the session's scratch folder, not committed: `probe.py`, `probe2.py`, `probe3.py`. The blocking game file, seed
110000, players 110101 / 110202, 200 games a cell (fewer than VALIDATION_QC §0 rule 2 asks: INFO only). "_z" = the
existing script plus a vertical command towards the height of the Strike drone it marks (field: the nearest in plan
view), vertical first, horizontal scaled by √(1 − vz²), as `_StrikeHeight` does. "_layers" = fixed heights 0.85 / 1.45 m.

| Size | Guard | straight | flank | high | low | sacrifice | converge | late low ¹ | late high ¹ |
|---|---|---|---|---|---|---|---|---|---|
| 2v1 | guard_mirror (control) | — | — | 0/200 ² | — | | | 0/200 | |
| 2v1 | guard_mirror_z | 200 | 200 | 193 (93.0–98.3) | 139 (62.8–75.5) | n/a | n/a | 111 (48.6–62.2) | 157 (72.3–83.6) |
| 3v2 | guard_field_z | 170 (79.4–89.3) | 200 | 160 (73.9–85.0) | 156 (71.8–83.2) | 193 | 200 | 164 (76.1–86.7) | 163 (75.5–86.3) |
| 3v2 | guard_field (control) | 170 ⁴ | | 0/200 | | | | | |
| 3v2 | guard_mirror_z | | | 62 (25.0–37.7) | 58 (23.2–35.6) | | | | |
| 4v3 | guard_field (control) | 125 ⁴ | | | 0/200 | | | | |
| 4v3 | guard_field_z | 125 (55.6–68.9) | 200 | 125 (55.6–68.9) | 127 (56.6–69.9) | 182 | 189 | | |
| 2v1 | guard_mirror_layers | 0/200 | | 56 | 51 | n/a | n/a | | |
| 3v2 | guard_field_layers | 0/200 | | 0 | 1 | | | | |
| 2v1, slow vertical ³ | guard_mirror_z | 200 | | 200 | 200 | | | | |
| 3v2, slow vertical ³ | guard_field_z | 170 | | 157 | 175 | | | | |

¹ PROPOSED new Strike scripts: level until 0.9 m outside the zone edge, then to the band edge, vertical first.
² Same as T114's 0/1,000 (`RR:222`): the probe reproduces the known answer. ³ `tau_z_s` and `acc_max_z_mps2` set to the
horizontal fit's 1.65 s and 1.72 m/s² (a bracket, not a model). ⁴ Equal to the `_z` script's count: with level attackers
the added vertical command is zero (control K2's shape).

Reading (INFO): (1) matching height restores most of the block: on these 200-game probes the best `_z` script's worst
cell clears 50 % on the Wilson lower bound at all three sizes (2v1 mirror_z 139, low; 3v2 field_z 156, low; 4v3 field_z
125, straight and high), so a script may already defend at n = x + 1, which makes the script stage the bar for training;
mirror_z does not carry to 3v2 (62 and 58 of 200); holding fixed different heights does not (0/200 v
straight at 2v1 and 3v2, at most 56/200 v high or low: the same knife edge). (2) Level defence is not lost (3v2 field_z v straight 85.0 % against T114's guard_field
81.8 %). (3) A late height change costs the matcher 14–18 points at 2v1 (low 139 → 111, high 193 → 157), none at 3v2 (low 156 → 164, high 160 → 163).
(4) A slower vertical response raises the matcher's holds against low (2v1 139 → 200, 3v2 156 → 175) and leaves 3v2 high
unchanged (160 → 157): the height result depends on the unfitted channel (section 5).

## 2. Candidate approaches

| | (a) Height-matching scripts | (b) Route 1: velocity policy | (c) Route 3: heads over skills | (d) Other |
|---|---|---|---|---|
| Built | 3 Guard scripts (`guard_mirror_z`, `guard_field_z`, `guard_mark_edge_z`, PROPOSED names), appended to `scripted.py` (line numbers cited elsewhere stay) + 2 late-switch Strike scripts; ~120 lines + tests | gate files per size from `configs/ste_l3/velocity_gates.toml` (one size per file, `:25`) with the blocking game and the six-script pool; no learner change expected (UNVERIFIED: the driver on a tag-off game) | a new distilled Guard skill per height script; the skill features carry no relative height of other drones in their frame blocks (`ste/skill_features.py:9-10`, `:57-58`; only the raw observation does); the Guard skills' vertical channel is masked to exact zero (`LS2_DESIGN.md:55`; owner decision 5 there recommends "a new channel is a new skill", `:249`) | (d1) fixed height layers: rejected by the probe. (d2) a lower band or ceiling: against R68 ("no artificial ceiling"). (d3) filter option B: a separate ruling (R31, R65). (d4) self-play: after Guards that cover height exist (R67 order) |
| Can learn | nothing (fixed rule); gives the bar and a known answer | any 3-D movement: vx, vy, vz all explored (only yaw noise frozen, `velocity_gates.toml:65`); e.g. anticipating a climb, splitting heights | when to use which skill; the skills only after LS2 | — |
| Cost | ~0.5 day build; ~0.5 GPU-h sweep | ~0.5–1 day gate files; ~5.6 GPU-h (section 6: T0–T2) | distil + LS1-style copy check + heads: several days, ≥ 3 GPU-h, behind LS2 | — |
| Risk | knife-edge tracking (rests on near-equal heights); exploitable by late switches | win-only sparse reward over 120 s (LS2 critique); may learn a script-like matcher only | flat Guard heads in LS1.4 (`records/2026-12-01_ste_ls14_heads_1p15_record.md:94-103`); feature gap above | — |
| Counts as | defended (section 4) at 2v1, 3v2, 4v3 against all six Strike scripts | the same, ≥ 2 of 3 seeds, and no worse than (a) | the same, later | — |

**Recommendation (PROPOSED): (a) then (b); (c) after LS2.** The scripts are the positive control and the bar: if a
fixed rule already defends, a trained team that does not is broken, and one that does better has headroom evidence (the
LS2 critique's missing piece). Route 1 is chosen for training because its action is already 3-D with trained vertical
noise, its Guard gained over the best script in the tag game (L5.1: 903/1,000 against 808, `records/2026-11-25_ste_l3_l6_pipeline_record.md:133`),
and it needs no new network; route 3 needs a new skill, a feature check and an output-mask change first. Since the probe
suggests a script may already defend, the training stage is judged on what a script cannot do: no drop against the
script bar, gain over it (INFO), the held-out late-switch attackers (2v1 mirror_z held 111/200, lower bound 48.6 %), and
the height robustness groups.

## 3. Opponents
- **Training pool (PROPOSED):** the six Strike scripts, high and low included (R69), uniform draw per game
  (`ste/pool.OpponentPool`, as `velocity_gates.toml` `[pool]`); at 2v1 sacrifice and converge fly as straight (`RATIO_TEST_SPEC.md`, "Team sizes").
- **Held out (PROPOSED, decision 3):** strike_late_low and strike_late_high, never in the pool (VALIDATION_QC §3 "held-out
  Strike drones"). They test whether a Guard tracks height or merely guesses the two band edges.
- **Sizes (FIXED, R69):** 2v1, 3v2, 4v3, one run per size (gate files carry one size). Attackers that adapt come with
  self-play, later.

## 4. Pass marks (pre-registered in gate files before the runs of record; owner sets the margins)
- **Defended (R68's reading, FIXED for scripts; applied to a trained team, PROPOSED):** at a size, the team's worst hold over the six Strike scripts, read on the Wilson
  95 % lower bound, ≥ 50 %; 1,000 games a cell on the size's paired starts (as T114 reads it, `scripts/ste_ratio_read.py`).
- **Stage S (scripts, INFO):** reports the best height script per size with and without high and low; no pass mark (INFO,
  like T114). It sets the bar B(size) = the best height script's worst hold.
- **Stage T (trained, gated; OPEN margins, decision 2):** at each size, ≥ 2 of 3 seeds (VALIDATION_QC §0 rule 6) must be
  (i) defended and (ii) no drop beyond margin m below B(size) on the worst cell (options: A m = 0.02; B m = 0.03, as R64's
  middle; C m = 0.05). Gain over B is read as INFO (paired difference, intervals disjoint = "real").
- **Controls with known answers (gated, a failure stops the stage):** K1 T114 replay: guard_mirror 2v1 v strike_high
  0/1,000 and guard_field 3v2 v strike_straight 818/1,000 game for game on the same device; K2 each `_z` script with its
  vertical command forced to zero equals its parent game for game; K3 stand-still Strike drones never reach; K4 reach
  fires (T114's controls); K5 run 0 (positive control for training, 2v1 v strike_high alone): the trained Guard reaches
  the height script's hold − 0.05 (L0.12's rule shape); K6 untrained Guard (zero-mean head) at 2v1 v strike_high holds
  near 0 (negative).
- **INFO robustness (VALIDATION_QC §3 "Height"):** Strike start +1 mm, +10 mm, ±0.3 m (`strike_start_dz_m` groups of the
  sweep driver, `scripts/ste_sweep_l011.py:215`, `:492`); tier 1's nominal estimate error on (the pattern of
  `configs/ste_l2/l26_landing_tag_1p15_err.toml:89`); the slow-vertical bracket; over/under counts.

## 5. The vertical caveat
Until the vertical response is fitted to real logs (L1.3, NEAR-962; [request](VERTICAL_LOGS_REQUEST.md)), every result
with strike_high, strike_low, the late scripts or a height-changing Guard carries "z_up_info: tier 1 vertical response not
fitted", and tables give the reading with and without those cells (as T114). Two brackets (PROPOSED): today's file and a
slow-vertical sensitivity file (horizontal values on z, labelled a bracket). A result that flips between brackets is
reported as "depends on the vertical model".

**Tier 2 cross-check (PROPOSED, decision 5):** the best height script and each size's best trained seed against the six
scripts in Isaac Lab (PX4 1.14 cascade, rigid body), 1,000 games a cell, as L2.6 did (T71: 0.145 GPU-h; 33 of 42 cells
"tier 1 predicts tier 2"; both misses beyond 0.10 were mark_edge v strike_low). It adds a vertical response from physics rather than a guess,
and drones that never hold exactly level (T13): the knife edge is tested where it is most likely to break. It does not
replace the flight fit (tier 2's vertical gains are the drone's file, not a flight measurement). Cost about 0.3–0.5 GPU-h
(estimate from T71; 2v1 and 4v3 in tier 2 UNVERIFIED in this driver, T13 played 2v1 and 5v3). After the fit of record:
re-score the S and T tables on the new parameter file (~0.3 GPU-h).

## 6. Jobs, order and GPU-hours (estimates from MEASURED rates)
Rates: T114 480 cells × 1,000 games in 0.608 GPU-h, 2,188 s wall (`records/LEDGER.md` T114); LS1.4 training jobs 1,025–1,534 s
each (0.28–0.43 h) at 553.6 M game-steps (LS1.4 record `:159`); route 1 Guard 0.246 GPU-h in L5.1 (pipeline record `:133`).

| # | Job | Cells / runs | GPU-h (est.) |
|---|---|---|---|
| S0 | build + tests (CPU): 3 Guard + 2 Strike scripts, gate file, slow-vertical params file | — | 0 |
| S1 | sweep of record: 9 Guard × 6–8 Strike scripts at 2v1, 3v2, 4v3 (~198 cells) + controls K1–K4 | ~200 cells | 0.35 |
| S2 | INFO robustness: best script per size × 8 Strike × (+1 mm, +10 mm, ±0.3 m, error on, slow vertical) | ~150 cells | 0.3 |
| T0 | pilots (rates) and run 0 (K5, K6) at 2v1 | 1 + 1 | 0.6 |
| T1 | route 1 Guard, 3 sizes × 3 seeds, win-only reward | 9 runs | 9 × 0.45 = 4.0 (side by side lowers the union) |
| T2 | scoring + held-out late scripts + clips (STANDARDS §8; 3-D hook 0.1 each) | 9 | 1.0 |
| X | tier 2 cross-check (decision 5) | ~36 cells | 0.4 |
| | **Total** | | **≈ 6.7; cap asked 8.0 (OPEN, decision 4)** |

Order: S0 → S1 → (owner read) → S2 beside T0 → T1 → T2 → X. Above the cap the lead stops and asks (R66 rule). Build size:
~120 lines in `scripted.py` + ~200 lines of tests, one sweep gate file, three route 1 gate files, one params file; no
interface change (observation v0.1 already holds every drone's relative 3-D position and own height, `core/observations.py:18-19`).

## 7. Decisions for the owner
1. **Order.** A: scripts, then route 1 (recommended); B: route 1 straight away; C: route 3 first; D: scripts only, training
   waits for self-play's adaptive attackers. **A**: the bar and a known answer cost about 0.5 GPU-h; the owner reads S1
   before T starts and may switch to D if the scripts defend everywhere.
2. **Trained pass margin m** below the best height script: A 0.02, B 0.03, C 0.05. **B** (matches R64's middle).
3. **Late-switch Strike scripts.** A held out for scoring only; B in the training pool; C not built. **A**.
4. **Budget.** A new cap of 8.0 GPU-h for this work (own key); B inside L1 + L2's remaining 7.95 of 13.0
   (`scripts/ste_job.py status`, 1 Dec 2026); C smaller (S only, 0.7). **A**: keeps L1's fit work separate.
5. **Tier 2 cross-check.** A before any trained result goes on a reader page (recommended, ~0.4 GPU-h); B after the
   vertical fit only; C none.
6. **Reward.** A win-only first, a shaped arm only if run 0 fails (recommended; comparable with T114); B shaped from the start.
7. **Route 3 for height.** A after LS2 (recommended); B in parallel now (needs a new skill and features); C drop for height.

## 8. What it cannot show; stop rules
**Cannot show:** real flight or flight readiness; the real vertical response (until L1.3 of record); attackers that adapt
(self-play); sizes other than 2v1, 3v2, 4v3; other arenas, speeds, bands or filter options; that a script-level defence is
the best possible. Observed in the training simulator only.

**Stop rules:** a failed control (K1–K6) stops the stage (VALIDATION_QC §0 rule 4); run 0 failing stops T1, one fix at a
time, back to the owner; a non-finite action stops the run; projected GPU-h above the cap stops and asks; if the tier 2
check shows the best height script ≥ 0.10 below its tier 1 hold (T13's gap) on high or low, trained height results are
labelled "tier 1 only" and the owner decides whether training of record waits for the vertical fit.
