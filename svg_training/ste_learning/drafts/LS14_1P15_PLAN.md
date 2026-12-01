INTERNAL · plan for LS1.4 head training at the 1.15 m tag (route 3 against route 2, two seeds per arm): the gate files, the run 0 marks, route 2 redone at 1.15 m, filter option B, the jobs and their GPU-hours, the owner's margin decision (R38) and the stop rules · links: [LS_EXECUTION_WORKFLOW.md](LS_EXECUTION_WORKFLOW.md) section 6 (the 1.6 m design), [LS1R_BUILD_1P15_PLAN.md](LS1R_BUILD_1P15_PLAN.md), [LS1_1P15_SWITCH.md](LS1_1P15_SWITCH.md), [DISCUSSION section 16](../DISCUSSION_2026-11-19_20.md), [README.md](README.md)

# LS1.4 head training at the 1.15 m tag: plan

**Status: DRAFT, lead's, 1 Dec 2026; owner rulings R64 (margins: option B, 0.03 / 0.02) and R65 (option B screen now, CPU) on 1 Dec; R66 (1 Dec): LS1.4 cap 6.5 GPU-h after the pilots projected about 5.6 (the 5.5 below is the cap when this plan was written); LS1.4 run 1 Dec, 3.10 GPU-h used: `records/2026-12-01_ste_ls14_heads_1p15_record.md`.** Written by the architect (Opus 5.5, read-only role) for the lead; advisor read
before writing and before hand-back; not yet reviewed. Training simulator, tier 1. Nothing here is flown. Labels: FIXED (a
ruling), MEASURED (a record or a run file), PROPOSED (the lead's, with a reason), OPEN (the owner's), UNVERIFIED.
Run folders (`runs/…`) are not in git; values cited from them are read from the files named.

## 0. In plain words

The skill networks copy the scripts at 1.15 m (LS1.2 DISTILLED both teams, T102; LS1.3 PASS, T104). LS1.4 trains the
two decision heads again with the networks flying the skills (route 3), and the same heads with the scripts flying them
(route 2), on the same seeds, and asks one question: does flying the copy cost the trained team anything? Nothing of
route 2 exists at 1.15 m, so both arms are trained here: 2 pilots, 4 run 0s, 8 runs of record. Expected about 2.3 to
3.0 GPU-h of the 5.5 cap (estimate, section 5); the pilots measure it before any long job.

## 1. Files

**Constraint (MEASURED).** `configs/ste_ls1/skills_gates_1p15.toml` (sha `9d5bcf92…`) is pinned in
`distil_gates_1p15.toml:47-48` (gate file of record of T98–T102, `6563b24b…`), `calibration_1p15.toml:74-75` (T95) and
`calibration_topup_1p15.toml:76-77` (T96); `tests/test_ste_ls1_1p15_files.py:66-67` asserts its `[run0]` equals the
1.6 m file's less `skills_reach_min` (so `opponent = "guard_parked_centre"`, `skills_gates_1p15.toml:126-132`), and
`:78-79`, `:88-90` re-hash it. Editing it would change inputs of finished runs of record. The build plan already moved
R58's `[run0]` out of M6 for this reason (`LS1R_BUILD_1P15_PLAN.md:257-260`). R58's own text names that file
(`DISCUSSION:773`); carrying it in new files changes where, not what: announce it to the owner (lead's call).

**The two 1.6 m templates stay as they are** (`heads_gates.toml`, `skills_seed2_gates.toml`, their test
`tests/test_ste_ls1_heads_gates.py:22-24, 49-86`): they point at `base.toml`, T44's reference, g* `guard_mark_edge`
and the 1.6 m run 0 mark 0.554 (`heads_gates.toml:44-63`, `skills_seed2_gates.toml` inherits `skills_gates.toml:116-127`).
Three new files (PROPOSED names), each a text copy with only the named keys changed and a labelled comment per key:

| New file | Parent | Changed keys (everything else equal to the parent) |
|---|---|---|
| `configs/ste_ls1/skills_seed1_gates_1p15.toml` (route 2, seed 1) | `skills_gates_1p15.toml` | `[run] task` "LS1.4" (R57 counts route 2's arm in LS1.4's cap, `DISCUSSION:772`); `[run0] opponent` "guard_parked_ring" and `skills_reach_min` 0.916 (FIXED R58, `DISCUSSION:773`; re-measured by job 0b); `[trainer] side_overrides.strike` and `game_steps_per_run` as route 2's 1.15 m pilot fills them (job 1; expected `{}` and 550 M unchanged); header |
| `configs/ste_ls1/skills_seed2_gates_1p15.toml` (route 2, seed 2) | the seed-1 file above | `[variants] base train_seed` {140211, 140212}, `[run0] train_seed` 140213 (as `skills_seed2_gates.toml` against `skills_gates.toml`, plan C8, R46) |
| `configs/ste_ls1/heads_gates_1p15.toml` (route 3, both seeds) | the seed-1 file above | `[learner] skill_source` "net"; `[learner.skill_net]` `ste_provisional/skill_nets/2026-11-30_ls1_{guard,strike}/…` sha `36308888…`, `959fb42f…` (`ste_provisional/SHA256SUMS`); `[variants] base_s2` (game `tag_1p15`, **`reference_variant` "tag_1p15", not "base"** as in `heads_gates.toml:63`, g* `guard_field`, s* `strike_straight`, seeds 140211/140212, `run0_seed` 140213); `[verdict] order` both; `[run0] per_variant` true (R46) and `skills_reach_min` = the net ceiling's mark (job 2); `[reading]` (the owner's margins, section 6; `last_reads` 3, `strike_read` "run0", the W3/OP-30 comment of `heads_gates.toml:177-198`) |

