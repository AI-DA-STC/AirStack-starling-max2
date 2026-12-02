#!/usr/bin/env python
"""STE task L2.9 clips (spec ste_learning/drafts/L2_9_SPEC.md "Videos"; RATIO_TEST_SPEC.md "Clips"): the post-read tool
that picks the extra 2-D games and the 3-D games of a finished L2.9 run by the spec's fixed rules, replays the 3-D games
on tier 1 from the run's own recorded batches, checks them against the record and writes the pick file the 3-D tool
(``scripts/ste_clips3d_picks.py``) draws. Visual tooling: no gate, no record, no ledger row besides the launcher's GPU-h.

    unset PYTHONPATH
    # CPU, writes nothing: the checks, the picks, the batches to replay and the GPU-hour asks
    PYTHONPATH=source <python> scripts/ste_l29_clips.py --run-dir runs/<L2.9 main run> --out <folder> --plan-only
    # the replay (the run's device: cuda), through the launcher; then the 2-D clips on the CPU, no GPU:
    scripts/ste_job.py launch --task L2.9 --name <job> --run-dir <folder> --min-s 300 --gpu-h <ask> -- \\
        env PYTHONPATH=source <python> scripts/ste_l29_clips.py --run-dir <run> --out <folder> --only replay
    CUDA_VISIBLE_DEVICES="" PYTHONPATH=source <python> scripts/ste_l29_clips.py --run-dir <run> --out <folder> --only 2d

**The pick rules (spec "Videos", fixed before the run).** At each of 2v1, 3v2 and 4v3:

- *S*, the best ``_z`` script: maximin among the three ``_z`` Guard scripts only, over every Strike script played at the
  size (reading 1), with the reader's tie rules (``ste/ratio.best_guard``), as for the INFO arms; its *hardest cell* = S
  against its hardest Strike script.
- *3-D games*: (a) the hardest cell's lowest-index held game; (b) its lowest-index reached game; if that cell has no
  reach, instead the parent of S (S without ``_z``) against strike_high: its lowest-index reached game in which a
  reaching Strike drone passed over or under (``ste/ratio.classify_passes``, the gate file's ``[read]`` thresholds),
  else its lowest-index reached game. A cell with no hold gives one game: about six games over the three sizes.
- *Extra 2-D cells*: S against strike_high, strike_low, strike_late_low and strike_late_high, and the parent against
  strike_high; per cell the first reach and the first hold among ``[read] clip_games`` games played on the CPU from the
  clip seed's own starts (never the scoring starts), drawn top-down with the height panel (``viz/replay.render_replay``,
  as the reader's clips and ``scripts/ste_l26_clips.py``).

**The replay.** Position noise is drawn per batch (``models/estimator_effect.py``: one generator per stream over the
whole batch) and the safety filter's early stop is batch-wide, so a single game played in another batch shape does not
reproduce. Each picked game's whole recorded batch is played again (``viz/replay3d.capture_batch``: the same group,
cells, seed, tick cap and Strike start offset, on the run's device; another device is refused) keeping every tick of
the picked games only. Every game of the batch must equal the record (outcome, end tick, tags, Strike drones left and
start positions exactly; the closest approach within the gate file's same-seed tolerance, 0 on the CPU), and each
picked game is compared on its own. Anything not equal: exit 1, ``replay3d.json`` says where, no trajectory and no pick
file are written. Needs every control PASS (``ctl_same_seed`` among them: the noise stream repeats from the seed).

**Writes** (only inside ``--out``): ``trajectories/<size>_<outcome>_<guard>_v_<strike>_g<game>.npz`` + ``.json``
(``viz/replay3d`` format; meta ``size``, ``guard``, ``strike``, ``game`` = the game index in its cell, ``tier`` 1,
``tags`` = the record's tags for the 3-D tool's hold banner),
``pick3d.json`` (``what``, ``tick_stride`` 4, ``trajectories`` [{size, outcome, guard, strike, game, npz}]: the format
``scripts/ste_clips3d_picks.py`` reads; npz paths relative to the working folder, run from ``svg_training/``) and
``replay3d.json`` (the checks); ``videos2d/*.gif`` and ``clips2d.json``. A finished part (its pick file or its 2-D
manifest present) is refused: new clips need a new folder. An ``--out`` that is the run folder, lies inside it or
holds it is refused: the run is read only.

Exit codes: 0 done; 1 the replay differs from the record (nothing drawn); 2 refused (a missing or changed file, a
control not PASS, another device, a finished --out, an --out at the run folder). Observed in the training simulator;
not a flight."""
from __future__ import annotations

