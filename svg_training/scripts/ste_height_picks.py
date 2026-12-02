#!/usr/bin/env python
"""Height clips (owner request, 2 Dec 2026: the 3-D clips looked flat; clips that show height): the pick file of five
height games from tier-1 runs with position noise, replayed from the runs' own recorded batches and checked equal to the
record, in the pick format ``scripts/ste_clips3d_picks.py`` draws. Visual tooling: no gate, no record, no ledger row.

    unset PYTHONPATH
    # CPU, writes nothing: the checks, the cells, the qualifying games, what replays on which device, the asks
    PYTHONPATH=source <python> scripts/ste_height_picks.py --source l210_tier1=runs/<L2.10 tier-1 run> \\
        --source l29_main=runs/<L2.9 main run> --out <folder> --plan-only
    # the picks whose run was recorded on the CPU (exact on the CPU, no GPU):
    CUDA_VISIBLE_DEVICES="" PYTHONPATH=source <python> scripts/ste_height_picks.py --source ... --out <folder>
    # the picks whose run was recorded on CUDA (a GPU job, through the launcher; adds them to the same pick file):
    scripts/ste_job.py launch ... -- env PYTHONPATH=source <python> scripts/ste_height_picks.py --source ... \\
        --out <folder> --device cuda

**The picks** (:data:`PICKS`, fixed before any trajectory was looked at): (a) 2v1 guard_mirror_z v strike_high, a hold;
(b) 2v1 guard_mirror_z v strike_low, a hold; (c) 2v1 guard_mirror (the level parent) v strike_high, a reach; (d) 4v3
guard_mark_edge_z v strike_high and (e) 4v3 guard_mark_edge_z v strike_low, a hold, or if the cell has none its longest
games (the largest recorded end tick). Each from the noise-on main arm of its source run (L2.10 tier 1 ``m2v1``: CPU;
L2.9 main ``r4v3``: CUDA, the only noise-on tier-1 run that played guard_mark_edge_z at 4v3).

**The rule** (:func:`choose`, by code, not by eye): among the qualifying games of the cell (the record's games with the
wanted outcome; with none, for (d) and (e), the games with the longest end tick), the game with the largest height
movement: per drone, the range of its height (max z - min z) over the ticks it is in the game; the game's movement is
the largest of its drones' ranges; ties go to the larger sum of the drones' ranges, then to the lower game index. Every
qualifying game is played again (kept tick by tick) so that its height can be measured.

**The replay.** A game cannot be played alone (the position noise is drawn per batch and the safety filter's early stop
is batch-wide), so each picked cell's whole recorded batch is played again (``viz/replay3d.capture_batch``: the same
group, cells, seed, tick cap and Strike start offset, on the run's device) and every game of the batch must equal the
record (outcome, end tick, tags, Strike drones left and start positions exactly; the closest approach within the gate
file's same-seed tolerance, 0 on the CPU). A run recorded on another device than ``--device`` is not replayed: its picks
are listed as ``pending`` in the pick file, and a later run with that ``--device`` into the same ``--out`` adds them
(the picks already made are kept as they are). Anything not equal: exit 1, ``height_replay.json`` says where, nothing
else written.

**Writes** (only inside ``--out``): ``trajectories/<size>_<outcome>_<guard>_v_<strike>_g<game>.npz`` + ``.json`` (the
picked games, ``viz/replay3d`` format; meta: the pick, the rule, the record's tags, the drones' height ranges),
``picks.json`` (``what``, ``tick_stride`` 4, ``trajectories`` [{size, outcome, guard, strike, game, npz, ...}] as
``scripts/ste_clips3d_picks.py`` reads it, the rule, ``pending``) and ``height_replay.json`` (the checks and each cell's
qualifying games with their height movement). Exit codes: 0 done; 1 the replay differs from the record; 2 refused (a
missing or changed file, a control not PASS, a pick made already, an --out at a run folder). Observed in the training
simulator; not a flight."""
from __future__ import annotations

import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True           # nothing beside the scripts: no __pycache__

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

from svg_training.core.game_config import TICK_S  # noqa: E402
from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN  # noqa: E402
from svg_training.ste import sweep  # noqa: E402

