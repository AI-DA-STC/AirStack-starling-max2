#!/usr/bin/env python
"""R65 filter option B screen at the 1.15 m tag: read the screen's run folder by its frozen spec (INFO).

    ste_optb_1p15_read.py --run-dir runs/<date>_ste_optb_screen_1p15

Applies ste_learning/drafts/OPTB_1P15_SPEC.md ("Plumbing check", "Reading words", "Withholding") to the run's own
per-game arrays (``cells/<group>__b00.npz``, one batch per group) and cell rows (``cells/<group>__b00.json``), and quotes
the driver's H, R, g*, s* from ``results.json``. The two groups read: ``ctl_reference_replay`` (the even split at 1.15 m,
T50's game, replayed: option B off) and ``gy`` (option B on); same 1,000 T44 starts, same player seeds, CPU, so their
cells are paired game for game. Writes ``optb_1p15_readings.md`` and ``optb_1p15_readings.json`` into the run folder.
Nothing is played; numbers only. Training simulator, tier 1: results are "observed in the training simulator".

The Wilson words, the paired readout and the loading are T70's reader's (``scripts/ste_l25_read.py``, imported). Added
here: reading 2, the convergence count (the first games' filter ticks that did not converge within the sweeps, that used
the push-apart emergency action, or that took option B's even-split fallback: ``ste/sweep.SweepGame``'s per-game counts),
and reading 3, the wall-shortfall count (fallback games, breaches of the 1.10 m filter distance, closest approach)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

from svg_training.core.metrics import wilson_interval  # noqa: E402
from svg_training.core.rewards import RUNNING  # noqa: E402
import ste_l25_read as l25  # noqa: E402  (T70's reader: loading, the Wilson words, the paired readout)

SPEC = "ste_learning/drafts/OPTB_1P15_SPEC.md"
OFF, ON = "ctl_reference_replay", "gy"            # the even split at 1.15 m (T50's game, replayed) and option B
KEEPOUT_M = 1.10                                   # filter.keepout_m (FIXED); the game's breach limit (tag_1p15.toml)
COUNTS = {"unconverged": "filter_unconverged_ticks", "emergency": "filter_emergency_ticks",
          "fallback": "filter_fallback_ticks"}
P_B_WORDS = "option B not shown to reach the game"
NO_CHANGE = l25.NO_CHANGE
NOT_MEASURABLE = ("the wall shortfall itself (L2.1: a Strike drone closing to 0.39 m on a Guard drone pinned at a wall) "
                  "cannot develop in a tag-on game: a live opposite pair is tagged out once it is inside 1.15 m, so the "
                  "closeness columns are bounded near the tag radius; the fallback count marks the ticks where a Guard "
                  "drone could not give way (at a wall or between two Strike drones; which one is not recorded)")


# ================================================================================================ helpers
def finished(cell: dict) -> np.ndarray:
    return np.asarray(cell["pg"]["outcome"]) != RUNNING


def count_cell(cell: dict) -> dict:
    """The filter counts of one cell over its finished first games: per count, games with at least one such tick and
    ticks summed; the first games' ticks summed. None per count when the run folder has no such array."""
    fin = finished(cell)
    pg = cell["pg"]
    out = {"games": int(fin.sum()), "game_ticks": int(np.asarray(pg["end_step"])[fin].sum())}
    for name, key in COUNTS.items():
        if key not in pg:
            out[name] = None
            continue
        ticks = np.asarray(pg[key])[fin]
        out[name] = {"games": int((ticks > 0).sum()), "ticks": int(ticks.sum())}
    return out


def wall_cell(cell: dict) -> dict:
    """Closeness of one cell over its finished first games, from the per-game arrays: games whose closest live opposite
    pair (3-D) came inside the 1.10 m filter distance (the game's breach test, keep-out - 1e-6 m), the smallest and the
    5th percentile closest approach, and the driver's share of tags at the filter edge (row)."""
    fin = finished(cell)
    close = np.asarray(cell["pg"]["closest_3d_m"], dtype=float)[fin]
    finite = close[np.isfinite(close)]
    return {"breach_games": int(np.sum(close < KEEPOUT_M - 1e-6)), "games": int(fin.sum()),
            "closest_min_m": float(finite.min()) if finite.size else None,
            "closest_p05_m": float(np.quantile(finite, 0.05)) if finite.size else None,
            "edge_tag_share": cell["row"].get("edge_tag_share"), "pushed_tag_share": cell["row"].get("pushed_tag_share")}


