#!/usr/bin/env python
"""STE task L2.7 Blocking game team-size ratio test (INFO; owner ruling R68, 1 Dec 2026): read the run folder by the
spec (ste_learning/drafts/RATIO_TEST_SPEC.md) and the gate file's pre-registered [read] section.

    ste_ratio_read.py --run-dir runs/<date>_ste_ratio_test [--no-clips]

Reads (read only): the run folder's pinned gate-file copy ``gates.toml`` (its sha256 must equal ``gates.sha256``),
``results.json``, ``controls.json`` and the per-game arrays ``cells/<group>__bNN.npz`` with their cell lists
(``.json``). Nothing is played except the clips. Writes into the run folder:

- ``ratio_readings.md`` / ``.json``: the controls first; per team size every cell's hold (Wilson 95 %), the best Guard
  script by the maximin rule (``ste/ratio.best_guard``) with its hardest Strike script, and the word against R68's line
  ("defended" / "not defended" / "cannot tell", read on ``[read] defended_on``; the point-estimate word beside it); the
  RATIO TABLE (per number of Strike drones the smallest number of Guard drones that defends), also without the
  vertical Strike scripts (``z_up_info``: tier 1's vertical response is not fitted) and, when ``[read] late_info``
  lists Strike scripts (STE L2.8c, R70), a third reading without them; how the reaching Strike drones got
  through ("over", "under", "around", "clear": ``ste/ratio.classify_passes``); how often the safety filter was busy
  (ticks it corrected a drone, did not converge, used its emergency action); the INFO comparison of the 3v3 parked
  cells with T70's tag-off cells (only with ``[read] t70_reference``); a whole-table caveat when a height script is
  played (a Guard script ending in "_z" or a ``z_up_info`` Strike script); the label "noiseless (R70): INFO only" in
  the title when the gate file says ``[run] position_noise = "noiseless"``;
- ``figures/ratio_heatmap.png``: the best Guard script's hold by Guard drones (columns) x Strike drones (rows), with
  and without the vertical Strike scripts (and without the late scripts, a third panel, when the list is given);
- ``videos/ratio_<size>_<guard>_v_<strike>_<reach|hold>.gif`` (unless ``--no-clips``): per size the best Guard script
  against its hardest Strike script, 2-D with the height panel (``viz/replay.py``, CPU), on the clip seed's own starts
  (never the scoring starts): the first reach and the first hold among ``clip_games`` games, each if one exists.

When a control is not PASS, or the run stopped before every cell was played, no word and no ratio is written (the
numbers are not read). Exit 0 written; 2 refused (a missing or changed file). Training simulator, tier 1: results are
"observed in the training simulator"; nothing here is a flight result."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))

import numpy as np  # noqa: E402

from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN  # noqa: E402
from svg_training.ste import exploit, noise_rule, ratio, sweep  # noqa: E402

SPEC = "ste_learning/drafts/RATIO_TEST_SPEC.md"
SIMULATOR = ("training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, "
             "fitted PX4 response, exploratory); the blocking game (tag off)")
NOT_READ = "not read: a control is not PASS or the run stopped before every cell was played"
PARKED = ("guard_parked_centre", "guard_parked_ring")     # the cells T70 played with the tag off
DPI = 120
Z_SUFFIX = "_z"                                            # a height-matching Guard script (STE L2.8b)
CAVEAT_HEAD = "**Caveat (whole table):**"
CAVEAT = "height results rest on tier 1's unfitted vertical response"
ALL, WITHOUT_LATE, WITHOUT_Z = "all", "without_late", "without_z_up"


def refuse(text: str) -> int:
    print(f"refused: {text}", file=sys.stderr, flush=True)
    return 2


# ================================================================================================ loading
def load_run(run_dir: Path) -> dict:
    """The pinned gate file, the [read] section, results, controls and every sweep group's per-game arrays."""
    copy = run_dir / "gates.toml"
    pinned = (run_dir / "gates.sha256").read_text().strip()
    if hashlib.sha256(copy.read_bytes()).hexdigest() != pinned:
        raise ValueError(f"{copy} does not have the pinned sha256 {pinned}")
    gates = sweep.load_gates(copy)
    read = ratio.load_read(gates.read)
    late = read.get(ratio.LATE_INFO)
    if late is not None and not set(late) <= set(gates.players["strikes"]):
        raise ValueError(f"[read] {ratio.LATE_INFO}: {sorted(set(late) - set(gates.players['strikes']))} are not Strike "
                         f"scripts of the gate file ([players] strikes)")
    results = json.loads((run_dir / "results.json").read_text())
    controls = json.loads((run_dir / "controls.json").read_text())
    groups = {}
    for p in sweep.build_plan(gates):
        if p.spec.role != sweep.ROLE_SWEEP:
            continue
        cells, per = [], []
        for i in range(len(p.batches)):
            stem = run_dir / "cells" / p.batch_id(i).replace("/", "__")
            if not stem.with_suffix(".json").is_file():
                break
            cells += [tuple(c) for c in json.loads(stem.with_suffix(".json").read_text())["cells"]]
            per.append(dict(np.load(stem.with_suffix(".npz"))))
        pg = {k: np.concatenate([x[k] for x in per]) for k in per[0]} if per else {}
        groups[p.spec.name] = {"size": p.spec.size, "cells": cells, "planned": list(p.cells), "pg": pg,
                               "complete": len(cells) == len(p.cells)}
    return {"gates": gates, "read": read, "results": results, "controls": controls, "groups": groups}


