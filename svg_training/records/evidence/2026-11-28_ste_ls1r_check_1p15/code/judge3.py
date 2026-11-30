"""Section 2 of LS1R_BUILD_1P15_PLAN.md judged (scratch, not of record), in the style of step E's judge.py. Reads this
check's results/ (replay3.py), s1/ (fit2.py), the R52 gate file (sha pinned) and step B's table (hold rates).

Marks, as written in section 2 before any run (not moved here):
  per assembly: LS1_REDESIGN 4.4 with R52's limits (scripts/ste_ls1_equivalence.py limit_failures): FAIL if a gate
  limit is missed; else PASS if the median changed games over gated cells <= 9 and at most 5 gated cells over 20; else
  MARGINAL. Team result: the worse of the two fit seeds (150003 -> s1, 151003 -> s2); Guard S1 (all R2), Strike S2 (R3 on
  sacrifice and converge).
  controls: the script-oracle arm 0 changed games; the C4 analogue and the permuted-code analogue each >= 15 of the 30
  fixed cells missed (the permuted analogue at both seeds); either failing voids the read (team VOID).
On a FAIL the trigger set is reported by 4.4's rule (stage2.trigger_set, with the gate file's flips_max_games and
cell_margin in place of the 1.6 m pilots' hard-coded 30 and 0.045), with each triggered skill's eligibility screen
(fit2's screen_rmse, the 4.3 screen r7; step two's size rule reads it above 0.10).

usage (from svg_training/, PYTHONPATH=source:<p4>):  judge3.py [<out.json> <out.md>]   (default: <run>/results/)
Step one of the FAIL row: P4_SET=5 judge3.py results/judged_step1.json results/judged_step1.md reads the step-one
replays (G5_s1, G5_s2, S5_s1, S5_s2) and permuted analogues (permG5_*, permS5_*); the script-oracle arm and the C4
analogue are the first read's (unchanged assemblies of no network / an unfitted one). Same rule, same marks. P4_SET
unset: the first read, as before."""
import hashlib
import json
import os
import sys
import tomllib
from pathlib import Path

import numpy as np

sys.path.insert(0, "scripts")
import ste_ls1_equivalence as eq  # noqa: E402

RUN = Path(os.environ.get("P4_RUN", "runs/2026-11-28_ste_ls1r_check_1p15"))
TINY = os.environ.get("P4_JUDGE_TINY") == "1"          # plumbing test only: accepts --batches files and short fits
RES = RUN / "results"
GATES = Path("configs/ste_ls1/distil_gates_1p15.toml")
GATES_SHA = "d5fdd0135e757f0fb0b462cc5291de476fb961745133508e360448ae5f91cfae"   # R52 filled
B_TABLE = Path("records/evidence/2026-11-27_ste_ls1_1p15_switch/b/b_table.json")
SEEDS = {"s1": 150003, "s2": 151003}
PREFIX = {"guard": "G", "strike": "S"}
DECIDES = {"guard": "S1 (all R2)", "strike": "S2 (R3 on sacrifice and converge)"}
RANK = {"PASS": 0, "MARGINAL": 1, "FAIL": 2}
PLAYERS = {"guard": ["guard_parked_centre", "guard_parked_ring", "guard_mark_edge", "guard_mirror", "guard_field"],
           "strike": ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]}
NEED = 15
SET = os.environ.get("P4_SET", "")                     # "" the first read; "5" step one (new replays, same rule)

out_json = Path(sys.argv[1]) if len(sys.argv) > 1 else RES / "judged.json"
out_md = Path(sys.argv[2]) if len(sys.argv) > 2 else RES / "judged.md"
if SET:
    assert out_json.name not in ("judged.json",) and out_md.name not in ("judged.md",), "never overwrite the first read"
assert hashlib.sha256(GATES.read_bytes()).hexdigest() == GATES_SHA, "gate file is not R52's"
limits = tomllib.loads(GATES.read_text())["limits"]


