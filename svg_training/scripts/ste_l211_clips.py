#!/usr/bin/env python
"""STE task L2.11 strike-dwell sweep: the 3-D picks (spec ste_learning/drafts/L2_11_SPEC.md, frozen, builder item 4).
Picks the games by the spec's fixed rule, replays them on tier 1 from the two runs' own recorded batches, checks them
against the records and writes the pick file(s) ``scripts/ste_clips3d_picks.py`` draws (real-time MP4 on by default,
R73 (b)). Visual tooling: no gate, no record, no ledger row besides the launcher's GPU-hours (task L2.11.5).

    unset PYTHONPATH
    # CPU, writes nothing: the checks, the picks, the batches to replay and the GPU-hour asks
    PYTHONPATH=source <python> scripts/ste_l211_clips.py --dwell-run runs/<N=20 run> --t123 <T123> --out <folder> --plan-only
    # the replay (the runs' device: cuda), through the launcher:
    scripts/ste_job.py launch --task L2.11.5 --name <job> --run-dir <folder> --min-s 300 --gpu-h <ask> -- \\
        env PYTHONPATH=source <python> scripts/ste_l211_clips.py --dwell-run <N=20 run> --t123 <T123> --out <folder>
    # then the 3-D clips (--task L2.11.5): scripts/ste_clips3d_picks.py --picks <folder>/pick3d.json --out <clips>

**The pick rule (spec item 4, fixed before the runs).** At 4v3 in the N = 20 run (the lab's 1.0 s), the best Guard
script's hardest cell (reading 1: maximin over every Strike script, ``ste/ratio.best_guard``, the reader's rule):
(a) the lowest-index game held at N = 20 and won at N = 1 (a "dwell save"); (b) its lowest-index win at N = 20; (c) game
(a) replayed from T123 (the same starts: checked equal in the two records). Fallbacks: no (a) -> the lowest-index hold
at N = 20 in its place (and (c) is that game from T123, as written; flagged in the output); no hold -> (b) only.

**The replay** (as ``scripts/ste_l29_clips.py``): each run's r4v3 batch is played again whole
(``viz/replay3d.capture_batch``: its game file, cells, seed, tick cap, on the run's device; another device is refused),
keeping the picked games; every game of the batch must equal its record and each picked game is compared on its own.
Anything not equal: exit 1, ``replay3d.json`` says where, no trajectory and no pick file.

**Writes** (only inside ``--out``): ``trajectories/n<N>_<size>_<outcome>_<guard>_v_<strike>_g<game>.npz`` + ``.json``
(meta ``win_steps_in_zone`` = N, ``pick`` = a, b or c, and the 3-D tool's keys); ``pick3d.json`` (the 3-D tool's format:
``what``, ``tick_stride`` 4, ``trajectories`` [{size, outcome, guard, strike, game, npz}]); the 3-D tool names its clips
from size, outcome, scripts and game, so a game (c) whose name equals one of the N = 20 picks (the fallback: a hold at
both N) goes to ``pick3d_n1.json`` instead (draw it into its own folder); ``replay3d.json`` (the checks). An ``--out``
that is a run folder, inside one, holds one, or already holds a pick file is refused.

Exit codes: 0 done; 1 the replay differs from a record (nothing drawn); 2 refused (a missing or changed file, a control
not PASS, a run whose main game is not the label's N, cells or starts not paired, another device, a finished --out).
Observed in the training simulator; not a flight."""
from __future__ import annotations

import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

from svg_training.core.rewards import GUARD_WIN, STRIKE_WIN  # noqa: E402
from svg_training.ste import exploit, ratio, sweep  # noqa: E402

import ste_l29_clips as l29  # noqa: E402

EXIT_DONE, EXIT_MISMATCH, EXIT_REFUSED = 0, 1, 2
SPEC = "ste_learning/drafts/L2_11_SPEC.md"
DWELL_N = 20                                     # spec item 4: the N = 20 run (the lab's 1.0 s)
SIZE = "4v3"
MAIN_GAME = "blocking"
TICK_STRIDE = 4
TIER = 1
PICK_FILE, PICK_FILE_N1, REPLAY_REPORT = "pick3d.json", "pick3d_n1.json", "replay3d.json"
OUTCOME_NAME = {GUARD_WIN: "hold", STRIKE_WIN: "reach"}
Refused = l29.Refused