**Checked on scratch copies (MEASURED, 1 Dec, CPU, scratchpad files, not committed).** All three load
(`exploit.load_gates`); `unfilled` empty; `game_file_problems` empty; `ref_variant` = `tag_1p15` for every variant;
g*/s* from T50's reference = (`guard_field`, `strike_straight`) for `base` and `base_s2` (the preflight check,
`ste_exploit_l012.py:224-230`); `net_file_problems` on the bundled networks against `tag_1p15` = [] (`:146-167`);
`ste_ls1_read.pair_gates` passes for both pairs (`ste_ls1_read.py:249-266`: game sha, starts, recipe, seeds, run 0
seed and `[run0] opponent`); `run0_cells` = (parked_ring × exploiter, zero, `strike_straight`); T50's reference cell
`guard_parked_ring` v `strike_straight` = 127 holds (873 reaches), as the 28 Nov ceiling's untrained team. The driver's
full preflight needs CUDA and was not run (UNVERIFIED until job 1). Seed scans (`tests/test_ste_l19_l110.py:189`,
`test_ste_l1side.py:373`, `test_ste_ls1_distil_gates.py:303`) glob `configs/ste_*/*.toml` but the new files add no
new seed number (all already in `skills_gates_1p15.toml`, `skills_seed2_gates.toml`, `heads_gates.toml`).

**Code and test changes needed (PROPOSED, one builder task, QC by one reviewer, full suite once at merge).**
- `scripts/ste_ls1_read.py:72-77` fixes `GATE_FILES` to the 1.6 m files (route 2 seed 1 = `configs/ste_l3/skills_gates.toml`)
  and `PILOT_RAN_UNDER` to route 2's 1.6 m L3.3 pilot; `pair_gates` (`:249-266`) would refuse any 1.6 m/1.15 m mix. Add
  a 1.15 m file set chosen by a manifest key (for example `tag = "1p15"`, 1.6 m by default so `tests/test_ste_ls1_read.py`
  stays green), route 2 seed 2 reading route 2 seed 1's 1.15 m pilot. Tests: the 1.15 m set loads and pairs; the
  committed-margins test (`tests/test_ste_ls1_read.py:312-318`) also run on `heads_gates_1p15.toml`.
- `scripts/ste_ls1_unseen.py` (LS1.4-H) takes `ste_ls1_read.GATE_FILES` and fixes route 1 to the 1.6 m velocity runs
  (`ste_ls1_unseen.py:72`): no 1.15 m route 1 team exists. LS1.4-H: OPEN, proposed dropped at 1.15 m (section 8).
- New `tests/test_ste_ls1_heads_1p15_files.py`: each new file equals its parent but the named keys (style of
  `test_ste_ls1_1p15_files.py:56-69`); seeds pair across arms; `unfilled` lists only the named fills while a draft;
  the shas of `skills_gates_1p15.toml` (`9d5bcf92…`) and `distil_gates_1p15.toml` (`6563b24b…`) unchanged.