import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True           # nothing beside the scripts: no __pycache__

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

from svg_training.core.rewards import GUARD_WIN, STRIKE_WIN  # noqa: E402
from svg_training.ste import exploit, ratio, sweep  # noqa: E402

EXIT_DONE, EXIT_MISMATCH, EXIT_REFUSED = 0, 1, 2
SPEC = "ste_learning/drafts/L2_9_SPEC.md"
SIZES = ("2v1", "3v2", "4v3")                                   # spec "Videos": the R69 sizes
Z_SUFFIX = "_z"
STRIKES_2D = ("strike_high", "strike_low", "strike_late_low", "strike_late_high")
PARENT_STRIKE = "strike_high"                                   # the climber: the pass the _z scripts are meant to stop
TICK_STRIDE = 4                                                 # holds drawn every 4th tick (as L2.10)
TIER = 1
MARGIN, RESERVE_S = 1.1, 600.0                                  # the spec's cap rule (x 1.1 + 600 s, up to 0.1 h)
PICK_FILE, REPLAY_REPORT, CLIPS_2D = "pick3d.json", "replay3d.json", "clips2d.json"
OUTCOME_NAME = {GUARD_WIN: "hold", STRIKE_WIN: "reach"}


class Refused(Exception):
    """Bad input: the message names the first problem (exit 2, nothing written)."""


def say(text: str) -> None:
    print(f"[l29 clips] {text}", flush=True)


# ================================================================================================ the pick rules
def best_z(holds: dict, guards: list[str], strikes: list[str]) -> dict:
    """S: the best ``_z`` Guard script by maximin among the ``_z`` scripts of ``guards`` only (their order) over
    ``strikes``, the reader's tie rules (``ratio.best_guard``). ``holds``: (Guard, Strike) -> ``ratio.rate``. Returns
    the best's row (guard, hardest_strike, k, n, rate, ci, worst_low)."""
    zs = [g for g in guards if g.endswith(Z_SUFFIX)]
    if not any((g, s) in holds for g in zs for s in strikes):
        raise Refused(f"no {Z_SUFFIX} Guard script played among {guards}")
    return ratio.best_guard(holds, zs, list(strikes))["best"]


def parent_of(script: str) -> str:
    """The script a ``_z`` script was made from (``guard_field_z`` -> ``guard_field``)."""
    if not script.endswith(Z_SUFFIX):
        raise ValueError(f"{script!r} is not a {Z_SUFFIX} script")
    return script[: -len(Z_SUFFIX)]


def pick_games(z_outcome: np.ndarray, parent_outcome: np.ndarray, parent_labels: np.ndarray) -> list[dict]:
    """The 3-D games of one size (spec "Videos"). ``z_outcome`` [n]: the hardest cell's per-game outcomes;
    ``parent_outcome`` [n] and ``parent_labels`` [n, S] (``ratio.classify_passes``): the parent against strike_high.
    Returns [{cell: "z" | "parent", outcome: "hold" | "reach", game, rule}] in the rule's order."""
    z = np.asarray(z_outcome)
    out = []
    held, reached = np.flatnonzero(z == GUARD_WIN), np.flatnonzero(z == STRIKE_WIN)
    if held.size:
        out.append({"cell": "z", "outcome": "hold", "game": int(held[0]),
                    "rule": "(a) the hardest cell's lowest-index held game"})
    if reached.size:
        out.append({"cell": "z", "outcome": "reach", "game": int(reached[0]),
                    "rule": "(b) the hardest cell's lowest-index reached game"})
        return out
    p = np.flatnonzero(np.asarray(parent_outcome) == STRIKE_WIN)
    if not p.size:
        return out
    ou = np.isin(np.asarray(parent_labels), (ratio.OVER, ratio.UNDER)).any(axis=1)
    hit = [int(i) for i in p if ou[i]]
    if hit:
        rule = (f"(b) no reach in the hardest cell: the parent against {PARENT_STRIKE}, its lowest-index reached game "
                f"passing over or under")
        out.append({"cell": "parent", "outcome": "reach", "game": hit[0], "rule": rule})
    else:
        rule = (f"(b) no reach in the hardest cell and no over or under reach of the parent against {PARENT_STRIKE}: "
                f"its lowest-index reached game")
        out.append({"cell": "parent", "outcome": "reach", "game": int(p[0]), "rule": rule})
    return out