EXIT_DONE, EXIT_MISMATCH, EXIT_REFUSED = 0, 1, 2
PICK_FILE, REPLAY_REPORT = "picks.json", "height_replay.json"
TICK_STRIDE = 4                                  # holds drawn every 4th tick in the 2x MP4 (as L2.9 and L2.10)
TIER = 1
OUTCOME_CODE = {"hold": GUARD_WIN, "reach": STRIKE_WIN}
OUTCOME_NAME = {GUARD_WIN: "hold", STRIKE_WIN: "reach"}
LONGEST = "longest"
RULE = ("among the cell's qualifying games (the recorded games with the wanted outcome; for (d) and (e), with no hold, "
        "the games with the longest recorded end tick), the largest height movement: per drone the range of its height "
        "(max z - min z) over the ticks it is in the game, the game's movement = the largest drone range; ties: the "
        "larger sum of the drone ranges, then the lower game index")
# (label, source run name, sweep group, Guard script, Strike script, wanted outcome, else): fixed 2 Dec 2026 (owner's
# list) before any trajectory was looked at
PICKS = (
    {"label": "a", "source": "l210_tier1", "group": "m2v1", "guard": "guard_mirror_z", "strike": "strike_high",
     "want": "hold", "else": None},
    {"label": "b", "source": "l210_tier1", "group": "m2v1", "guard": "guard_mirror_z", "strike": "strike_low",
     "want": "hold", "else": None},
    {"label": "c", "source": "l210_tier1", "group": "m2v1", "guard": "guard_mirror", "strike": "strike_high",
     "want": "reach", "else": None},
    {"label": "d", "source": "l29_main", "group": "r4v3", "guard": "guard_mark_edge_z", "strike": "strike_high",
     "want": "hold", "else": LONGEST},
    {"label": "e", "source": "l29_main", "group": "r4v3", "guard": "guard_mark_edge_z", "strike": "strike_low",
     "want": "hold", "else": LONGEST},
)


class Refused(Exception):
    """Bad input: the message names the first problem (exit 2, nothing written)."""


def say(text: str) -> None:
    print(f"[height picks] {text}", flush=True)


# ================================================================================================ the rule
def qualifying(outcome: np.ndarray, end_step: np.ndarray, want: str, fallback: str | None) -> tuple[list[int], str]:
    """(game indices of one cell that qualify, which branch). ``outcome`` and ``end_step`` [n]: the record's. The games
    with the wanted outcome ("hold" or "reach"); with none and ``fallback`` "longest", the finished games with the
    largest end tick ("longest"); else none."""
    o, e = np.asarray(outcome), np.asarray(end_step)
    hit = np.flatnonzero(o == OUTCOME_CODE[want])
    if hit.size:
        return [int(i) for i in hit], want
    if fallback == LONGEST:
        done = np.flatnonzero(o != RUNNING)
        if done.size:
            top = e[done].max()
            return [int(i) for i in done if e[i] == top], LONGEST
    elif fallback is not None:
        raise ValueError(f"fallback {fallback!r}: None or {LONGEST!r}")
    return [], "none"


def z_ranges_m(pos_m: np.ndarray, alive: np.ndarray) -> np.ndarray:
    """[M] per drone: max z - min z over the ticks it is in the game (``pos_m`` [T+1, M, 3], ``alive`` [T+1, M]); 0 for
    a drone never in the game."""
    z = np.asarray(pos_m, float)[..., 2]
    a = np.asarray(alive, bool)
    hi = np.where(a, z, -np.inf).max(axis=0)
    lo = np.where(a, z, np.inf).min(axis=0)
    return np.where(a.any(axis=0), hi - lo, 0.0)


def height_score(pos_m: np.ndarray, alive: np.ndarray) -> tuple[float, float]:
    """(the largest drone's height range, the sum of the drones' ranges) of one game, in m."""
    r = z_ranges_m(pos_m, alive)
    return float(r.max()), float(r.sum())


def choose(games: list[int], scores: list[tuple[float, float]]) -> int:
    """The game of ``games`` with the largest (movement, sum) score; ties to the lower game index."""
    if not games:
        raise ValueError("no qualifying game")
    best = min(range(len(games)), key=lambda i: (-scores[i][0], -scores[i][1], games[i]))
    return games[best]


