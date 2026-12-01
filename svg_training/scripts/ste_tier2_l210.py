#!/usr/bin/env python
"""STE task L2.10 Height scripts on tier 1 and tier 2 (INFO; owner ruling R70 point 4): the TIER-2 driver, one team size
per Isaac process, on the tier-1 run's own saved starts. Settings, controls and the reasons for each value:
``configs/ste_l2/l210_tier2_gates.toml``; spec ``ste_learning/drafts/L2_10_SPEC.md``; tests ``tests/test_ste_l210.py``;
reader ``scripts/ste_l210_read.py``.

    # after nvidia-smi and scripts/isaac_preflight.sh --approved-headless (exit 0), alone on the GPU, through the launcher:
    scripts/ste_job.py launch --task L2.10 --name l210_t2_<S> --run-dir runs/<date>_ste_l210_t2_<S> --min-s 300 \\
        --gpu-h <cap of S> --settings configs/ste_learning.toml -- <python> scripts/ste_tier2_l210.py \\
        --settings configs/ste_l2/l210_tier2_gates.toml --size <S> --tier1-run runs/<date>_ste_l210_tier1 \\
        --run-dir runs/<date>_ste_l210_t2_<S> --cap-h <cap of S> --rates-from runs/<date>_ste_l210_smoke --headless
    # the smoke (4v3, 100 ticks of every batch, 1,000 games; its own run folder, --cap-h at most [job] smoke_cap_h):
    ... --size 4v3 --run-dir runs/<date>_ste_l210_smoke --cap-h 0.10 --max-ticks 100 --headless
    # tests only (CPU, the PyTorch reference world; never of record): --dry-cpu [--games 16 --max-ticks 60]

Order. Before Isaac starts (standard library only; exit 2 refuses and writes nothing): the gate file (exact keys), every
pinned file by sha256, the R70 scan of the gate file (``ste/noise_rule.py``) and the noise of the tier-2 config the
main batch plays (its physics parameter file must have a position state error above 0, and its game file must not be a
noiseless one: refused outside a control batch), the launch check (the size's worst case against --cap-h; a run of
record needs the smoke's folder, --rates-from, every smoke control passed, its measured seconds per tick), the tier-1
run (complete, every control PASS, its gate file the pinned one, one start set per size). Then Isaac (headless), the
tier-1 starts (``starts.npz``, pinned at the first launch), one Isaac world of 11 cells x n games; controls
tier1_run_ok and condition_<S>; per batch, in order reach (200 ticks), stand (600), main (2,400): C-1a (L0.13's
physics agreement on this world, every batch and every launch), the batch through ``exploit.play_cells`` (the main
batch keeps every tick of the first [cells] keep_games games of every cell), its seconds per tick, peak memory (PyTorch
and nvidia-smi device-wide) and host, then its controls (starts_<batch>, reach_fires_<S> / stand_still_<S> /
tier2_<S>, memory_<batch>, repeat_<S> INFO). Only when every control is PASS (or INFO): ``results.json`` (last,
``complete``) and ``results.md``.

Run contract (``ste/run_contract.py``, as L2.6): the same command resumes at the next batch not yet checked; SIGINT or
SIGTERM stops before the next tick (exit 4); the cap is effective seconds = --cap-h x 3600 (exit 3). Exit codes: 0
done; 2 refused; 3 cap; 4 stopped; 5 a non-finite value; 6 CONTROL_FAILED (terminal: a new run needs a new run
folder). Training simulator, tier 2: observed in the training simulator; nothing here is a flight result."""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import time
import tomllib
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

from ste_tier2_score_l18 import _exact, _path, _sha, isaac_world_factory, torch_world_factory  # noqa: E402

HOUR_S, MIB = 3600.0, 2 ** 20
SIZES = ("2v1", "3v2", "4v3")
SETTINGS_COPY, PINNED_SHA, CONTROLS_FILE, RESULTS, GAMES, TRAJ = ("l210_tier2_gates.toml", "settings.sha256",
                                                                   "controls.json", "results.json", "games",
                                                                   "trajectories")
STARTS, STARTS_SHA, RUN_STAMP = "starts.npz", "starts.sha256", "run.json"
PASS, FAIL, NONFINITE, INFO = "PASS", "FAIL", "NONFINITE", "INFO"
OK_STATUSES = (PASS, INFO)
BATCHES = ("reach", "stand", "main")
ZERO, REACH_STRIKE = "zero", "strike_straight"
OBSERVED = "observed in the training simulator"
SIMULATOR = ("training simulator, tier 2 (the same command chain driving the Isaac Lab 2.3.2 rigid-body Starling in "
             "PhysX, PX4 1.14 cascade copy, SIM-ONLY yaw gains; state error of the nominal parameter file, EXPLORATORY); "
             "tag off")
SIMULATOR_DRY = "the PyTorch reference rigid-body world on the CPU (--dry-cpu: a test of the code path, never a result)"
TIER1_RESULTS, TIER1_CONTROLS, TIER1_PIN, TIER1_GATES = "results.json", "controls.json", "gates.sha256", "gates.toml"

_KEYS = {
    "run": {"task", "kind", "position_noise", "noiseless_game_files", "seed", "games_per_cell", "ticks_cap", "device",
            "cap_check_every_ticks"},
    "job": {"cap_h", "smoke_cap_h", "smoke_size", "smoke_ticks"},
    "games": {"main", "reach", "blocking"},
    "params": {"off", "nominal"},
    "tier1": {"gates", "sha256", "main_groups", "true_groups"},
    "cells": {"guards", "strikes", "repeat_strike", "keep_games"},
    "controls": {"reach_ticks", "stand_ticks", "agree_strike", "agree_ticks", "agree_max_m", "agree_seed", "z_lift_tick",
                 "z_lift_high_min_m", "z_lift_low_max_m", "z_lift_parent_m", "z_lift_parent_tol_m"},
    "memory": {"limit_gb", "smoke_margin_gb", "alloc_conf"},
    "projection": {"fallback_s_per_tick", "rate_margin", "safety_factor", "fixed_s"},
    "clips": {"speed", "fps", "dpi", "tick_stride_3d"},
    "reading": {"t13_gap", "owner_flag_gap", "owner_flag_strikes", "defended_line", "defended_on"},
}


def say(text: str) -> None:
    print(f"[l210] {text}", flush=True)


def refuse(text: str) -> int:
    print(f"refused: {text}", file=sys.stderr, flush=True)
    return 2