def load(name):
    d = json.loads((RES / f"{name}.json").read_text())
    if d.get("max_batches") is not None and not TINY:
        raise SystemExit(f"{name}: a tiny-test file (max_batches {d['max_batches']}), not a full replay")
    assert d.get("gates_sha256") == GATES_SHA and abs(d["tag_m"] - 1.15) < 1e-9 and d["n"] == 1000, name
    return d


def classify(gated, pooled, errors):
    fails = eq.limit_failures(gated, pooled, errors, limits)
    flips = [r["flips"] for r in gated]
    median, over20 = float(np.median(flips)), sum(f > 20 for f in flips)
    return ("FAIL" if fails else ("PASS" if median <= 9 and over20 <= 5 else "MARGINAL")), fails, median, over20


def trigger_set(side, gated, fails):
    """4.4's trigger set (stage2.trigger_set, no screen stop), with R52's flips_max_games and cell_margin."""
    players, m = PLAYERS[side], limits["cell_margin"]
    off = [r for r in gated if r["flips"] > limits["flips_max_games"] or not (-m <= r["ci"][0] and r["ci"][1] <= m)]
    out = set()
    if off:
        cnt = {s: sum(s in r["codes"] for r in off) for s in players}
        half = {s for s, c in cnt.items() if c >= len(off) / 2}
        out |= half or {s for s, c in cnt.items() if c == max(cnt.values())}
    for f in fails:
        if f.startswith(("cmd_rmse_max", "cmd_unused_max_abs", "cmd_zero_skill_max_abs")):
            out |= {s for s in players if f" {s} " in f + " " or f": {s}" in f}
        if f.startswith("pooled_margin"):
            contrib = {s: sum(r["diff"] * r["codes"].count(s) / 3 for r in gated) / max(len(gated), 1) for s in players}
            sign = np.sign(sum(r["diff"] for r in gated))
            cand = {s: v for s, v in contrib.items() if np.sign(v) == sign}
            if cand:
                top = max(abs(v) for v in cand.values())
                out |= {s for s, v in cand.items() if abs(v) == top}
    return sorted(out)


btab = json.loads(B_TABLE.read_text())
report = {"gates": str(GATES), "gates_sha256": GATES_SHA, "limits": limits, "marks": {
    "headroom": "median <= 9 and <= 5 gated cells over 20", "team": "worse of two seeds",
    "oracle": "0 changed games", "c4_min_miss": NEED, "permuted_min_miss": NEED}, "controls": {}, "assemblies": {},
    "teams": {}, "fits": {}}