def cell_pg(group: dict, cell: tuple, n: int) -> dict:
    return exploit.slice_cell(group["pg"], group["cells"].index(cell), n)


# ================================================================================================ the reading
def readings(gates: sweep.Gates, read: dict) -> list[tuple[str, str]]:
    """The readings in page order, (key, title): every Strike script; without ``[read] late_info`` (only when given,
    STE L2.8c); without ``z_up_info``."""
    late = read.get(ratio.LATE_INFO)
    return ([(ALL, "every Strike script")]
            + ([(WITHOUT_LATE, f"without {', '.join(late)} (late scripts)")] if late else [])
            + [(WITHOUT_Z, f"without {', '.join(gates.players['z_up_info'])} ({gates.players['z_up_label']})")])


def caveat(guards: list[str], strikes: list[str], z_up_info: list[str]) -> str | None:
    """The whole-table caveat when a height script is played: a Guard script ending in "_z" (``guards``: the Guard
    scripts played) or a ``z_up_info`` Strike script among ``strikes`` (the Strike scripts played); else None."""
    names = [g for g in guards if g.endswith(Z_SUFFIX)] + [s for s in strikes if s in z_up_info]
    if not names:
        return None
    return (f"{CAVEAT_HEAD} {CAVEAT} ({', '.join(dict.fromkeys(names))} played; not fitted to flight logs, so every "
            f"height result here is exploratory); observed in the training simulator.")


