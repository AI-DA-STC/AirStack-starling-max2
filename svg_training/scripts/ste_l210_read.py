#!/usr/bin/env python
"""STE task L2.10 Height scripts on tier 1 and tier 2 (INFO; owner ruling R70 point 4): the READER (CPU). Spec
``ste_learning/drafts/L2_10_SPEC.md`` ("Reading", "Videos"); settings ``configs/ste_l2/l210_tier2_gates.toml``
([reading], [controls] z_lift_*, [clips]); tests ``tests/test_ste_l210.py``.

    PYTHONPATH=source <python> scripts/ste_l210_read.py --tier1-run runs/<date>_ste_l210_tier1 \\
        --tier2-run 2v1=runs/<date>_ste_l210_t2_2v1 --tier2-run 3v2=runs/... --tier2-run 4v3=runs/... \\
        --out runs/<date>_ste_l210_read [--settings configs/ste_l2/l210_tier2_gates.toml] [--no-clips]

Refuses (exit 2, nothing written) unless the tier-1 run is complete with every control PASS (and the gate file the
settings pin), and each of the three tier-2 runs is complete (``results.json`` complete, every control PASS or INFO),
played these settings and this tier-1 run's starts; a smoke or --dry-cpu tier-2 run only with --test-size (tests: never
a result). Then, per size: z_lift on both tiers (tier 2 from the kept games; tier 1 from a 40-tick CPU capture of the
same four cells, the run's seed and games, so the run's starts; ``viz/replay3d.capture_batch``): a failed z_lift writes
no word for that size. Readings 1-5 with L2.6's words (imported from ``scripts/ste_tier12_l26.py``): per cell tier 1
(main file) v tier 2; per size; parent -> _z per tier and across tiers; the owner flag; the maximin per size and tier
with T114's "defended" rule (``ste/ratio.py``). The true-state arm beside them, INFO. Writes ``results.json``,
``results.md``, the 2-D clips (``clips/``, ``viz/replay.render_replay`` with the height panel) and the pick list for the
3-D job (``pick3d.json``). Observed in the training simulator; nothing here is a flight result."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

import ste_tier2_l210 as t2  # noqa: E402
from ste_tier12_l26 import (BEYOND_T13, INSIDE_T13, PREDICTS, cross_word, effect_word, group_word,  # noqa: E402,F401
                            predict_word)
from ste_tier2_score_l18 import _sha, paired  # noqa: E402
from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN  # noqa: E402
NOT_KEPT = "not among the kept games"
NO_WORD = "no word: z_lift failed on a tier (the height rule was not shown to reach it)"
HIGH, LOW = "strike_high", "strike_low"
OBSERVED = "observed in the training simulator"
ARMS = ("main", "true")


def say(text: str) -> None:
    print(f"[l210 read] {text}", flush=True)


def refuse(text: str) -> int:
    print(f"refused: {text}", file=sys.stderr, flush=True)
    return 2


# ================================================================================================ rules (pure)
def owner_flags(rows: list[dict], s: dict) -> list[dict]:
    """Reading 4 (FIXED by the plan): a _z Guard cell (``role`` "z") against an [reading] owner_flag_strikes script
    whose tier-2 hold minus tier-1 hold is at or below owner_flag_gap (-0.10, boundary included), on either arm.
    ``rows``: {"size", "strike", "arm", "role", "t1": (k, n), "t2": (k, n)}."""
    r = s["reading"]
    out = []
    for row in rows:
        (k1, n1), (k2, n2) = row["t1"], row["t2"]
        if row["role"] != "z" or row["strike"] not in r["owner_flag_strikes"] or not (n1 and n2):
            continue
        gap = k2 / n2 - k1 / n1
        if gap <= float(r["owner_flag_gap"]) + 1e-12:
            out.append({"size": row["size"], "strike": row["strike"], "arm": row["arm"], "gap": gap,
                        "t1": list(row["t1"]), "t2": list(row["t2"])})
    return out


def pick_clips(cells: list[dict], strikes: list[str]) -> dict:
    """The clip pick rule ([clips], fixed before the run). ``cells``: {"guard", "strike", "role" ("z" | "parent"),
    "t2_holds", "kept": [(game index, outcome)]}. Per role, cells in order of tier-2 holds (ties: ``strikes`` order);
    the first _z cell whose kept games hold both outcomes gives its lowest-index hold and reach; else the same over the
    parents; else the first cell with a finished kept game gives its outcome and any kept game of the other outcome
    (cells in the same order) the other; none: NOT_KEPT."""
    def order(role: str) -> list[dict]:
        return sorted((c for c in cells if c["role"] == role), key=lambda c: (c["t2_holds"], strikes.index(c["strike"])))

    def first(c: dict, outcome: int) -> dict | None:
        games = sorted(i for i, o in c["kept"] if o == outcome)
        return {"guard": c["guard"], "strike": c["strike"], "game": int(games[0])} if games else None

    ordered = order("z") + order("parent")
    for group in (order("z"), order("parent")):
        for c in group:
            hold, reach = first(c, GUARD_WIN), first(c, STRIKE_WIN)
            if hold and reach:
                return {"hold": hold, "reach": reach, "note": {"hold": None, "reach": None}, "rule": "one cell"}
    pick = {"hold": None, "reach": None}
    start = next((c for c in ordered if any(o in (GUARD_WIN, STRIKE_WIN) for _, o in c["kept"])), None)
    if start is not None:
        index, outcome = min((i, o) for i, o in start["kept"] if o in (GUARD_WIN, STRIKE_WIN))
        pick["hold" if outcome == GUARD_WIN else "reach"] = first(start, outcome)
        other = STRIKE_WIN if outcome == GUARD_WIN else GUARD_WIN
        pick["reach" if outcome == GUARD_WIN else "hold"] = next(
            (p for p in (first(c, other) for c in ordered) if p is not None), None)
    return {**pick, "note": {k: (NOT_KEPT if v is None else None) for k, v in pick.items()}, "rule": "any kept game"}


def z_lift_check(h: dict, c: dict) -> dict:
    """z_lift (gated, [controls]): the _z Guard v strike_high at least z_lift_high_min_m, v strike_low at most
    z_lift_low_max_m, both parents within z_lift_parent_m +- z_lift_parent_tol_m. ``h``: the medians ("z_high", "z_low",
    "parent_high", "parent_low"; None where no game was read)."""
    keys = ("z_high", "z_low", "parent_high", "parent_low")
    missing = [k for k in keys if h.get(k) is None]
    if missing:
        return {"status": "FAIL", "detail": f"no live Guard height read for {missing}", **{k: h.get(k) for k in keys}}
    tol = float(c["z_lift_parent_tol_m"]) + 1e-12
    checks = {"z_high": h["z_high"] >= float(c["z_lift_high_min_m"]),
              "z_low": h["z_low"] <= float(c["z_lift_low_max_m"]),
              "parent_high": abs(h["parent_high"] - float(c["z_lift_parent_m"])) <= tol,
              "parent_low": abs(h["parent_low"] - float(c["z_lift_parent_m"])) <= tol}
    ok = all(checks.values())
    return {"status": "PASS" if ok else "FAIL", **{k: h[k] for k in keys}, "checks": checks,
            "detail": (f"median live-Guard height at tick {c['z_lift_tick']}: _z v high {h['z_high']:.3f} m (>= "
                       f"{c['z_lift_high_min_m']}), _z v low {h['z_low']:.3f} m (<= {c['z_lift_low_max_m']}), parents "
                       f"{h['parent_high']:.3f} / {h['parent_low']:.3f} m ({c['z_lift_parent_m']} +- "
                       f"{c['z_lift_parent_tol_m']})")}


def _role(guard: str, size: str, s: dict) -> str | None:
    guards = s["cells"]["guards"][size]
    return "z" if guard == guards[0] else "parent" if guard == guards[1] else None


def z_lift_heights(trajs: list, size: str, s: dict, tier: int) -> dict:
    """The medians over games of the live Guard drones' mean height at tick z_lift_tick, per (role, strike_high /
    strike_low), from trajectories whose meta names their Guard and Strike script; a game that ended before the tick or
    had no live Guard drone then is left out (counted in ``games``)."""
    tick = int(s["controls"]["z_lift_tick"])
    guards = int(size.split("v")[0])
    vals: dict = {}
    for t in trajs:
        role = _role(t.meta.get("guard"), size, s)
        strike = t.meta.get("strike")
        if role is None or strike not in (HIGH, LOW) or t.pos_m.shape[0] <= tick:
            continue
        live = np.asarray(t.alive[tick, :guards], dtype=bool)
        if not live.any():
            continue
        vals.setdefault(f"{role}_{'high' if strike == HIGH else 'low'}", []).append(
            float(np.asarray(t.pos_m[tick, :guards, 2], dtype=float)[live].mean()))
    out = {k: (float(np.median(vals[k])) if vals.get(k) else None) for k in ("z_high", "z_low", "parent_high",
                                                                             "parent_low")}
    out["games"] = {k: len(v) for k, v in vals.items()}
    out["tier"] = tier
    return out


def tier1_z_lift_heights(s: dict, tier1_dir: Path, size: str) -> dict:
    """z_lift on tier 1: a CPU capture of the four cells (_z and parent v strike_high and strike_low) to tick
    z_lift_tick on the tier-1 run's main game file, its seed and games per cell (so the run's starts), every game
    kept (``viz/replay3d.capture_batch``)."""
    from svg_training.ste import sweep
    from svg_training.viz import replay3d as r3
    gates = sweep.load_gates(Path(tier1_dir) / t2.TIER1_GATES)
    cfg = sweep.variant_cfg(gates, "main")
    guards = s["cells"]["guards"][size]
    cells = tuple((g, x) for g in guards for x in (HIGH, LOW))
    n = int(gates.run["games_per_cell"])
    run = {"games_per_cell": n, "device": "cpu", "seed": int(gates.run["seed"]),
           "ticks_cap": int(s["controls"]["z_lift_tick"])}
    cap = r3.capture_batch(cfg, size, cells, run, list(range(len(cells) * n)), unfinished=True)
    for k, t in enumerate(cap.trajectories):
        t.meta.update({"guard": cells[k // n][0], "strike": cells[k // n][1]})
    return z_lift_heights(cap.trajectories, size, s, tier=1)


def load_kept(run_dir: Path) -> list:
    """The kept tier-2 games of a run folder (``trajectories/``), every one with its meta."""
    from svg_training.viz import replay3d as r3
    return [r3.load_trajectory(p) for p in sorted((Path(run_dir) / t2.TRAJ).rglob("*.npz"))]


# ================================================================================================ inputs
def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--settings", type=Path, default=ROOT / "configs" / "ste_l2" / "l210_tier2_gates.toml")
    ap.add_argument("--tier1-run", type=Path, required=True)
    ap.add_argument("--tier2-run", action="append", default=[], help="<size>=<run folder>, once per size")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--test-size", action="store_true", help="tests only: accept smoke and --dry-cpu tier-2 runs")
    ap.add_argument("--no-clips", action="store_true", help="skip the 2-D clips")
    return ap


def tier2_problem(s: dict, settings: Path, tier1_dir: Path, size: str, run_dir: Path, test_size: bool) -> str | None:
    d = Path(run_dir)
    for name in (t2.RESULTS, t2.CONTROLS_FILE, t2.RUN_STAMP, t2.PINNED_SHA):
        if not (d / name).is_file():
            return f"the tier-2 run {d} ({size}): {name} is missing"
    res = json.loads((d / t2.RESULTS).read_text())
    if res.get("complete") is not True or res.get("size") != size:
        return f"the tier-2 run {d} is not a complete run of {size}"
    controls = json.loads((d / t2.CONTROLS_FILE).read_text())
    bad = {k: v["status"] for k, v in controls.items() if v["status"] not in ("PASS", "INFO")
           or (v["status"] == "INFO" and not v.get("info"))}
    if bad:
        return f"the tier-2 run {d} has a control not passed: {bad}"
    if (d / t2.PINNED_SHA).read_text().strip() != _sha(settings):
        return f"the tier-2 run {d} played other settings than {settings}"
    stamp = json.loads((d / t2.RUN_STAMP).read_text())
    if stamp.get("tier1_run") != str(Path(tier1_dir).resolve()):
        return f"the tier-2 run {d} played the starts of {stamp.get('tier1_run')}, not of {Path(tier1_dir).resolve()}"
    if (res.get("smoke") or res.get("dry_cpu")) and not test_size:
        return f"the tier-2 run {d} is a smoke or a --dry-cpu run: not a result (--test-size for tests)"
    return None


# ================================================================================================ readings
def _counts(outcome: np.ndarray) -> tuple[int, int]:
    o = np.asarray(outcome)
    return int(np.sum(o == GUARD_WIN)), int(np.sum(o != RUNNING))


def _rate(k: int, n: int) -> dict:
    from svg_training.core.metrics import wilson_interval
    lo, hi = wilson_interval(k, n) if n else (None, None)
    return {"k": k, "n": n, "rate": k / n if n else None, "ci": [lo, hi]}


def _slice(pg: dict, k: int, n: int, n_used: int | None = None) -> dict:
    m = n if n_used is None else n_used
    return {key: np.asarray(v)[k * n:k * n + m] for key, v in pg.items() if isinstance(v, np.ndarray) and v.ndim >= 1
            and v.shape[0] >= (k + 1) * n}


def _pass_dz(cell: dict) -> float | None:
    """INFO: the median height difference (Strike minus Guard, m) at each Strike drone's closest 3-D approach."""
    if "pass_dz_m" not in cell:
        return None
    d3, dz = np.asarray(cell["pass_d3_m"], float), np.asarray(cell["pass_dz_m"], float)
    ok = np.isfinite(d3)
    return float(np.median(dz[ok])) if ok.any() else None