def cells_2d(s: str, strikes_played: list[str]) -> list[tuple[str, str]]:
    """The extra 2-D cells of one size: S against the four vertical scripts, the parent against strike_high."""
    missing = [x for x in STRIKES_2D if x not in strikes_played]
    if missing:
        raise Refused(f"the extra 2-D cells need {missing}, not played at this size")
    return [(s, x) for x in STRIKES_2D] + [(parent_of(s), PARENT_STRIKE)]


def replay_estimate(batches: list[dict], rates: dict) -> dict:
    """GPU time of replaying ``batches`` ([{size, steps_played, seconds}], the run's own batch records): each batch's
    recorded ticks at the gate file's projection rate (the pilot's seconds per tick x 1.5) and, beside it, the run's
    measured seconds; the ask by the spec's cap rule (projected x MARGIN + RESERVE_S, rounded up to 0.1 h)."""
    projected = sum(int(b["steps_played"]) * float(rates[b["size"]]) for b in batches)
    measured = sum(float(b["seconds"]) for b in batches)
    ask = float(np.ceil((projected * MARGIN + RESERVE_S) / 360) / 10)
    return {"projected_s": projected, "measured_s": measured, "ask_gpu_h": ask, "margin": MARGIN,
            "reserve_s": RESERVE_S}


# ================================================================================================ the plan
def _load(run_dir: Path) -> dict:
    import ste_ratio_read as reader

    for name in ("gates.toml", "gates.sha256", "results.json", "controls.json"):
        if not (run_dir / name).is_file():
            raise Refused(f"{run_dir / name} missing")
    try:
        d = reader.load_run(run_dir)
    except (OSError, ValueError, KeyError) as err:
        raise Refused(f"{run_dir}: {err}") from err
    gates = d["gates"]
    bad = {k: v.get("status") for k, v in d["controls"].items() if v.get("status") != "PASS"}
    if bad or "ctl_same_seed" not in d["controls"]:
        raise Refused(f"controls not PASS: {bad or 'ctl_same_seed missing'} (the replay needs the noise stream to "
                      f"repeat from the seed)")
    if d["results"].get("stopped"):
        raise Refused(f"the run stopped ({d['results']['stopped']}): not read")
    if gates.reference is not None:
        raise Refused("the gate file plays a reference's starts: capture_batch replays drawn starts only")
    problems = sweep.game_file_problems(gates)
    if problems:
        raise Refused("game files changed since the run: " + "; ".join(problems))
    return d