for side in ("guard", "strike"):
    o = load(f"oracle_{side}")
    c4 = load(f"c4_{side}")
    perm = {t: load(f"perm{PREFIX[side]}{SET}_{t}") for t in SEEDS}
    ctl = {"oracle_cells": o["cells"], "oracle_changed_games": o["changed_games"],
           "oracle_pass": bool(o["oracle_pass"] and o["changed_games"] == 0),
           "c4_fixed_cells": c4["fixed_cells"], "c4_miss": c4["miss"],
           "c4_pass": c4["miss"] >= NEED and c4["fixed_cells"] == 30}
    for t, p in perm.items():
        ctl[f"permuted_{t}_fixed_cells"], ctl[f"permuted_{t}_miss"] = p["fixed_cells"], p["miss"]
        ctl[f"permuted_{t}_pass"] = p["miss"] >= NEED and p["fixed_cells"] == 30
    ctl["all_pass"] = ctl["oracle_pass"] and ctl["c4_pass"] and all(ctl[f"permuted_{t}_pass"] for t in SEEDS)
    report["controls"][side] = ctl
    hold = {("+".join(r["codes"]), r["opponent"]): r["wins_1p15"] for r in btab[side]}
    verdicts = []
    for t, seed in SEEDS.items():
        name = f"{PREFIX[side]}{SET}_{t}"
        S = load(name)
        gated = [r for r in S["rows"] if r["kind"] != "info"]
        info = [r for r in S["rows"] if r["kind"] == "info"]
        verdict, fails, median, over20 = classify(gated, S["pooled"], S["errors"])
        verdicts.append(verdict)
        fits = {sk: json.loads((RUN / "s1" / f"{tag}.json").read_text()) for sk, tag in S["assembly"].items()}
        for sk, f in fits.items():
            report["fits"][f["tag"]] = {"side": side, "skill": sk, "rung": f["rung"], "seed": f["seed"],
                                        "steps": f["steps"], "screen_rmse": f["screen_rmse"], "eligible": f["eligible"],
                                        "fit_seconds": f["fit_seconds"]}
            size_ok = (f["steps"] == 40000 and f["hidden"] == "128,128,128") or (
                SET == "6" and f["tag"].startswith("P6") and f["steps"] == 80000 and f["hidden"] == "256,256,256"
                and f.get("rounds") == [0, 3, 4])                      # the B test's fits (R61), as fixed in the plan
            assert TINY or size_ok and f["seed"] == seed and f["n_train_per_round"] == 1_000_000, f["tag"]
            report["fits"][f["tag"]].update({"hidden": f["hidden"], "device": f.get("device", "cpu")})
        lop = [r for r in gated if (h := hold.get(("+".join(r["codes"]), r["opponent"]))) is not None and (h < 100 or h > 900)]
        trig = trigger_set(side, gated, fails) if verdict == "FAIL" else []
        report["assemblies"][name] = {
            "side": side, "seed": seed, "verdict": verdict, "gated": len(gated), "max_flips": max(r["flips"] for r in gated),
            "median": median, "over20": over20, "over31": sum(r["flips"] > 31 for r in gated),
            "pooled_ci": (S["pooled"] or {}).get("ci"), "n_fail": len(fails),
            "fail_keys": sorted({f.split(":")[0] for f in fails}), "failures": fails[:40],
            "rmse": {s: e.get("rmse") for s, e in S["errors"]["skills"].items()},
            "rungs": {sk: f["rung"] for sk, f in fits.items()}, "tags": S["assembly"],
            "lopsided_cells": len(lop), "lopsided_median": float(np.median([r["flips"] for r in lop])) if lop else None,
            "info_cells": len(info), "info_max": max((r["flips"] for r in info), default=None),
            "trigger_set": trig, "trigger_screen": {s: fits[s]["screen_rmse"] for s in trig if s in fits},
            "worst_cells": sorted(({"cell": "+".join(r["codes"]) + "@" + r["opponent"], "flips": r["flips"],
                                    "ci": r["ci"]} for r in gated), key=lambda c: -c["flips"])[:10]}
    worst = max(verdicts, key=RANK.get)
    report["teams"][side] = {"deciding": DECIDES[side], "seeds": [f"{PREFIX[side]}{SET}_{t}" for t in SEEDS],
                             "worse_of_seeds": worst, "controls_ok": ctl["all_pass"],
                             "result": worst if ctl["all_pass"] else "VOID"}

md = ["# Section 2 check at 1.15 m, judged (LS1R_BUILD_1P15_PLAN.md; scratch, not of record)"
      + ((f" — B test, 3x256 for guard_mirror, guard_mark_edge, strike_converge (owner R61; replay set {SET}; the oracle and C4 analogue reused from the first read)" if SET == "6" else f" — step one, data (replay set {SET}; the oracle and C4 analogue reused from the first read)") if SET else "")
      + "\n",
      "Training simulator, tier 1 (fast engine; Starling layer), CPU. Observed in the training simulator; not a flight "
      "result.\n",
      f"**Rule** (section 2, written before the run): gate file `{GATES}` (`{GATES_SHA[:8]}…`, R52): flips_max_games "
      f"{limits['flips_max_games']}, cell margin {limits['cell_margin']}, pooled {limits['pooled_margin']}, command error "
      f"{limits['cmd_rmse_max']} / {limits['cmd_unused_max_abs']} / {limits['cmd_zero_skill_max_abs']}; headroom median ≤ 9 "
      "and ≤ 5 gated cells over 20; worse of two seeds; controls: script-oracle arm 0 changed games, the C4 analogue and "
      f"the permuted-code analogue each ≥ {NEED} of 30 fixed cells missed (either failing voids the read).\n",
      "## Controls\n", "| Team | Script-oracle (changed games) | C4 analogue (missed of 30) | Permuted s1 | Permuted s2 | "
      "Controls |\n|---|---|---|---|---|---|"]