# ================================================================================================ the runs
def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_source(name: str, run_dir: Path) -> dict:
    """A finished sweep run, read only: the pinned gate file, every control PASS (the same-seed one among them), not
    stopped, drawn starts, game files unchanged."""
    run_dir = Path(run_dir)
    for f in ("gates.toml", "gates.sha256", "results.json", "controls.json"):
        if not (run_dir / f).is_file():
            raise Refused(f"{name}: {run_dir / f} missing")
    if _sha(run_dir / "gates.toml") != (run_dir / "gates.sha256").read_text().strip():
        raise Refused(f"{name}: {run_dir / 'gates.toml'} does not have its pinned sha256")
    try:
        gates = sweep.load_gates(run_dir / "gates.toml")
    except (OSError, ValueError, KeyError) as err:
        raise Refused(f"{name}: {err}") from err
    controls = json.loads((run_dir / "controls.json").read_text())
    bad = {k: v.get("status") for k, v in controls.items() if v.get("status") != "PASS"}
    if bad or "ctl_same_seed" not in controls:
        raise Refused(f"{name}: controls not PASS: {bad or 'ctl_same_seed missing'} (the replay needs the noise stream "
                      f"to repeat from the seed)")
    if json.loads((run_dir / "results.json").read_text()).get("stopped"):
        raise Refused(f"{name}: the run stopped: not read")
    if gates.reference is not None:
        raise Refused(f"{name}: the gate file plays a reference's starts: capture_batch replays drawn starts only")
    if sweep.position_noise(gates) != "on":
        raise Refused(f"{name}: position noise is not on in {run_dir / 'gates.toml'}")
    problems = sweep.game_file_problems(gates)
    if problems:
        raise Refused(f"{name}: game files changed since the run: " + "; ".join(problems))
    return {"name": name, "run_dir": run_dir, "gates": gates, "device": str(gates.run["device"]),
            "plan": sweep.build_plan(gates), "n": int(gates.run["games_per_cell"])}


def make_plan(sources: dict, picks=None) -> dict:
    """Per pick: its source, batch, cell index and the record's qualifying games. Returns {picks: [...], batches:
    {(source, batch): {...}}}."""
    from svg_training.viz import replay3d as r3

    out, batches = [], {}
    for p in (PICKS if picks is None else picks):
        if p["source"] not in sources:
            raise Refused(f"pick ({p['label']}) needs --source {p['source']}=<run folder>")
        src = sources[p["source"]]
        gates, n = src["gates"], src["n"]
        spec = gates.group(p["group"])
        if spec.role != sweep.ROLE_SWEEP:
            raise Refused(f"pick ({p['label']}): {p['group']} is not a sweep group of {src['name']}")
        game_name, size = sweep.group_game(gates, spec)
        if game_name in set(gates.run.get("noiseless_game_files", [])):
            raise Refused(f"pick ({p['label']}): {p['group']} plays a noiseless game file")
        cell = (p["guard"], p["strike"])
        try:
            bid, bcells, ci = r3.find_cell(gates, src["plan"], p["group"], cell)
        except KeyError as err:
            raise Refused(f"pick ({p['label']}): {err}") from err
        stem = src["run_dir"] / "cells" / bid.replace("/", "__")
        if not stem.with_suffix(".npz").is_file() or not stem.with_suffix(".json").is_file():
            raise Refused(f"pick ({p['label']}): {stem}.npz/.json missing")
        meta = json.loads(stem.with_suffix(".json").read_text())
        if [tuple(c) for c in meta["cells"]] != list(bcells):
            raise Refused(f"{bid}: the run's cell list differs from the gate file's plan")
        with np.load(stem.with_suffix(".npz")) as d:
            sl = slice(ci * n, (ci + 1) * n)
            outcome, end = d["outcome"][sl], d["end_step"][sl]
        games, branch = qualifying(outcome, end, p["want"], p["else"])
        if not games:
            raise Refused(f"pick ({p['label']}): {p['guard']} v {p['strike']} has no {p['want']}"
                          + (" and no finished game" if p["else"] else ""))
        key = (p["source"], bid)
        b = batches.setdefault(key, {"source": p["source"], "batch": bid, "group": p["group"], "size": size,
                                     "game_name": game_name, "cells": bcells, "device": src["device"],
                                     "steps_played": int(meta["steps_played"]), "seconds": float(meta["seconds"]),
                                     "picks": []})
        q = {**p, "size": size, "batch": bid, "cell_index": ci, "games": games, "branch": branch,
             "record_counts": {"holds": int((outcome == GUARD_WIN).sum()),
                               "reaches": int((outcome == STRIKE_WIN).sum()), "games": int(n)}}
        b["picks"].append(q)
        out.append(q)
    return {"picks": out, "batches": batches}


