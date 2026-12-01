INTERNAL · scratch probes behind ste_learning/drafts/HEIGHT_GUARD_DESIGN.md (1 Dec 2026), kept so they can be re-run; not of record, no ledger row · start at [../HEIGHT_GUARD_DESIGN.md](../HEIGHT_GUARD_DESIGN.md)

# Height-guard probes (scratch, not of record)

CPU probes, 200 games a cell, on the blocking game file and T114's seeds: probe.py (height-matching Guard rules), probe2.py (late-switch Strike scripts; slow-vertical parameter variant zslow_params.toml / ratio_zslow.toml), probe3.py (fixed height layers). Outputs in probe*.txt. Paths inside the scripts are relative to svg_training/ or were written for the session's scratch folder; adjust before re-running.

**Probe 4 (added 1 Dec 2026 late, laptop):** the noisy numbers quoted in the T114 record's "Later finding" had no saved code
(probes 1–3 all ran the noiseless file). `probe4_noise.py` with `noise_estimate.toml` / `noise_true.toml` (the ratio file
plus tier 1's nominal `[estimate_error]`, commander reading the estimate or the true state) reproduces them: 2v1
guard_mirror v strike_straight 4/200 (estimate) and 1/200 (true); outputs `probe4_estimate.txt`, `probe4_true.txt`.