def size_reading(gates: sweep.Gates, read: dict, group: dict, keepout_m: float) -> dict:
    """One team size: every cell's hold, the best Guard script (all Strike scripts; without late_info when given; and
    without z_up_info) with its word, the pass labels and the filter counts pooled over the size's cells, over the best
    Guard script's cells and over its hardest cell."""
    n = int(gates.run["games_per_cell"])
    guards, strikes = list(gates.players["guards"]), list(dict.fromkeys(s for _, s in group["cells"]))
    no_z = [s for s in strikes if s not in gates.players["z_up_info"]]
    late = read.get(ratio.LATE_INFO) or []
    among_by_key = {ALL: strikes, WITHOUT_LATE: [s for s in strikes if s not in late], WITHOUT_Z: no_z}
    holds = {c: ratio.cell_holds(cell_pg(group, c, n)["outcome"]) for c in group["cells"]}
    thresholds = {"keepout_m": keepout_m, "min_dz_m": float(read["min_dz_m"]),
                  "clear_margin_m": float(read["clear_margin_m"])}
    passes = {c: ratio.pass_counts(cell_pg(group, c, n), **thresholds) for c in group["cells"]}
    busy = {c: busy_counts(cell_pg(group, c, n)) for c in group["cells"]}
    out = {"size": group["size"], "strikes_played": strikes,
           "cells": [{"guard": g, "strike": s, **holds[(g, s)], "passes": passes[(g, s)], "busy": busy[(g, s)]}
                     for g, s in group["cells"]]}
    for key, among in ((k, among_by_key[k]) for k, _ in readings(gates, read)):
        b = ratio.best_guard(holds, guards, among)
        best = b["best"]
        words = ratio.verdict(best["k"], best["n"], float(read["defended_line"]))
        mine = [c for c in group["cells"] if c[0] == best["guard"] and c[1] in among]
        out[key] = {"best_guard": best["guard"], "hardest_strike": best["hardest_strike"], "hold": words,
                    "word": words[read["defended_on"]], "point_word": words[ratio.POINT],
                    "per_guard": [{k: p[k] for k in ("guard", "hardest_strike", "k", "n", "rate", "ci")}
                                  for p in b["per_guard"]],
                    "passes_best_guard": _sum([passes[c] for c in mine]),
                    "passes_hardest_cell": passes[(best["guard"], best["hardest_strike"])],
                    "busy_best_guard": _sum([busy[c] for c in mine])}
    out["passes_all_cells"] = _sum(list(passes.values()))
    out["busy_all_cells"] = _sum(list(busy.values()))
    return out


def busy_counts(pg: dict) -> dict:
    """Over the finished first games: game ticks, and per filter count (busy = corrected a drone; unconverged;
    emergency) the ticks and the games with at least one such tick. Empty when the arrays are absent."""
    fin = np.asarray(pg["outcome"]) != RUNNING
    out = {"games": int(fin.sum()), "game_ticks": int(np.asarray(pg["end_step"])[fin].sum())}
    for name, key in (("busy", sweep.FILTER_ACTIVE_KEY), ("unconverged", "filter_unconverged_ticks"),
                      ("emergency", "filter_emergency_ticks")):
        if key in pg:
            t = np.asarray(pg[key])[fin]
            out[f"{name}_ticks"], out[f"{name}_games"] = int(t.sum()), int((t > 0).sum())
    return out


def _sum(dicts: list[dict]) -> dict:
    keys = set().union(*dicts) if dicts else set()
    return {k: int(sum(d.get(k, 0) for d in dicts)) for k in sorted(keys)}


def t70_comparison(gates: sweep.Gates, read: dict, groups: dict) -> dict:
    """INFO (not a control): the size group ``t70_group``'s parked cells against T70's tag-off cells, by
    ``exploit.replay_ok`` with the run's device and [read]'s CUDA tolerances; only when that group played T44's starts
    (T70's): the CUDA draw at seed 110000 is T44's start set; a CPU draw is not."""
    if "t70_reference" not in read:                  # optional as a whole (STE L2.8c): a noisy game is not T70's
        return {"available": False, "detail": "no [read] t70_reference (not compared)"}
    path = ROOT / read["t70_reference"]
    if not path.is_file() or exploit.sha256_file(path) != read["t70_reference_sha256"]:
        return {"available": False, "detail": f"{read['t70_reference']} missing or not the pinned file"}
    ref = exploit.load_reference(path)
    group = groups.get(read["t70_group"])
    n = int(gates.run["games_per_cell"])
    if group is None or not group["complete"] or n > ref.games:
        return {"available": False, "detail": f"group {read['t70_group']} not played in full, or more games than T70's"}
    tol = {"replay_count_tol_cuda_games": read["t70_count_tol_cuda_games"],
           "replay_differ_tol_cuda_games": read["t70_differ_tol_cuda_games"]}
    rows = []
    for c in [c for c in group["cells"] if c[0] in PARKED]:
        mine = cell_pg(group, c, n)
        if exploit.starts_sha(mine["start_pos_m"]) != exploit.starts_sha(ref.starts_m[:n]):
            return {"available": False, "detail": "the run's starts at this size are not T44's (T70's): not comparable"}
        t70 = {f: v[:n] for f, v in ref.cell(read["t70_variant"], *c).items()}
        ok, text = exploit.replay_ok(mine, t70, gates.run["device"], tol, ticks_cap=int(gates.run["ticks_cap"]))
        rows.append({"guard": c[0], "strike": c[1], "agrees": bool(ok), "detail": text})
    return {"available": True, "device": gates.run["device"], "cells": rows,
            "agree": sum(r["agrees"] for r in rows), "of": len(rows)}


