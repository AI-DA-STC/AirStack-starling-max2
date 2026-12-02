Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory; position noise on; the blocking game, tag off); hand-written Guard scripts and copies of them fitted by imitation (DAgger), against the scripted Strike scripts; GPU (RTX 5090) for every job. Observed in the training simulator; not a flight result.

# 2026-12-02 ste_hgi gate I record (HG-I.0 held-12 matrix, HG-I.P-I I pilots, HG-I.1 gate I at the run 0 seed 0 of arms C, S and M)

**Reviews: one review (2 Dec 2026), run as a workflow: four Sonnet reviewers (numbers, claims, format, privacy), each finding checked by two Sonnet refuters against the run folders; 10 findings, 4 upheld and fixed (a GPU-h rounding basis in T134; the cause of M's FAIL stated as INFERRED with the evidence against it; one spec citation; the pilot network size in T130), 6 refuted.** All jobs in this record have ended; the last, `ste_hgi_m4v3_s0`, ended 2026-12-02T20:35:53+08:00 (exit 0). Written from the run folders `runs/2026-12-02_ste_hgi_*` (matrix_2v1, matrix_4v3, pilot_c2v1, pilot_s4v3, pilot_m4v3, pilot_s4v3_b, pilot_m4v3_b, c2v1_s0, s4v3_s0, m4v3_s0), RTX 5090 only, not in git; the spec `ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md` (FROZEN for the build, `344907a6`; §2, §3, §5, §7), owner rulings R71, R73, R74 and R75 in `ste_learning/DISCUSSION_2026-11-19_20.md`, the commits `abcd12e2`, `ba54cd2b` and `e8bae1e3`, and `configs/ste_hg_imit/`. Small evidence (results, controls and result JSON files, two stopped-job logs, ten 2-D clips; the host name replaced by `rtx5090-workstation`, no absolute paths) is in `records/evidence/2026-12-02_ste_hgi_gate_i/`. **Naming:** the record covers the whole HG-I measurement, imitation and gate stage, so it is named for gate I, `2026-12-02_ste_hgi_gate_i_record.md` (the first draft's name, `..._imitation_pilots_record.md`, covered only the pilots). **Not in this record:** the HG-I.7 re-render and the height clips (planned as separate clip records; ledger numbers T131 and T132 are left free for them), the diagnosis read and fix round of arm M, the I jobs of seeds 1 to 3 and 9, and any fine-tune (F).

## Plain summary

1. The held-12 matrix (HG-I.0) picked each arm's teacher by code: C (2v1) and S (4v3) copy guard_mark_edge_z; M (4v3) copies guard_field_z in five cells and guard_mark_edge_z against strike_sacrifice. Every control PASS (T129).
2. The I pilots (HG-I.P-I) filled the recipe by code: 40 epochs in every arm; [128, 128] for C and S, [256, 256] for M (an announced recipe change). The first 4v3 pilots stopped at their 0.6 GPU-h cap and were re-run with cap 2.0 (T130).
3. **Gate I, seed 0, first read on starts 171501 (T133, T134, T135): C PASS, S PASS, M FAIL.** C: copy 995 / 971 / 640 / 596 holds of 1,000 against the teacher's 997 / 984 / 652 / 597 (worst margin +37). S: every one of 6 cells passes (worst margin +50). M: copy 78 against 390 in strike_straight, 658 against 823 in strike_flank, 210 against 397 in strike_sacrifice, each below the line (teacher minus `TOL`); worst margin -246.
4. M's copy fails the same way in the pilot and in gate I, possibly, in part, the spec's "known catch" (the copy cannot see which Strike script it faces; the labels conflict and the squared-error fit averages them). Not tested by a control. The evidence is mixed (INFERRED; the diagnosis read did not run): the fit error is large in every cell (decisions off by more than 0.05: 0.83–0.95 of each cell), including the five cells that share one teacher (guard_field_z) and so have no label conflict among themselves; and within that group the copy fails strike_straight and strike_flank but beats its teacher on strike_high and strike_low. A guard_field_z that is hard to fit from the observation is an untested alternative. Cause: unknown until the diagnosis read.
5. **On hold (R74 corrected, R75, 2 Dec 2026):** the HG-I fine-tune and M's diagnosis and fix round wait for the strike-dwell sweep (L2.11). C and S "this seed's F job may start" is a gate word, not a start.
6. HG-I used 5.46 GPU-h effective today in these ten jobs (matrix 0.22, pilots 3.17, gate I 2.07), from `launches.jsonl` and `progress.json`.

## Purpose

STE tasks HG-I.0, HG-I.P-I and HG-I.1 (seed 0) of ruling R73 option 1 ("ok go with option 1", 2 Dec 2026): the Guard team first learns to copy the hand-written height scripts (imitation, stage I), then trains further (fine-tune, stage F). HG-I.0 is the B12x matrix: every teacher candidate played with its command held 12 ticks (the learner's 0.6 s decision), so the teachers are chosen by code from the held counts (spec §2). HG-I.P-I is the I pilot per arm (spec §3): it times the job and computes two FILL values by fixed rules, the epochs per round and the network size. HG-I.1 at seed 0 is gate I of record (spec §3): per arm the copy of record (round 3's fit) is read held 12 ticks against the teacher held 12 ticks in the same batch, 1,000 games a cell on its own read starts; a cell passes when copy >= teacher - `TOL`. The matrix and the pilots have no pass mark (their controls are gated); gate I has.

## What ran