def make_plan(run_dir: Path) -> dict:
    """Read the run (read only) and apply the pick rules. Returns {run, gates_sha256, device, sizes: [{size, group, s,
    parent, hardest_strike, k, n, picks: [...], cells_2d}], batches: [{batch, group, size, cells, steps_played,
    seconds, picks}], estimate}; each pick {size, group, guard, strike, outcome, outcome_code, game, batch, cell_index,
    global_index, end_step, rule}."""
    run_dir = Path(run_dir)
    d = _load(run_dir)
    gates, read, groups = d["gates"], d["read"], d["groups"]
    n = int(gates.run["games_per_cell"])
    plan_groups = sweep.build_plan(gates)
    from svg_training.viz import replay3d as r3
    game0 = sweep.group_game(gates, next(g for g in gates.groups if g.role == sweep.ROLE_SWEEP))[0]
    cfg = sweep.variant_cfg(gates, game0)
    keepout = min(cfg.rules.keepout_guard_m, cfg.rules.keepout_strike_m)
    sizes, batches = [], {}
    for size in SIZES:
        named = [name for name, g in groups.items() if g["size"] == size]
        if len(named) != 1:
            raise Refused(f"{size}: {len(named)} sweep groups of this size in the gate file, expected 1")
        name = named[0]
        g = groups[name]
        if not g["complete"]:
            raise Refused(f"{name}: not every cell was played")
        strikes = list(dict.fromkeys(s for _, s in g["cells"]))

        def cell_pg(cell, g=g):
            if cell not in g["cells"]:
                raise Refused(f"{name}: cell {cell} not played")
            return exploit.slice_cell(g["pg"], g["cells"].index(cell), n)
        holds = {c: ratio.cell_holds(cell_pg(c)["outcome"]) for c in g["cells"] if c[0].endswith(Z_SUFFIX)}
        best = best_z(holds, list(gates.players["guards"]), strikes)
        s, hard = best["guard"], best["hardest_strike"]
        parent = parent_of(s)
        zc, pc = (s, hard), (parent, PARENT_STRIKE)
        ppg = cell_pg(pc)
        labels = ratio.classify_passes(ppg["reached"], ppg["pass_d3_m"], ppg["pass_dh_m"], ppg["pass_dz_m"],
                                       keepout_m=keepout, min_dz_m=float(read["min_dz_m"]),
                                       clear_margin_m=float(read["clear_margin_m"]))
        picks = []
        for p in pick_games(cell_pg(zc)["outcome"], ppg["outcome"], labels):
            cell = zc if p["cell"] == "z" else pc
            bid, bcells, ci = r3.find_cell(gates, plan_groups, name, cell)
            rec = cell_pg(cell)
            picks.append({"size": size, "group": name, "guard": cell[0], "strike": cell[1], "outcome": p["outcome"],
                          "outcome_code": int(rec["outcome"][p["game"]]), "game": p["game"], "batch": bid,
                          "cell_index": ci, "global_index": ci * n + p["game"],
                          "end_step": int(rec["end_step"][p["game"]]), "rule": p["rule"]})
            batches.setdefault(bid, {"batch": bid, "group": name, "size": size, "cells": bcells, "picks": []})
            batches[bid]["picks"].append(picks[-1])
        sizes.append({"size": size, "group": name, "s": s, "parent": parent, "hardest_strike": hard,
                      "k": int(best["k"]), "n": int(best["n"]), "picks": picks, "cells_2d": cells_2d(s, strikes)})
    for b in batches.values():
        meta = json.loads((run_dir / "cells" / (b["batch"].replace("/", "__") + ".json")).read_text())
        if [tuple(c) for c in meta["cells"]] != list(b["cells"]):
            raise Refused(f"{b['batch']}: the run's cell list differs from the gate file's plan")
        b.update(steps_played=int(meta["steps_played"]), seconds=float(meta["seconds"]))
    rates = dict(gates.projection.get("seconds_per_batch_tick", {})) if gates.projection else {}
    missing = sorted({b["size"] for b in batches.values()} - set(rates))
    if missing:
        raise Refused(f"[projection.seconds_per_batch_tick] has no rate for {missing}")
    bl = list(batches.values())
    return {"run": run_dir.name, "run_dir": run_dir, "gates": gates, "read": read,
            "gates_sha256": gates.sha256, "device": str(gates.run["device"]), "games_per_cell": n, "sizes": sizes,
            "batches": bl, "estimate": replay_estimate(bl, rates), "render": render_estimate(sizes)}


def render_estimate(sizes: list[dict]) -> dict:
    """The 3-D job's ask from the recorded end ticks, by ``ste_clips3d_picks``'s own cost model and frame plan (holds
    every 4th tick in the MP4; with ``[realtime] on`` every tick drawn and the real-time MP4s encoded, owner ruling
    R73(b); one Isaac launch per size)."""
    import ste_clips3d_picks as c3
    import ste_l5_clips3d as l5
    from svg_training.viz import replay3d as r3
    from svg_training.viz.starling_look import SETTINGS_FILE, load_video_settings

    pb = load_video_settings(str(SETTINGS_FILE))["playback"]
    hold = r3.hold_frames(float(pb["hold_s"]), r3.playback_fps(float(pb["speed_x"])))
    rt = l5.realtime_settings(str(SETTINGS_FILE))
    entries = [c3.frame_plan(int(p["end_step"]), TICK_STRIDE if p["outcome"] == "hold" else 1, rt)
               for s in sizes for p in s["picks"]]
    launches = sum(1 for s in sizes if s["picks"])
    return c3.estimate(entries, launches, hold) if entries else {"ask_gpu_h": 0.0, "frames_to_render": 0}