def read_run(run_dir: Path) -> dict:
    d = load_run(run_dir)
    gates, read, results = d["gates"], d["read"], d["results"]
    cfg = sweep.variant_cfg(gates, next(iter(g for g in gates.groups if g.role == sweep.ROLE_SWEEP)).game)
    keepout = min(cfg.rules.keepout_guard_m, cfg.rules.keepout_strike_m)
    controls_ok = all(v["status"] == "PASS" for v in d["controls"].values())
    complete = all(g["complete"] for g in d["groups"].values()) and not results.get("stopped")
    readable = controls_ok and complete
    sizes = {name: size_reading(gates, read, g, keepout) for name, g in d["groups"].items() if g["complete"]}
    by_size = {sweep.parse_size(s["size"]): s for s in sizes.values()}
    ns = sorted({n for n, _ in by_size})
    xs = sorted({x for _, x in by_size})
    tables = {}
    order = readings(gates, read)
    for key, _ in order:
        words = {k: s[key]["hold"] for k, s in by_size.items()}
        tables[key] = {rule: ratio.ratio_table(words, rule, ns, xs) for rule in ratio.DEFENDED_ON}
    return {"spec": SPEC, "simulator": SIMULATOR, "run_dir": run_dir.name, "gates_sha256": gates.sha256,
            "device": gates.run["device"], "games_per_cell": gates.run["games_per_cell"], "read": read,
            "keepout_m": keepout, "controls": d["controls"], "controls_all_pass": controls_ok,
            "complete": complete, "stopped": results.get("stopped"), "readable": readable,
            "z_up_info": list(gates.players["z_up_info"]), "z_up_label": gates.players["z_up_label"],
            "sizes": {by_size[k]["size"]: by_size[k] for k in sorted(by_size, key=lambda t: (t[1], t[0]))},
            "ratio": tables if readable else None, "t70": t70_comparison(gates, read, d["groups"]),
            # STE L2.8c (R70): the readings in page order, the late list, the whole-table caveat, the noise label
            "task": gates.run["task"], "readings": [list(r) for r in order], "late_info": read.get(ratio.LATE_INFO),
            "caveat": caveat(sorted({c[0] for g in d["groups"].values() for c in g["cells"]}),
                             sorted({c[1] for g in d["groups"].values() for c in g["cells"]}),
                             list(gates.players["z_up_info"])),
            "noise_label": sweep.noise_label(gates)}


# ================================================================================================ rendering
def _pct(r: dict) -> str:
    return f"{100 * r['rate']:.1f} % ({100 * r['ci'][0]:.1f}–{100 * r['ci'][1]:.1f})"


def _share(k: int, n: int) -> str:
    return "n/a" if not n else f"{k} ({100 * k / n:.1f} %)"


def _ratio_md(rows: list[dict], line: float) -> list[str]:
    out = ["| Strike drones | smallest number of Guard drones that defends | larger numbers not defended |", "|---|---|---|"]
    for r in rows:
        smallest = r["smallest_guards"] if r["smallest_guards"] is not None else "none up to the largest played"
        above = ", ".join(map(str, r["not_defended_above"])) or "—"
        out.append(f"| {r['strikes']} | {smallest} | {above} |")
    return out


