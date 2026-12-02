#!/usr/bin/env python
"""STE task L2.11 strike-dwell sweep: the CPU comparison across the runs (spec ste_learning/drafts/L2_11_SPEC.md, frozen
2 Dec 2026, "Checks in scripts/ste_dwell_compare.py", "H2", "Reading"; its freeze notes first). Reads only.

    unset PYTHONPATH
    # after each run (the reader first): the checks that gate the next launch, and the tables
    CUDA_VISIBLE_DEVICES="" PYTHONPATH=source <python> scripts/ste_dwell_compare.py --run 1=<T123> --run 40=<N=40 run> \\
        --repro <N1-REPRO folder> --out <folder>
    # the r4v3 tripwire on a RUNNING job (freeze note 2: the per-batch files only; C-pair and C-mono on the named groups)
    CUDA_VISIBLE_DEVICES="" PYTHONPATH=source <python> scripts/ste_dwell_compare.py --run 1=<T123> --run 40=<running> \\
        --repro <N1-REPRO folder> --groups r4v3 --out <folder>

``--run N=DIR``: any subset of runs that includes N = 1 (L2.9's run T123, the N = 1 arm) and N in {10, 20, 40}.
``--repro DIR``: N1-REPRO's folder (``scripts/ste_l29_clips.py --only replay`` on T123 at commit C); C-code reads its
``replay3d.json``. Not in the spec's command lines (they cannot check C-code without it): the lead adds it.

**Refused (exit 2, nothing written)** unless: every run's ``gates.toml`` has its pinned sha256 (``gates.sha256``) and
equals the committed gate file of its N (N = 1: ``configs/ste_l2/ratio_noise_gates.toml``; N: ``dwell_n<N>_gates.toml``),
its game files are unchanged (``sweep.game_file_problems``); the main game's ``win_steps_in_zone`` equals the label N; no
control FAILED (full mode: every control PASS and the run finished, ``results.json`` written, not stopped); and C-code
holds: N1-REPRO's ``replay3d.json`` says ``all_equal`` and its commit equals, by the 12-character prefix (freeze note 1),
every commit in every N > 1 run's ``code.json`` (``first`` and every ``changes`` entry), whose diffs are all empty; with
``--commit C`` all of them equal C too. ``--out`` must be a folder of its own, outside every run folder.

**Checks (exit 1: a check failed or H2 fired; every word withheld, the tables not written)**
- C-pair: per size group (and per named group with ``--groups``), every batch's cell list and per-cell start sha256 on
  disk equal T123's (``cells/<group>__bNN.json``), and the two gate files plan the same cells.
- C-mono: per cell, the games held at N = 1 and won by the Strike team at N (nesting violations); a cell above
  MONO_SUSPECT_SHARE of its games (10 of 1,000, PROPOSED) fails.
- C-dwell (full mode): in the reach-fires games (their starts checked equal first), win tick at N minus T123's >= N - 1 in
  every game and exactly N - 1 in more than DWELL_MOST_SHARE of them (the builder's number for the spec's "most"); and every
  sweep game won at both N = 1 and N has its tick at N >= its N = 1 tick + N - 1.
- H2 (full mode; human gate): at each N > 1 and size, ``guard_parked_centre`` and ``guard_parked_ring``'s worst hold over
  the Strike scripts (reading 1, the gate file's ``[read]`` line): either "defended" -> that N is flagged trivial: exit 1,
  the lead asks the owner. INFO beside it (stops nothing): a parked script defended in reading 2 or 3 only, or a parked
  cell holding H2_INFO_CELL_SHARE of its games or more (100 of 1,000).

**Writes** (only inside ``--out``): ``dwell_readings.json`` and ``.md`` (the checks; when all pass, the spec's tables
1-6), ``figures/defended_map.png`` and ``figures/win_time_cdf_4v3.png``; with ``--groups``: ``dwell_trip.json``/``.md``.
The words come from the unchanged reader's own functions (``scripts/ste_ratio_read.read_run``). Observed in the
training simulator; not a flight. Exit codes: 0 every check clean; 1 a check failed or H2 fired; 2 refused."""
from __future__ import annotations

import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

from svg_training.core.game_config import TICK_S  # noqa: E402
from svg_training.core.rewards import GUARD_WIN, STRIKE_WIN  # noqa: E402
from svg_training.ste import ratio, sweep  # noqa: E402

EXIT_DONE, EXIT_CHECK_FAILED, EXIT_REFUSED = 0, 1, 2
SPEC = "ste_learning/drafts/L2_11_SPEC.md"
COMMITTED = {1: ROOT / "configs" / "ste_l2" / "ratio_noise_gates.toml",
             **{n: ROOT / "configs" / "ste_l2" / f"dwell_n{n}_gates.toml" for n in (10, 20, 40)}}