def _share_word(k_on: int, n_on: int, k_off: int, n_off: int, what: str) -> str:
    word = l25.compare(k_on, k_off, n_on, n_off)
    if word == "above":
        return f"option B raises {what}"
    if word == "below":
        return "option B lowers it"
    return NO_CHANGE


# ================================================================================================ the readings
def plumbing(groups: dict) -> dict:
    """P-b: option B reached the game: the option B cells differ from the even-split cells in at least one paired game
    (outcome, end step or closest 3-D approach)."""
    on, off = groups[ON], groups[OFF]
    differ = sum(int(np.sum(l25._differ(on[c]["pg"]["outcome"], off[c]["pg"]["outcome"])
                            | l25._differ(on[c]["pg"]["end_step"], off[c]["pg"]["end_step"])
                            | l25._differ(on[c]["pg"]["closest_3d_m"], off[c]["pg"]["closest_3d_m"]))) for c in on)
    games = sum(len(on[c]["pg"]["outcome"]) for c in on)
    return {"holds": differ > 0, "games_differ": differ, "games": games,
            "compared": f"{ON} v {OFF}: outcome, end_step or closest_3d_m",
            "words": "option B shown to reach the game" if differ > 0 else P_B_WORDS}


def reading1(groups: dict, withheld: bool) -> dict:
    """Option B on v off per paired cell (T70's reading 3 at 1.15 m, landing off)."""
    r = l25.on_off({l25.RULE_SETS["gy"]: groups[ON], l25.BASE: groups[OFF]}, [("gy v even split", "gy", "base")],
                   "option B", {"gy v even split": withheld})
    return r["pairs"][0]


def reading2(groups: dict, withheld: bool) -> dict:
    """The convergence count: per cell and pooled, even split v option B."""
    on, off = groups[ON], groups[OFF]
    cells, pooled = [], {g: {"games": 0, "game_ticks": 0, **{k: {"games": 0, "ticks": 0} for k in COUNTS}}
                         for g in (ON, OFF)}
    available = True
    for c in on:
        a, b = count_cell(on[c]), count_cell(off[c])
        for name, x in ((ON, a), (OFF, b)):
            pooled[name]["games"] += x["games"]
            pooled[name]["game_ticks"] += x["game_ticks"]
            for k in COUNTS:
                if x[k] is None:
                    available = False
                    continue
                pooled[name][k]["games"] += x[k]["games"]
                pooled[name][k]["ticks"] += x[k]["ticks"]
        word = None
        if a["unconverged"] is not None and b["unconverged"] is not None and not withheld:
            word = _share_word(a["unconverged"]["games"], a["games"], b["unconverged"]["games"], b["games"],
                               "the share of games with an unconverged filter tick")
        cells.append({"guard": c[0], "strike": c[1], "on": a, "off": b, "word": word})
    words: dict = {}
    for cell in cells:
        if cell["word"] is not None:
            words.setdefault(cell["guard"], {}).setdefault(cell["word"], 0)
            words[cell["guard"]][cell["word"]] += 1
    p_on, p_off = pooled[ON], pooled[OFF]
    pooled_word = None
    if available and not withheld:
        pooled_word = _share_word(p_on["unconverged"]["games"], p_on["games"], p_off["unconverged"]["games"],
                                  p_off["games"], "the share of games with an unconverged filter tick")
    return {"available": available, "withheld": withheld, "cells": cells, "words_by_guard": words, "pooled": pooled,
            "pooled_word": pooled_word}