def _closest(cell: dict) -> float | None:
    x = np.asarray(cell["closest_3d_m"], float)
    return float(x[np.isfinite(x)].min()) if np.isfinite(x).any() else None


def _length(cell: dict) -> float | None:
    o, e = np.asarray(cell["outcome"]), np.asarray(cell["end_step"])
    return float(np.median(e[o != RUNNING]) * 0.05) if (o != RUNNING).any() else None


def _spread(trajs: list) -> float | None:
    """INFO: the standard deviation of every live drone's true height over the kept games' ticks (m)."""
    zs = [np.asarray(t.pos_m[..., 2], float)[np.asarray(t.alive, bool)] for t in trajs]
    zs = [z for z in zs if z.size]
    return float(np.concatenate(zs).std()) if zs else None


def read_size(s: dict, tier1_dir: Path, size: str, run_dir: Path) -> dict:
    """Readings 1-3 and 5 of one size, the z_lift on both tiers, the INFO columns and the clip pick."""
    from svg_training.ste import ratio, scoring
    r, strikes = s["reading"], list(s["cells"]["strikes"])
    guards = s["cells"]["guards"][size]
    gap = float(r["t13_gap"])
    n1 = t2.tier1_games_per_cell(tier1_dir)
    with np.load(Path(tier1_dir) / "cells" / f"{s['tier1']['main_groups'][size]}__b00.npz") as z:
        t1m = {k: z[k] for k in z.files}
    with np.load(Path(tier1_dir) / "cells" / f"{s['tier1']['true_groups'][size]}__b00.npz") as z:
        t1t = {k: z[k] for k in z.files}
    main = scoring.load_batch(Path(run_dir) / t2.GAMES / f"main_{size}.npz")
    n2 = len(main["outcome"]) // len(t2.main_cells(s, size))
    kept = load_kept(run_dir)
    z2 = z_lift_check(z_lift_heights(kept, size, s, tier=2), s["controls"])
    z1 = z_lift_check(tier1_z_lift_heights(s, tier1_dir, size), s["controls"])
    words_ok = z1["status"] == "PASS" and z2["status"] == "PASS"
    cells, words, holds = [], [], {"tier1": {}, "tier1_true": {}, "tier2": {}}
    pick_in = []
    for i, (g, x) in enumerate(t2.main_cells(s, size)[:-1]):        # the 10 main cells (not the repeat copy)
        c1, ct, c2 = _slice(t1m, i, n1, n2), _slice(t1t, i, n1, n2), _slice(main, i, n2)
        (k1, m1), (kt, mt), (k2, m2) = _counts(c1["outcome"]), _counts(ct["outcome"]), _counts(c2["outcome"])
        word = predict_word(k1, m1, k2, m2, gap) if words_ok else NO_WORD
        true_word = predict_word(kt, mt, k2, m2, gap) if words_ok else NO_WORD
        words.append(word)
        for key, (k, m) in (("tier1", (k1, m1)), ("tier1_true", (kt, mt)), ("tier2", (k2, m2))):
            holds[key][(g, x)] = ratio.rate(k, m)
        mine = [t for t in kept if t.meta.get("cell") == i]
        cells.append({"guard": g, "strike": x, "role": _role(g, size, s),
                      "tier1": _rate(k1, m1), "tier1_true": _rate(kt, mt), "tier2": _rate(k2, m2),
                      "gap": (k2 / m2 - k1 / m1) if m1 and m2 else None,
                      "true_gap": (k2 / m2 - kt / mt) if mt and m2 else None, "word": word, "true_word": true_word,
                      "same_outcome_share": float(np.mean(c1["outcome"] == c2["outcome"])),
                      "paired_holds": paired(c1["outcome"], c2["outcome"], GUARD_WIN),
                      "closest_3d_min_m": {"tier1": _closest(c1), "tier2": _closest(c2)},
                      "pass_dz_median_m": {"tier1": _pass_dz(c1), "tier2": _pass_dz(c2)},
                      "length_median_s": {"tier1": _length(c1), "tier2": _length(c2)},
                      "kept_height_spread_m": _spread(mine)})
        pick_in.append({"guard": g, "strike": x, "role": _role(g, size, s), "t2_holds": k2,
                        "kept": [(int(t.meta["game"]), int(t.outcome)) for t in mine]})
    group = group_word(words) if words_ok else NO_WORD
    matching = []
    for x in strikes:                                         # reading 3: parent -> _z, per tier and across
        row = {"strike": x}
        for key, label in (("tier1", "tier 1"), ("tier1_true", "tier 1 true"), ("tier2", "tier 2")):
            a, b = holds[key][(guards[1], x)], holds[key][(guards[0], x)]
            row[key] = {"parent": a["k"], "z": b["k"], "n": [a["n"], b["n"]],
                        "word": effect_word(a["k"], a["n"], b["k"], b["n"]) if words_ok else NO_WORD}
        row["cross"] = cross_word(row["tier1"]["word"], row["tier2"]["word"]) if words_ok else NO_WORD
        row["true_cross"] = cross_word(row["tier1_true"]["word"], row["tier2"]["word"]) if words_ok else NO_WORD
        matching.append(row)
    maximin = {}
    for key in ("tier1", "tier1_true", "tier2"):              # reading 5: T114's maximin and "defended"
        best = ratio.best_guard(holds[key], guards, strikes)["best"]
        v = ratio.verdict(best["k"], best["n"], float(r["defended_line"]))
        maximin[key] = {"guard": best["guard"], "hardest_strike": best["hardest_strike"], "k": best["k"],
                        "n": best["n"], "ci": best["ci"], "word": v[r["defended_on"]] if words_ok else NO_WORD}
    flags_in = [{"size": size, "strike": c["strike"], "arm": arm, "role": c["role"],
                 "t1": (c["tier1" if arm == "main" else "tier1_true"]["k"],
                        c["tier1" if arm == "main" else "tier1_true"]["n"]),
                 "t2": (c["tier2"]["k"], c["tier2"]["n"])} for c in cells for arm in ARMS]
    return {"size": size, "games": {"tier1": n2, "tier2": n2}, "z_lift": {"tier1": z1, "tier2": z2},
            "words_written": words_ok, "cells": cells, "group_word": group, "height_matching": matching,
            "maximin": maximin, "flag_rows": flags_in, "pick": pick_clips(pick_in, strikes),
            "repeat": json.loads((Path(run_dir) / t2.CONTROLS_FILE).read_text()).get(f"repeat_{size}")}