MAIN_GAME = "blocking"
REACH_FIRES = ("ctl_reach_fires_1v1", "ctl_reach_fires_5v3")
PARKED = ("guard_parked_centre", "guard_parked_ring")
KEY_SIZE = "4v3"
COMMIT_PREFIX = 12                                   # freeze note 1: replay3d.json holds rev-parse --short=12
EMPTY_DIFF_SHA256 = hashlib.sha256(b"").hexdigest()  # code.json's diff_sha256 of a clean tree
MONO_SUSPECT_SHARE = 0.01                            # PROPOSED (spec C-mono): more than 10 of 1,000 games in a cell
DWELL_MOST_SHARE = 0.5                               # builder's number for the spec's "most": more than half
DWELL_SWEEP_SHARE = 0.01                             # R76 (owner, 3 Dec 2026): C-dwell's sweep clause allows this share of
#   a cell's games won at both N with the N tick < the N = 1 tick + N - 1 (as C-mono): paired games drift apart at the
#   float level through the filter's early stop (its working batch follows the batch-mates); the reach fires stay exact
H2_INFO_CELL_SHARE = 0.1                             # spec H2 INFO: a parked cell at 100 of 1,000 or more
PASS, FAIL, NOT_RUN = "PASS", "FAIL", "not run"
READING_1 = "all"


class Refused(Exception):
    """Bad input: the message names the first problem (exit 2, nothing written)."""


def say(text: str) -> None:
    print(f"[dwell compare] {text}", flush=True)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ================================================================================================ loading and refusals
def parse_runs(items: list[str]) -> dict[int, Path]:
    runs: dict[int, Path] = {}
    for item in items:
        label, sep, folder = item.partition("=")
        if not sep or not label.isdigit() or not folder:
            raise Refused(f"--run {item!r}: expected N=DIR, as 1=runs/<T123>")
        n = int(label)
        if n in runs:
            raise Refused(f"--run: N = {n} given twice")
        runs[n] = Path(folder)
    if 1 not in runs:
        raise Refused("--run 1=<T123> is required: every check compares against the N = 1 arm")
    if len(runs) < 2:
        raise Refused("give at least one N > 1 run beside N = 1")
    return runs


def load_pinned(run_dir: Path, n: int, committed: dict[int, Path]) -> sweep.Gates:
    """The run's pinned gate file, checked against its pin, the committed file of its N, its game files and its label."""
    if n not in committed:
        raise Refused(f"N = {n}: no committed gate file for this N (known: {sorted(committed)})")
    copy, pin = run_dir / "gates.toml", run_dir / "gates.sha256"
    if not copy.is_file() or not pin.is_file():
        raise Refused(f"{run_dir}: gates.toml or gates.sha256 missing (not a sweep run folder)")
    sha = sha256_file(copy)
    if sha != pin.read_text().strip():
        raise Refused(f"{copy} does not have its pinned sha256 {pin.read_text().strip()[:12]}")
    if sha != sha256_file(committed[n]):
        raise Refused(f"N = {n}: {copy} (sha256 {sha[:12]}) is not the committed {committed[n].name} "
                      f"(sha256 {sha256_file(committed[n])[:12]})")
    gates = sweep.load_gates(copy)
    problems = sweep.game_file_problems(gates)
    if problems:
        raise Refused(f"N = {n}: game files changed since the run: {'; '.join(problems)}")
    got = sweep.variant_cfg(gates, MAIN_GAME).rules.win_steps_in_zone
    if got != n:
        raise Refused(f"N = {n}: the main game ({gates.games[MAIN_GAME].file}) plays win_steps_in_zone = {got}, not {n}")
    return gates


def check_controls(run_dir: Path, n: int, finished: bool) -> dict:
    path = run_dir / "controls.json"
    if not path.is_file():
        raise Refused(f"N = {n}: {path} missing")
    controls = json.loads(path.read_text())
    failed = sorted(k for k, v in controls.items() if v.get("status") == FAIL)
    if failed:
        raise Refused(f"N = {n}: control(s) FAILED: {failed}")
    if finished:
        results = run_dir / "results.json"
        if not results.is_file():
            raise Refused(f"N = {n}: {results} missing: the run has not finished (use --groups on a running job)")
        stopped = json.loads(results.read_text()).get("stopped")
        if stopped:
            raise Refused(f"N = {n}: the run stopped ({stopped})")
        open_ = sorted(k for k, v in controls.items() if v.get("status") != PASS)
        if open_:
            raise Refused(f"N = {n}: control(s) not PASS: {open_}")
    return controls


def code_entries(run_dir: Path) -> list[dict]:
    """Every code identity a run folder recorded: ``code.json`` ``first`` and each ``changes`` entry."""
    path = run_dir / "code.json"
    if not path.is_file():
        raise Refused(f"{path} missing")
    d = json.loads(path.read_text())
    return [d["first"], *d.get("changes", [])]