# ================================================================================================ settings (stdlib only)
def load_settings(path: Path) -> dict:
    """The gate file with exactly its keys; ValueError names the first problem."""
    data = tomllib.loads(Path(path).read_text())
    unknown = sorted(set(data) - set(_KEYS))
    if unknown:
        raise ValueError(f"unknown section(s): {unknown}")
    for sec, keys in _KEYS.items():
        _exact(data.get(sec), keys, sec)
    for sec in ("games", "params"):
        for k, v in data[sec].items():
            _exact(v, {"file", "sha256"}, f"{sec}.{k}")
    r = data["run"]
    if r["position_noise"] != "on":
        raise ValueError('[run] position_noise must be "on" (R70: L2.10 is a gated run with the noise on)')
    if not set(r["noiseless_game_files"]) <= set(data["games"]):
        raise ValueError("[run] noiseless_game_files must name [games] entries")
    if "main" in r["noiseless_game_files"]:
        raise ValueError("[run] noiseless_game_files cannot list the main game (R70)")
    per_size = {"job.cap_h": data["job"]["cap_h"], "projection.fallback_s_per_tick":
                data["projection"]["fallback_s_per_tick"], "cells.guards": data["cells"]["guards"],
                "tier1.main_groups": data["tier1"]["main_groups"], "tier1.true_groups": data["tier1"]["true_groups"]}
    for where, table in per_size.items():
        if not isinstance(table, dict) or set(table) != set(SIZES):
            raise ValueError(f"[{where}] must hold exactly the sizes {SIZES}")
    for size, guards in data["cells"]["guards"].items():
        if len(guards) != 2 or not guards[0].endswith("_z") or guards[0] != guards[1] + "_z":
            raise ValueError(f"[cells] guards.{size}: the _z Guard script, then its parent")
    if data["cells"]["repeat_strike"] not in data["cells"]["strikes"]:
        raise ValueError("[cells] repeat_strike must be one of [cells] strikes")
    if data["job"]["smoke_size"] not in SIZES:
        raise ValueError(f"[job] smoke_size must be one of {SIZES}")
    for k in ("games_per_cell", "ticks_cap", "cap_check_every_ticks"):
        if int(r[k]) <= 0:
            raise ValueError(f"[run] {k} must be above 0")
    return data


def pin_problems(s: dict) -> list[str]:
    """One line per pinned file that is missing or another (game files, parameter files, the tier-1 gate file)."""
    want = [(_path(v["file"]), v["sha256"], f"game {k}") for k, v in s["games"].items()]
    want += [(_path(v["file"]), v["sha256"], f"parameter file {k}") for k, v in s["params"].items()]
    want += [(_path(s["tier1"]["gates"]), s["tier1"]["sha256"], "the tier-1 gate file")]
    out = []
    for path, sha, what in want:
        if not path.is_file():
            out.append(f"{what} {path} is missing")
        elif _sha(path) != sha:
            out.append(f"{what} {path} has sha256 {_sha(path)}, the settings pin {sha}")
    return out


def game_cfg(s: dict, key: str):
    """A [games] file as committed (use_local=False)."""
    from svg_training.core.game_config import load_game_cfg
    return load_game_cfg(_path(s["games"][key]["file"]), local_dir=None, use_local=False)[0]


def tier2_cfg(s: dict, key: str):
    """The tier-2 game of a [games] file, in ONE replace call (the config check runs once on the final values):
    [estimate_error] reset to off (the physics backend refuses it), backend "physics", the nominal parameter file."""
    from svg_training.core.game_config import EstimateErrorCfg
    return game_cfg(s, key).replace(estimate_error=EstimateErrorCfg(), **{
        "starling.backend": "physics", "starling.physics_params": s["params"]["nominal"]["file"]})


def main_cells(s: dict, size: str) -> list[tuple[str, str]]:
    """The main batch: every Guard script (the _z first) x every Strike script, then the repeat cell."""
    guards = s["cells"]["guards"][size]
    return [(g, x) for g in guards for x in s["cells"]["strikes"]] + [(guards[0], s["cells"]["repeat_strike"])]


def batch_cells(s: dict, size: str, batch: str) -> list[tuple[str, str]]:
    """11 cells a batch (one world): reach tiles zero v strike_straight; stand alternates both Guard scripts v zero."""
    k = len(main_cells(s, size))
    if batch == "reach":
        return [(ZERO, REACH_STRIKE)] * k
    if batch == "stand":
        guards = s["cells"]["guards"][size]
        return [(guards[i % len(guards)], ZERO) for i in range(k)]
    return main_cells(s, size)


def batch_game(batch: str) -> str:
    return "reach" if batch == "reach" else "main"


def batch_ticks(s: dict, batch: str, max_ticks: int | None = None) -> int:
    c = s["controls"]
    full = {"reach": int(c["reach_ticks"]), "stand": int(c["stand_ticks"]), "main": int(s["run"]["ticks_cap"])}[batch]
    return min(full, int(max_ticks)) if max_ticks else full


# ================================================================================================ the R70 noise rule
def _quiet_files(s: dict) -> set[str]:
    quiet = set(s["run"]["noiseless_game_files"])
    return quiet | {s["games"][q]["file"] for q in quiet if q in s["games"]}


def noise_problem(s: dict, cfg, key: str, control: bool) -> str | None:
    """R70 on a config this driver builds (the scan cannot see it: the gate file names the tier-1 file): outside a
    control batch, the source game file must not be a noiseless one ([run] noiseless_game_files, or no position noise
    of its own) and the built config must have position noise by the shared rule (``noise_rule.game_noise``: on the
    physics backend a ``state_error_pos*`` sigma above 0 in its parameter file). The reason to refuse, or None."""
    from svg_training.ste import noise_rule
    if control:
        return None
    file = s["games"][key]["file"]
    if key in _quiet_files(s) or file in _quiet_files(s):
        return (f"game {key} ({file}) is a noiseless file ([run] noiseless_game_files): only a control batch may play "
                f"it (R70)")
    own, trouble = noise_rule.game_noise(tomllib.loads(_path(file).read_text()), noise_rule.ROOT)
    if trouble or not own:
        return f"game {key} ({file}) is noiseless (no position noise of its own): only a control batch may play it (R70)"
    table = {noise_rule.STARLING_TABLE: {"backend": cfg.starling.backend, "physics_params": cfg.starling.physics_params},
             "estimate_error": dataclasses.asdict(cfg.estimate_error)}
    on, trouble = noise_rule.game_noise(table, noise_rule.ROOT)
    if trouble:
        return f"the tier-2 config of game {key}: {trouble}"
    if not on:
        return (f"the tier-2 config of game {key} has no position noise: every state_error_pos* of its parameter file "
                f"{cfg.starling.physics_params} is 0 (R70: refused outside a control batch)")
    return None