| Step | Jobs (run folders `runs/2026-12-02_ste_hgi_<name>`) | What |
|---|---|---|
| HG-I.0 matrix | `matrix_2v1`, `matrix_4v3` | every teacher candidate v every gated Strike script, 1,000 games a cell on L2.9 (T123)'s starts, played at hold 1 (control) and held 12 ticks; scripts only, no clips (spec §6) |
| FILL step 1 | commit `abcd12e2` | the two matrix result files committed byte for byte as `configs/ste_hg_imit/held12_matrix_2v1.json` and `held12_matrix_4v3.json`, pinned in the three I gate files |
| HG-I.P-I, C | `pilot_c2v1` | I pilot, arm C (2v1): controls, four DAgger rounds at [128, 128], fits of round 3's rows at 10, 20 and 40 epochs, a [256, 256] fit, a 3-player read (copy [128, 128], copy [256, 256], teacher) and clips |
| HG-I.P-I, S and M, first tries | `pilot_s4v3`, `pilot_m4v3` | the same for arms S and M (4v3); **STOPPED at the 0.6 GPU-h cap in the read** (exit 3); superseded |
| Cap raise | commit `ba54cd2b` | 4v3 pilot caps 0.6 to 2.0 in the S and M I files; HG-I.P-I task cap 1.5 to 5.5 |
| HG-I.P-I, S and M, redo | `pilot_s4v3_b`, `pilot_m4v3_b` | the S and M pilots again, in new folders, side by side |
| FILL step 2 and freeze | commit `e8bae1e3` | epochs, hidden sizes and job caps filled per arm; post-FILL sha256 frozen |
| HG-I.1 gate I, seed 0 | `c2v1_s0`, `s4v3_s0`, `m4v3_s0` | the I job of record per arm at the run 0 seed: controls, four DAgger rounds, the gate I read, clips; the three ran side by side |

The three arms (spec §2): **C** (control, 2v1) one teacher by the maximin rule; **S** (single teacher, 4v3) the same rule; **M** (mixture by opponent, 4v3) per gated cell the candidate with the highest held-12 hold, the label of a game being its cell's teacher. "Hold" = the 120 s clock ends with no Strike drone inside the zone; "reach" = a Strike drone reaches the zone.

## Settings