def print_plan(p: dict, device: str) -> None:
    say(f"run {p['run']} (gate file sha256 {p['gates_sha256'][:8]}, recorded on {p['device']}); replay on {device}")
    for s in p["sizes"]:
        say(f"{s['size']}: best _z script {s['s']} (worst hold {s['k']}/{s['n']} against {s['hardest_strike']}); "
            f"parent {s['parent']}")
        for q in s["picks"]:
            say(f"  3-D {q['outcome']}: {q['guard']} v {q['strike']}, game {q['game']} (batch {q['batch']}, cell "
                f"{q['cell_index']}, global {q['global_index']}), recorded end tick {q['end_step']}; {q['rule']}")
        if not s["picks"]:
            say("  3-D: no game (no hold, no reach in the hardest cell nor the parent's)")
        say("  2-D cells: " + ", ".join(f"{g} v {x}" for g, x in s["cells_2d"]))
    for b in p["batches"]:
        say(f"replay batch {b['batch']}: {len(b['cells'])} cells x {p['games_per_cell']} games, {b['steps_played']} "
            f"ticks (the run took {b['seconds']:.0f} s), keeps {len(b['picks'])} game(s)")
    e, r = p["estimate"], p["render"]
    say(f"replay: projected {e['projected_s']:.0f} s at the gate file's rates (the run measured {e['measured_s']:.0f} "
        f"s); ask --gpu-h {e['ask_gpu_h']:.1f} (x {MARGIN} + {RESERVE_S:.0f} s, up to 0.1 h)")
    say(f"3-D render (ste_clips3d_picks.py cost model): {r.get('frames_to_render', 0)} frames, "
        f"{r.get('render_launches', 0)} Isaac launches, real-time MP4s {r.get('realtime_frames_to_encode', 0)} "
        f"frames, expected {r.get('expected_s', 0):.0f} s; ask --gpu-h "
        f"{r['ask_gpu_h']:.2f}")


# ================================================================================================ the replay
def git_commit() -> str:
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


def _shown(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path.resolve())