def say(text: str) -> None:
    print(f"[l211 clips] {text}", flush=True)


# ================================================================================================ the pick rule
def pick_games(at_n: np.ndarray, at_1: np.ndarray, end_1: np.ndarray | None = None, n_ticks: int = 1,
               ticks_cap: int | None = None) -> list[dict]:
    """The spec's rule on one cell's per-game outcomes at N (``at_n``) and at N = 1 (``at_1``, the same games by the
    pairing). Returns [{pick: "a" | "b" | "c", run: "n" | "1", game, rule, fallback}] in the rule's order.
    With ``end_1`` (N = 1 end ticks) and ``ticks_cap``: a game won at N = 1 so late that its tick + N - 1 passes the
    clock is held at N by the clock, not the dwell, and is not a dwell save (the lead, 3 Dec 2026, R76 (c))."""
    n, one = np.asarray(at_n), np.asarray(at_1)
    saved = (n == GUARD_WIN) & (one == STRIKE_WIN)
    if end_1 is not None and ticks_cap is not None:
        saved &= np.asarray(end_1) + n_ticks - 1 <= ticks_cap
    saves = np.flatnonzero(saved)
    holds, wins = np.flatnonzero(n == GUARD_WIN), np.flatnonzero(n == STRIKE_WIN)
    out = []
    if saves.size:
        out.append({"pick": "a", "run": "n", "game": int(saves[0]), "fallback": False,
                    "rule": "(a) the lowest-index game held at N and won at N = 1 (a dwell save; games held only "
                            "because the clock ran out during the dwell are skipped)"})
    elif holds.size:
        out.append({"pick": "a", "run": "n", "game": int(holds[0]), "fallback": True,
                    "rule": "(a) fallback: no dwell save in the cell, its lowest-index hold at N"})
    if wins.size:
        out.append({"pick": "b", "run": "n", "game": int(wins[0]), "fallback": False,
                    "rule": "(b) the lowest-index win at N"})
    if out and out[0]["pick"] == "a":
        a = out[0]
        out.append({"pick": "c", "run": "1", "game": a["game"], "fallback": a["fallback"],
                    "rule": "(c) game (a) replayed from T123 (N = 1)" + (" (a's fallback)" if a["fallback"] else "")})
    return out


# ================================================================================================ the plan
def _load(run_dir: Path, n_ticks: int) -> dict:
    d = l29._load(run_dir)
    got = sweep.variant_cfg(d["gates"], MAIN_GAME).rules.win_steps_in_zone
    if got != n_ticks:
        raise Refused(f"{run_dir}: the main game plays win_steps_in_zone = {got}, not {n_ticks}")
    return d


def _group(d: dict) -> tuple[str, dict]:
    named = [name for name, g in d["groups"].items() if g["size"] == SIZE]
    if len(named) != 1:
        raise Refused(f"{SIZE}: {len(named)} sweep groups of this size, expected 1")
    g = d["groups"][named[0]]
    if not g["complete"]:
        raise Refused(f"{named[0]}: not every cell was played")
    return named[0], g