- No change: the driver, the loader, the ceiling, `ste_job.py`, the budget (LS1.4 = 5.5 already,
  `configs/ste_learning.toml:115`). The 28 Nov ceilings ran on copies with only `[run0] opponent` changed, every control
  PASS (`LS1R_BUILD_1P15_PLAN.md:244`). A training run 0 against `guard_parked_ring` has not run (UNVERIFIED).

## 2. The network arm's run 0 mark (heads `[run0] skills_reach_min`, `heads_gates.toml:136-140`)

- **Job (task LS1-M4-T3, `LS1_TASK_PLAN.md:1277-1305`).** `scripts/ste_l3_run0_ceiling.py --out runs/<date>_ste_ls14_net_ceiling_1p15
  --gates <draft heads_gates_1p15> --games 1000 --device cpu --chunk 22 --equivalence runs/2026-11-30_ste_ls12r_read_1p15_guard
  --equivalence runs/2026-11-30_ste_ls12r_read_1p15_strike`, then `--oracle-check` on the same draft (the check refuses a
  changed gate sha, `ste_l3_run0_ceiling.py:375-378`); then the mark is written and the file hashed once. Through
  `ste_job.py --task LS1.4 --gpu-h 0`. Both LS1.2 folders are complete, of record, DISTILLED, with the bundled shas
  (MEASURED, their `results.json`).
- **Against** `guard_parked_ring` at 1.15 m (R58), on T44's first 1,000 starts, 66 constant choices flown by the Strike
  network (`ste_l3_run0_ceiling.py:47-57`).
- **Device: CPU, 0 GPU-h.** The ceiling trains nothing; "of record" is 1,000 games on the CPU (`:239-242`) and the
  oracle check is CPU only (`:386`); the scripts arm's 0.916 is a CPU ceiling (28 Nov folder, `device cpu`). R62
  (`DISCUSSION:777`) covers fits and training and lets CPU replays stand where they must match CPU results; this is that
  case, said so in the record. A GPU ceiling would need a code change and a GPU oracle (R63 style): not proposed.
- **Cost.** UNVERIFIED for the networks. The scripts' ceiling against parked_ring took 249 s (28 Nov, its
  `launches.jsonl`); the same job shape against parked_centre took 10,991 s wall on 27 Nov (shared CPU, cause not
  checked). The networks run per tick on CPU: estimate tens of minutes to about 2 CPU-h.
- **Pre-registered rule (unchanged, `ste_l3_run0_ceiling.py:223-236`):** mark = (network's best constant choice's reaches
  − `[run0] margin` 0.05 × 1,000) / 1,000, required above the untrained network team's (free + `strike_straight` ×3)
  Wilson 95 % upper bound (`MARK_SET`); not route 2's 0.916 (`heads_gates.toml:137-140`). Expected near the scripts'
  966 / 873 (LS1.2 Strike against parked_ring: worst cell 19 changed games, `2026-11-30_ste_ls1r_build_1p15_record.md:85`).
  **Not set** (mark not above the bound, or oracle FAIL): no route 3 run 0 or Strike run; the lead brings options to the
  owner (as R58's 3b). Read as a plumbing check, not a strong learner control (R58), on both arms.
- **Job 0b, the scripts arm's mark of record (PROPOSED).** 0.916 has no ledger row and no oracle check (the 28 Nov folder
  has none; its gate copy was in a scratchpad and is gone; `LEDGER.md` has no row between T97 and T98). Re-run the
  scripts ceiling and its oracle check on the seed-1 draft (CPU, 0 GPU-h): it must reproduce 966 / 873 → 0.916 exactly
  (expected: step C0 replayed T50's 30 cells exactly on the CPU, `2026-11-27_ste_ls1_1p15_switch_record.md:19`; a
  ceiling re-run is UNVERIFIED); a different count goes back to the owner.

## 3. Route 2 redone at 1.15 m (R51, R57)

- **Why both seeds.** Route 2's runs are at 1.6 m (L3.3 pilot, L3.5 run 0, L5.2; pipeline record lines 129-136); the read
  pairs only runs with the same game sha and `[run0] opponent` (`ste_ls1_read.py:261-266`). R51 moves route 3 to 1.15 m
  (`DISCUSSION:766`), R57 raises the cap for "route 2's comparison arm redone at 1.15 m" (`:772`). Jobs: R2-P, R2-0a,
  R2-0b, R2-G1, R2-G2, R2-S1, R2-S2 (run 0 per seed, R46 option B, `:761`).
