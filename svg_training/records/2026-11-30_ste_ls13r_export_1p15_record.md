Simulator: none (CPU export and reload of two skill networks trained in the training simulator, tier 1). Observed in the training simulator; not a flight result.

# 2026-11-30 LS1.3 at the 1.15 m tag: export and reload of the LS1-R skill networks (record)

**Reviewed** (one reviewer, 30 Nov: every number, sha, commit and time checked against the run folders; the ratio range corrected to 0.85 to 1.16). Written by the lead (Opus 5.5) from the run folders (`runs/2026-11-30_ste_ls13r_*`, 5090
only) and the job ledger. Task LS1.3 (`configs/ste_learning.toml`, cap 0.0 GPU-h, CPU): `scripts/ste_l6_export.py
--skill-net` on the two networks of record of T101 (DISTILLED in T102): Guard `363088883b088fd1…`
(`2026-11-30_ste_ls11r_distil_1p15_guard_b/skill_net_guard.pt`), Strike `959fb42ff0f077e1…`
(`2026-11-30_ste_ls11r_distil_1p15_strike/skill_net_strike.pt`). Pipeline check, not for flight.

## First export: ledger T103 (FAIL)

Commit `70f0e3f5`, launched 20:47:55 through `ste_job.py` (task LS1.3, `--gpu-h 0`, `CUDA_VISIBLE_DEVICES=""`), 8
golden games, both teams side by side, 2.4 to 2.5 s each.

| Team | Run folder | Exit | `ctl_net_equals_export` | `ctl_reload_fresh_process` |
|---|---|---|---|---|
| Guard | `2026-11-30_ste_ls13r_export_1p15_guard` | 0 | PASS (0.0, 8 games × 3 drones × 5 codes) | PASS (120 rows, onnxruntime and onnx.reference, max 1.25e-06) |
| Strike | `2026-11-30_ste_ls13r_export_1p15_strike` | 6 | PASS (0.0, 8 × 3 × 6) | **FAIL**: "onnxruntime differs by up to 4.77e-06 (tolerance 1e-06 + 1e-06 * max \|golden row\|, commands up to 1)" |

ONNX files: Guard `9797d55b…`, Strike `1b3e359d…`. The tolerance was `export.GOLDEN_ATOL` + `GOLDEN_RTOL` × max |row|
(1e-6 + 1e-6, PROPOSED in the L6 build), shared by every export type. Both folders are kept, not reused.

### Diagnosis (one hypothesis, confirmed)

Hypothesis: the difference is float32 rounding, not a wrong graph. Test: every path against a float64 copy of the same
network on the same 144 Strike rows (`float64_diagnosis.py`, output in the evidence folder). The float64 copy computes
its skill features in float32 (`SkillFeatures` casts its input; QC finding), so it is float64 from the normaliser on;
rounding inside the features is common to every path and not in these numbers:

| Path | Guard: max from float64 | Strike: max from float64 |
|---|---|---|
| torch float32 (`all_codes`, the golden rows) | 1.01e-06 | 7.50e-06 |
| torch float32 (`forward`, the traced path) | 1.01e-06 | 7.50e-06 |
| onnxruntime | 9.48e-07 | 8.67e-06 |
| onnx.reference | 1.17e-06 | 6.36e-06 |
| onnxruntime against the golden rows | 7.82e-07 | 4.77e-06 |
| onnx.reference against the golden rows | 1.25e-06 | 6.56e-06 |

- The exported graph computes the network: the two ONNX runtimes are as far from the exact answer as torch's own
  float32 (ratio 0.85 to 1.16). The 2e-06 limit is below float32's accuracy for the Strike network.
- The large errors sit in `strike_flank` (code 1) and `strike_sacrifice` (code 4), both 3x128, not in the 3x256
  `strike_converge`. Likely cause (not tested by a control): an extra feature (index 23 after the 71 raw inputs) with
  mean -10 and spread at the normaliser's floor 0.01, so its normalised value magnifies float32 rounding about 1,000
  times (`normaliser_conditioning.py`); the same feature exists for every code, only some codes use it strongly.
- Effect on play: none expected (commands in [-1, 1]; 8.7e-06 at most). Head training (LS1.4) reads the torch file
  (`configs/ste_ls1/heads_gates.toml` `[skill_net]`), not the ONNX graph.

### Decision (owner, 30 Nov 2026, option 1 of three)

Keep this FAIL; set the skill network's reload tolerance from the measurement before a new export in new folders;
add a control that the ONNX graph is no farther from the exact answer than torch is. The lead set the values (announced
in chat before the change): skill-network golden tolerance 2e-05 + 1e-06 × max |row| (three times the worst measured
6.56e-06; the owner was first told 1e-05, raised for margin because LS1.4's team export uses other golden games);
the new control passes when each runtime's distance from a float64 copy is at most 2 × torch float32's distance plus
1e-06 (measured ratios 0.85 to 1.16). Options not taken: re-conditioning that feature (changes the network: LS1.1 and
LS1.2 again, about 1.1 GPU-h) and leaving Strike FAIL until the team export.

## Export of record: ledger T104 (PASS)

Code `88b6553a` (the skill network's tolerance and the new control, QC by one reviewer: sound, two minor findings fixed
in `db28ea91`; full suite on `88b6553a`: one stale budget test, fixed in the same commit) and the networks from the
bundle (`b7900cf6`: `ste_provisional/skill_nets/2026-11-30_ls1_{guard,strike}/`, sha256 equal to T101's). Launched
21:07:36 through `ste_job.py` (task LS1.3, `--gpu-h 0`, CPU), new folders, 8 golden games; both exit 0.

| Team | Run folder | `ctl_net_equals_export` | `ctl_reload_fresh_process` (2e-05 + 1e-06 × max \|row\|) | `ctl_onnx_as_close_as_torch` |
|---|---|---|---|---|
| Guard | `2026-11-30_ste_ls13r_export_1p15_guard_b` | PASS, 0.0 | PASS, 120 rows, max 1.25e-06 | PASS: torch 1.01e-06; onnxruntime 9.48e-07, onnx.reference 1.17e-06; limit 3.03e-06 |
| Strike | `2026-11-30_ste_ls13r_export_1p15_strike_b` | PASS, 0.0 | PASS, 144 rows, max 6.56e-06 | PASS: torch 7.50e-06; onnxruntime 8.67e-06, onnx.reference 6.36e-06; limit 1.60e-05 |

- The ONNX files are byte for byte those of T103 (Guard `9797d55b…`, Strike `1b3e359d…`): the graph did not change,
  only the tolerance it is read against and the control added.
- `interface.toml` of each folder names `net_file` in the bundle, its sha256, `golden_tolerance` (top level and
  `[skill_net]`) and `git_commit` `b7900cf6`.
- What it supports: each team's skill network is an ONNX graph that onnxruntime and onnx's reference runtime reload in a
  fresh process and that computes the network to float32 rounding. Not: a policy for flight (a skill network alone has
  no heads; the team export with heads is LS1.4-X), anything about tier 2. No videos (an export plays no game; the
  network's clips are LS1.1's, T101).
- 0 GPU-h.