def replay(p: dict, device: str, out: Path) -> int:
    """Play every picked batch again, check it, and (all equal) write the trajectories and the pick file."""
    from svg_training.ste import atomic
    from svg_training.viz import replay3d as r3

    gates, n = p["gates"], p["games_per_cell"]
    tol = 0.0 if device == "cpu" else float(gates.controls["same_seed_closest_tol_m"])
    commit = git_commit()
    report = {"what": "STE L2.9 3-D picks replayed on tier 1 and checked against the run's record", "spec": SPEC,
              "run": p["run"], "gates_sha256": p["gates_sha256"], "device": device, "tolerance_m": tol,
              "commit": commit, "batches": [], "all_equal": False, "complete": False}
    keep, record_tags = [], {}
    for b in p["batches"]:
        spec = gates.group(b["group"])
        game_name, size = sweep.group_game(gates, spec)
        cfg = sweep.variant_cfg(gates, game_name)
        run = dict(gates.run, ticks_cap=spec.ticks_cap(gates.run), device=device)
        with np.load(p["run_dir"] / "cells" / (b["batch"].replace("/", "__") + ".npz")) as d:
            record = {k: d[k] for k in r3.EXACT_KEYS + r3.CLOSE_KEYS if k in d.files}
        globals_ = sorted({q["global_index"] for q in b["picks"]})
        say(f"replaying {b['batch']}: {len(b['cells'])} cells x {n} games on {device}, keeping {globals_}")
        t0 = time.time()
        cap = r3.capture_batch(cfg, size, b["cells"], run, globals_, strike_start_dz_m=spec.strike_start_dz_m or 0)
        seconds = time.time() - t0
        bc = r3.check_against_record(cap.per_game, record, tol_m=tol)
        record_tags[b["batch"]] = record["tags"]
        row = {"batch": b["batch"], "group": b["group"], "size": size, "game_file": game_name,
               "games_compared": int(len(b["cells"]) * n), "seconds": round(seconds, 1),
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
            row["games"].append({"size": q["size"], "guard": q["guard"], "strike": q["strike"], "game": q["game"],
                                 "global_index": g, "outcome": q["outcome"], "equal": bool(same),
                                 "record_end_step": q["end_step"], "replay_end_step": int(cap.per_game["end_step"][g]),
                                 "record_outcome": q["outcome_code"], "replay_outcome": int(cap.per_game["outcome"][g]),
                                 "mismatches": {k: v for k, v in gc["mismatches"].items() if v}})
            keep.append((q, t, b))
        say(f"  batch check {'EQUAL' if bc['equal'] else 'DIFFERENT ' + str(row['batch_check']['mismatches'])}; "
            + "; ".join(f"{x['guard']} v {x['strike']} game {x['game']}: "
                        f"{'EQUAL' if x['equal'] else 'DIFFERENT'} (end tick {x['replay_end_step']} v recorded "
                        f"{x['record_end_step']})" for x in row["games"]) + f" ({seconds:.0f} s)")
        report["batches"].append(row)
    report["all_equal"] = all(r["batch_check"]["equal"] and all(x["equal"] for x in r["games"])
                              for r in report["batches"])
    out.mkdir(parents=True, exist_ok=True)
    if not report["all_equal"]:
        report["complete"] = True
        atomic.write_text(out / REPLAY_REPORT, json.dumps(report, indent=1) + "\n")
        say(f"the replay differs from the record: nothing drawn ({_shown(out / REPLAY_REPORT)}); exit {EXIT_MISMATCH}")
        return EXIT_MISMATCH
    rows = []
    for q, t, b in keep:
        stem = f"{q['size']}_{q['outcome']}_{q['guard']}_v_{q['strike']}_g{q['game']}"
        t.meta.update({"kind": "l29_pick", "size": q["size"], "guard": q["guard"], "strike": q["strike"],
                       "game": q["game"], "outcome_name": q["outcome"], "tier": TIER, "rule": q["rule"],
                       "tags": int(record_tags[b["batch"]][q["global_index"]]),        # the 3-D tool's hold banner
                       "batch": b["batch"], "group": b["group"], "cell_index": q["cell_index"],
                       "games_per_cell": n, "run": p["run"], "gates_sha256": p["gates_sha256"],
                       "seed": int(gates.run["seed"]), "device": device, "commit": commit, "spec": SPEC})
        npz = r3.save_trajectory(out / "trajectories" / stem, t)
        rows.append({"size": q["size"], "outcome": q["outcome"], "guard": q["guard"], "strike": q["strike"],
                     "game": q["game"], "npz": _shown(npz), "rule": q["rule"]})
    report["complete"] = True
    atomic.write_text(out / REPLAY_REPORT, json.dumps(report, indent=1) + "\n")
    pick = {"what": (f"STE L2.9 (ratio test with position noise), run {p['run']}: per size 2v1, 3v2, 4v3 the best _z "
                     f"Guard script's hardest cell (reading 1), its lowest-index hold and reach (spec {SPEC}, "
                     f"Videos), replayed on tier 1 from the run's own batch and checked equal to the record"),
            "tick_stride": TICK_STRIDE, "run": p["run"], "gates_sha256": p["gates_sha256"], "trajectories": rows}
    atomic.write_text(out / PICK_FILE, json.dumps(pick, indent=1) + "\n")         # written last
    say(f"{len(rows)} trajectories and {_shown(out / PICK_FILE)} written")
    return EXIT_DONE


# ================================================================================================ the 2-D clips
def clips_2d(p: dict, out: Path) -> int:
    """The extra 2-D cells: ``[read] clip_games`` games each on the CPU from the clip seed, the first reach and the
    first hold drawn with the height panel."""
    from svg_training.ste import atomic
    from svg_training.viz.replay import record_games, render_replay

    gates, read = p["gates"], p["read"]
    speed, fps, dpi = int(read["clip_speed"]), int(read["clip_fps"]), int(read["clip_dpi"])
    manifest = {"what": "STE L2.9 extra 2-D clips (spec Videos, 2-D item 3)", "spec": SPEC, "run": p["run"],
                "clip_seed": int(read["clip_seed"]), "clip_games": int(read["clip_games"]),
                "max_ticks": int(read["clip_max_ticks"]), "device": "cpu", "commit": git_commit(),
                "rule": "the first reach and the first hold among the clip games, each if one exists", "cells": []}
    (out / "videos2d").mkdir(parents=True, exist_ok=True)
    for s in p["sizes"]:
        cfg = sweep.variant_cfg(gates, sweep.group_game(gates, gates.group(s["group"]))[0])
        guards, strikes = sweep.parse_size(s["size"])
        for g, x in s["cells_2d"]:
            t0 = time.time()
            recs = record_games(cfg, guards, strikes, g, x, int(read["clip_games"]), seed=int(read["clip_seed"]),
                                band=0, max_steps=int(read["clip_max_ticks"]))
            first = {}
            for rec in recs:
                kind = OUTCOME_NAME.get(int(rec.outcome))
                if kind and kind not in first:
                    first[kind] = rec
            row = {"size": s["size"], "cell": [g, x], "outcomes": [int(r.outcome) for r in recs], "gifs": [],
                   "missing": sorted({"reach", "hold"} - set(first))}
            for kind in ("reach", "hold"):
                if kind not in first:
                    continue
                rec = first[kind]
                name = f"videos2d/l29_{s['size']}_{g}_v_{x}_{kind}.gif"
                path = render_replay(rec, out / name, speed=speed, fps=fps, dpi=dpi,
                                     playback_label=f"{speed * fps * 0.05:g}x real time")
                row["gifs"].append({"kind": kind, "clip_game": int(rec.game_index), "end_s": float(rec.end_time_s),
                                    "file": name, "bytes": path.stat().st_size})
            say(f"2-D {s['size']} {g} v {x}: " + (", ".join(f"{q['kind']} (clip game {q['clip_game']}, "
                                                            f"{q['end_s']:.1f} s)" for q in row["gifs"]) or "no clip")
                + (f"; no {' or '.join(row['missing'])}" if row["missing"] else "") + f" ({time.time() - t0:.0f} s)")
            manifest["cells"].append(row)
    atomic.write_text(out / CLIPS_2D, json.dumps(manifest, indent=1) + "\n")
    say(f"{_shown(out / CLIPS_2D)} written")
    return EXIT_DONE


# ================================================================================================ main
def parse(argv):
    ap = argparse.ArgumentParser(prog="ste_l29_clips.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--run-dir", type=Path, required=True, help="the finished L2.9 main run (read only)")
    ap.add_argument("--out", type=Path, required=True, help="the clips' folder (nothing is written outside it)")
    ap.add_argument("--device", choices=("cpu", "cuda"), default=None,
                    help="the replay's device; must be the run's (default: the run's gate file's)")
    ap.add_argument("--only", choices=("replay", "2d"), default=None, help="one part only (default: both)")
    ap.add_argument("--plan-only", action="store_true", help="the checks, picks and asks only; writes nothing")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    a = parse(argv)
    cwd = Path.cwd().resolve()
    out = (cwd / a.out).resolve()
    parts = ("replay", "2d") if a.only is None else (a.only,)
    try:
        if out == cwd or out in cwd.parents:
            raise Refused(f"--out {out} is the working folder or holds it: give a folder of its own")
        run_dir = (cwd / a.run_dir).resolve()
        if out == run_dir or run_dir in out.parents or out in run_dir.parents:
            raise Refused(f"--out {out} is the run folder, inside it or holds it: the run is read only")
        p = make_plan(run_dir)
        device = a.device or p["device"]
        if device != p["device"]:
            raise Refused(f"the run played on {p['device']}; a replay on {device} does not reproduce its noise "
                          f"stream game for game")
        finished = [f for part, f in (("replay", PICK_FILE), ("2d", CLIPS_2D)) if part in parts and (out / f).exists()]
        if finished and not a.plan_only:
            raise Refused(f"{out} holds {finished} already: new clips need a new folder")
    except Refused as err:
        say(f"refused: {err}")
        return EXIT_REFUSED
    print_plan(p, device)
    if a.plan_only:
        return EXIT_DONE
    code = EXIT_DONE
    if "replay" in parts:
        code = replay(p, device, out)
    if "2d" in parts and code == EXIT_DONE:
        code = clips_2d(p, out)
    return code


if __name__ == "__main__":
    sys.exit(main())