- **The recipe pilot must be redone (PROPOSED; the file's own header requires it, `skills_gates_1p15.toml:8-9`).** Three reasons: the rule
  picks the Strike recipe from probes against g* only (`ste/exploit.py:386-410`), and g* is `guard_field` at 1.15 m
  (`LS1_1P15_SWITCH.md:13-14`), not `guard_mark_edge`; `game_steps_per_run` (550 M) must be confirmed at 1.15 m rates
  (not measured); and the read checks a pilot's sha or a pre-fill copy (`ste_l6_read.py:167-179`), so the 1.6 m pilot
  cannot serve a 1.15 m file. Expected: the T41 recipe again (the untrained team reaches 355 of 1,000 against
  `guard_field`, `LS1R_BUILD_1P15_PLAN.md:244`, so the bare probe will see reaches), but not assumed.
- **Pre-registered.** If R2-P picks the shaped recipe or a smaller budget, all three new files carry it before any hash
  or ceiling (the arms must share recipe and budget, `ste_ls1_read.py:253-259`).
- **The route 3 pilot LS1.4-P is a check, not a fill** (`heads_gates.toml:19-21`): `net_pilot_problem`
  (`ste_exploit_l012.py:333-363`) refuses a route 3 launch unless the network pilot's rule picks the pinned (route 2's
  1.15 m) recipe and its measured rate reaches 550 M game-steps at that job's `--cap-h`. A different pick: nothing is
  launched, it comes back to the owner (`LS_EXECUTION_WORKFLOW.md:212`).

## 4. Filter option B at 1.15 m (R31, R51): OPEN, owed

- **What it is.** Only the Guard drone gives way in a Guard–Strike pair; the default splits each correction evenly
  (`configs/ste_game.toml:71`). Built in L2.1, off.
- **Still owed.** R31 deferred it "when the 1.15 m main training nears, with a 1.15 m screen, the convergence check and the
  L2.1 wall shortfall" (`DISCUSSION:740`); R51: "option B comes back with a 1.15 m screen before LS1.4" (`:766`;
  `LS1_1P15_SWITCH.md:75`). Evidence so far: at 1.6 m not testable with scripted play (T70,
  `2026-11-24_ste_l25_screen_record.md:99`); at 1.15 m 6 cells with landing on: lowers `mark_edge` v `straight`
  only, and tier-1 cost ×3.6 a tick (T71, `2026-11-24_ste_l26_tier12_record.md:58-59, 154`).
- **Why it cannot enter LS1.4 without redoing LS1.** The networks are pinned to the even-split game file
  (`tag_1p15.toml` `b2e09683…`; `net_problems` checks game file and sha, `ste/skill_net.py:451-470`); option B would
  mean a new game file, distillation and copy check again, and about ×3.6 tick cost on every run (over the 5.5 cap).