def check_code(runs: dict[int, Path], repro: Path, commit: str | None) -> dict:
    """C-code (freeze note 1: 12-character prefixes). Raises Refused; returns the detail."""
    report = repro / "replay3d.json"
    if not report.is_file():
        raise Refused(f"C-code: {report} missing (N1-REPRO's report)")
    r = json.loads(report.read_text())
    if r.get("all_equal") is not True or r.get("complete") is not True:
        raise Refused(f"C-code: N1-REPRO is not EQUAL (all_equal {r.get('all_equal')}, complete {r.get('complete')})")
    c = str(r.get("commit", ""))[:COMMIT_PREFIX]
    if len(c) != COMMIT_PREFIX:
        raise Refused(f"C-code: N1-REPRO's commit {r.get('commit')!r} is not a commit")
    if commit is not None and commit[:COMMIT_PREFIX] != c:
        raise Refused(f"C-code: N1-REPRO ran at {c}, not at C = {commit[:COMMIT_PREFIX]}")
    for n, run_dir in sorted(runs.items()):
        if n == 1:
            continue
        for e in code_entries(run_dir):
            if str(e["commit"])[:COMMIT_PREFIX] != c:
                raise Refused(f"C-code: N = {n} ran at {str(e['commit'])[:COMMIT_PREFIX]}, N1-REPRO at {c}")
            if e["diff_sha256"] != EMPTY_DIFF_SHA256:
                raise Refused(f"C-code: N = {n} ran with uncommitted changes (diff sha256 {e['diff_sha256'][:12]})")
    return {"status": PASS, "commit": c, "detail": f"N1-REPRO EQUAL at {c}; every N > 1 run's code.json at {c}, no diff"}


# ================================================================================================ per-batch files
def sweep_groups(gates: sweep.Gates) -> dict[str, sweep.PlannedGroup]:
    return {p.spec.name: p for p in sweep.build_plan(gates) if p.spec.role == sweep.ROLE_SWEEP}


def plan_of(gates: sweep.Gates) -> dict:
    return {p.spec.name: p for p in sweep.build_plan(gates)}


def batch_meta(run_dir: Path, bid: str) -> dict | None:
    path = run_dir / "cells" / (bid.replace("/", "__") + ".json")
    return json.loads(path.read_text()) if path.is_file() else None


def batch_arrays(run_dir: Path, bid: str, keys=("outcome", "end_step")) -> dict:
    with np.load(run_dir / "cells" / (bid.replace("/", "__") + ".npz")) as d:
        return {k: np.asarray(d[k]) for k in keys}


def check_pair(base: tuple[Path, sweep.Gates], other: tuple[Path, sweep.Gates], names: list[str], strict: bool) -> dict:
    """C-pair over the groups ``names`` (by name, in both gate files). ``strict``: a batch not on disk refuses (--groups)."""
    (bdir, bg), (odir, og) = base, other
    bplan, oplan = plan_of(bg), plan_of(og)
    bad, batches = [], 0
    for name in names:
        if name not in bplan or name not in oplan:
            raise Refused(f"C-pair: group {name!r} is not in both gate files")
        bp, op = bplan[name], oplan[name]
        if list(bp.cells) != list(op.cells) or [list(b) for b in bp.batches] != [list(b) for b in op.batches]:
            bad.append(f"{name}: the gate files plan different cells or batches")
            continue
        for i in range(len(op.batches)):
            bid = op.batch_id(i)
            a, b = batch_meta(bdir, bid), batch_meta(odir, bid)
            if a is None or b is None:
                if strict:
                    raise Refused(f"C-pair: {bid} is not on disk in {'T123' if a is None else odir.name}")
                bad.append(f"{bid}: not on disk")
                continue
            batches += 1
            if a["cells"] != b["cells"]:
                bad.append(f"{bid}: cell lists differ")
            if a["start_sha256"] != b["start_sha256"]:
                k = sum(x != y for x, y in zip(a["start_sha256"], b["start_sha256"]))
                bad.append(f"{bid}: start sha256 of {k} cell(s) differ")
    return {"status": FAIL if bad else PASS, "batches": batches, "problems": bad,
            "detail": "; ".join(bad) if bad else f"{batches} batch(es): cells and starts equal"}


def check_mono(base_dir: Path, run_dir: Path, gates: sweep.Gates, names: list[str]) -> dict:
    """C-mono per cell: held at N = 1 and won at N (violations); also won at 1 and held at N (converted)."""
    n = int(gates.run["games_per_cell"])
    plan = plan_of(gates)
    cells, over, total, converted = {}, [], 0, 0
    for name in names:
        p = plan[name]
        for i, batch in enumerate(p.batches):
            bid = p.batch_id(i)
            a, b = batch_arrays(base_dir, bid)["outcome"], batch_arrays(run_dir, bid)["outcome"]
            for j, cell in enumerate(batch):
                sl = slice(j * n, (j + 1) * n)
                v = int(np.sum((a[sl] == GUARD_WIN) & (b[sl] == STRIKE_WIN)))
                c = int(np.sum((a[sl] == STRIKE_WIN) & (b[sl] == GUARD_WIN)))
                cells[f"{name} {cell[0]} v {cell[1]}"] = {"violations": v, "converted": c, "games": n}
                total += v
                converted += c
                if v > MONO_SUSPECT_SHARE * n:
                    over.append(f"{name} {cell[0]} v {cell[1]}: {v} of {n}")
    return {"status": FAIL if over else PASS, "violations": total, "converted": converted, "cells_over": over,
            "limit_share": MONO_SUSPECT_SHARE, "cells": cells,
            "detail": (f"cells over {MONO_SUSPECT_SHARE:.0%}: {over}" if over else
                       f"{total} nesting violation(s) in {len(cells)} cells (none over {MONO_SUSPECT_SHARE:.0%}); "
                       f"{converted} games won at N = 1 held at N")}