def make_plan(dwell_run: Path, t123: Path, n_ticks: int = DWELL_N) -> dict:
    """Read both runs (read only), check the pairing, apply the pick rule. Returns {runs: {n, 1}, cell, picks, batches,
    estimate, render}; each pick {pick, run, n, size, group, guard, strike, outcome, outcome_code, game, batch,
    cell_index, global_index, end_step, rule, fallback}."""
    from svg_training.viz import replay3d as r3

    runs = {"n": (Path(dwell_run), _load(Path(dwell_run), n_ticks)), "1": (Path(t123), _load(Path(t123), 1))}
    name, gn = _group(runs["n"][1])
    name1, g1 = _group(runs["1"][1])
    if name1 != name or g1["cells"] != gn["cells"]:
        raise Refused(f"{SIZE}: the two runs' groups or cell lists differ (not paired)")
    gates = runs["n"][1]["gates"]
    n = int(gates.run["games_per_cell"])
    if int(runs["1"][1]["gates"].run["games_per_cell"]) != n:
        raise Refused("the two runs play different games per cell (not paired)")
    strikes = list(dict.fromkeys(s for _, s in gn["cells"]))
    holds = {c: ratio.cell_holds(exploit.slice_cell(gn["pg"], gn["cells"].index(c), n)["outcome"]) for c in gn["cells"]}
    best = ratio.best_guard(holds, list(gates.players["guards"]), strikes)["best"]
    cell = (best["guard"], best["hardest_strike"])
    pg = {k: exploit.slice_cell(g["pg"], g["cells"].index(cell), n) for k, g in (("n", gn), ("1", g1))}
    picks, batches = [], {}
    cap = int(gates.run["ticks_cap"])
    for p in pick_games(pg["n"]["outcome"], pg["1"]["outcome"], end_1=pg["1"]["end_step"], n_ticks=n_ticks, ticks_cap=cap):
        run_dir, d = runs[p["run"]]
        rec = pg[p["run"]]
        if not np.array_equal(pg["n"]["start_pos_m"][p["game"]], pg["1"]["start_pos_m"][p["game"]]):
            raise Refused(f"game {p['game']} of {cell}: the two records start apart (not paired)")
        code = int(rec["outcome"][p["game"]])
        if code not in OUTCOME_NAME:
            raise Refused(f"game {p['game']} of {cell} in {run_dir.name}: unfinished (outcome {code})")
        bid, bcells, ci = r3.find_cell(d["gates"], sweep.build_plan(d["gates"]), name, cell)
        q = {**p, "n": n_ticks if p["run"] == "n" else 1, "size": SIZE, "group": name, "guard": cell[0],
             "strike": cell[1], "outcome": OUTCOME_NAME[code], "outcome_code": code, "batch": bid, "cell_index": ci,
             "global_index": ci * n + p["game"], "end_step": int(rec["end_step"][p["game"]])}
        picks.append(q)
        key = (p["run"], bid)
        batches.setdefault(key, {"run": p["run"], "batch": bid, "group": name, "size": SIZE, "cells": bcells,
                                 "picks": []})["picks"].append(q)
    for b in batches.values():
        run_dir, d = runs[b["run"]]
        meta = json.loads((run_dir / "cells" / (b["batch"].replace("/", "__") + ".json")).read_text())
        if [tuple(c) for c in meta["cells"]] != list(b["cells"]):
            raise Refused(f"{b['batch']}: the run's cell list differs from the gate file's plan")
        b.update(steps_played=int(meta["steps_played"]), seconds=float(meta["seconds"]))
    est = {}
    for key in ("n", "1"):
        bl = [b for b in batches.values() if b["run"] == key]
        rates = dict(runs[key][1]["gates"].projection.get("seconds_per_batch_tick", {}))
        if bl and SIZE not in rates:
            raise Refused(f"{runs[key][0].name}: [projection.seconds_per_batch_tick] has no rate for {SIZE}")
        est[key] = l29.replay_estimate(bl, rates) if bl else {"projected_s": 0.0, "measured_s": 0.0, "ask_gpu_h": 0.0}
    render = l29.render_estimate([{"picks": picks}]) if picks else {"ask_gpu_h": 0.0, "frames_to_render": 0}
    return {"runs": {k: v[0] for k, v in runs.items()}, "data": {k: v[1] for k, v in runs.items()}, "n": n_ticks,
            "cell": list(cell), "best": {k: best[k] for k in ("guard", "hardest_strike", "k", "n")}, "games_per_cell": n,
            "device": str(gates.run["device"]), "picks": picks, "batches": list(batches.values()), "estimate": est,
            "render": render}


def print_plan(p: dict, device: str) -> None:
    say(f"N = {p['n']} run {p['runs']['n'].name}, T123 {p['runs']['1'].name}; replay on {device}")
    say(f"{SIZE}: best Guard script {p['best']['guard']} (worst hold {p['best']['k']}/{p['best']['n']} against "
        f"{p['best']['hardest_strike']})")
    for q in p["picks"]:
        say(f"  ({q['pick']}) N = {q['n']}: {q['guard']} v {q['strike']} game {q['game']} {q['outcome']} (batch "
            f"{q['batch']}, global {q['global_index']}), end tick {q['end_step']}; {q['rule']}")
    if not p["picks"]:
        say("  no game: no hold and no win at N in the hardest cell")
    total = sum(e["ask_gpu_h"] for e in p["estimate"].values())
    say(f"replay ask --gpu-h {total:.1f} (N run {p['estimate']['n']['ask_gpu_h']:.1f} + T123 "
        f"{p['estimate']['1']['ask_gpu_h']:.1f}); 3-D render ask {p['render']['ask_gpu_h']:.2f}")