- **Proposal (owner's choice).** (a) Run the screen now as R51 says, beside the LS1.4 prep: the 30 scripted cells, even
  split against option B, on `tag_1p15`, landing off, with the convergence count, `scripts/ste_sweep_l011.py` as T70
  (one new game file and a screen gate file; CPU, 0 GPU-h; T70 took 46 min for 1.6 m groups,
  `2026-11-24_ste_l25_screen_record.md:26`; at 1.15 m option B's ticks cost more: estimate 1–3 CPU-h); pre-registered:
  LS1.4 keeps the even split whatever the screen shows, the result is P2's evidence for LS2. (b) Defer again to before
  LS2, said so. Lead's recommendation: (a), it is owed, cheap and off the GPU.

## 5. Jobs in order

Measured basis (1.6 m, RTX 5090): route 2 pilot 0.055 GPU-h alone (pipeline record line 129); training-length jobs ran
in side-by-side pairs, each pair 0.284 h wall, union 0.28 (run folders' `launches.jsonl`: run 0 + Guard 03:43–04:00,
Strike + pool-only Guard 04:06–04:23, 25 Nov); pilot rate alone 889,946 game-steps/s, side by side 568,879–578,824
(pipeline record lines 99-112): about 0.64. Route 3 adds `one_code` at 49,152 rows (16,384 games × 3): 11.8–13.8 ms
(T99, build record line 41), × 33,792 ticks (88 updates × 384) = 400–470 s a run alone if called once a tick
(UNVERIFIED); the LS1.0 network batches also ran slower than expected, unexplained (build record lines 24-29). Used
hours are a union (side by side count once, `ste/budget.py:13`); a launch is refused if union-used + its ask > 5.5
(`:250`). LS1.4 used: 0.0 (ledger, 1 Dec).

| # | Job | Device | Asked GPU-h | Expected GPU-h | Notes |
|---|---|---|---|---|---|
| 0a | Three files (drafts), reader change, tests | CPU | 0 | 0 | section 1; QC one reviewer; full suite at merge |
| 0b | Scripts ceiling + oracle, seed-1 draft v parked_ring | CPU | 0 | 0 | must give 966/873 → 0.916 |
| 0c | Option B screen at 1.15 m (if the owner picks (a)) | CPU | 0 | 0 | section 4 |
| 1 | R2-P route 2 pilot at 1.15 m | GPU, alone | 0.1 | 0.06 (MEASURED 0.055 at 1.6 m) | fills `side_overrides.strike`, confirms 550 M in all three files |
| 2 | Net ceiling + oracle, heads draft | CPU | 0 | 0 | section 2; mark into heads |
| 3 | Owner's margins (R38) written; the three files hashed together | — | 0 | 0 | sha in the record; every launch passes `--expect-gates-sha256`; **job 4 waits on this**: the driver refuses any file with a `FILL_` left, pilot included (`heads_gates.toml:3-4`, `ste_exploit_l012.py:209-211`) |
| 4 | LS1.4-P route 3 pilot | GPU, alone | 0.1 | 0.07–0.10 (estimate) | **the timing check** (below); peak memory at 16,384 games |
| 5 | R3-0a + R3-0b run 0s, route 3 | GPU, pair | route 3 ask each | 0.40–0.55 (estimate) | 2-D clips in the run (`ste_exploit_l012.py:1245`); no 3-D hook for run 0 |
| 6 | R2-0a + R2-0b run 0s, route 2 | GPU, pair | 0.6 each (R46) | 0.28–0.30 | |
| 7 | R3-G1 + R3-G2 | GPU, pair | route 3 ask | 0.40–0.55 | 2-D in run; 3-D hook, 0.1 asked each |
| 8 | R2-G1 + R2-G2 | GPU, pair | 0.6 | 0.28–0.30 | as 7 |
| 9 | R3-S1 + R3-S2 (a seed only after its run 0 PASS) | GPU, pair | = its run 0's ask | 0.40–0.55 | as 7 |
| 10 | R2-S1 + R2-S2 (same) | GPU, pair | 0.6 | 0.28–0.30 | as 7 |
| 11 | LS1.4-X export of the route 3 teams | CPU | 0 | 0 | `ste_l6_export.py` |
| 12 | LS1.4-H scores against players of no pool | — | — | — | OPEN: no 1.15 m route 1 team (section 8) |
| 13 | The read (`ste_ls1_read.py`), record, ledger, two reviewers | CPU | 0 | 0 | section 7 |

**Totals.** Expected (union): 0.06 + 0.07–0.10 + 3 × 0.28–0.30 + 3 × 0.40–0.55 + 3-D clips 8 × 0.016–0.043 (25 Nov,
pipeline record lines 384-389) ≈ **2.3–3.0 GPU-h** of 5.5; up to about 3.8 if the network doubles route 3's time.
Asked is per launch, not a sum: 12 training jobs at 0.6 would sum to 7.2 but never all at once.

**Route 3 ask (PROPOSED rule, set from job 4 before job 5).** ask = (553.6 M / (0.64 × the pilot's network rate at
16,384) + reads + `final_reserve_s` 600 s) × 1.15, rounded up to 0.1 h; the arithmetic above gives about 0.8. Run 0 and
its Strike run must ask the same (`ste/exploit.py:1050-1051`). Route 2 keeps 0.6 (R46; the same rule gives about 0.6).

**Side by side.** Route 2 pairs fit 32 GB (MEASURED 25 Nov; pilot peak reserved 8.1–8.8 GB at 16,384, its `pilot.json`).
Route 3: pair only if 2 × job 4's peak reserved + 2 GB ≤ 30 GB (PROPOSED); else one at a time. The two LS1.1 jobs that
did not fit held 2 M-row buffers (28.7 GiB, build record line 50, 55), not comparable. Pilots and the timing check alone.

**Timing check and the R57 re-ask rule (FIXED intent, R57 `DISCUSSION:772`; arithmetic PROPOSED).** After job 4:
P = LS1.4 used + the projected union hours of jobs 5–10 (pairs at 0.64 of each pilot's rate, plus 0.05 per 3-D clip
job). P > 5.5 → stop before any training-length launch and ask the owner. Recomputed after job 5 with its measured
wall; P > 5.5 → stop and ask. Any launcher refusal → stop and ask; never cut game-steps or asks to fit. A third pair
(INCONCLUSIVE word) is a new announced addition (about 1.1–1.6 GPU-h, and `PAIRS` is fixed at two, `ste_ls1_read.py:66`).
The route 3 timing check therefore comes after the owner's margins (job 3). Timing first is possible only as a pilot
not of record on a stand-in draft (about 0.1 GPU-h, a side-track addition; the read accepts a pilot only under its
file or a copy differing in the fill fields, `ste_l6_read.py:151-179`): not proposed if R38 is answered with this plan.

**Clips (STANDARDS section 8, `STANDARDS.md:327`).** Every run draws 2-D clips with the height panel inside the driver
(`[videos]`, `skills_gates_1p15.toml:107-113`). The post-run 3-D hook is on by default for runs of record
(`scripts/ste_job.py:25-37`, 0.1 asked, `ste/post_run.py:71`) and rendered route 2's L5 clips on 25 Nov; the status
lists the copy's 3-D clips (LS1.6) as waiting on VID-1 (`STATUS_LATEST.md:47`). PROPOSED: keep the hook on; whether its
renders meet VID-1's look is UNVERIFIED; a route 3 replay that differs leaves its clip undrawn and the run stands
(`LS1_TASK_PLAN.md:1431-1437`). The record says which 3-D clips are pending.

**Gate files of record (job 3, lead, 1 Dec 2026; before any LS1.4 run of record).** Filled from job 1 (route 2's
pilot at 1.15 m, `runs/2026-12-01_ste_ls14_pilot_r2_1p15`, exit 0, every control PASS: T41's recipe `{}`, 550 M
game-steps confirmed; Guard 410,895, Strike 476,062 game-steps/s alone at 16,384 games) and job 2 (the net ceiling,
`runs/2026-12-01_ste_ls14_ceiling_r3_1p15`, oracle PASS: 966 / 873, mark 0.916); job 0b re-measured route 2's mark
(`runs/2026-12-01_ste_ls14_ceiling_r2_1p15`, oracle PASS: 966 / 873, 0.916). Every LS1.4 launch passes
`--expect-gates-sha256` with its file's value:

| File | sha256 |
|---|---|
| `configs/ste_ls1/skills_seed1_gates_1p15.toml` | `2a59bb759d9074148f2ea924a373114ea6e9c3efbdbf4d66650006c448884d32` |
| `configs/ste_ls1/skills_seed2_gates_1p15.toml` | `3a9d4b8a0101721ca08a1e01f109b33887b4ac5e75008f952f3654900dfa90aa` |
| `configs/ste_ls1/heads_gates_1p15.toml` | `84756670b83999ead23508a577e6fde7dc9f528fc3a3225db37eebe3670c2759` |

**Route 2 ask (PROPOSED, lead, 1 Dec 2026, announced):** 0.9 GPU-h a job (was 0.6, R46's 1.6 m reading). At the 1.15 m
pilot's rates two jobs side by side (0.64 of the alone rate, 25 Nov) need about 2,090 s (Guard) of training for 550 M
plus about 600 s of reserve and reads: 0.75 h; × 1.15, rounded up. An ask is per launch, inside LS1.4's 5.5 cap.

**Launch guard for the recipe fields (lead, 1 Dec 2026, after QC of job 0a).** `[trainer] side_overrides.strike` and
`game_steps_per_run` in the three files carry the parent's values with a "FILL STEP (job 1)" comment, not a `FILL_`
mark (the loader needs a table and a number), so `exploit.unfilled` does not stop a launch before job 1. Rule: no run of
record launches before job 1 has filled all three files and they are hashed together (job 3); every launch passes
`--expect-gates-sha256` with that hash, so a file launched before the fill is refused. Only the route 2 pilot (job 1)
and the ceilings (jobs 0b, 2) run on the files before the hash.

## 6. The owner's decision R38: the two margins

**What the reader does (`scripts/ste_ls1_read.py`).** Per side, each training pair gets a score per arm. Strike: the mean
of the last 3 run 0 reads (reaches of 1,000 against the run 0 Guard, `:179-208`). Guard: the pooled row of the final
batch, the trained Guard team against every Strike script of the pool, 6 × 1,000 games (`:211-236`). The rule
(`:120-127`), on exact counts: **NO DROP BEYOND THE MARGIN** when route 3's mean over the two pairs ≥ route 2's mean − Δ
**and** each route 3 pair ≥ route 2's lower pair − Δ; **BELOW** when route 3's mean < route 2's mean − 2Δ (`:82`);
otherwise **INCONCLUSIVE** and a third pair per arm (`:84`). Δ is `margin_cell` for Strike and `margin_pooled` for Guard
(`:80`); the Guard per-cell gaps against `margin_cell` are INFO, never gated (`:293-303`). The word "level" is never used.

**What the data say (MEASURED).** No second-seed run of the skills route exists ("one seed per route and side",
pipeline record line 344). Nearest data: the same seeds with only the absent-drone mask off moved the Guard pooled row
by 0.002 (skills, 0.8948 v 0.8927) and 0.005 (velocity, 0.9632 v 0.9582), single cells by up to 14 games (L5.1–L5.4
`results.json`); a run 0's reads move between checkpoints (644 final, a single dip to 461 at update 50; L3.5
`learner_control.json`); two 1.15 m velocity Guard seeds tracked within 5 of 256 curve games
(`2026-11-22_ste_l012c_tag_1p15_guard_record.md:92-93`). At 1.15 m the best Guard script (`guard_field`) holds
4,185 of 6,000 against the six Strike scripts, pooled 0.698 (`records/evidence/2026-11-27_ste_ls1_1p15_switch/b/b_table.md`,
its six fixed cells), so a Guard pooled row there has a sampling SE of about 0.006 per run (0.0063 at 1.6 m, L5.2).
The copy itself: pooled +0.0000 Guard, −0.0007 Strike (T102).

**The Strike word adds little at 1.15 m.** The run 0 cell spans untrained 873 to best constant 966; the mark is 0.916
(R58). If route 2's run 0 scores 0.92–0.97, BELOW needs route 3's mean under: 0.88–0.93 with Δ 0.02 (around the mark),
0.86–0.91 with Δ 0.03 (under the mark: route 3's run 0 would read FAIL anyway), 0.82–0.87 with Δ 0.05 (under the
untrained team). The 1.6 m proposal 0.08 (`LS_EXECUTION_WORKFLOW.md:239`) is nearly the whole 93-game span. So run 0's
own PASS/FAIL carries most of the Strike evidence, and **`margin_pooled` (the Guard read) is the decision that
matters**. The two keys need not be equal; `margin_cell` also sets the Guard per-cell INFO flags.

| Option | `margin_pooled` / `margin_cell` | What "no drop" lets through | Risk |
|---|---|---|---|
| A, tight | 0.02 / 0.02 | a route 3 Guard team up to 2 games in 100 worse over all Strike scripts; Strike run 0 up to 2 in 100 | about 3 sampling SEs of the two-pair mean difference, with no seed spread measured: more INCONCLUSIVE, so a third pair (about 1.1–1.6 GPU-h and a reader change) |
| **B (recommended)** | **0.03 / 0.02** | Guard up to 3 in 100 worse, BELOW past 6 in 100; Strike as A | Guard: room for an unmeasured seed spread of 1–2 points (the proxies above); Strike: BELOW still reachable near the mark |
| C, loose | 0.04 / 0.03 | Guard up to 4 in 100, BELOW past 8; Strike up to 3 in 100 | a 4-point Guard loss passes as "no drop"; the Strike read cannot say BELOW unless route 3's run 0 fails |

Recommendation: **B**. The copy costs under 0.1 % (T102), so a real Guard drop of 3 in 100 would be a training effect
worth knowing, and B keeps both words reachable on both sides. Option D, if the owner prefers measured spread: set the
margins after route 2's two seeds have run (jobs 1, 6, 8, 10), blind to route 3; it costs calendar time, moves the
route 3 timing check (job 4) after about 1 GPU-h of route 2 runs, and gives one spread from two seeds. The margins are
written into `heads_gates_1p15.toml` and hashed before LS1.4-P (`heads_gates.toml:25-27`).

## 7. Stop rules, reads, records

- **Gated (exit 6, terminal, never retried):** every control of every pilot, run 0, run and ceiling; the oracle checks.
- **Run 0 (PASS/FAIL against its mark, final checkpoint, `ste_exploit_l012.py:1184-1199`):** route 2 0.916, route 3 the
  net ceiling's mark; read as a plumbing check (R58). FAIL never overridden; that seed's Strike run on that arm is not
  launched (`ste/exploit.py:1040-1042`); the Strike read still uses the run 0 reads (`ste_l6_read.py:198-206`).
- **INFO (R23 kind, `heads_gates.toml:34`):** pilots, runs of record, LS1.4-X, the read's word. The pilot check
  (section 3) and the timing rule (section 5) stop launches; the owner decides what follows.
- **Ceilings:** `MARK_SET` or not (section 2). **Option B screen:** INFO, for P2.
- **Records:** one record `records/<date>_ste_ls14_heads_1p15_record.md`; one ledger row per job folder (next T numbers
  from T105); status, `LOG.md`, HANDOFF §0. Reviews: the file and code merge, one QC reviewer; pilot and ceiling notes,
  one reviewer; **the LS1.4 read, two independent reviewers** (a numbers/source check against the run files and a
  completeness check, given the sources, not the conclusion; Sonnet 5.5); advisor before hashing the files and before
  LS1.4 is reported done.

## 8. What is now wrong at 1.15 m in the older pages

- `LS_EXECUTION_WORKFLOW.md:211-223`: route 2 seed 1 taken as done (L3.3, L3.5, L5.2) and only route 2 seed 2 run; "One
  run 0 serves both Strike seeds" (`:213`, replaced by R46); run 0 against the parked (centre) Guard with 0.554 (R58:
  parked_ring, 0.916); 0.4 GPU-h asks (R46: 0.6) and "4.0" in total (R57: 5.5); the expectations 644/466, 176, 813/808
  (`:229-232`) are 1.6 m numbers; margins 0.04/0.08 (`:239`; section 6).
- `heads_gates.toml:33`, `skills_seed2_gates.toml:21`: "cap 4.0 GPU-h, owner R43" (now 5.5); both 1.6 m throughout
  (game `base`, T44, g* `guard_mark_edge`; `heads_gates.toml:63` `reference_variant = "base"`).
- `STATUS_LATEST.md:30, 46, 61`, R58's text (`DISCUSSION:773`): "`[run0]` edit of `skills_gates_1p15.toml`" (section 1).
- `ste_ls1_read.py:12-17, 72-77`: 1.6 m files, route 2's L3.3 pilot. `ste_ls1_unseen.py:72`: route 1 = the 1.6 m
  velocity pair; no 1.15 m route 1 team, so LS1.4-H is dropped at 1.15 m (PROPOSED, INFO only) or needs a design.
- `LS1_TASK_PLAN.md:1302-1303`: ceiling cost "8 to 11 min" (scripts, 1.6 m); `LS1_1P15_SWITCH.md:74` "near 5.3" (then
  4.96–5.16, `LS1R_BUILD_1P15_PLAN.md:245`): this plan expects less, used hours being a union.

## 9. Owner decisions and announcements

1. **R38 margins**: A, B (recommended: pooled 0.03, cell 0.02), C or D (section 6). The route 3 timing check (job 4)
   waits on this answer (section 5).
2. **Filter option B screen**: (a) now on the CPU, LS1.4 keeps the even split (recommended), or (b) defer to LS2 (section 4).
3. Announced, lead's calls: R58 carried in three new files, `skills_gates_1p15.toml` untouched; job 0b re-measures 0.916;
   LS1.4-H dropped at 1.15 m; route 3 asks about 0.8 from job 4; the 3-D hook kept on.
4. Comes back only if triggered: R2-P picks another recipe or budget; the network's mark is not set; P > 5.5; an
   INCONCLUSIVE word (third pair).