def check_dwell(base: tuple[Path, sweep.Gates], other: tuple[Path, sweep.Gates], n_ticks: int) -> dict:
    """C-dwell: the reach-fires games (pairing checked first; every delay >= N - 1, most exactly) and the sweep games won at
    both N = 1 and N: per cell at most DWELL_SWEEP_SHARE of the games early (R76, owner 3 Dec 2026; the frozen spec's
    clause was "every game", kept in ``original_clause``)."""
    (bdir, bg), (odir, og) = base, other
    bad, delays = [], []
    for name in REACH_FIRES:
        bid = plan_of(og)[name].batch_id(0)
        a, b = batch_meta(bdir, bid), batch_meta(odir, bid)
        if a is None or b is None:
            bad.append(f"{bid}: not on disk")
            continue
        if a["start_sha256"] != b["start_sha256"]:
            bad.append(f"{bid}: the starts differ from T123's: not paired, not compared")
            continue
        x, y = batch_arrays(bdir, bid), batch_arrays(odir, bid)
        both = (x["outcome"] == STRIKE_WIN) & (y["outcome"] == STRIKE_WIN)
        if not np.all(y["outcome"] == STRIKE_WIN) or not np.all(x["outcome"] == STRIKE_WIN):
            bad.append(f"{bid}: not every game won at both N (reach fires)")
        delays += (y["end_step"][both] - x["end_step"][both]).tolist()
    d = np.asarray(delays, dtype=np.int64)
    exact = float(np.mean(d == n_ticks - 1)) if d.size else 0.0
    if d.size and int(d.min()) < n_ticks - 1:
        bad.append(f"reach fires: a win came {int(d.min())} ticks after N = 1's, less than N - 1 = {n_ticks - 1}")
    if d.size and not exact > DWELL_MOST_SHARE:
        bad.append(f"reach fires: {exact:.0%} of the games won exactly N - 1 ticks later (needs more than "
                   f"{DWELL_MOST_SHARE:.0%})")
    early, both_n, over, n_games = 0, 0, [], int(og.run["games_per_cell"])
    for name, p in sweep_groups(og).items():
        for i, batch in enumerate(p.batches):
            bid = p.batch_id(i)
            x, y = batch_arrays(bdir, bid), batch_arrays(odir, bid)
            both = (x["outcome"] == STRIKE_WIN) & (y["outcome"] == STRIKE_WIN)
            both_n += int(both.sum())
            soon = both & (y["end_step"] < x["end_step"] + n_ticks - 1)
            early += int(soon.sum())
            for j, cell in enumerate(batch):                    # R76: per cell, as C-mono
                k = int(soon[j * n_games:(j + 1) * n_games].sum())
                if k > DWELL_SWEEP_SHARE * n_games:
                    over.append(f"{name} {cell[0]} v {cell[1]}: {k} of {n_games}")
    if over:
        bad.append(f"sweep: cells over {DWELL_SWEEP_SHARE:.0%} of games won at both N with the N tick < the N = 1 tick "
                   f"+ N - 1 (R76): {over}")
    return {"status": FAIL if bad else PASS, "reach_fires_games": int(d.size), "exact_share": exact,
            "delay_min": int(d.min()) if d.size else None, "sweep_games_won_at_both": both_n, "sweep_early": early,
            "sweep_cells_over": over, "sweep_limit_share": DWELL_SWEEP_SHARE,
            "original_clause": FAIL if early else PASS,          # the frozen spec's "every game" clause, kept for the record
            "most_share": DWELL_MOST_SHARE, "problems": bad,
            "detail": "; ".join(bad) if bad else (f"reach fires: {d.size} games, every delay >= {n_ticks - 1}, "
                                                  f"{exact:.0%} exactly {n_ticks - 1}; sweep: {both_n} games won at "
                                                  f"both, {early} early (none of the cells over "
                                                  f"{DWELL_SWEEP_SHARE:.0%}; R76)")}