def noise_refusal(settings_path: Path, s: dict) -> str | None:
    """The R70 scan of the gate file (as the sweep driver's) and the main batch's config. The reason, or None."""
    from svg_training.ste import noise_rule
    problems = noise_rule.scan_gate_file(Path(settings_path), noise_rule.ROOT)
    why = noise_problem(s, tier2_cfg(s, "main"), "main", control=False)
    problems += [why] if why else []
    return ("position noise rule: " + "; ".join(dict.fromkeys(problems))) if problems else None


# ================================================================================================ the projection
def launch_rate(s: dict, size: str, measured: dict | None) -> float:
    """Seconds per batch tick for ``size``: the smoke's own rate of that size; else the fallback (laptop) table's rate
    x the largest measured/table ratio of the sizes the smoke played; else the fallback table's."""
    table = {k: float(v) for k, v in s["projection"]["fallback_s_per_tick"].items()}
    measured = measured or {}
    if size in measured:
        return float(measured[size])
    ratios = [float(v) / table[k] for k, v in measured.items() if k in table]
    return table[size] * max(ratios) if ratios else table[size]


def worst_seconds(s: dict, size: str, ticks: int | None = None, rate: float | None = None) -> float:
    """The size's worst case: fixed_s + safety_factor x rate_margin x rate x the ticks of its three batches (each to its
    clock, or to ``ticks`` in a smoke)."""
    pr = s["projection"]
    rate = float(pr["fallback_s_per_tick"][size]) if rate is None else float(rate)
    total = sum(batch_ticks(s, b, ticks) for b in BATCHES)
    return float(pr["fixed_s"]) + float(pr["safety_factor"]) * float(pr["rate_margin"]) * rate * total


def rates_from(run_dir: Path, s: dict) -> dict:
    """Seconds per batch tick by size from a finished Isaac smoke of this driver: the largest over its batches. ValueError
    unless the smoke ran on the GPU (not --dry-cpu), at the gate file's games per cell, with every control passed (the
    spec's pre-launch conditions: every control PASS, C-1a, no non-finite value, the memory guard)."""
    run_dir = Path(run_dir)
    stamp = json.loads((run_dir / RUN_STAMP).read_text())
    if stamp.get("dry_cpu"):
        raise ValueError(f"{run_dir} is a --dry-cpu folder: rates must come from the Isaac smoke")
    controls = json.loads((run_dir / CONTROLS_FILE).read_text())
    bad = {k: v["status"] for k, v in controls.items() if v["status"] not in OK_STATUSES}
    if bad or not controls:
        raise ValueError(f"the smoke {run_dir} has a control not passed: {bad or 'none recorded'}")
    want = int(s["run"]["games_per_cell"])
    out: dict = {}
    for meta_path in sorted((run_dir / GAMES).glob("*.json")):
        meta = json.loads(meta_path.read_text())
        size = meta_path.stem.rsplit("_", 1)[-1]
        if size not in SIZES or "s_per_tick" not in meta:
            continue
        if int(meta.get("games_per_cell", want)) != want:
            raise ValueError(f"{meta_path} played {meta['games_per_cell']} games per cell, the run plays {want}")
        out[size] = max(float(meta["s_per_tick"]), out.get(size, 0.0))
    if not out:
        raise ValueError(f"{run_dir} holds no timed batch")
    return out


# ================================================================================================ the tier-1 run (stdlib)
def _batch_json(tier1_dir: Path, group: str) -> Path:
    return Path(tier1_dir) / "cells" / f"{group}__b00.json"


def tier1_problem(s: dict, tier1_dir: Path, size: str) -> str | None:
    """Control tier1_run_ok, before Isaac starts: the tier-1 run is complete (results written, not stopped, nothing
    cut), every control PASS, its gate file the one the settings pin, and every tier-1 cell of ``size`` has one start
    sha256. The reason, or None."""
    d = Path(tier1_dir)
    for name in (TIER1_RESULTS, TIER1_CONTROLS, TIER1_PIN, TIER1_GATES):
        if not (d / name).is_file():
            return f"the tier-1 run {d}: {name} is missing (not a finished tier-1 run)"
    pinned = (d / TIER1_PIN).read_text().strip()
    if pinned != s["tier1"]["sha256"] or _sha(d / TIER1_GATES) != s["tier1"]["sha256"]:
        return (f"the tier-1 run {d} played the gate file with sha256 {pinned}, the settings pin "
                f"{s['tier1']['sha256']}")
    res = json.loads((d / TIER1_RESULTS).read_text())
    if res.get("stopped") or res.get("cut") or not res.get("controls_all_pass"):
        return f"the tier-1 run {d} is not complete with every control PASS (stopped {res.get('stopped')}, cut {res.get('cut')})"
    controls = json.loads((d / TIER1_CONTROLS).read_text())
    bad = {k: v["status"] for k, v in controls.items() if v["status"] != PASS}
    if bad:
        return f"the tier-1 run {d} has a control not PASS: {bad}"
    shas, found = set(), []
    for path in sorted((d / "cells").glob("*__b*.json")):
        data = json.loads(path.read_text())
        if data.get("size") == size:
            shas |= set(data["start_sha256"])
            found.append(data["group"])
    for group in (s["tier1"]["main_groups"][size], s["tier1"]["true_groups"][size]):
        if group not in found:
            return f"the tier-1 run {d} has no batch of group {group}"
    if len(shas) != 1:
        return f"the tier-1 cells of {size} have {len(shas)} start sets, not one"
    return None


def tier1_games_per_cell(tier1_dir: Path) -> int:
    return int(json.loads((Path(tier1_dir) / TIER1_RESULTS).read_text())["meta"]["games_per_cell"])