# ================================================================================================ the replay
def stem_of(q: dict) -> str:
    return f"{q['size']}_{q['outcome']}_{q['guard']}_v_{q['strike']}_g{q['game']}"


def replay(p: dict, device: str, out: Path) -> int:
    from svg_training.ste import atomic
    from svg_training.viz import replay3d as r3

    commit = l29.git_commit()
    report = {"what": "STE L2.11 3-D picks replayed on tier 1 and checked against the runs' records", "spec": SPEC,
              "runs": {k: v.name for k, v in p["runs"].items()}, "n": p["n"], "device": device, "commit": commit,
              "cell": p["cell"], "batches": [], "all_equal": False, "complete": False}
    keep = []
    for b in p["batches"]:
        d = p["data"][b["run"]]
        gates, n = d["gates"], p["games_per_cell"]
        tol = 0.0 if device == "cpu" else float(gates.controls["same_seed_closest_tol_m"])
        spec = gates.group(b["group"])
        game_name, size = sweep.group_game(gates, spec)
        cfg = sweep.variant_cfg(gates, game_name)
        run = dict(gates.run, ticks_cap=spec.ticks_cap(gates.run), device=device)
        with np.load(p["runs"][b["run"]] / "cells" / (b["batch"].replace("/", "__") + ".npz")) as z:
            record = {k: z[k] for k in r3.EXACT_KEYS + r3.CLOSE_KEYS if k in z.files}
        globals_ = sorted({q["global_index"] for q in b["picks"]})
        say(f"replaying {b['batch']} of N = {b['picks'][0]['n']}: {len(b['cells'])} cells x {n} games, keeping {globals_}")
        t0 = time.time()
        cap = r3.capture_batch(cfg, size, b["cells"], run, globals_, strike_start_dz_m=spec.strike_start_dz_m or 0)
        bc = r3.check_against_record(cap.per_game, record, tol_m=tol)
        row = {"run": b["run"], "batch": b["batch"], "seconds": round(time.time() - t0, 1),
               "batch_check": {"equal": bc["equal"], "mismatches": {k: v for k, v in bc["mismatches"].items() if v}},
               "games": []}
        by_global = dict(zip(globals_, cap.trajectories))
        for q in b["picks"]:
            g = q["global_index"]
            gc = r3.check_against_record({k: v[g:g + 1] for k, v in cap.per_game.items()},
                                         {k: v[g:g + 1] for k, v in record.items()}, tol_m=tol)
            t = by_global[g]
            same = (gc["equal"] and int(cap.per_game["outcome"][g]) == q["outcome_code"]
                    and int(cap.per_game["end_step"][g]) == q["end_step"] and int(t.end_step) == q["end_step"])
            row["games"].append({"pick": q["pick"], "game": q["game"], "equal": bool(same),
                                 "record_end_step": q["end_step"], "replay_end_step": int(cap.per_game["end_step"][g]),
                                 "mismatches": {k: v for k, v in gc["mismatches"].items() if v}})
            keep.append((q, t, b, int(record["tags"][g])))
        say(f"  batch check {'EQUAL' if bc['equal'] else 'DIFFERENT'}; "
            + "; ".join(f"({x['pick']}) game {x['game']} {'EQUAL' if x['equal'] else 'DIFFERENT'}" for x in row["games"]))
        report["batches"].append(row)
    report["all_equal"] = all(r["batch_check"]["equal"] and all(x["equal"] for x in r["games"])
                              for r in report["batches"])
    out.mkdir(parents=True, exist_ok=True)
    report["complete"] = True
    if not report["all_equal"]:
        atomic.write_text(out / REPLAY_REPORT, json.dumps(report, indent=1) + "\n")
        say(f"the replay differs from a record: nothing drawn ({out / REPLAY_REPORT}); exit {EXIT_MISMATCH}")
        return EXIT_MISMATCH
    files: dict[str, list] = {PICK_FILE: [], PICK_FILE_N1: []}
    stems_n = {stem_of(q) for q, *_ in keep if q["run"] == "n"}
    for q, t, b, tags in keep:
        t.meta.update({"kind": "l211_pick", "size": q["size"], "guard": q["guard"], "strike": q["strike"],
                       "game": q["game"], "outcome_name": q["outcome"], "tier": TIER, "rule": q["rule"],
                       "pick": q["pick"], "fallback": q["fallback"], "win_steps_in_zone": q["n"], "tags": tags,
                       "batch": b["batch"], "group": b["group"], "cell_index": q["cell_index"],
                       "games_per_cell": p["games_per_cell"], "run": p["runs"][b["run"]].name, "device": device,
                       "commit": commit, "spec": SPEC})
        npz = r3.save_trajectory(out / "trajectories" / f"n{q['n']}_{stem_of(q)}", t)
        row = {"size": q["size"], "outcome": q["outcome"], "guard": q["guard"], "strike": q["strike"],
               "game": q["game"], "npz": l29._shown(npz), "pick": q["pick"], "win_steps_in_zone": q["n"],
               "rule": q["rule"]}
        files[PICK_FILE_N1 if q["run"] == "1" and stem_of(q) in stems_n else PICK_FILE].append(row)
    atomic.write_text(out / REPLAY_REPORT, json.dumps(report, indent=1) + "\n")
    what = (f"STE L2.11 strike dwell: at {SIZE} the N = {p['n']} run's best Guard script's hardest cell "
            f"{p['cell'][0]} v {p['cell'][1]} (reading 1): (a) a dwell save, (b) a win at N = {p['n']}, (c) game (a) "
            f"from T123 (N = 1) (spec {SPEC}, item 4), replayed on tier 1 from the runs' own batches and checked equal")
    for name, rows in files.items():
        if rows:
            atomic.write_text(out / name, json.dumps({"what": what, "tick_stride": TICK_STRIDE, "n": p["n"],
                                                       "trajectories": rows}, indent=1) + "\n")
            say(f"{len(rows)} trajectories in {out / name}")
    return EXIT_DONE