def reading3(groups: dict, withheld: bool) -> dict:
    """The wall-shortfall count: per cell, option B's fallback games and both groups' closeness."""
    on, off = groups[ON], groups[OFF]
    cells = []
    for c in on:
        a, b = wall_cell(on[c]), wall_cell(off[c])
        fb = count_cell(on[c])["fallback"]
        cells.append({"guard": c[0], "strike": c[1], "on": a, "off": b, "fallback_games": None if fb is None else fb["games"],
                      "breach_word": (f"breach of the 1.10 m filter distance in {a['breach_games']} games"
                                      if a["breach_games"] else "no breach of the 1.10 m filter distance seen")})
    total = {g: sum(x[k]["breach_games"] for x in cells) for g, k in ((ON, "on"), (OFF, "off"))}
    mins = {g: min((x[k]["closest_min_m"] for x in cells if x[k]["closest_min_m"] is not None), default=None)
            for g, k in ((ON, "on"), (OFF, "off"))}
    fallback_games = sum(x["fallback_games"] or 0 for x in cells)
    return {"withheld": withheld, "cells": cells, "breach_games": total, "closest_min_m": mins,
            "fallback_games": fallback_games, "not_measurable": NOT_MEASURABLE}


def read_run(run_dir: Path) -> dict:
    groups = {n: l25.load_group(run_dir, n) for n in (ON, OFF)}
    plumb = plumbing(groups)
    withheld = not plumb["holds"]
    driver = {}
    results = run_dir / "results.json"
    if results.is_file():
        sl = json.loads(results.read_text())["shortlist"]
        for v in sl["variants"] + sl.get("info_reference", []):
            driver[v["variant"]] = {k: v.get(k) for k in ("H", "R", "g_star", "s_star")}
    return {"spec": SPEC, "run_dir": f"runs/{run_dir.name}", "plumbing": plumb,
            "withheld": ["P-b failed: reading 1's words and reading 2's words; reading 3's numbers labelled"]
            if withheld else [], "option_b_label": P_B_WORDS if withheld else None,
            "reading1": reading1(groups, withheld), "reading2": reading2(groups, withheld),
            "reading3": reading3(groups, withheld), "driver_shortlist": driver, "no_effect_note": l25.NO_EFFECT_NOTE}


# ================================================================================================ the page
def _share(k: int, n: int) -> str:
    if not n:
        return f"{k} of {n}"
    lo, hi = wilson_interval(k, n)
    return f"{k} of {n} ({100 * lo:.1f}–{100 * hi:.1f} %)"


def _m(v) -> str:
    return "n/a" if v is None else f"{v:.3f}"


def _c(x: dict | None, n: int | None = None) -> str:
    if x is None:
        return "not recorded"
    return f"{x['games']} games, {x['ticks']} ticks" if n is None else f"{_share(x['games'], n)}; {x['ticks']} ticks"


