"""STE task L2.7 Blocking game team-size ratio test (INFO; owner ruling R68, 1 Dec 2026): the reading's arithmetic.

The game: the 1.15 m game with the tag off (``configs/ste_l2/ratio_1p15_tag_off.toml``): a game ends by a reach or by
the 120 s clock (a hold); the safety filter's 1.10 m bubble makes a Guard drone a wall. The sweep driver
(``scripts/ste_sweep_l011.py``, gate file ``configs/ste_l2/ratio_test_gates.toml``) plays every Guard script against
every Strike script at every team size; ``scripts/ste_ratio_read.py`` reads the run folder with the functions here and
the gate file's pre-registered ``[read]`` section (spec ``ste_learning/drafts/RATIO_TEST_SPEC.md``).

- :func:`load_read`: the ``[read]`` section, every key required (but the optional ones below), an unknown one refused.
- :func:`classify_passes` / :func:`pass_counts`: how each Strike drone that reached got through ("over", "under",
  "around", "clear"), from the pass record ``ste/sweep.pass_update`` writes (recording only).
- :func:`best_guard`: per team size, the Guard script whose worst hold over the Strike scripts is highest (maximin).
- :func:`verdict` and :func:`ratio_table`: the words "defended" / "not defended" / "cannot tell" and, per number of
  Strike drones, the smallest number of Guard drones that defends.

NumPy only, no game here; no tuned number lives here (every threshold comes from the gate file)."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from ..core.metrics import wilson_interval
from ..core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN

OVER, UNDER, AROUND, CLEAR = "over", "under", "around", "clear"
PASS_CLASSES = (OVER, UNDER, AROUND, CLEAR)
DEFENDED, NOT_DEFENDED, CANNOT_TELL = "defended", "not defended", "cannot tell"
WILSON_LOW, POINT = "wilson_low", "point"            # what the "defended" line is read on
DEFENDED_ON = (WILSON_LOW, POINT)
READ_KEYS = {"defended_line", "defended_on", "min_dz_m", "clear_margin_m", "t70_reference", "t70_reference_sha256",
             "t70_variant", "t70_group", "t70_count_tol_cuda_games", "t70_differ_tol_cuda_games", "clip_seed",
             "clip_games", "clip_max_ticks", "clip_speed", "clip_fps", "clip_dpi"}
# STE L2.8c (owner ruling R70): the T70 comparison is optional as a whole (all six keys or none: a noisy game is not T70's),
# and ``late_info`` (a list of Strike scripts) asks the reader for a third reading without them.
T70_KEYS = frozenset(k for k in READ_KEYS if k.startswith("t70_"))
LATE_INFO = "late_info"
READ_OPTIONAL = T70_KEYS | {LATE_INFO}


def load_read(table: dict | None) -> dict:
    """The gate file's ``[read]`` section, checked: every key of ``READ_KEYS`` present (the ``T70_KEYS`` all or none),
    ``late_info`` optional (a non-empty list), no other, ``defended_on`` one of ``DEFENDED_ON``, the line inside (0, 1),
    the thresholds not negative. ValueError names the problem."""
    if not isinstance(table, dict):
        raise ValueError("the gate file has no [read] table (the ratio test's pre-registered reading)")
    unknown = sorted(set(table) - READ_KEYS - READ_OPTIONAL)
    missing = sorted(READ_KEYS - READ_OPTIONAL - set(table))
    if unknown or missing:
        raise ValueError(f"[read]: unknown key(s) {unknown}, missing key(s) {missing}")
    t70 = T70_KEYS & set(table)
    if t70 and t70 != T70_KEYS:
        raise ValueError(f"[read]: the t70 comparison needs all of {sorted(T70_KEYS)} or none, missing "
                         f"{sorted(T70_KEYS - t70)}")
    late = table.get(LATE_INFO)
    if late is not None and not (isinstance(late, list) and late and all(isinstance(s, str) for s in late)):
        raise ValueError(f"[read] {LATE_INFO} must be a non-empty list of Strike script names, got {late!r}")
    if table["defended_on"] not in DEFENDED_ON:
        raise ValueError(f"[read] defended_on must be one of {DEFENDED_ON}, got {table['defended_on']!r}")
    if not 0 < float(table["defended_line"]) < 1:
        raise ValueError(f"[read] defended_line must lie in (0, 1), got {table['defended_line']!r}")
    for key in ("min_dz_m", "clear_margin_m"):
        if not (isinstance(table[key], (int, float)) and math.isfinite(table[key]) and table[key] >= 0):
            raise ValueError(f"[read] {key} must be a finite number >= 0, got {table[key]!r}")
    return dict(table)


# ================================================================================================ how they got through
def classify_passes(reached: np.ndarray, d3_m: np.ndarray, dh_m: np.ndarray, dz_m: np.ndarray, *, keepout_m: float,
                    min_dz_m: float, clear_margin_m: float) -> np.ndarray:
    """Name each Strike drone that reached ([N, S] arrays; ``reached`` bool, the others from the pass record at the
    drone's closest 3-D approach to any live Guard drone in its first game). Returns [N, S] str, "" where not reached:

    - "clear": no Guard drone came within ``keepout_m + clear_margin_m`` in 3-D (or none was live): not opposed;
    - "over" / "under": in plan view inside the filter distance of that Guard drone (horizontal distance < ``keepout_m``:
      a flat wall of bubbles would have stopped it) and at least ``min_dz_m`` above / below it;
    - "around": every other reach (beside the Guard drone, through a gap, or level with it).
    """
    reached = np.asarray(reached, dtype=bool)
    d3, dh, dz = (np.asarray(x, dtype=float) for x in (d3_m, dh_m, dz_m))
    out = np.full(reached.shape, "", dtype="<U6")
    clear = ~(d3 <= keepout_m + clear_margin_m)                    # inf (no live Guard) is clear too
    inside = dh < keepout_m
    out[reached] = AROUND
    out[reached & ~clear & inside & (dz >= min_dz_m)] = OVER
    out[reached & ~clear & inside & (dz <= -min_dz_m)] = UNDER
    out[reached & clear] = CLEAR
    return out


def pass_counts(per_game: dict, *, keepout_m: float, min_dz_m: float, clear_margin_m: float) -> dict:
    """Over the FINISHED first games of ``per_game``: the reaching Strike drones by label (``PASS_CLASSES``), their total
    and the reach games. An empty dict when the pass record is absent (older per-game arrays)."""
    if "reached" not in per_game:
        return {}
    fin = np.asarray(per_game["outcome"]) != RUNNING
    labels = classify_passes(np.asarray(per_game["reached"])[fin], np.asarray(per_game["pass_d3_m"])[fin],
                             np.asarray(per_game["pass_dh_m"])[fin], np.asarray(per_game["pass_dz_m"])[fin],
                             keepout_m=keepout_m, min_dz_m=min_dz_m, clear_margin_m=clear_margin_m)
    out = {"reaching_drones": int((labels != "").sum())}
    out.update({c: int((labels == c).sum()) for c in PASS_CLASSES})
    out["reach_games"] = int((np.asarray(per_game["outcome"])[fin] == STRIKE_WIN).sum())
    return out


# ================================================================================================ the hold and the words
def rate(k: int, n: int) -> dict:
    """k of n with the Wilson 95 % interval (``core/metrics.wilson_interval``)."""
    low, high = wilson_interval(int(k), int(n))
    return {"k": int(k), "n": int(n), "rate": k / n if n else float("nan"), "ci": [low, high]}


def cell_holds(per_game_outcome: np.ndarray) -> dict:
    """Holds of one cell over ALL its games (an unfinished game is not a hold)."""
    outcome = np.asarray(per_game_outcome)
    return rate(int((outcome == GUARD_WIN).sum()), len(outcome))


def best_guard(holds: dict, guards: list[str], strikes: list[str]) -> dict:
    """The best Guard script of one team size by the maximin rule: ``holds`` maps (Guard, Strike) -> ``rate`` dict.
    Each Guard script's worst hold over ``strikes`` (its hardest Strike script: the lowest hold, ties to the lower
    Wilson upper bound, then the order of ``strikes``); the best Guard script has the highest worst hold, ties to the
    higher worst Wilson lower bound, then the order of ``guards``. Returns the best and every Guard script's worst."""
    per = []
    for g in guards:
        cells = [(s, holds[(g, s)]) for s in strikes if (g, s) in holds]
        if not cells:
            continue
        hardest, worst = min(cells, key=lambda c: (c[1]["rate"], c[1]["ci"][1], strikes.index(c[0])))
        per.append({"guard": g, "hardest_strike": hardest, **worst,
                    "worst_low": min(c[1]["ci"][0] for c in cells)})
    if not per:
        raise ValueError("no cell to read")
    best = max(per, key=lambda p: (p["rate"], p["worst_low"], -guards.index(p["guard"])))
    return {"best": best, "per_guard": per}