- **Game** (all jobs): the blocking game, tag off (R68, R69), position noise on (R70), 2,400 ticks of 0.05 s (120 s), Starling layer on. 2v1 (C) and 4v3 (S, M).
- **Matrix** (`scripts/ste_hg_held_line.py --matrix`): 1,000 games a cell; 2v1 24 cells (6 candidates x 4 Strike scripts), 4v3 18 cells (3 x 6), each at hold 1 then held 12. Candidates by the spec §2 inclusion rule: the three height (`_z`) scripts always; a level parent when within 50 games of the best in some cell (at 2v1 all three parents qualified on strike_flank: guard_mirror 987, guard_mark_edge 998, guard_field 990 v best 1,000; at 4v3 none).
- **I pilot** (`scripts/ste_hg_imit.py --pilot`): seeds data 171601, fit 171602, Strike 171601; read seed 171603 (first read), 1,000 games a cell. Four DAgger rounds, each 1,638,400 decision states (x 2 Guard slots at 2v1, x 4 at 4v3), teacher share beta 1.0 / 0.5 / 0.25 / 0.0 (round 0: 8,192 teacher games; round 3: 4,096 copy-mean and 4,096 copy-sampled games), each round's fit 40 epochs at [128, 128]. Then round 3's rows fitted at 10, 20 and 40 epochs (the epoch rule) and once at [256, 256] (no DAgger of its own).
- **Epoch rule** (spec §3): E = the smallest of 10, 20, 40 whose validation RMSE (mean of the four axes) is within 5 % of the 40-epoch fit's.
- **Size rule** (spec §3, gate I's cell rule only): [128, 128] if it passes every cell (copy holds at least teacher holds minus `TOL`); else [256, 256] if it does; else the size with the larger worst-cell margin (copy minus teacher plus `TOL`), and the I runs of record go ahead with it.
- **Gate I job** (`scripts/ste_hg_imit.py`, seed digit 0; the frozen I files): seeds data / fit / Strike 171110 / 171210 / 171710 (C), 171120 / 171220 / 171720 (S), 171130 / 171230 / 171730 (M); gate I read starts 171501 (first read, 1,000 games a cell); the second read (fresh starts 171606, after one fix round) was not run. Same four DAgger rounds as the pilot (1,638,400 decision states each, x 2 Guard slots at 2v1, x 4 at 4v3; beta 1.0 / 0.5 / 0.25 / 0.0; round 3 4,096 copy-mean and 4,096 copy-sampled games), 40 epochs, hidden [128, 128] (C, S) or [256, 256] (M). The copy of record is round 3's fit (`copy_r3.pt`, sha256 in each `results.json`).
- **Gate I rule** (spec §3): PASS when every control passes and in every gated cell copy >= teacher - `TOL`, `TOL` = max(50, ceil(3 sqrt(2) sqrt(1000 p (1 - p)))) games, p the in-batch teacher's hold share (the "line" column below). C only, in addition: the worst cell >= 515 of 1,000 (the no-drop line). FAIL: stop that arm for diagnosis, then one announced fix round and a second read on fresh starts; a second FAIL is final for the arm.

## Commit, config and time

| Job | Gate file sha256 (`gates.sha256`) | Commit (`code.json`) | Started, ended (+08:00, 2 Dec; `launches.jsonl`) | Exit | GPU-h asked | Effective s (`progress.json`) |
|---|---|---|---|---|---|---|
| `matrix_2v1` | `169eda2ef81c1a3e9c101fc14431bf24c6cc94446798efa8ac2737bcc313b017` (route 1 2v1, frozen) | `0b3cf305`, empty diff | 16:44:01, 16:46:35 | 0 | 0.15 | 152.7 |
| `matrix_4v3` | `b75c46539f07631c73213ffa82d092a72e3a57f422e4da5f23c00daaba7a8b00` (route 1 4v3, frozen) | `0b3cf305`, empty diff | 16:44:01, 16:54:49 | 0 | 0.35 | 646.8 |
| `pilot_c2v1` | `077ca97d9a6c03c70728298c64846a7b9208de7e223508b8df1d7f9f99fcf266` (C I file after FILL step 1) | `abcd12e2`, empty diff | 17:08:30, 17:17:52 | 0 | 0.3 | 561.1 |
| `pilot_s4v3` | `06814f388e53e906475d529a06b6529767bec9d1ae14c5146cc07c9a209822d0` (S, pilot cap 0.6) | `abcd12e2`, empty diff | 17:18:10, 17:54:14 | **3 (CAP)** | 0.6 | 2,162.6 |
| `pilot_m4v3` | `a380a3dfe4f5ad05587c1a93a62b94ec1c19ddc54b802898edf91af9e6ec207b` (M, pilot cap 0.6) | `abcd12e2`, empty diff | 17:54:30, 18:30:42 | **3 (CAP)** | 0.6 | 2,170.7 |
| `pilot_s4v3_b` | `ff91375f75bc37b2884c43b4a7d8e473e8734cd05467783612703dda03dec6cd` (S, pilot cap 2.0) | `ba54cd2b`, empty diff | 18:33:05, 19:29:02 | 0 | 2.0 | 3,353.9 |
| `pilot_m4v3_b` | `2a2b7c0e518d389e52c9188710425c1d8a74e1322c28fb41a08f1f3141d09758` (M, pilot cap 2.0) | `ba54cd2b`, empty diff | 18:33:05, 19:25:44 | 0 | 2.0 | 3,156.7 |
| `c2v1_s0` | `228b882a3065dbee4a6ba272122c6be77aba33a5b7cacede34ade7a030c08301` (C, frozen post-FILL) | `e8bae1e3`, empty diff | 19:41:37, 19:58:30 | 0 | 0.4 | 1,011.4 |
| `s4v3_s0` | `d1a81bb8ad68ccedd7a3acf8aecab286a9a35772327c869cae66476498f49199` (S, frozen post-FILL) | `e8bae1e3`, empty diff | 19:41:37, 20:34:34 | 0 | 2.0 | 3,175.5 |
| `m4v3_s0` | `e630c44c22fe78750ac723839b7d51dd51a9fe122344f4aba4bf480c21f2383a` (M, frozen post-FILL) | `e8bae1e3`, empty diff | 19:41:37, 20:35:53 | 0 | 2.0 | 3,254.1 |

The two matrix jobs ran side by side; `pilot_c2v1`, `pilot_s4v3` and `pilot_m4v3` ran one after another; the two redo pilots ran side by side; the three gate I jobs ran side by side from one start time. Committed matrix files: `held12_matrix_2v1.json` sha256 `1e742506fcb769cdcd5aa64928209d8c6b410174e123429b7d030d577c2487e2`, `held12_matrix_4v3.json` sha256 `44ffd81a43ebbf6a13daed311e191d29174f6ed6fe02455ca68263667079a4c6`; each equal byte for byte to its run's `results.json` (the matrix file carries no host name, `71d7d52e`).

## HG-I.0 held-12 matrix (INFO; controls gated)

**Controls:** 7 of 7 PASS in both jobs (`controls.json`): `ctl_hold1_band` (every cell's hold-1 count within its band around the closed-loop reference: 3.5 SD of the difference, floor 10 games), `ctl_paired_starts` and `ctl_paired_starts_held` (one start set; reference `1767997e08ff` at 2v1, `07642c5e5232` at 4v3), `tags_one_for_one` and `tags_one_for_one_held` (0 games not one for one of 24,000 at 2v1, of 18,000 at 4v3), `no_nonfinite_actions` and `no_nonfinite_actions_held` (0).

Holds of 1,000, held 12 ticks (`results.md` of each job; closed loop and hold 1 are in the evidence copies):

| 2v1 Guard script | v strike_straight | v strike_flank | v strike_high | v strike_low | worst |
|---|---|---|---|---|---|
| guard_mirror_z | 1,000 | 1,000 | 637 | 545 | 545 v low |
| guard_mark_edge_z | 998 | 974 | 609 | 549 | 549 v low |
| guard_field_z | 997 | 986 | 611 | 549 | 549 v low |
| guard_mirror (parent) | 7 | 997 | 0 | 0 | 0 v high |
| guard_mark_edge (parent) | 38 | 993 | 0 | 0 | 0 v high |
| guard_field (parent) | 0 | 983 | 0 | 0 | 0 v straight |

| 4v3 Guard script | straight | flank | high | low | sacrifice | converge | worst |
|---|---|---|---|---|---|---|---|
| guard_mirror_z | 146 | 424 | 216 | 202 | 8 | 863 | 8 v sacrifice |
| guard_mark_edge_z | 122 | 512 | 244 | 229 | 380 | 885 | 122 v straight |
| guard_field_z | 388 | 824 | 408 | 399 | 1 | 910 | 1 v sacrifice |

Held 12 against closed loop (INFO): at 2v1 the `_z` scripts lose 0.186 to 0.289 against strike_high and strike_low and at most 0.019 elsewhere; at 4v3 the largest loss is guard_mark_edge_z v strike_sacrifice (510 to 380, -0.130).

**Teachers, computed by code (spec §2):**

| Arm | Rule | Teacher | Worst held-12 cell |
|---|---|---|---|
| C (2v1) | maximin | guard_mark_edge_z | 549 v strike_low |
| S (4v3) | maximin | guard_mark_edge_z | 122 v strike_straight |
| M (4v3) | per cell | guard_field_z v straight (388), flank (824), high (408), low (399), converge (910); guard_mark_edge_z v sacrifice (380) | 380 v strike_sacrifice |

M is not S at 4v3 (`M is S: False`), so M runs. At 2v1 the per-cell rule would give guard_mirror_z in three cells and guard_mark_edge_z v strike_low, but the spec has no mixture arm at 2v1. **C's teacher differs from the spec's expectation:** §2 expected guard_mirror_z (worst 545); in the matrix guard_mark_edge_z and guard_field_z both have worst 549 and guard_mirror_z 545, and the code took guard_mark_edge_z (equal counts; the spec's tie rule then takes candidate order, guard_mark_edge_z before guard_field_z). S's teacher is the one the spec expected.

## HG-I.P-I I pilots

### Arm C, 2v1 (`pilot_c2v1`; done)

| Strike script | copy [128, 128] | copy [256, 256] | teacher (guard_mark_edge_z) |
|---|---|---|---|
| strike_straight | 995 | 994 | 997 |
| strike_flank | 968 | 973 | 974 |
| strike_high | 619 | 625 | 631 |
| strike_low | 581 | 586 | 587 |

- **Epoch rule:** validation RMSE 0.0351 / 0.0260 / 0.0195 at 10 / 20 / 40 epochs, so E = 40.
- **Size rule:** [128, 128] PASS in every cell, worst margin +44 (strike_flank: 968 against the line 924); [256, 256] PASS, worst margin +47. So [128, 128].
- INFO, not applied by the size rule: C's no-drop line, 515 of 1,000 (from the held-12 guard_mirror_z v strike_low cell, 545); the worst cell of each copy is strike_low (581, 586).
- **Controls:** 12 of 12 PASS (`ctl_reference_replay`, `ctl_k1h`, `ctl_untrained_is_still`, `ctl_untrained_holds_at_most`, `ctl_paired_starts`, `tags_one_for_one`, `no_nonfinite_actions`, `ctl_i_labels`, `ctl_i_load`, `ctl_paired_starts_read`, `tags_one_for_one_read`, `no_nonfinite_actions_read`).
- **Timing** (`pilot.json` "timing"): collection 36.0 / 37.3 / 36.1 / 36.0 s, fits 9.1 / 16.0 / 25.7 / 30.5 s (226.5 s for the four rounds), controls 42.1 s, read 51.8 s; `effective_s` 561.1 s alone on the GPU.

### Arms S and M, first tries (`pilot_s4v3`, `pilot_m4v3`; STOPPED at the cap, superseded)

Both ran their controls (6 of 6 PASS each: `ctl_reference_replay`, `ctl_k1h`, `ctl_untrained_is_still`, `ctl_paired_starts`, `tags_one_for_one`, `no_nonfinite_actions`), the four DAgger rounds and the pilot fits, then stopped in the read ("stopped (cap) in phase read (round step 8)", exit 3) at their 0.6 GPU-h cap: 2,162.6 and 2,170.7 effective s. No read counts, no size rule, no `pilot.json`, no clips. **Why:** 4v3 collection took far longer than at 2v1: 282.9 / 232.5 / 409.5 / 397.0 s a round (S) and 158.5 / 127.7 / 390.0 / 481.7 s (M), against about 36 s at 2v1 (`job.log`); the spec's §7 estimate for HG-I.P-I was about 0.7 GPU-h over the three arms. Their pilot fits printed the same validation RMSE as the redo pilots (S 0.0354 / 0.0260 / 0.0198, M 0.1745 / 0.1614 / 0.1516). **The redo ran in new folders** because the pilot cap sits in the hashed I gate file: raising it (commit `ba54cd2b`, 0.6 to 2.0) changes the file's sha256 (S `06814f38` to `ff91375f`, M `a380a3df` to `2a2b7c0e`), and a run folder is tied to one gate sha256.

### Arm S, 4v3 (`pilot_s4v3_b`; done)

| Strike script | copy [128, 128] | copy [256, 256] | teacher (guard_mark_edge_z) |
|---|---|---|---|
| strike_straight | 102 | 89 | 104 |
| strike_flank | 499 | 503 | 502 |
| strike_high | 218 | 221 | 222 |
| strike_low | 200 | 199 | 203 |
| strike_sacrifice | 429 | 411 | 394 |
| strike_converge | 881 | 886 | 885 |

- **Epoch rule:** validation RMSE 0.0354 / 0.0260 / 0.0198 at 10 / 20 / 40, so E = 40.
- **Size rule:** [128, 128] PASS in every cell, worst margin +46 (strike_converge); [256, 256] PASS, worst margin +35 (strike_straight). So [128, 128].
- **Controls:** 11 of 11 PASS (the list of C without `ctl_untrained_holds_at_most`, which is 2v1 only).
- **Timing:** collection 350.4 / 280.8 / 487.3 / 458.9 s, fits 24.5 / 60.6 / 94.0 / 105.6 s (1,862.2 s for the four rounds), controls 330.3 s, read 496.5 s; `effective_s` 3,353.9 s, beside the M pilot.

### Arm M, 4v3 (`pilot_m4v3_b`; done)

| Strike script | teacher script | copy [128, 128] | copy [256, 256] | teacher | line (teacher - `TOL`) |
|---|---|---|---|---|---|
| strike_straight | guard_field_z | 22 | 49 | 383 | 317 |
| strike_flank | guard_field_z | 435 | 610 | 813 | 760 |
| strike_high | guard_field_z | 402 | 465 | 384 | 318 |
| strike_low | guard_field_z | 398 | 482 | 387 | 321 |
| strike_sacrifice | guard_mark_edge_z | 132 | 147 | 394 | 328 |
| strike_converge | guard_field_z | 680 | 841 | 921 | 871 |

- **Epoch rule:** validation RMSE 0.1745 / 0.1614 / 0.1516 at 10 / 20 / 40, so E = 40.
- **Size rule:** neither size passes. [128, 128] FAIL in four cells (straight, flank, sacrifice, converge), worst margin -325 (strike_flank); [256, 256] FAIL in the same four, worst margin -268 (strike_straight). The larger worst-cell margin is [256, 256]'s, so [256, 256].
- **Controls:** 11 of 11 PASS.
- **Timing:** collection 199.1 / 158.6 / 477.2 / 585.7 s, fits 30.3 / 60.7 / 90.4 / 128.5 s (1,730.5 s for the four rounds), controls 292.6 s, read 650.0 s; `effective_s` 3,156.7 s, beside the S pilot.

### The M finding

The mixture copy falls far below its teachers in four of six cells (strike_straight 22 and 49 against 383; strike_sacrifice 132 and 147 against 394) while beating them against strike_high and strike_low (402 to 482 against 384 and 387). Its fit error is about seven times that of the single-teacher copies: validation RMSE 0.1516 at [128, 128] and 0.1411 at [256, 256], against 0.0198 and 0.0177 for S and 0.0195 and 0.0155 for C; 0.92 and 0.89 of M's validation rows have an error above 0.05, against 0.17 and 0.14 for S (`pilot.json` "info", "validation"). One candidate cause (INFERRED; the evidence is mixed: the fit error is large in every cell, including the five cells that share one teacher and so have no label conflict, and the copy beats its teacher on strike_high and strike_low; a guard_field_z that is hard to fit is an untested alternative) is the catch the spec wrote down before the run (§2): "The observation does not name the Strike script", so "where two Strike scripts look alike to the copy, the M labels conflict and a squared-error fit learns their average". Not tested by a control here. S, whose labels come from one script, has no such conflict and passes.

### Pilot 2-D clips

The pilots recorded 2-D top-down clips with the height panel for the same game index for every player (`results.md`, "Clips"); they are in `runs/2026-12-02_ste_hgi_pilot_<arm>/videos/`, RTX 5090 only, not in git:

- C: strike_low game 0 (copies and teacher hold), game 1 (all reach); strike_high game 0 (all hold), game 1 (all reach).
- S: strike_straight game 7 (all hold), game 0 (all reach); strike_sacrifice game 1 (copies hold, teacher reaches), game 0 (all reach), game 2 (all hold).
- M: strike_straight game 0 (copies reach, teacher holds), game 1 (all reach); strike_sacrifice game 6 (all hold), game 0 (all reach), game 2 (copies reach, teacher holds).
- The first tries `pilot_s4v3` and `pilot_m4v3` stopped before the clips and have none.

Four of the pilot clips are copied into the evidence folder:

![Arm C (2v1), strike_low game 0, the [128, 128] copy holds](evidence/2026-12-02_ste_hgi_gate_i/pilot_c2v1_strike_low_game0_copy_128x128_hold.gif)

![Arm C (2v1), strike_low game 0, the teacher guard_mark_edge_z holds](evidence/2026-12-02_ste_hgi_gate_i/pilot_c2v1_strike_low_game0_teacher_hold.gif)

![Arm M (4v3), strike_straight game 0, the [256, 256] copy: reach](evidence/2026-12-02_ste_hgi_gate_i/pilot_m4v3_b_strike_straight_game0_copy_256x256_reach.gif)

![Arm M (4v3), strike_straight game 0, the teacher guard_field_z holds](evidence/2026-12-02_ste_hgi_gate_i/pilot_m4v3_b_strike_straight_game0_teacher_hold.gif)

## FILL step 2 and the freeze (commit `e8bae1e3`)

Values written into the three I gate files from the pilots' rule outputs (`pilot.json` "fills", computed by code):

| Arm | I file | `epochs` | `hidden` | `job_gpu_h` (lead's cap, no owner limit, R71) | `pilot_gpu_h` | Frozen post-FILL sha256 |
|---|---|---|---|---|---|---|
| C | `imit_c2v1_gates.toml` | 40 | [128, 128] | 0.4 | 0.3 | `228b882a3065dbee4a6ba272122c6be77aba33a5b7cacede34ade7a030c08301` |
| S | `imit_s4v3_gates.toml` | 40 | [128, 128] | 2.0 | 2.0 | `d1a81bb8ad68ccedd7a3acf8aecab286a9a35772327c869cae66476498f49199` |
| M | `imit_m4v3_gates.toml` | 40 | [256, 256] | 2.0 | 2.0 | `e630c44c22fe78750ac723839b7d51dd51a9fe122344f4aba4bf480c21f2383a` |

The sha256 values are those of the commit message (`git show -s e8bae1e3`) and equal `sha256sum` of the files at writing.

- **Announced recipe change for M** (spec §3): arm M's networks are [256, 256], a recipe change from L5.1 for that arm only, because neither size passed and the rule takes the larger worst-cell margin (-268 against -325). The I runs of record go ahead with it; gate I of record decides.
- **Budget moves** (the lead's caps, no owner limit, R71; not gates): HG-I.P-I 1.5 to 5.5 GPU-h (`ba54cd2b`; the phase cap then 57.2); HG-I.1 5.0 to 24.0 GPU-h (`e8bae1e3`; an I job measured about 0.15 h at 2v1 and about 0.95 h at 4v3, up to 5 I jobs an arm); the HG phase cap 76.2 GPU-h (HG 28.0 + HG-I 48.2, a number the launcher needs, not a limit). The job caps are about 2.5x (C) and 2x (S, M) of the pilot-based estimate (I file comments).
- **Reviews:** three Sonnet reviewers (rules, budget, adversarial) gave FREEZE-OK (commit message).

## HG-I.1 gate I, seed 0 (first read, starts 171501)

All three jobs: controls 13 of 13 PASS in the read (C 14 of 14; `ctl_reference_replay`, `ctl_k1h`, `ctl_untrained_is_still`, `ctl_untrained_holds_at_most` (C only), `ctl_paired_starts`, `tags_one_for_one`, `no_nonfinite_actions`, `ctl_i_labels`, `ctl_i_load`, `ctl_i_oracle`, `ctl_i_zero`, `ctl_paired_starts_read`, `tags_one_for_one_read`, `no_nonfinite_actions_read`). The I-oracle control (the teacher in the copy's place) passes the gate in every arm (oracle holds in the tables below), and the I-zero control (an untrained zero-mean copy) holds 0 of 1,000 in every cell of every arm and gets the verdict FAIL, as it should.

### Arm C, 2v1 (T133): **PASS**

| Strike script | copy | teacher (guard_mark_edge_z) | oracle | `TOL` | line | margin |
|---|---|---|---|---|---|---|
| strike_straight | 995 | 997 | 996 | 50 | 947 | +48 |
| strike_flank | 971 | 984 | 980 | 50 | 934 | +37 |
| strike_high | 640 | 652 | 646 | 64 | 588 | +52 |
| strike_low | 596 | 597 | 594 | 66 | 531 | +65 |

C no-drop line: worst cell strike_low 596 >= 515 of 1,000: True. Worst margin +37 (strike_flank; margin = copy minus line, computed from the table). Validation rows: RMSE (mean of four axes) 0.0185, 0.124 of rows with an error above 0.05 (`results.json` "info", "validation"). Timing: collection 70.9 / 81.1 / 71.0 / 53.7 s, fits 54.7 / 107.2 / 150.1 / 171.1 s, controls 80.2 s, read 67.3 s (beside S and M, so slower than the alone-on-GPU pilot's 36 s collections). Verdict text: "the copy of record; this seed's F job may start (once B-F1 is built)".

### Arm S, 4v3 (T134): **PASS**

| Strike script | copy | teacher (guard_mark_edge_z) | oracle | `TOL` | line | margin |
|---|---|---|---|---|---|---|
| strike_straight | 101 | 100 | 102 | 50 | 50 | +51 |
| strike_flank | 541 | 551 | 541 | 67 | 484 | +57 |
| strike_high | 233 | 236 | 234 | 57 | 179 | +54 |
| strike_low | 224 | 218 | 223 | 56 | 162 | +62 |
| strike_sacrifice | 417 | 397 | 396 | 66 | 331 | +86 |
| strike_converge | 902 | 902 | 904 | 50 | 852 | +50 |

Worst margin +50 (strike_converge). Validation: RMSE 0.0197, 0.165 above 0.05. Timing: collection 388.6 / 335.0 / 432.9 / 484.9 s, fits 65.8 / 63.5 / 97.6 / 138.5 s, controls 436.3 s, read 549.8 s. **Read this PASS with the matrix in view:** the teacher itself holds only 100 of 1,000 against strike_straight (the held-12 matrix: 122), and the 50-game floor of `TOL` makes the line there 50; the copy matches the teacher, not a defended outcome. The spec's own note (plain summary and §5) that the best 4v3 script's worst cell is 122 against 531 for "defended" stands.

### Arm M, 4v3 (T135): **FAIL**

| Strike script | teacher script | copy | teacher | oracle | `TOL` | line | margin | pass |
|---|---|---|---|---|---|---|---|---|
| strike_straight | guard_field_z | 78 | 390 | 399 | 66 | 324 | -246 | no |
| strike_flank | guard_field_z | 658 | 823 | 825 | 52 | 771 | -113 | no |
| strike_high | guard_field_z | 481 | 391 | 388 | 66 | 325 | +156 | yes |
| strike_low | guard_field_z | 475 | 373 | 376 | 65 | 308 | +167 | yes |
| strike_sacrifice | guard_mark_edge_z | 210 | 397 | 397 | 66 | 331 | -121 | no |
| strike_converge | guard_field_z | 861 | 910 | 909 | 50 | 860 | +1 | yes |

Reasons (`results.md`): strike_straight 78 < 390 - 66 = 324; strike_flank 658 < 823 - 52 = 771; strike_sacrifice 210 < 397 - 66 = 331. Worst margin -246 (strike_straight). Validation: RMSE 0.1378, 0.878 of rows above 0.05 (about seven times C's and S's RMSE); the share of decisions above 0.05 by cell is 0.83 to 0.95 (`results.json` "info", "probe"). Timing: collection 230.1 / 173.3 / 552.1 / 614.6 s, fits 79.7 / 108.4 / 140.2 / 130.1 s, controls 383.3 s, read 651.6 s. Outcome word (`results.json` "outcome"): FAIL; `fix_round` true, `arm_stops` false, `f_job` false, second read seed 171606 named but not run.

**Against the pilot.** The pilot's [256, 256] copy read 49 / 610 / 465 / 482 / 147 / 841 on starts 171603 (strike_straight, flank, high, low, sacrifice, converge); the gate I copy reads 78 / 658 / 481 / 475 / 210 / 861, a different copy on different starts, the same pattern: far below the teacher in strike_straight, strike_flank and strike_sacrifice, above it in strike_high and strike_low. The pilot also failed strike_converge (841 against the line 871); gate I passes it by 1 game (861 against 860). Likely cause, as for the pilot: the spec's "known catch" (§2), "The observation does not name the Strike script", so where two Strike scripts look alike to the copy the M labels conflict and a squared-error fit learns their average. Not tested by a control here. The arm's diagnosis read (cells, axes, where in the game the copy leaves the teacher) was **not run**: the spec's FAIL path (diagnosis, one announced fix round, second read on 171606) waits (below).

### What the verdict allows, and the hold

- **C and S PASS** at seed 0: their copies of record are `runs/2026-12-02_ste_hgi_c2v1_s0/copy_r3.pt` and `runs/2026-12-02_ste_hgi_s4v3_s0/copy_r3.pt` (RTX 5090 only, not in git; sha256 in each `results.json` "copy"). The words "this seed's F job may start (once B-F1 is built)" say the gate is met; B-F1 (the fine-tune's builder) is not built and no F job has run.
- **Owner rulings R74 (as corrected) and R75 (2 Dec 2026, evening).** R74 (a): the training game stays the STE Strike v Guard game; ideas from the Crazyflie game that could improve its results are discussed before anything is built or run; (b) the lead's first reading (the Crazyflie Guard game as the new target, HG-I closed at gate I) is withdrawn, R73 stands, whether the HG-I fine-tune goes ahead is part of that discussion, and the gate I copy runs finish and are recorded (this record). R75: test the strike dwell first, with the scripts, 0.5 / 1 / 2 s (task L2.11, "Strike-dwell sweep", INFO); the contested strike and take-outs wait for that result. **The HG-I fine-tune and M's diagnosis and fix round wait for L2.11** (R75: "gate I, 2 Dec: C and S PASS, M FAIL"). Nothing in this record starts them.
- Gate I is read at seed 0 only. Seeds 1 to 3 (and the follow-up seed 9) have not run; each runs its own I job and its own gate I read (spec §3, §5).

### 2-D clips

Each job recorded 2-D top-down clips with the height panel, the copy and the teacher on the same game index of the same starts (`results.md`, "Clips"), in `runs/2026-12-02_ste_hgi_<arm>_s0/videos/` (RTX 5090 only, not in git):

- C: strike_low game 0 (copy and teacher hold), game 1 (both reach); strike_high game 0 (both hold), game 1 (both reach).
- S: strike_straight game 7 (both hold), game 0 (both reach); strike_sacrifice game 1 (copy holds, teacher reaches), game 0 (both reach), game 2 (both hold).
- M: strike_straight game 7 (both hold), game 0 (copy reaches, teacher holds), game 1 (both reach); strike_sacrifice game 5 (both hold), game 0 (both reach), game 2 (copy reaches, teacher holds).

Six are copied into the evidence folder (the others stay in the run folders):

![Arm C (2v1), gate I, strike_low game 0, the copy holds](evidence/2026-12-02_ste_hgi_gate_i/gate_i_c2v1_s0_strike_low_game0_copy_hold.gif)

![Arm C (2v1), gate I, strike_low game 0, the teacher guard_mark_edge_z holds](evidence/2026-12-02_ste_hgi_gate_i/gate_i_c2v1_s0_strike_low_game0_teacher_hold.gif)

![Arm S (4v3), gate I, strike_sacrifice game 1, the copy holds](evidence/2026-12-02_ste_hgi_gate_i/gate_i_s4v3_s0_strike_sacrifice_game1_copy_hold.gif)

![Arm S (4v3), gate I, strike_sacrifice game 1, the teacher guard_mark_edge_z reaches](evidence/2026-12-02_ste_hgi_gate_i/gate_i_s4v3_s0_strike_sacrifice_game1_teacher_reach.gif)

![Arm M (4v3), gate I, strike_straight game 0, the copy reaches](evidence/2026-12-02_ste_hgi_gate_i/gate_i_m4v3_s0_strike_straight_game0_copy_reach.gif)

![Arm M (4v3), gate I, strike_straight game 0, the teacher guard_field_z holds](evidence/2026-12-02_ste_hgi_gate_i/gate_i_m4v3_s0_strike_straight_game0_teacher_hold.gif)

## GPU-hours

Wall-clock of each job from `launches.jsonl` (launch to end; the jobs never paused) and the effective seconds of `progress.json` (`effective_s`; the two agree to a few seconds):

| Group | Jobs | Launch-to-end s (h) | Effective s (h) |
|---|---|---|---|
| HG-I.0 matrix | `matrix_2v1` 153.9, `matrix_4v3` 648.0 (side by side) | 801.9 (0.223) | 799.4 (0.222) |
| HG-I.P-I, stopped first tries | `pilot_s4v3` 2,163.8, `pilot_m4v3` 2,171.9 | 4,335.7 (1.204) | 4,333.3 (1.204) |
| HG-I.P-I, the rest | `pilot_c2v1` 562.3, `pilot_s4v3_b` 3,357.6, `pilot_m4v3_b` 3,159.6 | 7,079.5 (1.967) | 7,071.7 (1.964) |
| HG-I.1 gate I, seed 0 | `c2v1_s0` 1,012.7, `s4v3_s0` 3,177.0, `m4v3_s0` 3,255.8 (side by side) | 7,445.5 (2.068) | 7,440.9 (2.067) |
| Total of this record | ten jobs | 19,662.7 (5.462) | 19,645.3 (5.457) |

Sums of per-job seconds (jobs side by side overlap on the clock; the GPU was shared). Asked (job caps): matrix 0.15 + 0.35 = 0.5 (task cap HG-I.0 0.5); pilots 0.3 + 0.6 + 0.6 + 2.0 + 2.0 = 5.5 (task cap HG-I.P-I 5.5 after `ba54cd2b`); gate I 0.4 + 2.0 + 2.0 = 4.4 (task cap HG-I.1 24.0 after `e8bae1e3`, for up to 5 I jobs an arm). Used: C 0.28 of 0.4, S 0.88 of 2.0, M 0.90 of 2.0 (launch-to-end hours). The shared GPU-hour ledger (`runs/shared/gpu_hours.log` of the main clone) books, in launcher intervals, 153.9 and 647.9 s (matrix); 562.3, 2,163.8, 2,171.9, 3,357.6 and 3,159.5 s (pilots); and 1,012.7, 3,177.0 and 3,255.7 s (gate I: C, S, M).

## Deviations and incidents

- **Pilot caps too small, redo.** The first 4v3 pilots (`pilot_s4v3`, `pilot_m4v3`, cap 0.6) stopped in the read (exit 3, `launches.jsonl` and `job.log`). The lead raised the 4v3 pilot caps to 2.0 and HG-I.P-I to 5.5 (`ba54cd2b`) and re-ran both as `pilot_s4v3_b` and `pilot_m4v3_b`. The stopped folders stay as they are; nothing of them is used.
- **C's teacher** is guard_mark_edge_z, not the spec's expected guard_mirror_z (above); the teacher rule is computed by code, so this is the rule's answer, not a change.
- **Held-12 counts differ slightly from B12 (T126)** for the same 4v3 cells: guard_field_z v strike_straight 388 here against 404 in B12, guard_mark_edge_z v strike_sacrifice 380 against 374. Both are 1,000-game reads; the cause of the difference was not checked here. The I files pin the matrix files of this record.
- **M's gate I FAIL** is the arm's first gate read; the diagnosis and the fix round are on hold (R74, R75), not skipped.
- **Host name.** Each `pilot.json` and gate I `results.json` records the machine's host name; the evidence copies carry `rtx5090-workstation` in its place (no other change). The matrix files carry no host key. The two stopped job logs carry no absolute paths or user name (checked by search); colour codes were removed from them.

## Limits

- One seed per arm for gate I (seed 0; data 171110 / 171120 / 171130); one pilot seed set per arm (data 171601, fit 171602, read 171603). The size rule's [256, 256] copy has no DAgger of its own (a bias toward [128, 128], stated in the spec).
- Gate I at seed 0 says the copy can follow its teacher in the 2v1 game (C) and in the 4v3 game with one teacher (S); it does not say the Guard team defends. S's teacher holds 100 to 122 of 1,000 against strike_straight in the scripted game, far below "defended" (531, spec plain summary and §5).
- The pilots and the matrix are INFO. Gate I of record is per arm and per seed; M's FAIL is its first read only, and a second read was not made.
- Scripts and copies of scripts only; no fine-tune has run. Not a tier 2 or flight result.

## Ledger rows

T129 (HG-I.0 matrix, INFO), T130 (the I pilots, INFO), T133 (gate I, C, PASS), T134 (gate I, S, PASS), T135 (gate I, M, FAIL), appended to `records/LEDGER.md`. **T131 and T132 are left free** for the two clip records planned by the previous session (the HG-I.7 re-render and the height clips); numbers are never reused.

## Evidence in this folder

`records/evidence/2026-12-02_ste_hgi_gate_i/` (about 11 MB, mostly ten GIFs): `matrix_{2v1,4v3}_results.md` and `matrix_{2v1,4v3}_controls.json` (the matrix `results.json` files are already committed as `configs/ste_hg_imit/held12_matrix_{2v1,4v3}.json`); `pilot_{c2v1,s4v3_b,m4v3_b}_pilot.json` (host name replaced), `_results.md` and `_controls.json`; `pilot_{s4v3,m4v3}_stopped_job.log` (colour codes removed) and `_stopped_controls.json` of the two stopped first tries; `gate_i_{c2v1,s4v3,m4v3}_s0_results.md`, `_results.json` (host name replaced) and `_controls.json`; ten GIFs (four pilot clips, six gate I clips, above). **Skipped:** the `.pt` files (data, copies, checkpoints; 1.1 to 2.1 GB of data a round), `read_per_game.npz`, `per_game.npz`, `job.json`, `cmd.txt` (absolute paths), the other 2-D clips.