def load_tier1_starts(s: dict, tier1_dir: Path, size: str, n: int):
    """The size's tier-1 starts (the main group's batch): start_pos_m [n, M, 3] and start_miss [n] of its first n
    games, after checking that every cell of that batch's per-game file has the start sha256 its record holds (a
    changed start is refused: ValueError)."""
    import numpy as np

    from svg_training.ste import exploit
    group = s["tier1"]["main_groups"][size]
    data = json.loads(_batch_json(tier1_dir, group).read_text())
    g1 = tier1_games_per_cell(tier1_dir)
    if n > g1:
        raise ValueError(f"{n} games per cell asked, the tier-1 run played {g1}")
    with np.load(_batch_json(tier1_dir, group).with_suffix(".npz")) as z:
        starts, miss = z["start_pos_m"], z["start_miss"]
    want = set(data["start_sha256"])
    for k in range(len(data["cells"])):
        if exploit.starts_sha(starts[k * g1:(k + 1) * g1]) not in want or len(want) != 1:
            raise ValueError(f"the tier-1 starts of {group} cell {k} do not hash to the sha256 its record holds: a "
                             f"changed start (refused)")
    return np.ascontiguousarray(starts[:n]), np.ascontiguousarray(miss[:n])


# ================================================================================================ the arguments
def parser(isaac: bool = False) -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--settings", type=Path, required=True)
    ap.add_argument("--size", required=True, choices=SIZES)
    ap.add_argument("--tier1-run", type=Path, required=True, help="the finished tier-1 run folder (read only)")
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--cap-h", type=float, required=True, help="cap in effective hours (= the launcher's --gpu-h)")
    ap.add_argument("--allow-code-change", action="store_true",
                    help="resume although the code differs from the first launch's (recorded in code.json)")
    ap.add_argument("--dry-cpu", action="store_true", help="tests only: CPU, the PyTorch reference world; never of record")
    ap.add_argument("--games", type=int, help="smoke: fewer games per cell (stamped)")
    ap.add_argument("--max-ticks", type=int, help="smoke: every batch to at most this many ticks (stamped)")
    ap.add_argument("--rates-from", type=Path, help="the Isaac smoke's run folder: needed by every run of record")
    if not isaac:
        ap.add_argument("--headless", action="store_true", help="required without --dry-cpu (Isaac Lab)")
    return ap


def preflight(a: argparse.Namespace) -> tuple[int, str] | None:
    """Every check before Isaac starts (standard library only): (exit code, why) or None. Sets a.s, a.smoke, a.measured,
    a.projection."""
    a.run_dir = Path(a.run_dir).resolve()
    try:
        s = load_settings(a.settings)
    except (OSError, ValueError, KeyError, TypeError) as err:
        return 2, f"settings {a.settings}: {err}"
    a.s, a.smoke = s, a.games is not None or a.max_ticks is not None
    if not (math.isfinite(a.cap_h) and a.cap_h > 0):
        return 2, f"--cap-h must be a finite number of hours above 0, got {a.cap_h!r}"
    cap = float(s["job"]["cap_h"][a.size])
    if a.smoke and a.cap_h > float(s["job"]["smoke_cap_h"]) + 1e-9:
        return 2, f"--cap-h {a.cap_h}: a smoke asks at most [job] smoke_cap_h {s['job']['smoke_cap_h']}"
    if not a.smoke and abs(a.cap_h - cap) > 1e-9:
        return 2, f"--cap-h {a.cap_h} differs from [job] cap_h of {a.size}, {cap}"
    if not a.dry_cpu and (ROOT / "runs").resolve() not in a.run_dir.parents:
        return 2, f"{a.run_dir} is not under {ROOT / 'runs'}"
    if not a.dry_cpu and not getattr(a, "headless", True):
        return 2, "the tier 2 batches start Isaac Lab: --headless (after scripts/isaac_preflight.sh --approved-headless)"
    for flag, value, full in (("--games", a.games, int(s["run"]["games_per_cell"])),
                              ("--max-ticks", a.max_ticks, int(s["run"]["ticks_cap"]))):
        if value is not None and not 0 < value <= full:
            return 2, f"{flag} {value}: a smoke plays between 1 and the settings' {full}"
    problems = pin_problems(s)
    if problems:
        return 2, "pinned file(s): " + "; ".join(problems)
    why = noise_refusal(a.settings, s)
    if why:
        return 2, why
    a.measured = None
    if not a.smoke and not a.dry_cpu:
        if a.rates_from is None:
            return 2, ("a run of record needs --rates-from <the Isaac smoke's run folder>: every smoke control passed and "
                       "its measured seconds per tick (spec, 'Order and stop rules')")
        try:
            a.measured = rates_from(a.rates_from, s)
        except (OSError, ValueError, KeyError) as err:
            return 2, f"--rates-from {a.rates_from}: {err}"
    rate = launch_rate(s, a.size, a.measured)
    worst = worst_seconds(s, a.size, ticks=a.max_ticks, rate=rate)
    a.projection = {"rate_s_per_tick": rate, "measured": a.measured, "worst_s": worst, "cap_s": a.cap_h * HOUR_S,
                    "rates_from": None if a.rates_from is None else str(a.rates_from)}
    if not a.dry_cpu and worst > a.cap_h * HOUR_S:
        return 2, (f"the worst case of {a.size} ({worst:.0f} s at {rate:.4g} s per batch tick) is over the cap "
                   f"{a.cap_h * HOUR_S:.0f} s")
    why = tier1_problem(s, a.tier1_run, a.size)
    if why:
        return 2, why
    controls = a.run_dir / CONTROLS_FILE
    if controls.is_file():
        statuses = {v.get("status") for v in json.loads(controls.read_text()).values()}
        if NONFINITE in statuses:
            return 5, f"a non-finite value was recorded in {controls}: no retry"
        if FAIL in statuses:
            return 6, f"a control failed in {controls}: terminal, a new run needs a new run folder (CONTROL_FAILED)"
    return None


def pre_isaac_problem(argv: list[str]) -> tuple[int, str] | None:
    """Before Isaac Sim starts (standard library only)."""
    a, _ = parser().parse_known_args(argv)
    return preflight(a)


# ================================================================================================ the run
def main(argv: list[str] | None = None, world_factory=None) -> int:
    return run(parser().parse_args(list(sys.argv[1:] if argv is None else argv)), world_factory)


def load_batch(path: Path) -> dict:
    from svg_training.ste import scoring
    return scoring.load_batch(path)


def run(a: argparse.Namespace, world_factory=None) -> int:
    problem = preflight(a)
    if problem:
        return refuse(problem[1]) if problem[0] == 2 else _say_terminal(problem)
    s = a.s
    sha = _sha(a.settings)
    pinned = a.run_dir / PINNED_SHA
    if pinned.is_file() and pinned.read_text().strip() != sha:
        return refuse(f"the settings changed since the first launch in {a.run_dir}: a new pin means a new run folder")
    res = a.run_dir / RESULTS
    if res.is_file() and json.loads(res.read_text()).get("complete") is True:
        say(f"this run folder is done ({res}); nothing to do")
        return 0
    stamp = a.run_dir / RUN_STAMP
    want = {"dry_cpu": bool(a.dry_cpu), "games": a.games, "max_ticks": a.max_ticks, "size": a.size,
            "tier1_run": str(Path(a.tier1_run).resolve())}
    if stamp.is_file() and {k: json.loads(stamp.read_text()).get(k) for k in want} != want:
        return refuse(f"{a.run_dir} was started as {json.loads(stamp.read_text())}: one kind of run per folder")
    n = int(a.games or s["run"]["games_per_cell"])
    try:
        starts, miss = load_tier1_starts(s, a.tier1_run, a.size, n)
    except (OSError, ValueError, KeyError) as err:
        return refuse(f"tier-1 starts: {err}")

    import numpy as np
    import torch

    from svg_training.ste import atomic, exploit
    from svg_training.ste.run_contract import RunBusyError, RunGuard
    import ste_sweep_l011 as l011
    sha_starts = exploit.starts_sha(starts)
    if (a.run_dir / STARTS).is_file():
        with np.load(a.run_dir / STARTS) as z:
            mine = exploit.starts_sha(z["start_pos_m"])
        pin = (a.run_dir / STARTS_SHA).read_text().strip() if (a.run_dir / STARTS_SHA).is_file() else None
        if mine != pin or mine != sha_starts:
            return refuse(f"the starts of {a.run_dir} (sha256 {mine}, pinned {pin}) are not the tier-1 run's "
                          f"({sha_starts}): a changed start is refused")
    device = "cpu" if a.dry_cpu else str(s["run"]["device"])
    if device.startswith("cuda") and not torch.cuda.is_available():
        return refuse("the settings play on cuda and PyTorch sees no GPU")
    job = a.run_dir / "job.json"
    if job.is_file():
        gpu_h = float(json.loads(job.read_text()).get("gpu_h", 0))
        if abs(gpu_h - a.cap_h) > 1e-9:
            return refuse(f"the launcher asked for {gpu_h} GPU-h, --cap-h is {a.cap_h}: keep the two equal")
        if not device.startswith("cuda"):
            return refuse("a launched job on the CPU: runs of record play on the GPU (--dry-cpu is for tests)")
    a.run_dir.mkdir(parents=True, exist_ok=True)
    try:
        with RunGuard(a.run_dir, cap_s=a.cap_h * HOUR_S) as guard:
            changed = l011.pin_code(a)
            if changed:
                return refuse(changed)
            if not pinned.is_file():
                shutil.copyfile(a.settings, a.run_dir / SETTINGS_COPY)
                np.savez_compressed(a.run_dir / STARTS, start_pos_m=starts, start_miss=miss)
                atomic.write_text(a.run_dir / STARTS_SHA, sha_starts + "\n")
                atomic.write_text(pinned, sha + "\n")
                l011.write_json(stamp, {**want, "device": device, "cap_h": a.cap_h, "settings_sha256": sha,
                                        "tier1_sha256": s["tier1"]["sha256"], "start_sha256": sha_starts,
                                        "alloc_conf": os.environ.get("PYTORCH_CUDA_ALLOC_CONF"),
                                        "projection": a.projection})
            state = guard.load_latest()
            launches = int((state.state if state is not None else {}).get("launches", 0)) + 1
            ref = exploit.Reference(starts, miss, {}, {"seed": int(s["run"]["seed"])})
            return Context(s, a, device, world_factory, ref, sha_starts).play(guard, launches)
    except RunBusyError as err:
        return refuse(str(err))


def _say_terminal(problem: tuple[int, str]) -> int:
    print(problem[1], file=sys.stderr, flush=True)
    return problem[0]


# ================================================================================================ measurements
def device_used_mib() -> int | None:
    """Device-wide memory in use (MiB), the largest over the GPUs nvidia-smi lists; None without nvidia-smi."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=20, check=True).stdout
        values = [int(x) for x in out.split() if x.strip().isdigit()]
        return max(values) if values else None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def peak_rss_mb() -> float:
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0      # Linux: KiB


class Context:
    """Everything one size's run reads, loaded once."""

    def __init__(self, s: dict, a, device: str, world_factory, ref, sha_starts: str):
        import numpy as np

        from svg_training.ste import exploit
        self.s, self.a, self.device, self.np, self.ex, self.ref = s, a, device, np, exploit, ref
        self.size = a.size
        self.n = int(a.games or s["run"]["games_per_cell"])
        self.seed = int(s["run"]["seed"])
        self.sha_starts = sha_starts
        self.world_factory = world_factory or (torch_world_factory if a.dry_cpu else isaac_world_factory)
        self.world = None
        self.cfgs = {"reach": tier2_cfg(s, "reach"), "main": tier2_cfg(s, "main")}

    def cfg(self, batch: str):
        return self.cfgs[batch_game(batch)]

    def keep(self) -> list[int]:
        k = min(int(self.s["cells"]["keep_games"]), self.n)
        return [c * self.n + g for c in range(len(main_cells(self.s, self.size))) for g in range(k)]

    # ------------------------------------------------------------------------------------------- controls
    def check_batch(self, batch: str, pg: dict) -> dict:
        """The batch's own control: the tier it ran (2: the physics drone), no non-finite wrench or setpoint, no
        non-finite action, no tag (the tag is off), and its known answer (reach: a reach in every game; stand: none)."""
        from svg_training.ste import sweep, tier2_train as T
        np = self.np
        ran, nf_phys = T.batch_tier(pg), int(pg["physics_nonfinite"])
        nf_act = int(np.sum(pg["nonfinite_actions"]))
        tags = int(np.sum(pg["tags"]))
        if batch == "reach":
            ok, text = sweep.check_reach_fires(pg)
        elif batch == "stand":
            ok, text = sweep.check_never_reaches(pg)
        else:
            unfinished = int(np.sum(pg["outcome"] == self.ex.RUNNING))
            ok, text = True, f"{len(pg['outcome'])} games ({unfinished} unfinished at {pg['steps_played']} ticks)"
        ok = ok and ran == 2 and nf_phys == 0 and tags == 0
        status = NONFINITE if nf_act or nf_phys else PASS if ok else FAIL
        upsets = int(np.sum(pg["upset"])) if "upset" in pg else None
        return {"status": status, "tier": ran, "physics_nonfinite": nf_phys, "nonfinite_actions": nf_act, "tags": tags,
                "upsets": upsets,
                "detail": f"{text}; ran {pg['motion']} (tier {ran}, want 2); non-finite wrench or setpoint {nf_phys}; "
                          f"non-finite actions {nf_act}; tags {tags} (tag off: 0); upset games {upsets} (INFO)"}

    def check_starts(self, pg: dict) -> dict:
        shas = set(pg["start_sha256"])
        ok = shas == {self.sha_starts}
        return {"status": PASS if ok else FAIL,
                "detail": f"{len(shas)} start set(s) over {len(pg['start_sha256'])} cells; starts.npz {self.sha_starts[:12]}"}

    def check_memory(self, meta: dict) -> dict:
        m = self.s["memory"]
        used = meta.get("device_used_mib")
        if used is None:
            return {"status": INFO, "info": True, "detail": "device memory not measured (no GPU or no nvidia-smi)"}
        need = used / 1024.0 + (float(m["smoke_margin_gb"]) if self.a.smoke else 0.0)
        ok = need <= float(m["limit_gb"])
        gated = bool(self.a.smoke) and not self.a.dry_cpu
        status = (PASS if ok else FAIL) if gated else INFO
        margin = f" + {m['smoke_margin_gb']} GB margin" if self.a.smoke else ""
        return {"status": status, "info": not gated, "device_used_gib": used / 1024.0, "limit_gb": m["limit_gb"],
                "detail": f"device-wide {used / 1024.0:.2f} GiB after the batch{margin} {'<=' if ok else '>'} "
                          f"{m['limit_gb']} GB ({'gated: smoke' if gated else 'INFO: run of record'})"}

    def repeat(self, pg: dict) -> dict:
        cells = main_cells(self.s, self.size)
        i, j = len(cells) - 1, cells.index(cells[-1])
        a, b = self.ex.slice_cell(pg, j, self.n), self.ex.slice_cell(pg, i, self.n)
        ha, hb = (int(self.np.sum(x["outcome"] == self.ex.GUARD_WIN)) for x in (a, b))
        differ = int(self.np.sum(a["outcome"] != b["outcome"]))
        return {"status": INFO, "info": True, "holds": [ha, hb], "outcome_differs": differ,
                "detail": f"{cells[j][0]} v {cells[j][1]}: holds {ha} / {hb} (repeat), {differ} games end otherwise "
                          f"(INFO: each copy draws its own state error)"}

    def agreement(self, batch: str) -> dict:
        from types import SimpleNamespace

        from svg_training.ste import tier2_train as T
        c = self.s["controls"]
        gates = SimpleNamespace(controls={"agree_guard": self.s["cells"]["guards"][self.size][0],
                                          "agree_strike": c["agree_strike"], "agree_ticks": c["agree_ticks"],
                                          "agree_max_m": c["agree_max_m"]},
                                run={"size": self.size, "train_seed": int(c["agree_seed"])})
        return T.physics_agreement(gates, self.cfg(batch), self.world, self.device)

    # ------------------------------------------------------------------------------------------- the run
    def play(self, guard, launches: int) -> int:
        import torch

        from svg_training.core.physics_layer import load_game_physics_params
        from svg_training.ste import scoring, sweep
        from svg_training.ste.run_contract import EXIT_FOR_STOP, STOP_CAP
        from svg_training.viz import replay3d as r3
        import ste_sweep_l011 as l011
        rd, size = self.a.run_dir, self.size
        (rd / GAMES).mkdir(exist_ok=True)
        controls = json.loads((rd / CONTROLS_FILE).read_text()) if (rd / CONTROLS_FILE).is_file() else {}
        every, seen = int(self.s["run"]["cap_check_every_ticks"]), [0]
        state = {"launches": launches}
        cuda = str(self.device).startswith("cuda")

        def should_stop() -> bool:
            if guard.stop_requested:
                return True
            seen[0] += 1
            return seen[0] % every == 0 and guard.cap_reached()

        def save() -> None:
            guard.save(len(controls), {**state, "done": sorted(controls)})

        def settle(key: str, ctl: dict) -> int | None:
            controls[key] = ctl
            l011.write_json(rd / CONTROLS_FILE, controls)
            say(f"{key} {ctl['status']}: {ctl['detail'][:400]}")
            save()
            code = scoring.ending({key: ctl})
            if code is not None:
                write_md(rd, self, controls, None)
                say(f"{'NON-FINITE' if code == 5 else 'CONTROL FAILED'}: no number is reported (exit {code})")
            return code

        pgs: dict = {}
        try:
            if "tier1_run_ok" not in controls:
                code = settle("tier1_run_ok", {"status": PASS, "tier1_run": str(Path(self.a.tier1_run).resolve()),
                                               "detail": f"the tier-1 run is complete, every control PASS, gate file "
                                                         f"{self.s['tier1']['sha256'][:12]}, one start set for {size} "
                                                         f"({self.sha_starts[:12]})"})
                if code is not None:
                    return code
            if controls.get(f"condition_{size}", {}).get("status") != PASS:
                code = settle(f"condition_{size}", condition_check(self.s))
                if code is not None:
                    return code
            g, x = (int(v) for v in size.split("v"))
            cells_n = len(main_cells(self.s, size)) * self.n
            t0 = time.perf_counter()
            self.world = self.world_factory(cells_n, g + x, load_game_physics_params(self.cfgs["main"]), self.device)
            say(f"world: {getattr(self.world, 'label', type(self.world).__name__)}, {cells_n} games x {g + x} drones "
                f"({time.perf_counter() - t0:.0f} s)")
            for batch in BATCHES:
                name = f"{batch}_{size}"
                key = {"reach": f"reach_fires_{size}", "stand": f"stand_still_{size}", "main": f"tier2_{size}"}[batch]
                path = rd / GAMES / f"{name}.npz"
                if controls.get(key, {}).get("status") == PASS and path.is_file():
                    pgs[batch] = scoring.load_batch(path)
                    continue
                akey = f"c1a_{batch}_{size}_launch{launches}"
                if akey not in controls:
                    ag = self.agreement(batch)
                    code = settle(akey, {"status": PASS if ag["pass"] else FAIL, **ag,
                                         "detail": f"{ag['games']} games x {ag['drones']} drones x {ag['ticks']} ticks "
                                                   f"on {ag['world']}: largest gap {ag['max_gap_m']:.5f} m (limit "
                                                   f"{ag['limit_m']} m)"})
                    if code is not None:
                        return code
                cells = batch_cells(self.s, size, batch)
                ticks = batch_ticks(self.s, batch, self.a.max_ticks)
                say(f"batch {name}: {len(cells)} cells x {self.n} games, up to {ticks} ticks on {self.device}")
                if cuda:
                    torch.cuda.reset_peak_memory_stats()
                t0 = time.perf_counter()
                pg = self.ex.play_cells(self.cfg(batch), size, self.ref, cells, self.n, self.device, self.seed, ticks,
                                        should_stop=should_stop, world=self.world,
                                        keep=self.keep() if batch == "main" else None)
                if cuda:
                    torch.cuda.synchronize()
                took = time.perf_counter() - t0
                trajs = pg.pop("trajectories", None)
                meta = {"batch": name, "cells": [list(c) for c in cells], "games_per_cell": self.n, "seconds": took,
                        "steps_played": int(pg["steps_played"]), "ticks_cap": ticks,
                        "s_per_tick": took / max(int(pg["steps_played"]), 1), "motion": str(pg["motion"]),
                        "physics_nonfinite": int(pg["physics_nonfinite"]), "backend": self.cfg(batch).starling.backend,
                        "params": self.cfg(batch).starling.physics_params, "device": self.device,
                        "host": platform.node(), "peak_rss_mb": peak_rss_mb(),
                        "torch_peak_allocated_bytes": torch.cuda.max_memory_allocated() if cuda else None,
                        "torch_peak_reserved_bytes": torch.cuda.max_memory_reserved() if cuda else None,
                        "device_used_mib": device_used_mib() if cuda else None,
                        "upsets": int(self.np.sum(pg["upset"])) if "upset" in pg else None}
                scoring.save_batch(path, pg)
                if trajs is not None:
                    self.save_trajectories(r3, trajs, cells, name)
                l011.write_json(path.with_suffix(".json"), meta)
                say(f"{name}: {meta['steps_played']} ticks, {took:.1f} s, {meta['s_per_tick'] * 1e3:.1f} ms per tick")
                checks = [(f"starts_{name}", lambda: self.check_starts(pg)),
                          (f"memory_{name}", lambda: self.check_memory(meta)),
                          (key, lambda: self.check_batch(batch, pg))]
                if batch == "main":
                    checks.append((f"repeat_{size}", lambda: self.repeat(pg)))
                for ckey, check in checks:
                    code = settle(ckey, {**check(), "seconds": took})
                    if code is not None:
                        return code
                pgs[batch] = pg
        except sweep.SweepStopped:
            save()
            reason = guard.stop_reason() or STOP_CAP
            say(f"stopped ({reason}); the same command resumes at the next batch not yet checked")
            return EXIT_FOR_STOP[reason]
        bad = {k: v["status"] for k, v in controls.items() if v["status"] not in OK_STATUSES
               or (v["status"] == INFO and not v.get("info"))}
        if bad:
            say(f"not published: controls not passed {bad}")
            write_md(rd, self, controls, None)
            from svg_training.ste.run_contract import EXIT_CONTROL_FAILED
            return EXIT_CONTROL_FAILED
        result = results_of(self, controls, pgs, guard)
        result["complete"] = True                                       # written last
        l011.write_json(rd / RESULTS, result)
        write_md(rd, self, controls, result)
        guard.save(len(controls), {**state, "done": sorted(controls), "phase": "done"})
        say(f"done: {rd / 'results.md'}")
        return 0

    def save_trajectories(self, r3, trajs: list, cells: list, batch: str) -> None:
        """Every kept game of the main batch: trajectories/<cell>_<Guard>__<Strike>/g<game>.npz and .json."""
        k = min(int(self.s["cells"]["keep_games"]), self.n)
        for t in trajs:
            gi = int(t.meta["global_index"])
            c, game = divmod(gi, self.n)
            t.meta.update({"size": self.size, "guard": cells[c][0], "strike": cells[c][1], "cell": c, "game": game,
                           "batch": batch, "tier": 2, "kept_per_cell": k})
            r3.save_trajectory(self.a.run_dir / TRAJ / f"c{c:02d}_{cells[c][0]}__{cells[c][1]}" / f"g{game:04d}", t)


# ================================================================================================ the condition check
def condition_check(s: dict) -> dict:
    """condition_<S>: the tier-2 config equals the blocking file but for the backend and the parameter file; the main
    file is the blocking file but for [estimate_error]; the nominal parameter file differs from the off one only in
    state_error_* and flies its file's values, with the position error on."""
    from svg_training.core.physics_layer import load_game_physics_params
    from svg_training.models.physics_params import ERROR_KEYS
    from svg_training.ste import tier2_train as T
    blocking, cfg2 = game_cfg(s, "blocking"), tier2_cfg(s, "main")
    diff = T.cfg_differences(blocking, cfg2)
    main_diff = T.cfg_differences(blocking, game_cfg(s, "main"))
    p = load_game_physics_params(cfg2)
    off = load_game_physics_params(blocking.replace(**{"starling.backend": "physics",
                                                       "starling.physics_params": s["params"]["off"]["file"]}))
    other = [f.name for f in dataclasses.fields(p) if f.name not in ERROR_KEYS and f.name != "source"
             and getattr(p, f.name) != getattr(off, f.name)]
    from svg_training.ste.noise_rule import _items
    want = dict(_items(tomllib.loads(_path(s["params"]["nominal"]["file"]).read_text())))
    flies = {k: getattr(p, k) for k in ERROR_KEYS}
    same = all(k in want for k in ERROR_KEYS) and flies == {k: float(want[k]) for k in ERROR_KEYS}
    pos_on = float(flies["state_error_pos_m"]) > 0
    ok = (sorted(diff) == ["starling.backend", "starling.physics_params"] and bool(main_diff)
          and all(d.startswith("estimate_error.") for d in main_diff) and not other and same and pos_on)
    return {"status": PASS if ok else FAIL, "differs": diff, "main_differs": main_diff,
            "params_differ_besides_error": other, "state_error": flies,
            "detail": f"tier 2 v the blocking file: {diff}; the main file v the blocking file: {main_diff}; the "
                      f"parameter file differs from the off file besides state_error_* in {other}; flies "
                      f"{'its file' if same else 'NOT its file'} (position error {'on' if pos_on else 'OFF'})"}


# ================================================================================================ results
def _rate(k: int, n: int) -> dict:
    from svg_training.core.metrics import wilson_interval
    lo, hi = wilson_interval(int(k), int(n)) if n else (None, None)
    return {"k": int(k), "n": int(n), "rate": k / n if n else None, "ci": [lo, hi]}


def results_of(ctx: Context, controls: dict, pgs: dict, guard) -> dict:
    np, ex = ctx.np, ctx.ex
    main = pgs["main"]
    rows = []
    for i, c in enumerate(main_cells(ctx.s, ctx.size)):
        cp = ex.slice_cell(main, i, ctx.n)
        o = cp["outcome"]
        done = o != ex.RUNNING
        finite = np.isfinite(cp["closest_3d_m"])
        rows.append({"cell": list(c), "repeat": i == len(main_cells(ctx.s, ctx.size)) - 1,
                     "hold": _rate(int(np.sum(o == ex.GUARD_WIN)), int(np.sum(done))),
                     "reaches": int(np.sum(o == ex.STRIKE_WIN)), "unfinished": int(np.sum(~done)),
                     "closest_3d_min_m": float(cp["closest_3d_m"][finite].min()) if finite.any() else None,
                     "length_median_s": float(np.median(cp["end_step"][done]) * 0.05) if done.any() else None,
                     "upsets": int(np.sum(cp["upset"])) if "upset" in cp else None})
    batches = {}
    for b in BATCHES:
        p = ctx.a.run_dir / GAMES / f"{b}_{ctx.size}.json"
        batches[b] = json.loads(p.read_text()) if p.is_file() else None
    from ste_exploit_l012 import machine
    m = machine()
    return {"what": f"STE {ctx.s['run']['task']}: height scripts, tier 2, {ctx.size}; {OBSERVED}",
            "task": ctx.s["run"]["task"], "kind": ctx.s["run"]["kind"],
            "simulator": SIMULATOR_DRY if ctx.a.dry_cpu else SIMULATOR, "size": ctx.size, "controls_pass": True,
            "cells": rows, "batches": batches, "games": ctx.n, "seed": ctx.seed, "start_sha256": ctx.sha_starts,
            "tier1_run": str(Path(ctx.a.tier1_run).resolve()), "tier1_sha256": ctx.s["tier1"]["sha256"],
            "device": ctx.device, "dry_cpu": bool(ctx.a.dry_cpu), "smoke": bool(ctx.a.smoke),
            "max_ticks": ctx.a.max_ticks, "effective_s": guard.effective_s(), "cap_h": ctx.a.cap_h,
            "projection": ctx.a.projection, "machine": m,
            "code": json.loads((ctx.a.run_dir / "code.json").read_text()), "settings_sha256": _sha(ctx.a.settings)}


def write_md(run_dir: Path, ctx: Context, controls: dict, result: dict | None) -> None:
    from svg_training.ste import atomic
    sim = SIMULATOR_DRY if ctx.a.dry_cpu else SIMULATOR
    lines = [f"Simulator: {sim}. {OBSERVED.capitalize()}; nothing here is a flight result. State-error values: "
             "EXPLORATORY (T63).", "", f"# {ctx.s['run']['task']}: height scripts on tier 2, {ctx.size} (INFO)", "",
             "## Controls (read these first; any control not PASS or INFO: no number is reported)", "",
             "| Control | Status | Detail |", "|---|---|---|"]
    lines += [f"| {k} | **{v['status']}** | {v['detail']} |" for k, v in controls.items()]
    if result is not None:
        lines += ["", f"## Holds per cell ({result['games']} games a cell, the tier-1 run's starts; Wilson 95 %)", "",
                  "| Guard | Strike | holds | finished | interval | reaches | unfinished | closest 3-D min (m) | "
                  "length median (s) |", "|---|---|---|---|---|---|---|---|---|"]
        for r in result["cells"]:
            h = r["hold"]
            ci = "-" if h["ci"][0] is None else f"{h['ci'][0]:.3f}-{h['ci'][1]:.3f}"
            lines.append(f"| {r['cell'][0]}{' (repeat)' if r['repeat'] else ''} | {r['cell'][1]} | {h['k']} | {h['n']} "
                         f"| {ci} | {r['reaches']} | {r['unfinished']} | {r['closest_3d_min_m']} | "
                         f"{r['length_median_s']} |")
        lines += ["", "## Batches (speed and memory)", "",
                  "| Batch | ticks | s | s per tick | torch peak reserved (GiB) | device-wide (GiB) | peak RSS (MB) | host |",
                  "|---|---|---|---|---|---|---|---|"]
        for b in result["batches"].values():
            if b is None:
                continue
            res = "-" if b["torch_peak_reserved_bytes"] is None else f"{b['torch_peak_reserved_bytes'] / 2 ** 30:.2f}"
            dev = "-" if b["device_used_mib"] is None else f"{b['device_used_mib'] / 1024:.2f}"
            lines.append(f"| {b['batch']} | {b['steps_played']} | {b['seconds']:.1f} | {b['s_per_tick']:.4f} | {res} | "
                         f"{dev} | {b['peak_rss_mb']:.0f} | {b['host']} |")
        lines += ["", "Tier 2 is another drone model, not a correction of tier 1. The reading (tier 1 against tier 2) "
                  "is scripts/ste_l210_read.py's."]
    atomic.write_text(run_dir / "results.md", "\n".join(lines) + "\n")


# ================================================================================================ Isaac
def _isaac_cli() -> int:
    """Isaac Sim starts headless before torch is imported; the process leaves through os._exit (as L1.8, L2.6)."""
    code = 1
    try:
        from _isaac_app import start_headless
        args, _app = start_headless(parser(isaac=True))
        args.headless = True
        code = run(args)
    except KeyboardInterrupt:
        code = 4
    except SystemExit as ex:
        code = ex.code if isinstance(ex.code, int) else 2
    except BaseException:  # noqa: BLE001
        traceback.print_exc()
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(code)
    return code


if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--dry-cpu" not in argv:
        problem = pre_isaac_problem(argv)
        if problem:
            print(f"refused: {problem[1]}" if problem[0] == 2 else problem[1], file=sys.stderr)
            sys.exit(problem[0])
        _isaac_cli()
    sys.exit(main())