# ================================================================================================ outputs
def _traj_path(run_dir: Path, size: str, s: dict, choice: dict) -> Path:
    cells = t2.main_cells(s, size)
    c = cells.index((choice["guard"], choice["strike"]))
    return Path(run_dir) / t2.TRAJ / f"c{c:02d}_{choice['guard']}__{choice['strike']}" / f"g{choice['game']:04d}.npz"


def clip_2d(traj, path: Path, s: dict) -> Path:
    from svg_training.viz.replay import Recording, render_replay
    c = s["clips"]
    p = np.asarray(traj.pos_m, float)
    rec = Recording(pos_m=p, alive=np.asarray(traj.alive, bool), zone_centre_m=np.asarray(traj.zone_centre_m),
                    zone_radius_m=traj.zone_radius_m, half_m=traj.half_m, outcome=int(traj.outcome),
                    end_step=int(traj.end_step), guards=traj.guards, strikes=traj.strikes, band="lab",
                    rules="blocking game, tag off, tier 2 (Isaac Lab)", guard_name=traj.meta["guard"],
                    strike_name=traj.meta["strike"], seed=int(s["run"]["seed"]), game_index=int(traj.meta["game"]),
                    closest_cross_m=float("nan"), height_band_m=tuple(traj.height_band_m))
    speed, fps = int(c["speed"]), int(c["fps"])
    return render_replay(rec, path, speed=speed, fps=fps, dpi=int(c["dpi"]),
                         playback_label=f"{speed * fps * 0.05:g}x real time; tier 2, a counted game")