def render(out: dict) -> str:
    lab = f" ({out['option_b_label']})" if out["option_b_label"] else ""
    L = ["# R65 option B screen at 1.15 m: readings (INFO)", "",
         f"Spec `{out['spec']}`; run `{out['run_dir']}`. Training simulator, tier 1, scripted players, T44's 1,000 3v3 "
         "starts, the 1.15 m tag, landing off, CPU; observed in the training simulator. Hold = Guard team wins of 1,000 "
         "games (Wilson 95 %). Option B is PROPOSED; LS1.4 keeps the even split whatever this shows (R65).", "",
         out["no_effect_note"], "", "## Plumbing check (read first)", "",
         "| Check | Compared | Games that differ | Result |", "|---|---|---|---|"]
    p = out["plumbing"]
    L += [f"| P-b | {p['compared']} | {p['games_differ']} of {p['games']} | {p['words']} |", "",
          "Withheld: " + ("; ".join(out["withheld"]) if out["withheld"] else "nothing (P-b holds)."), ""]
    r1 = out["reading1"]
    L += [f"## Reading 1: option B on and off{lab}", "",
          "Words counted per Guard script: " + "; ".join(
              f"{g}: " + ", ".join(f"{w} × {n}" for w, n in ws.items()) for g, ws in r1["words_by_guard"].items())
          + (" (WITHHELD)" if r1["withheld"] else ""), "",
          "| Guard script | hold → reach | reach → hold | other | end step only |", "|---|---|---|---|---|"]
    for g, c in r1["paired_by_guard"].items():
        L.append(f"| {g} | {c['hold_to_reach']} | {c['reach_to_hold']} | {c['other_outcome']} | "
                 f"{c['same_outcome_end_step_changed']} |")
    t = r1["paired_total"]
    L += [f"| **all** | **{t['hold_to_reach']}** | **{t['reach_to_hold']}** | **{t['other_outcome']}** | "
          f"**{t['same_outcome_end_step_changed']}** |", "",
          "| Guard | Strike | option B | even split | Word | h→r | r→h |", "|---|---|---|---|---|---|---|"]
    for c in r1["cells"]:
        word = c["word"] if not r1["withheld"] else "(withheld)"
        L.append(f"| {c['guard']} | {c['strike']} | {l25._pct(c['on'])} | {l25._pct(c['off'])} | {word} | "
                 f"{c['paired']['hold_to_reach']} | {c['paired']['reach_to_hold']} |")
    d = out["driver_shortlist"]
    if d:
        L += ["", "The driver's maximin (results.json): " + "; ".join(
            f"{k}: H {v['H']}, R {v['R']}, g* {v['g_star']}, s* {v['s_star']}" for k, v in d.items()) + "."]
    r2 = out["reading2"]
    L += ["", f"## Reading 2: the convergence count{lab}", ""]
    if not r2["available"]:
        L += ["The run folder has no filter counts (`filter_*_ticks` arrays): not recorded.", ""]
    for name in (ON, OFF):
        x = r2["pooled"][name]
        L.append(f"- {name}: {x['games']} finished games, {x['game_ticks']} game ticks; unconverged "
                 f"{_c(x['unconverged'], x['games'])}; emergency action {_c(x['emergency'], x['games'])}; "
                 f"option B fallback {_c(x['fallback'], x['games'])}")
    L += ["", f"Pooled word (games with an unconverged tick): **{r2['pooled_word'] or '(none)'}**. Per Guard script: "
          + "; ".join(f"{g}: " + ", ".join(f"{w} × {n}" for w, n in ws.items()) for g, ws in r2["words_by_guard"].items()),
          "", "| Guard | Strike | unconverged, option B | unconverged, even split | Word | fallback, option B | "
              "emergency (B / even) |", "|---|---|---|---|---|---|---|"]
    for c in r2["cells"]:
        a, b = c["on"], c["off"]
        emer = (f"{a['emergency']['games']} / {b['emergency']['games']}" if a["emergency"] and b["emergency"]
                else "not recorded")
        L.append(f"| {c['guard']} | {c['strike']} | {_c(a['unconverged'], a['games'])} | {_c(b['unconverged'], b['games'])}"
                 f" | {c['word'] or '(withheld)'} | {_c(a['fallback'])} | {emer} |")
    r3 = out["reading3"]
    L += ["", f"## Reading 3: the wall-shortfall count{lab}", "",
          f"Games with a breach of the 1.10 m filter distance: option B {r3['breach_games'][ON]}, even split "
          f"{r3['breach_games'][OFF]}; smallest closest 3-D approach {_m(r3['closest_min_m'][ON])} m / "
          f"{_m(r3['closest_min_m'][OFF])} m; option B games with a fallback tick: {r3['fallback_games']}.", "",
          f"Limit: {r3['not_measurable']}.", "",
          "| Guard | Strike | fallback games (B) | breach (B / even) | closest min m (B / even) | closest p05 m (B / even) | "
          "tags at the filter edge (B / even) | words |", "|---|---|---|---|---|---|---|---|"]
    for c in r3["cells"]:
        a, b = c["on"], c["off"]
        L.append(f"| {c['guard']} | {c['strike']} | {c['fallback_games'] if c['fallback_games'] is not None else 'n/a'} | "
                 f"{a['breach_games']} / {b['breach_games']} | {_m(a['closest_min_m'])} / {_m(b['closest_min_m'])} | "
                 f"{_m(a['closest_p05_m'])} / {_m(b['closest_p05_m'])} | {_m(a['edge_tag_share'])} / "
                 f"{_m(b['edge_tag_share'])} | {c['breach_word']} |")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run-dir", type=Path, required=True)
    args = ap.parse_args(argv)
    out = read_run(args.run_dir)
    (args.run_dir / "optb_1p15_readings.json").write_text(json.dumps(out, indent=1, default=l25._jsonable) + "\n")
    (args.run_dir / "optb_1p15_readings.md").write_text(render(out))
    print(f"P-b: {out['plumbing']['words']}; written {args.run_dir / 'optb_1p15_readings.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