# ================================================================================================ H2
def h2(readings: dict, n_ticks: int, read: dict) -> dict:
    """H2 at one N from the reader's readings of that run: per size, the two parked scripts' worst hold (reading 1)."""
    line, on = float(read["defended_line"]), read["defended_on"]
    rows, fired, info = [], [], []
    for size, s in readings["sizes"].items():
        for guard in PARKED:
            words = {}
            for key, _ in readings["readings"]:
                pg = {p["guard"]: p for p in s[key]["per_guard"]}.get(guard)
                if pg is not None:
                    words[key] = ratio.verdict(int(pg["k"]), int(pg["n"]), line)[on]
            p1 = {p["guard"]: p for p in s[READING_1]["per_guard"]}.get(guard)
            if p1 is None:
                continue
            rows.append({"size": size, "guard": guard, "hardest_strike": p1["hardest_strike"], "k": int(p1["k"]),
                         "n": int(p1["n"]), "word": words.get(READING_1), "words": words})
            if words.get(READING_1) == ratio.DEFENDED:
                fired.append(f"{size} {guard} {p1['k']}/{p1['n']}")
            elif any(w == ratio.DEFENDED for w in words.values()):
                info.append(f"{size} {guard}: defended in reading 2 or 3 only")
        for c in s["cells"]:
            if c["guard"] in PARKED and c["k"] >= H2_INFO_CELL_SHARE * c["n"]:
                info.append(f"{size} {c['guard']} v {c['strike']}: {c['k']} of {c['n']}")
    return {"n": n_ticks, "status": FAIL if fired else PASS, "fired": fired, "info": info, "rows": rows,
            "detail": (f"TRIVIAL at N = {n_ticks}: {fired}: stop, ask the owner" if fired else
                       f"silent at N = {n_ticks}" + (f"; INFO: {info}" if info else ""))}


# ================================================================================================ tables 1-6
def win_seconds(end_step: np.ndarray) -> dict:
    s = np.asarray(end_step, dtype=np.float64) * TICK_S
    if not s.size:
        return {"wins": 0, "median_s": None, "p10_s": None, "p90_s": None}
    return {"wins": int(s.size), "median_s": float(np.median(s)), "p10_s": float(np.percentile(s, 10)),
            "p90_s": float(np.percentile(s, 90))}


def tables(runs: dict[int, Path], gates: dict[int, sweep.Gates], readings: dict[int, dict]) -> dict:
    ns = sorted(runs)
    big = max(ns)
    n_games = int(gates[1].run["games_per_cell"])
    t1 = []
    for size in readings[1]["sizes"]:
        for n in ns:
            s = readings[n]["sizes"][size]
            r = s[READING_1]
            t1.append({"size": size, "n": n, "script": r["best_guard"], "hardest_strike": r["hardest_strike"],
                       "k": r["hold"]["k"], "games": r["hold"]["n"], "ci": r["hold"]["ci"], "word": r["word"],
                       "words": {key: s[key]["word"] for key, _ in readings[n]["readings"]}})
    t2 = {n: {"words": {size: s[READING_1]["word"] for size, s in readings[n]["sizes"].items()},
              "ratio": (readings[n]["ratio"] or {}).get(READING_1, {}).get(readings[n]["read"]["defended_on"])}
          for n in ns}
    changed = {n: sorted(sz for sz, w in t2[n]["words"].items() if w != t2[1]["words"].get(sz)) for n in ns if n != 1}
    group = next(name for name, p in sweep_groups(gates[1]).items() if p.spec.size == KEY_SIZE)
    p = sweep_groups(gates[1])[group]
    arrays = {n: [batch_arrays(runs[n], p.batch_id(i)) for i in range(len(p.batches))] for n in ns}
    cat = {n: {k: np.concatenate([a[k] for a in arrays[n]]) for k in ("outcome", "end_step")} for n in ns}
    cells = [c for b in p.batches for c in b]

    def cell(n, c):
        j = cells.index(tuple(c))
        return {k: v[j * n_games:(j + 1) * n_games] for k, v in cat[n].items()}
    t3 = {"per_guard": {n: readings[n]["sizes"][KEY_SIZE][READING_1]["per_guard"] for n in ns},
          "cell_table": {m: {f"{c['guard']} v {c['strike']}": c["k"] for c in readings[m]["sizes"][KEY_SIZE]["cells"]}
                         for m in sorted({1, big})},
          "hardest_cell": {}}
    t4 = {"tick_s": TICK_S, "per_n": {}, "per_size_median_s": {}}
    ticks_cap = int(gates[1].run["ticks_cap"])
    for n in ns:
        r = readings[n]["sizes"][KEY_SIZE][READING_1]
        hc = (r["best_guard"], r["hardest_strike"])
        one, mine = cell(1, hc), cell(n, hc)
        won = cat[n]["outcome"] == STRIKE_WIN
        both = won & (cat[1]["outcome"] == STRIKE_WIN)
        delay = cat[n]["end_step"][both] - cat[1]["end_step"][both]
        clip = int(np.sum((cat[1]["outcome"] == STRIKE_WIN) & (cat[1]["end_step"] > ticks_cap - n + 1))) if n > 1 else 0
        t3["hardest_cell"][n] = {"cell": list(hc),
                                 "converted": int(np.sum((one["outcome"] == STRIKE_WIN) & (mine["outcome"] == GUARD_WIN))),
                                 "reverse": int(np.sum((one["outcome"] == GUARD_WIN) & (mine["outcome"] == STRIKE_WIN)))}
        t4["per_n"][n] = {"hardest_cell": {"cell": list(hc), **win_seconds(mine["end_step"][mine["outcome"] == STRIKE_WIN])},
                          "pooled": win_seconds(cat[n]["end_step"][won]),
                          "delay_ticks": ({"games": int(delay.size), "median": float(np.median(delay)),
                                           "p10": float(np.percentile(delay, 10)), "p90": float(np.percentile(delay, 90))}
                                          if delay.size else {"games": 0}),
                          "clock_clipped_n1_wins": clip,
                          "win_seconds": (cat[n]["end_step"][won] * TICK_S).tolist()}
        t4["per_size_median_s"][n] = {}
        for name, q in sweep_groups(gates[n]).items():
            ends = [batch_arrays(runs[n], q.batch_id(i)) for i in range(len(q.batches))]
            o = np.concatenate([e["outcome"] for e in ends])
            e = np.concatenate([e["end_step"] for e in ends])
            t4["per_size_median_s"][n][q.spec.size] = win_seconds(e[o == STRIKE_WIN])["median_s"]
    t5 = {n: {size: {"passes": s[READING_1]["passes_best_guard"], "busy": s[READING_1]["busy_best_guard"]}
              for size, s in readings[n]["sizes"].items()} for n in ns}
    return {"t1": t1, "t2": t2, "t2_changed": changed, "t3": t3, "t4": t4, "t5": t5}