def _ci(r: dict) -> str:
    lo, hi = r["ci"]
    return f"{r['k']}/{r['n']}" + ("" if lo is None else f" ({lo:.3f}-{hi:.3f})")


def write_md(out: Path, result: dict) -> None:
    from svg_training.ste import atomic
    lines = [f"Simulators: tier 1 (fast engine; noise main file, commander reads the estimate) and tier 2 (Isaac Lab "
             f"rigid-body Starling, nominal state error). {OBSERVED.capitalize()}; nothing here is a flight result.",
             "", "# L2.10: height scripts on tier 1 and tier 2 (INFO)", ""]
    if result["test_size"]:
        lines += ["**Test size (smoke or --dry-cpu tier-2 runs): a test of the code path, never a result.**", ""]
    flags = result["owner_flags"]
    lines += ["## Owner flag (reading 4)", "",
              ("**The owner hears before L2.9 launches:** " + "; ".join(
                  f"{f['size']} {f['strike']} ({f['arm']} arm): tier 2 minus tier 1 {f['gap']:+.3f}" for f in flags))
              if flags else "No flag: no _z Guard falls 0.10 or more below tier 1 against strike_high or strike_low.", ""]
    for size, r in result["sizes"].items():
        lines += [f"## {size}", "", f"z_lift: tier 1 **{r['z_lift']['tier1']['status']}** ({r['z_lift']['tier1']['detail']}); "
                  f"tier 2 **{r['z_lift']['tier2']['status']}** ({r['z_lift']['tier2']['detail']}).", "",
                  f"Reading 2: **{r['group_word']}**.", "",
                  "| Guard | Strike | tier 1 | tier 1 true (INFO) | tier 2 | tier 2 - tier 1 | reading 1 | true arm (INFO) | "
                  "same outcome | pass dz median t1 / t2 (m) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for c in r["cells"]:
            gap = "-" if c["gap"] is None else f"{c['gap']:+.3f}"
            dz = {k: "-" if v is None else f"{v:+.3f}" for k, v in c["pass_dz_median_m"].items()}
            lines.append(f"| {c['guard']} | {c['strike']} | {_ci(c['tier1'])} | {_ci(c['tier1_true'])} | {_ci(c['tier2'])} "
                         f"| {gap} | {c['word']} | {c['true_word']} | {c['same_outcome_share']:.3f} | "
                         f"{dz['tier1']} / {dz['tier2']} |")
        lines += ["", "Reading 3 (parent -> _z):", "", "| Strike | tier 1 | tier 2 | across tiers | true arm across (INFO) |",
                  "|---|---|---|---|---|"]
        for m in r["height_matching"]:
            lines.append(f"| {m['strike']} | {m['tier1']['parent']} -> {m['tier1']['z']}: {m['tier1']['word']} | "
                         f"{m['tier2']['parent']} -> {m['tier2']['z']}: {m['tier2']['word']} | {m['cross']} | "
                         f"{m['true_cross']} |")
        lines += ["", "Reading 5 (maximin, T114's 'defended'):", ""]
        lines += [f"- {k}: {v['guard']}, worst {v['k']}/{v['n']} against {v['hardest_strike']}: **{v['word']}**"
                  for k, v in r["maximin"].items()]
        lines += ["", f"Clips (pick rule): hold {r['pick']['hold']}, reach {r['pick']['reach']}.", ""]
    lines += ["Tier 2 is another drone model, not a correction of tier 1: a difference between the two is a difference "
              "between two simulators."]
    atomic.write_text(out / "results.md", "\n".join(lines) + "\n")


def main(argv: list[str] | None = None) -> int:
    a = parser().parse_args(argv)
    try:
        s = t2.load_settings(a.settings)
    except (OSError, ValueError, KeyError) as err:
        return refuse(f"settings {a.settings}: {err}")
    runs = {}
    for item in a.tier2_run:
        size, _, path = item.partition("=")
        if size not in t2.SIZES or not path or size in runs:
            return refuse(f"--tier2-run {item!r}: <size>=<run folder>, once per size {t2.SIZES}")
        runs[size] = Path(path)
    if set(runs) != set(t2.SIZES):
        return refuse(f"the reader needs one tier-2 run per size {t2.SIZES}, got {sorted(runs)}")
    for size, rd in runs.items():
        why = t2.tier1_problem(s, a.tier1_run, size) or tier2_problem(s, a.settings, a.tier1_run, size, rd, a.test_size)
        if why:
            return refuse(why)
    sizes = {size: read_size(s, a.tier1_run, size, runs[size]) for size in t2.SIZES}
    rows = [row for size in t2.SIZES if sizes[size]["words_written"] for row in sizes[size]["flag_rows"]]
    flags = owner_flags(rows, s)
    a.out.mkdir(parents=True, exist_ok=True)
    picks, clips = [], []
    for size, r in sizes.items():
        for outcome in ("hold", "reach"):
            choice = r["pick"][outcome]
            if choice is None:
                continue
            npz = _traj_path(runs[size], size, s, choice)
            picks.append({"size": size, "outcome": outcome, **choice, "npz": str(npz)})
            if not a.no_clips:
                from svg_training.viz import replay3d as r3
                gif = clip_2d(r3.load_trajectory(npz), a.out / "clips" /
                              f"{size}_{outcome}_{choice['guard']}_v_{choice['strike']}_g{choice['game']}.gif", s)
                clips.append(str(gif.relative_to(a.out)))
    from svg_training.ste import atomic
    pick3d = {"what": "L2.10 3-D clips: the picked tier-2 games (viz/replay3d trajectories), one held and one reached "
                      "game per size", "tick_stride": int(s["clips"]["tick_stride_3d"]), "trajectories": picks,
              "renderer": "scripts/make_ste_3d.py --replay <npz ...> (its own launcher job after the reader)"}
    atomic.write_text(a.out / "pick3d.json", json.dumps(pick3d, indent=1) + "\n")
    result = {"what": f"STE L2.10: height scripts, tier 1 v tier 2; {OBSERVED}", "test_size": bool(a.test_size),
              "settings_sha256": _sha(a.settings), "tier1_run": str(Path(a.tier1_run).resolve()),
              "tier2_runs": {k: str(v.resolve()) for k, v in runs.items()}, "sizes": sizes, "owner_flags": flags,
              "clips": clips, "pick3d": picks,
              "z_lift_failed": [k for k, v in sizes.items() if not v["words_written"]]}
    atomic.write_text(a.out / "results.json", json.dumps(result, indent=1, default=_jsonable) + "\n")
    write_md(a.out, result)
    say(f"done: {a.out / 'results.md'}; owner flags {len(flags)}")
    return 0


def _jsonable(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, (np.bool_,)):
        return bool(v)
    if isinstance(v, tuple):
        return list(v)
    raise TypeError(f"not JSON: {type(v).__name__}")


if __name__ == "__main__":
    raise SystemExit(main())