for side, c in report["controls"].items():
    md.append(f"| {side} | {c['oracle_changed_games']} in {c['oracle_cells']} cells: {'PASS' if c['oracle_pass'] else 'FAIL'}"
              f" | {c['c4_miss']} of {c['c4_fixed_cells']}: {'PASS' if c['c4_pass'] else 'FAIL'} | "
              + " | ".join(f"{c[f'permuted_{t}_miss']} of {c[f'permuted_{t}_fixed_cells']}: "
                           f"{'PASS' if c[f'permuted_{t}_pass'] else 'FAIL'}" for t in SEEDS)
              + f" | {'PASS' if c['all_pass'] else 'FAIL: read void'} |")
md += ["\n## Assemblies\n", "| Assembly | Seed | Result | Gated | Over 31 | Max | Median | Over 20 | Pooled CI | Misses | "
       "Failed keys | Lopsided cells (median) | Trigger set |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for name, a in report["assemblies"].items():
    ci = a["pooled_ci"]
    md.append(f"| {name} | {a['seed']} | **{a['verdict']}** | {a['gated']} | {a['over31']} | {a['max_flips']} | "
              f"{a['median']:g} | {a['over20']} | {'—' if ci is None else f'[{ci[0]:+.4f}, {ci[1]:+.4f}]'} | {a['n_fail']} | "
              f"{', '.join(a['fail_keys']) or '—'} | {a['lopsided_cells']} ({a['lopsided_median']}) | "
              f"{', '.join(a['trigger_set']) or '—'} |")
md += ["\n## Command error per skill (largest active-channel RMSE; limit 0.05) and the fit screen\n",
       "| Assembly | Skill | Rung | Fit | RMSE in play | Screen r7 (held-out rows) |\n|---|---|---|---|---|---|"]
for name, a in report["assemblies"].items():
    for sk, tag in a["tags"].items():
        r = a["rmse"].get(sk)
        md.append(f"| {name} | {sk} | {a['rungs'][sk]} | `{tag}` | {'—' if not r else f'{max(r):.3f}'} | "
                  f"{report['fits'][tag]['screen_rmse']:.4f} |")
md.append("\n## Team results\n")
for side, t in report["teams"].items():
    md.append(f"- **{side}**: {t['result']} (assembly {t['deciding']}, worse of {', '.join(t['seeds'])}: "
              f"{t['worse_of_seeds']}; controls {'PASS' if t['controls_ok'] else 'FAIL, read void'})")
md.append("\n## Worst cells and failures\n")
for name, a in report["assemblies"].items():
    md.append(f"**{name}**: " + "; ".join(f"{c['cell']} {c['flips']}" for c in a["worst_cells"]))
    md += [f"- {f}" for f in a["failures"]]
    md.append("")
out_json.write_text(json.dumps(report, indent=1, default=float))
out_md.write_text("\n".join(md) + "\n")
for name, a in report["assemblies"].items():
    print(f"{name:6s} {a['verdict']:8s} max {a['max_flips']:3d} median {a['median']:4g} over20 {a['over20']:2d} "
          f"over31 {a['over31']} keys {a['fail_keys']} trigger {a['trigger_set']}")
print(json.dumps(report["controls"]))
print(json.dumps(report["teams"]))