# ================================================================================================ writing
def _w(word: str | None) -> str:
    return {ratio.DEFENDED: "D", ratio.NOT_DEFENDED: "-", ratio.CANNOT_TELL: "?"}.get(word, " ")


def render_md(out: dict) -> str:
    L = [f"# L2.11 strike-dwell comparison ({'tripwire' if out['mode'] == 'groups' else 'all checks'})", "",
         f"Spec `{SPEC}` (frozen). Runs: " + ", ".join(f"N = {n}: `{d}`" for n, d in out["runs"].items())
         + f". Observed in the training simulator, tier 1.", "", "## Checks", "", "| Check | Status | Detail |",
         "|---|---|---|"]
    for name, c in out["checks"].items():
        L.append(f"| {name} | {c['status']} | {c['detail']} |")
    L.append("")
    if not out["clean"]:
        L += ["**A check failed or H2 fired: every word is withheld; the lead stops before the next launch.**", ""]
        return "\n".join(L) + "\n"
    if "tables" not in out:
        return "\n".join(L) + "\n"
    t = out["tables"]
    ns = sorted(int(n) for n in out["runs"])
    L += ["## 1. Best Guard script's worst-cell hold per size and N (reading 1; readings 2, 3 beside)", "",
          "| Size | N | Script | Hardest Strike script | Hold | Wilson 95 % | Word | Readings 2, 3 |", "|---|---|---|---|---|---|---|---|"]
    for r in t["t1"]:
        other = ", ".join(w for k, w in r["words"].items() if k != READING_1)
        L.append(f"| {r['size']} | {r['n']} | {r['script']} | {r['hardest_strike']} | {r['k']}/{r['games']} | "
                 f"{r['ci'][0]:.3f}-{r['ci'][1]:.3f} | {r['word']} | {other} |")
    L += ["", "## 2. Defended map (D defended, - not defended, ? cannot tell; rows Strike drones, columns Guard drones)", ""]
    for n in ns:
        words = t["t2"][n]["words"]
        L += [f"N = {n}:", "", "| x \\ n | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for x in (1, 2, 3):
            L.append(f"| {x} | " + " | ".join(_w(words.get(f"{g}v{x}")) for g in range(1, 6)) + " |")
        ratio_row = t["t2"][n]["ratio"] or []
        L += ["", "Smallest defended n per x: " + ", ".join(f"x = {r['strikes']}: {r['smallest_guards']}" for r in ratio_row),
              ""]
        if n != 1:
            L += [f"Sizes whose word changes from N = 1: {t['t2_changed'][n] or 'none'}", ""]
    L += [f"## 3. {KEY_SIZE} in detail", ""]
    for n in ns:
        L.append(f"N = {n}: " + "; ".join(f"{p['guard']} {p['k']}/{p['n']} (v {p['hardest_strike']})"
                                         for p in t["t3"]["per_guard"][n]))
        if n != 1:
            h = t["t3"]["hardest_cell"][n]
            L.append(f"  hardest cell {h['cell'][0]} v {h['cell'][1]}: {h['converted']} games won at N = 1 held at N; "
                     f"{h['reverse']} the reverse")
    for m, table in t["t3"]["cell_table"].items():      # the 9 x 8 cell table at N = 1 and the largest N (spec table 3)
        guards = list(dict.fromkeys(k.split(" v ")[0] for k in table))
        strikes = list(dict.fromkeys(k.split(" v ")[1] for k in table))
        L += ["", f"Cell table, N = {m} (games held by the Guard team per cell; rows Guard scripts, columns Strike scripts):",
              "", "| Guard \\ Strike | " + " | ".join(strikes) + " |", "|---" * (len(strikes) + 1) + "|"]
        L += [f"| {g} | " + " | ".join(str(table.get(f"{g} v {s}", "-")) for s in strikes) + " |" for g in guards]
    L += ["", f"## 4. Reach times at {KEY_SIZE} (s; tick {TICK_S} s)", "",
          "| N | Hardest cell wins | median | p10-p90 | Pooled wins | median | p10-p90 | Delay v N = 1 (ticks) median | Clipped N = 1 wins |",
          "|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda v: "-" if v is None else f"{v:.1f}"  # noqa: E731
    for n in ns:
        q = t["t4"]["per_n"][n]
        h, p, d = q["hardest_cell"], q["pooled"], q["delay_ticks"]
        L.append(f"| {n} | {h['wins']} | {fmt(h['median_s'])} | {fmt(h['p10_s'])}-{fmt(h['p90_s'])} | {p['wins']} | "
                 f"{fmt(p['median_s'])} | {fmt(p['p10_s'])}-{fmt(p['p90_s'])} | {d.get('median', '-')} | "
                 f"{q['clock_clipped_n1_wins']} |")
    L += ["", "## 5. Passes and filter (best Guard script's cells, reading 1)", "",
          "Note: at N > 1 games run longer, so reaching-drone counts and closest-approach labels are not like-for-like "
          "with N = 1.", "", "| Size | N | Reaching drones | over | under | around | clear | Busy games |",
          "|---|---|---|---|---|---|---|---|"]
    for size in t["t5"][1]:
        for n in ns:
            q = t["t5"][n][size]
            ps, b = q["passes"], q["busy"]
            L.append(f"| {size} | {n} | {ps.get('reaching_drones', 0)} | {ps.get('over', 0)} | {ps.get('under', 0)} | "
                     f"{ps.get('around', 0)} | {ps.get('clear', 0)} | {b.get('busy_games', 0)}/{b.get('games', 0)} |")
    L += ["", "## 6. H2: the parked scripts' worst hold per size and N (reading 1)", "",
          "| Size | N | Script | Worst hold | Word |", "|---|---|---|---|---|"]
    for h in out["h2"]:
        for r in h["rows"]:
            L.append(f"| {r['size']} | {h['n']} | {r['guard']} | {r['k']}/{r['n']} | {r['word']} |")
    L += ["", "Neither team's scripts are dwell-aware (spec Limits): the direction of the bias is unknown."]
    return "\n".join(L) + "\n"


def figures(out: dict, folder: Path) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder.mkdir(parents=True, exist_ok=True)
    t, ns = out["tables"], sorted(int(n) for n in out["runs"])
    code = {ratio.DEFENDED: 2, ratio.CANNOT_TELL: 1, ratio.NOT_DEFENDED: 0}
    fig, axes = plt.subplots(1, len(ns), figsize=(3.2 * len(ns), 2.8), squeeze=False)
    for ax, n in zip(axes[0], ns):
        words = t["t2"][n]["words"]
        grid = np.array([[code.get(words.get(f"{g}v{x}"), -1) for g in range(1, 6)] for x in (1, 2, 3)], dtype=float)
        ax.imshow(np.ma.masked_less(grid, 0), cmap="RdYlGn", vmin=0, vmax=2, origin="lower")
        ax.set_xticks(range(5), [str(g) for g in range(1, 6)])
        ax.set_yticks(range(3), ["1", "2", "3"])
        ax.set_xlabel("Guard drones")
        ax.set_ylabel("Strike drones")
        ax.set_title(f"N = {n} ({n * TICK_S:.2f} s)")
    fig.suptitle("Defended map (green defended, yellow cannot tell, red not defended)", fontsize=9)
    fig.tight_layout()
    a = folder / "defended_map.png"
    fig.savefig(a, dpi=100)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(5, 3.2))
    for n in ns:
        s = np.sort(np.asarray(t["t4"]["per_n"][n]["win_seconds"]))
        if s.size:
            ax.step(s, np.arange(1, s.size + 1) / s.size, where="post", label=f"N = {n} ({s.size} wins)")
    ax.set_xlabel("win time (s)")
    ax.set_ylabel("share of the wins")
    ax.set_title(f"{KEY_SIZE}: win time over every cell, per N", fontsize=9)
    ax.legend(fontsize=7)
    fig.tight_layout()
    b = folder / "win_time_cdf_4v3.png"
    fig.savefig(b, dpi=100)
    plt.close(fig)
    return [str(a), str(b)]


def _jsonable(v):
    if isinstance(v, dict):
        return {str(k): _jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, Path):
        return str(v)
    return v


# ================================================================================================ main
def compare(runs: dict[int, Path], repro: Path, out: Path, groups: list[str] | None = None, commit: str | None = None,
            committed: dict[int, Path] | None = None, draw: bool = True) -> int:
    """The whole comparison (``main`` without the argument parsing; tests give ``committed``). Returns the exit code."""
    from svg_training.ste import atomic

    committed = COMMITTED if committed is None else committed
    try:
        out = out.resolve()
        for d in [*runs.values(), repro]:
            d = d.resolve()
            if out == d or d in out.parents or out in d.parents:
                raise Refused(f"--out {out} is a run folder, inside one or holds one: the runs are read only")
        gates = {n: load_pinned(d, n, committed) for n, d in runs.items()}
        finished = groups is None
        controls = {n: check_controls(d, n, finished) for n, d in runs.items()}
        code = check_code(runs, repro, commit)
        names = groups if groups is not None else sorted(sweep_groups(gates[1]))
        if groups is not None:
            unknown = [g for g in groups if g not in sweep_groups(gates[1])]
            if unknown:
                raise Refused(f"--groups {unknown}: not sweep groups of the gate files")
        checks = {"C-code": code}
        for n in sorted(runs):
            if n == 1:
                continue
            checks[f"C-pair N={n}"] = check_pair((runs[1], gates[1]), (runs[n], gates[n]), names, strict=groups is not None)
            if checks[f"C-pair N={n}"]["status"] == PASS:
                checks[f"C-mono N={n}"] = check_mono(runs[1], runs[n], gates[n], names)
            else:
                checks[f"C-mono N={n}"] = {"status": NOT_RUN, "detail": "C-pair failed: not paired, not compared"}
    except Refused as err:
        say(f"refused: {err}")
        return EXIT_REFUSED
    result = {"what": "STE L2.11 strike-dwell comparison", "spec": SPEC, "mode": "groups" if groups else "full",
              "groups": groups, "runs": {n: str(d) for n, d in sorted(runs.items())}, "repro": str(repro),
              "controls": {n: {k: v.get("status") for k, v in c.items()} for n, c in controls.items()},
              "checks": checks, "h2": []}
    if groups is None:
        import ste_ratio_read as reader
        readings = {n: reader.read_run(d) for n, d in runs.items()}
        for n in sorted(runs):
            if n == 1:
                continue
            if checks[f"C-pair N={n}"]["status"] == PASS:
                checks[f"C-dwell N={n}"] = check_dwell((runs[1], gates[1]), (runs[n], gates[n]), n)
            else:
                checks[f"C-dwell N={n}"] = {"status": NOT_RUN, "detail": "C-pair failed"}
            h = h2(readings[n], n, readings[n]["read"])
            checks[f"H2 N={n}"] = h
            result["h2"].append(h)
        result["h2"].insert(0, h2(readings[1], 1, readings[1]["read"]))
    result["clean"] = all(c["status"] == PASS for c in checks.values())
    if groups is None and result["clean"]:
        result["tables"] = tables(runs, gates, readings)
    out.mkdir(parents=True, exist_ok=True)
    stem = "dwell_trip" if groups else "dwell_readings"
    if groups is None and result["clean"] and draw:
        result["figures"] = figures(result, out / "figures")
    atomic.write_text(out / f"{stem}.json", json.dumps(_jsonable(result), indent=1) + "\n")
    atomic.write_text(out / f"{stem}.md", render_md(result))
    for name, c in checks.items():
        say(f"{name}: {c['status']}: {c['detail']}")
    say(f"{out / (stem + '.md')} written; {'clean' if result['clean'] else 'NOT clean: words withheld'}")
    return EXIT_DONE if result["clean"] else EXIT_CHECK_FAILED


def parse(argv):
    ap = argparse.ArgumentParser(prog="ste_dwell_compare.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", action="append", default=[], metavar="N=DIR", help="a run folder and its N (1 = T123)")
    ap.add_argument("--repro", type=Path, required=True, help="N1-REPRO's folder (its replay3d.json): C-code")
    ap.add_argument("--groups", default=None, help="comma-separated sweep groups (the tripwire on a running job)")
    ap.add_argument("--commit", default=None, help="C: every run and N1-REPRO must be at it (12-character prefix)")
    ap.add_argument("--out", type=Path, required=True, help="the comparison's own folder")
    ap.add_argument("--no-figures", action="store_true", help="skip the two figures")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    a = parse(argv)
    try:
        runs = parse_runs(a.run)
    except Refused as err:
        say(f"refused: {err}")
        return EXIT_REFUSED
    groups = [g.strip() for g in a.groups.split(",") if g.strip()] if a.groups else None
    return compare(runs, a.repro, a.out, groups=groups, commit=a.commit, draw=not a.no_figures)


if __name__ == "__main__":
    sys.exit(main())
