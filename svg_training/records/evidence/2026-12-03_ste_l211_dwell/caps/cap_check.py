"""Computed cap per L2.11 N run (spec "Cap per N run"): sum over batches of tick cap x filled table rate, x safety factor
1.1 + 600 s, rounded up to 0.1 h. Written for the record (3 Dec 2026), not an output of the jobs. Run from svg_training:
  env -u PYTHONPATH PYTHONPATH=source python <this file>
It reads configs/ste_l2/dwell_n{40,20,10}_gates.toml with the driver's own plan builder (scripts/ste_sweep_l011.project_grid
does the same sum for the pilot)."""
import math
import sys

sys.path[:0] = ["source", "scripts"]
import ste_sweep_l011 as m  # noqa: E402

sweep = m.sweep
for n in (40, 20, 10):
    g = sweep.load_gates(f"configs/ste_l2/dwell_n{n}_gates.toml")
    total = 0.0
    for p in sweep.build_plan(g):
        size = sweep.group_game(g, p.spec)[1]
        rate = g.projection["seconds_per_batch_tick"][size]
        s = len(p.batches) * p.spec.ticks_cap(g.run) * rate
        total += s
        if n == 40:
            print(f"  {p.spec.name}: {len(p.batches)} batch x {p.spec.ticks_cap(g.run)} ticks x {rate} s = {s:.2f} s")
    cap = (total * float(g.cut["safety_factor"]) + float(g.clips["reserve_s"])) / 3600
    print(f"N = {n}: sum {total:.2f} s; x {g.cut['safety_factor']} + {g.clips['reserve_s']} s = "
          f"{total * float(g.cut['safety_factor']) + float(g.clips['reserve_s']):.1f} s = {cap:.4f} GPU-h; rounded up to 0.1: "
          f"{math.ceil(cap * 10) / 10:.1f}")