def render(out: dict) -> str:
    read = out["read"]
    line = float(read["defended_line"])
    rule = read["defended_on"]
    noise = out.get("noise_label")
    lines = [f"# {out.get('task', 'L2.7')} Blocking game team-size ratio test (INFO){' [' + noise + ']' if noise else ''}: "
             f"readings", "",
             f"Simulator: {out['simulator']}. Observed in the training simulator; nothing here is a flight result. "
             f"Spec `{out['spec']}`; gate file sha256 `{out['gates_sha256']}`; device {out['device']}; "
             f"{out['games_per_cell']} games per cell.", "",
             "## Controls (read these first)", "", "| Control | Kind | Status | Detail |", "|---|---|---|---|"]
    for k, c in out["controls"].items():
        lines.append(f"| {k} | {c['control']} | **{c['status']}** | {c['detail']} |")
    lines.append("")
    if not out["readable"]:
        lines += [f"**{NOT_READ}.** The numbers below are not read (no word, no ratio).", ""]
    word_rule = ("the Wilson 95 % lower bound" if rule == ratio.WILSON_LOW else "the point estimate")
    lines += [f"**Defended** (R68): the best Guard script (maximin: its worst hold over the Strike scripts is the highest) "
              f"holds at least {100 * line:g} %, read on {word_rule}: \"defended\" when that bound is at least "
              f"{100 * line:g} %, \"not defended\" when the upper bound is below it, else \"cannot tell\". The point-"
              f"estimate word is shown beside it. One seed, one start set per size, scripted players only.", ""]
    if out.get("caveat"):
        lines += [out["caveat"], ""]
    if out["ratio"]:
        for key, title in out["readings"]:
            lines += [f"## Ratio table: {title}", "", f"On {word_rule}:", ""]
            lines += _ratio_md(out["ratio"][key][rule], line) + ["", "On the point estimate (INFO):", ""]
            lines += _ratio_md(out["ratio"][key][ratio.POINT], line) + [""]
    lines += ["## Best Guard script per team size", "",
              "| Size | best Guard script | hardest Strike script | its hold (95 %) | word | point word | without "
              "z_up_info: best, hardest, hold, word |" + (" without late scripts: best, hardest, hold, word |"
                                                          if out.get("late_info") else ""),
              "|---|---|---|---|---|---|---|" + ("---|" if out.get("late_info") else "")]
    for s in out["sizes"].values():
        a, b = s["all"], s["without_z_up"]
        w = (lambda x: x if out["readable"] else "—")
        c = s.get(WITHOUT_LATE)
        lines.append(f"| {s['size']} | {a['best_guard']} | {a['hardest_strike']} | {_pct(a['hold'])} | {w(a['word'])} | "
                     f"{w(a['point_word'])} | {b['best_guard']}, {b['hardest_strike']}, {_pct(b['hold'])}, "
                     f"{w(b['word'])} |" + (f" {c['best_guard']}, {c['hardest_strike']}, {_pct(c['hold'])}, "
                                            f"{w(c['word'])} |" if c else ""))
    lines += ["", "## How the Strike drones got through", "",
              f"Each Strike drone that reached, at its closest 3-D approach to any Guard drone in its game: **clear** = no "
              f"Guard drone within {out['keepout_m']:.2f} + {read['clear_margin_m']} m; **over** / **under** = in plan "
              f"view inside the filter distance ({out['keepout_m']:.2f} m) of that Guard drone and at least "
              f"{read['min_dz_m']} m above / below it; **around** = every other reach. Counts of reaching drones "
              f"(share of them).", "",
              "| Size | reaching drones, all cells | over | under | around | clear | best Guard's cells: over / under / "
              "around / clear of reaching |", "|---|---|---|---|---|---|---|"]
    for s in out["sizes"].values():
        p, q = s["passes_all_cells"], s["all"]["passes_best_guard"]
        n, m = p.get("reaching_drones", 0), q.get("reaching_drones", 0)
        lines.append(f"| {s['size']} | {n} | {_share(p.get('over', 0), n)} | {_share(p.get('under', 0), n)} | "
                     f"{_share(p.get('around', 0), n)} | {_share(p.get('clear', 0), n)} | {q.get('over', 0)} / "
                     f"{q.get('under', 0)} / {q.get('around', 0)} / {q.get('clear', 0)} of {m} |")
    lines += ["", "## How often the safety filter was busy", "",
              "Over the finished games of all cells of a size: ticks on which the filter corrected any drone (busy), did "
              "not converge within its sweeps, or used its push-apart emergency action; and the games with at least one "
              "such tick.", "",
              "| Size | games | busy ticks (share of game ticks) | games busy | unconverged ticks | games unconverged | "
              "emergency ticks | games with emergency |", "|---|---|---|---|---|---|---|---|"]
    for s in out["sizes"].values():
        b = s["busy_all_cells"]
        lines.append(f"| {s['size']} | {b.get('games', 0)} | {_share(b.get('busy_ticks', 0), b.get('game_ticks', 0))} | "
                     f"{b.get('busy_games', 0)} | {b.get('unconverged_ticks', 0)} | {b.get('unconverged_games', 0)} | "
                     f"{b.get('emergency_ticks', 0)} | {b.get('emergency_games', 0)} |")
    t = out["t70"]
    lines += ["", "## T70's tag-off cells (INFO, not a control)", ""]
    if t["available"]:
        lines += [f"{t['agree']} of {t['of']} parked cells agree with T70's tag-off cells (device {t['device']}; on "
                  f"CUDA within the [read] tolerances). The exact CPU replay is the control job's.", "",
                  "| Guard | Strike | agrees | detail |", "|---|---|---|---|"]
        lines += [f"| {r['guard']} | {r['strike']} | {r['agrees']} | {r['detail']} |" for r in t["cells"]]
    else:
        lines.append(f"Not compared: {t['detail']}.")
    lines += ["", "## Every cell", ""]
    for s in out["sizes"].values():
        lines += [f"### {s['size']}", "", "| Guard | Strike | hold (95 %) | reaching drones | over | under | around | "
                  "clear |", "|---|---|---|---|---|---|---|---|"]
        for c in s["cells"]:
            p = c["passes"]
            lines.append(f"| {c['guard']} | {c['strike']} | {_pct(c)} | {p.get('reaching_drones', 'n/a')} | "
                         f"{p.get('over', 'n/a')} | {p.get('under', 'n/a')} | {p.get('around', 'n/a')} | "
                         f"{p.get('clear', 'n/a')} |")
        lines.append("")
    if out.get("clips"):
        lines += ["## Clips (videos/)", ""] + [f"- {c}" for c in out["clips"]] + [""]
    if out.get("figures"):
        lines += ["## Figures", ""] + [f"- {f}" for f in out["figures"]] + [""]
    return "\n".join(lines)