def replay_ask(b: dict, sources: dict) -> dict:
    """Wall time of replaying batch ``b``: the run's own measured seconds and, where the gate file has one, its
    projection rate (s per batch tick); the GPU-hour ask (projected or measured x 1.5, x 1.1 + 600 s, up to 0.1 h)."""
    gates = sources[b["source"]]["gates"]
    rates = dict(gates.projection.get("seconds_per_batch_tick", {})) if gates.projection else {}
    projected = b["steps_played"] * float(rates[b["size"]]) if b["size"] in rates else 1.5 * b["seconds"]
    return {"measured_s": b["seconds"], "projected_s": round(projected, 1),
            "ask_gpu_h": float(np.ceil((max(projected, 1.5 * b["seconds"]) * 1.1 + 600) / 360) / 10)}


# ================================================================================================ the replay
def git_commit() -> str:
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


def _shown(path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(Path(path).resolve())


def replay_batch(b: dict, src: dict, device: str) -> tuple[dict, dict]:
    """Play batch ``b`` again on ``device`` keeping every qualifying game of its picks; check the batch and each kept
    game against the record. Returns (report row, {label: chosen (game, trajectory, scores...)})."""
    from svg_training.viz import replay3d as r3

    gates, n = src["gates"], src["n"]
    spec = gates.group(b["group"])
    cfg = sweep.variant_cfg(gates, b["game_name"])
    run = dict(gates.run, ticks_cap=spec.ticks_cap(gates.run), device=device)
    tol = 0.0 if device == "cpu" else float(gates.controls["same_seed_closest_tol_m"])
    with np.load(src["run_dir"] / "cells" / (b["batch"].replace("/", "__") + ".npz")) as d:
        record = {k: d[k] for k in r3.EXACT_KEYS + r3.CLOSE_KEYS if k in d.files}
    keep = sorted({q["cell_index"] * n + g for q in b["picks"] for g in q["games"]})
    say(f"replaying {src['name']} {b['batch']}: {len(b['cells'])} cells x {n} games on {device}, keeping {len(keep)} "
        f"qualifying games")
    t0 = time.time()
    cap = r3.capture_batch(cfg, b["size"], b["cells"], run, keep, strike_start_dz_m=spec.strike_start_dz_m or 0)
    seconds = time.time() - t0
    bc = r3.check_against_record(cap.per_game, record, tol_m=tol)
    by_global = dict(zip(keep, cap.trajectories))
    row = {"source": src["name"], "run": src["run_dir"].name, "batch": b["batch"], "group": b["group"],
           "size": b["size"], "game_file": b["game_name"], "device": device, "tolerance_m": tol,
           "games_compared": int(len(b["cells"]) * n), "seconds": round(seconds, 1),
           "batch_check": {"equal": bc["equal"], "mismatches": {k: v for k, v in bc["mismatches"].items() if v}},
           "picks": []}
    chosen = {}
    for q in b["picks"]:
        scores, equal = [], True
        for g in q["games"]:
            gi = q["cell_index"] * n + g
            t = by_global[gi]
            gc = r3.check_against_record({k: v[gi:gi + 1] for k, v in cap.per_game.items()},
                                         {k: v[gi:gi + 1] for k, v in record.items()}, tol_m=tol)
            equal &= bool(gc["equal"] and int(t.end_step) == int(record["end_step"][gi])
                          and int(t.outcome) == int(record["outcome"][gi]))
            scores.append(height_score(t.pos_m, t.alive))
        game = choose(q["games"], scores)
        gi = q["cell_index"] * n + game
        t = by_global[gi]
        ranked = sorted(zip(q["games"], scores), key=lambda x: (-x[1][0], -x[1][1], x[0]))
        row["picks"].append({"label": q["label"], "guard": q["guard"], "strike": q["strike"], "branch": q["branch"],
                             "qualifying": len(q["games"]), "all_equal": equal, "chosen": game,
                             "top5": [{"game": g, "movement_m": round(s[0], 3), "sum_m": round(s[1], 3)}
                                      for g, s in ranked[:5]],
                             "movement_m_quartiles": [round(float(v), 3) for v in
                                                      np.percentile([s[0] for s in scores], [0, 25, 50, 75, 100])]})
        chosen[q["label"]] = {"pick": q, "game": game, "global_index": gi, "trajectory": t,
                              "tags": int(record["tags"][gi]), "score": scores[q["games"].index(game)],
                              "equal": equal}
        say(f"  ({q['label']}) {q['guard']} v {q['strike']}: {len(q['games'])} qualifying ({q['branch']}), "
            f"{'all EQUAL' if equal else 'DIFFERENT'}; chosen game {game}, movement "
            f"{scores[q['games'].index(game)][0]:.2f} m")
    say(f"  batch check {'EQUAL' if bc['equal'] else 'DIFFERENT ' + str(row['batch_check']['mismatches'])} "
        f"({seconds:.0f} s)")
    row["equal"] = bool(bc["equal"] and all(x["all_equal"] for x in row["picks"]))
    return row, chosen


def stem_of(size: str, outcome: str, guard: str, strike: str, game: int) -> str:
    return f"{size}_{outcome}_{guard}_v_{strike}_g{game}"


def pick_row(c: dict, src: dict, out: Path, device: str, commit: str) -> dict:
    """Save the chosen trajectory (meta: the pick, the rule, the record's tags, the height ranges) and return its row of
    the pick file."""
    from svg_training.viz import replay3d as r3

    q, t, game = c["pick"], c["trajectory"], c["game"]
    outcome = OUTCOME_NAME[int(t.outcome)]
    ranges = [round(float(v), 3) for v in z_ranges_m(t.pos_m, t.alive)]
    zmin = [round(float(v), 3) for v in np.where(t.alive, t.pos_m[..., 2], np.inf).min(axis=0)]
    zmax = [round(float(v), 3) for v in np.where(t.alive, t.pos_m[..., 2], -np.inf).max(axis=0)]
    rule = (f"({q['label']}) {q['guard']} v {q['strike']}: "
            + (f"the {q['want']}s" if q["branch"] == q["want"] else "no hold: the longest games")
            + f" ({len(q['games'])} of {src['n']}), the largest height movement")
    t.meta.update({"kind": "height_pick", "size": q["size"], "guard": q["guard"], "strike": q["strike"],
                   "game": game, "outcome_name": outcome, "tier": TIER, "rule": rule, "rule_text": RULE,
                   "tags": c["tags"], "batch": q["batch"], "group": q["group"], "cell_index": q["cell_index"],
                   "games_per_cell": src["n"], "run": src["run_dir"].name, "gates_sha256": src["gates"].sha256,
                   "seed": int(src["gates"].run["seed"]), "device": device, "commit": commit,
                   "z_range_m": ranges, "z_min_m": zmin, "z_max_m": zmax})
    stem = stem_of(q["size"], outcome, q["guard"], q["strike"], game)
    npz = r3.save_trajectory(out / "trajectories" / stem, t)
    return {"label": q["label"], "size": q["size"], "outcome": outcome, "guard": q["guard"], "strike": q["strike"],
            "game": game, "npz": _shown(npz), "rule": rule, "source_run": src["run_dir"].name,
            "group": q["group"], "end_tick": int(t.end_step), "end_s": round(t.end_step * TICK_S, 2),
            "tags": c["tags"], "height_movement_m": round(c["score"][0], 3),
            "z_range_m": ranges, "z_min_m": zmin, "z_max_m": zmax,
            "drones": [f"Guard {i}" for i in range(t.guards)] + [f"Strike {i}" for i in range(t.strikes)]}


# ================================================================================================ main
def parse(argv):
    ap = argparse.ArgumentParser(prog="ste_height_picks.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--source", action="append", default=[], metavar="NAME=RUN",
                    help="a source run (repeat): l210_tier1=<L2.10 tier-1 run>, l29_main=<L2.9 main run>")
    ap.add_argument("--out", type=Path, required=True, help="the picks' folder (nothing is written outside it)")
    ap.add_argument("--device", choices=("cpu", "cuda"), default="cpu",
                    help="replay the runs recorded on this device (default cpu); the others stay pending")
    ap.add_argument("--plan-only", action="store_true", help="the checks, cells and asks only; writes nothing")
    return ap.parse_args(argv)


def _what() -> str:
    return ("Height clips (owner request, 2 Dec 2026): five games that show height, from tier-1 runs with position "
            "noise (the main arm), each replayed from its run's own recorded batch and checked equal to the record; "
            "rule: " + RULE)


def main(argv=None) -> int:
    a = parse(argv)
    from svg_training.ste import atomic

    out = Path(a.out).resolve()
    try:
        sources = {}
        for s in a.source:
            name, sep, path = s.partition("=")
            if not sep or not name or not path:
                raise Refused(f"--source {s!r}: give NAME=RUN")
            run = Path(path).resolve()
            if out == run or run in out.parents or out in run.parents:
                raise Refused(f"--out {out} is the run folder {run}, inside it or holds it: the run is read only")
            sources[name] = load_source(name, run)
        p = make_plan(sources)
    except Refused as err:
        say(f"refused: {err}")
        return EXIT_REFUSED
    for q in p["picks"]:
        src = sources[q["source"]]
        now = src["device"] == a.device
        say(f"({q['label']}) {q['size']} {q['guard']} v {q['strike']}, a {q['want']}"
            + (" (else the longest)" if q["else"] else "") + f": {src['run_dir'].name} {q['batch']} cell "
            f"{q['cell_index']}; record {q['record_counts']['holds']} holds, {q['record_counts']['reaches']} reaches "
            f"of {q['record_counts']['games']}; {len(q['games'])} qualifying ({q['branch']}); recorded on "
            f"{src['device']}"
            + ("" if now else f": pending (replay with --device {src['device']})"))
    for b in p["batches"].values():
        ask = replay_ask(b, sources)
        say(f"batch {b['source']} {b['batch']}: {len(b['cells'])} cells x {sources[b['source']]['n']} games, "
            f"{b['steps_played']} ticks, recorded on {b['device']} in {b['seconds']:.0f} s"
            + (f"; GPU ask --gpu-h {ask['ask_gpu_h']:.1f}" if b["device"] == "cuda" else "; CPU, no GPU-h"))
    say(f"rule: {RULE}")
    if a.plan_only:
        return EXIT_DONE
    # what this run replays, what an earlier run made
    old = json.loads((out / PICK_FILE).read_text()) if (out / PICK_FILE).is_file() else None
    done = {r["label"] for r in old["trajectories"]} if old else set()
    if old and not old.get("pending"):
        say(f"refused: {out / PICK_FILE} is complete already: new picks need a new folder")
        return EXIT_REFUSED
    todo = [b for b in p["batches"].values() if b["device"] == a.device]
    again = sorted(done & {q["label"] for b in todo for q in b["picks"]})
    if again:
        say(f"refused: picks {again} are in {out / PICK_FILE} already")
        return EXIT_REFUSED
    if not todo:
        say(f"refused: no picked run was recorded on {a.device}")
        return EXIT_REFUSED
    commit = git_commit()
    report_old = json.loads((out / REPLAY_REPORT).read_text()) if (out / REPLAY_REPORT).is_file() else {"batches": []}
    report = {"what": _what(), "rule": RULE, "commit": commit, "batches": report_old["batches"], "complete": False}
    chosen, rows_now = {}, []
    for b in todo:
        row, ch = replay_batch(b, sources[b["source"]], a.device)
        report["batches"].append(row)
        chosen.update(ch)
        if not row["equal"]:
            out.mkdir(parents=True, exist_ok=True)
            report["complete"] = True
            report["all_equal"] = False
            atomic.write_text(out / REPLAY_REPORT, json.dumps(report, indent=1) + "\n")
            say(f"the replay differs from the record: nothing drawn ({_shown(out / REPLAY_REPORT)}); exit "
                f"{EXIT_MISMATCH}")
            return EXIT_MISMATCH
    out.mkdir(parents=True, exist_ok=True)
    for q in p["picks"]:
        if q["label"] in chosen:
            rows_now.append(pick_row(chosen[q["label"]], sources[q["source"]], out, a.device, commit))
    rows = sorted((old["trajectories"] if old else []) + rows_now, key=lambda r: r["label"])
    made = {r["label"] for r in rows}
    pending = [{"label": q["label"], "size": q["size"], "guard": q["guard"], "strike": q["strike"],
                "source_run": sources[q["source"]]["run_dir"].name, "device": sources[q["source"]]["device"]}
               for q in p["picks"] if q["label"] not in made]
    report.update(complete=True, all_equal=True)
    atomic.write_text(out / REPLAY_REPORT, json.dumps(report, indent=1) + "\n")
    pick = {"what": _what(), "tick_stride": TICK_STRIDE, "rule": RULE,
            "sources": {k: v["run_dir"].name for k, v in sources.items()}, "trajectories": rows, "pending": pending}
    atomic.write_text(out / PICK_FILE, json.dumps(pick, indent=1) + "\n")          # written last
    for r in rows_now:
        say(f"({r['label']}) {r['size']} {r['guard']} v {r['strike']}: game {r['game']}, {r['outcome']} at "
            f"{r['end_s']:.2f} s; z range per drone {r['z_range_m']} m (min {r['z_min_m']}, max {r['z_max_m']})")
    say(f"{len(rows_now)} trajectories and {_shown(out / PICK_FILE)} written"
        + (f"; pending: {[x['label'] for x in pending]}" if pending else ""))
    return EXIT_DONE


if __name__ == "__main__":
    sys.exit(main())