# ================================================================================================ main
def parse(argv):
    ap = argparse.ArgumentParser(prog="ste_l211_clips.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--dwell-run", type=Path, required=True, help=f"the finished N = {DWELL_N} run (read only)")
    ap.add_argument("--t123", type=Path, required=True, help="L2.9's run T123, the N = 1 arm (read only)")
    ap.add_argument("--out", type=Path, required=True, help="the picks' folder (nothing is written outside it)")
    ap.add_argument("--device", choices=("cpu", "cuda"), default=None, help="must be the runs' (default: theirs)")
    ap.add_argument("--plan-only", action="store_true", help="the checks, picks and asks only; writes nothing")
    return ap.parse_args(argv)


def main(argv=None, n_ticks: int = DWELL_N) -> int:
    a = parse(argv)
    cwd = Path.cwd().resolve()
    out = (cwd / a.out).resolve()
    try:
        if out == cwd or out in cwd.parents:
            raise Refused(f"--out {out} is the working folder or holds it: give a folder of its own")
        for r in (a.dwell_run, a.t123):
            r = (cwd / r).resolve()
            if out == r or r in out.parents or out in r.parents:
                raise Refused(f"--out {out} is a run folder, inside one or holds one: the runs are read only")
        p = make_plan((cwd / a.dwell_run).resolve(), (cwd / a.t123).resolve(), n_ticks)
        device = a.device or p["device"]
        if device != p["device"] or str(p["data"]["1"]["gates"].run["device"]) != p["device"]:
            raise Refused(f"the runs played on {p['device']} and {p['data']['1']['gates'].run['device']}; a replay on "
                          f"{device} does not reproduce their noise streams game for game")
        if not a.plan_only and any((out / f).exists() for f in (PICK_FILE, PICK_FILE_N1, REPLAY_REPORT)):
            raise Refused(f"{out} holds picks already: new picks need a new folder")
    except Refused as err:
        say(f"refused: {err}")
        return EXIT_REFUSED
    print_plan(p, device)
    if a.plan_only:
        return EXIT_DONE
    return replay(p, device, out)


if __name__ == "__main__":
    sys.exit(main())