def heatmap_panels(out: dict) -> list[tuple[str, str]]:
    """The heat map's panels, (reading key, title): every Strike script; without the late scripts (only when [read]
    late_info is given, STE L2.8c); without the z_up_info ones."""
    z = out["z_up_info"]
    no_z = "without high / low" if z == ["strike_high", "strike_low"] else f"without {', '.join(z)}"
    return ([(ALL, "every Strike script")] + ([(WITHOUT_LATE, "without the late scripts")] if out.get("late_info") else [])
            + [(WITHOUT_Z, no_z)])


def heatmap(out: dict, path: Path) -> Path:
    """Best Guard script's hold, Guard drones (columns) x Strike drones (rows), one panel per reading
    (:func:`heatmap_panels`); each square: the hold, the word and the best Guard script."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sizes = out["sizes"]
    ns = sorted({sweep.parse_size(s["size"])[0] for s in sizes.values()})
    xs = sorted({sweep.parse_size(s["size"])[1] for s in sizes.values()})
    panels = heatmap_panels(out)
    fig, axes = plt.subplots(1, len(panels), figsize=(6.5 * len(panels), 4.8), dpi=DPI, constrained_layout=True)
    for ax, (key, title) in zip(axes, panels):
        grid = np.full((len(xs), len(ns)), np.nan)
        for s in sizes.values():
            n, x = sweep.parse_size(s["size"])
            grid[xs.index(x), ns.index(n)] = s[key]["hold"]["rate"]
        im = ax.imshow(grid, cmap="Blues", vmin=0.0, vmax=1.0, origin="lower", aspect="auto")
        for s in sizes.values():
            n, x = sweep.parse_size(s["size"])
            r = s[key]
            word = r["word"] if out["readable"] else "not read"
            v = r["hold"]["rate"]
            ax.text(ns.index(n), xs.index(x), f"{100 * v:.0f} %\n{word}\n{r['best_guard'].removeprefix('guard_')}",
                    ha="center", va="center", fontsize=8, color="white" if v > 0.6 else "#1a1a1a")
        ax.set_xticks(range(len(ns)), [str(n) for n in ns])
        ax.set_yticks(range(len(xs)), [str(x) for x in xs])
        ax.set_xlabel("Guard drones")
        ax.set_ylabel("Strike drones")
        ax.set_title(f"Best Guard script's worst hold: {title}", fontsize=10)
    fig.colorbar(im, ax=axes, shrink=0.8, label=f"hold rate ({out['games_per_cell']:,} games a cell)")
    noise = f" [{out['noise_label']}]" if out.get("noise_label") else ""
    fig.suptitle(f"Blocking game (no tag), scripted players, tier 1{noise}: observed in the training simulator",
                 fontsize=10)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path


def make_clips(out: dict, gates: sweep.Gates, run_dir: Path) -> list[str]:
    """Per size: the best Guard script against its hardest Strike script, ``clip_games`` games on the CPU from the clip
    seed (their own starts), the first reach and the first hold rendered 2-D with the height panel."""
    from svg_training.viz.replay import record_games, render_replay
    read = out["read"]
    cfg = sweep.variant_cfg(gates, next(g for g in gates.groups if g.role == sweep.ROLE_SWEEP).game)
    done = []
    for s in out["sizes"].values():
        n, x = sweep.parse_size(s["size"])
        g, st = s["all"]["best_guard"], s["all"]["hardest_strike"]
        started = time.time()
        recs = record_games(cfg, n, x, g, st, int(read["clip_games"]), seed=int(read["clip_seed"]), band=0,
                            max_steps=int(read["clip_max_ticks"]))
        picks = {}
        for rec in recs:
            kind = "reach" if rec.outcome == STRIKE_WIN else "hold" if rec.outcome == GUARD_WIN else None
            if kind and kind not in picks:
                picks[kind] = rec
        if not picks:
            done.append(f"{s['size']} {g} v {st}: no clip game finished within {read['clip_max_ticks']} ticks")
            continue
        for kind, rec in picks.items():
            path = render_replay(rec, run_dir / "videos" / f"ratio_{s['size']}_{g}_v_{st}_{kind}.gif",
                                 speed=int(read["clip_speed"]), fps=int(read["clip_fps"]), dpi=int(read["clip_dpi"]),
                                 playback_label=f"{int(read['clip_speed']) * int(read['clip_fps']) * 0.05:g}x real time")
            done.append(f"videos/{path.name}: {s['size']} {g} v {st}, clip game {rec.game_index}, {kind} at "
                        f"{rec.end_time_s:.1f} s ({path.stat().st_size / 1e6:.2f} MB)")
        missing = {"reach", "hold"} - set(picks)
        if missing:
            done.append(f"{s['size']} {g} v {st}: no {' or '.join(sorted(missing))} among the {len(recs)} clip games "
                        f"({time.time() - started:.0f} s)")
    return done


def _jsonable(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, tuple):
        return list(v)
    raise TypeError(type(v).__name__)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--no-clips", action="store_true", help="skip the clips (tests)")
    a = ap.parse_args(argv)
    try:
        out = read_run(a.run_dir)
    except (OSError, ValueError, KeyError) as err:
        return refuse(f"{a.run_dir}: {err}")
    out["figures"] = [str(heatmap(out, a.run_dir / "figures" / "ratio_heatmap.png").relative_to(a.run_dir))]
    if not a.no_clips:
        out["clips"] = make_clips(out, sweep.load_gates(a.run_dir / "gates.toml"), a.run_dir)
    (a.run_dir / "ratio_readings.json").write_text(json.dumps(out, indent=1, default=_jsonable) + "\n")
    (a.run_dir / "ratio_readings.md").write_text(render(out) + "\n")
    print(f"wrote {a.run_dir / 'ratio_readings.md'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