def verdict(k: int, n: int, line: float) -> dict:
    """The words of one hold against the "defended" line, on both readings: ``wilson_low`` ("defended" when the Wilson
    95 % lower bound >= line, "not defended" when the upper bound < line, else "cannot tell") and ``point`` ("defended"
    when k / n >= line, else "not defended")."""
    r = rate(k, n)
    low, high = r["ci"]
    return {**r, WILSON_LOW: DEFENDED if low >= line else NOT_DEFENDED if high < line else CANNOT_TELL,
            POINT: DEFENDED if r["rate"] >= line else NOT_DEFENDED}


def ratio_table(words: dict, rule: str, guard_counts: list[int], strike_counts: list[int]) -> list[dict]:
    """Per number of Strike drones x: the smallest number of Guard drones n whose word (``words[(n, x)][rule]``) is
    "defended" (None if none up to the largest n played), and the larger n that are NOT "defended" (a non-monotone
    row: more Guard drones, a scripted team that does worse). Sizes missing from ``words`` are listed as not played."""
    rows = []
    for x in strike_counts:
        played = [n for n in guard_counts if (n, x) in words]
        defended = [n for n in played if words[(n, x)][rule] == DEFENDED]
        smallest = min(defended) if defended else None
        above = [n for n in played if smallest is not None and n > smallest and words[(n, x)][rule] != DEFENDED]
        rows.append({"strikes": x, "smallest_guards": smallest, "not_defended_above": above,
                     "not_played": [n for n in guard_counts if (n, x) not in words]})
    return rows


def sha256_file(path: str | Path) -> str:
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
