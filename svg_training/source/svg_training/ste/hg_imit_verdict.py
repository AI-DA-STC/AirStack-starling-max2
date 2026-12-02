"""HG-I B-V (I part): the gate I verdict of the route 1 height guard's imitation stage (spec
ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 3, 5 and 6; R73 option 1). Pure arithmetic on counts, no game; the
driver (``scripts/ste_hg_imit.py``) plays the read and passes the counts here. The F part (seed and arm words of F run
0, the main gates, "helped") is B-V's F part, built with the fine-tune.

* :func:`tol_games`: the band ``TOL`` = max(floor, ceil(sd sqrt(2) sqrt(n p (1 - p)))) games, p = the in-batch
  teacher's hold share, sd 3, floor 0.05 of the games (50 of 1,000): 3 SD of the difference of two independent n-game
  draws (``exploit.band_tol``, the same formula as B11's band at 3.5 SD).
* :func:`cell_rule`: a cell passes when copy holds >= teacher holds - TOL (one-sided: a copy above its teacher passes).
* :func:`gate_i`: PASS when every control passes and every gated cell passes; C only, in addition, the copy's worst
  gated cell >= the no-drop line (``exploit.hg_no_drop_line``'s ``min_holds``, 515 of 1,000 from the pinned
  ``held12_2v1.json``).
* :func:`seed_outcome`: what a seed's gate I verdict means (section 3, "Gate I is read per seed"): PASS; FAIL at the
  run 0 seed (s = 0) on the first read -> the diagnosis and one announced fix round, the second read on fresh starts
  171606; FAIL at that second read -> final for the arm (C: every arm stops); FAIL at a main seed (1-3) -> "copy
  failed" (a failing seed, its F job does not run); FAIL at the follow-up seed (9, S and M only) -> "copy failed at the
  follow-up" (the arm stops).
* :func:`oracle_control` (I-oracle), :func:`zero_control` (I-zero), :func:`k1h_control` (K1-h): the known answers of
  section 6 the gate I job checks before its verdict is written.

Counts are holds of n games a cell (1,000 in a run of record); a dict {Strike script: holds} per player."""
from __future__ import annotations

import math
from fractions import Fraction

from .exploit import band_tol

PASS, FAIL = "PASS", "FAIL"
FAIL_FINAL = "FAIL final"
COPY_FAILED = "copy failed"
COPY_FAILED_FOLLOW_UP = "copy failed at the follow-up"
FIRST_READ, SECOND_READ = "first", "second"
READS = (FIRST_READ, SECOND_READ)
TOL_SD = 3.0                       # spec section 3: 3 SD of the difference (a gate with one fix round)
TOL_FLOOR_SHARE = 0.05             # spec section 3: floor 0.05 of the games (run 0's margin)
FIRST_READ_SEED = 171501           # spec section 5: the gate I read starts
SECOND_READ_SEED = 171606          # spec section 5: the second read after the fix round (fresh starts)
RUN0_SEED = 0                      # spec section 5: the seed digits
FOLLOW_UP_SEED = 9
MAIN_SEEDS = (1, 2, 3)
ARMS = ("C", "S", "M")
CONTROL_ARM = "C"
ZERO_KNOWN_CELL = {"2v1": "strike_high"}   # spec section 6, I-zero: the one cell a committed count gives the answer


def floor_games(n: int, floor_share: float = TOL_FLOOR_SHARE) -> int:
    """The band's floor in games: ceil(floor_share x n), exact in decimal (50 of 1,000)."""
    return math.ceil(Fraction(str(floor_share)) * int(n))


def tol_games(k_ref: int, n: int, sd: float = TOL_SD, floor_share: float = TOL_FLOOR_SHARE) -> int:
    """``TOL`` in games at the reference count ``k_ref`` of ``n`` games (spec section 3)."""
    return band_tol(int(k_ref), int(n), float(sd), floor_games(n, floor_share))


def band_games(k_ref: int, n: int, sd: float, floor: int) -> int:
    """B11's band (``exploit.band_tol``) in games, the K1-h control's."""
    return band_tol(int(k_ref), int(n), float(sd), int(floor))


def cell_rule(copy_k: int, teacher_k: int, n: int, sd: float = TOL_SD, floor_share: float = TOL_FLOOR_SHARE) -> dict:
    """One gated cell: {copy, teacher, tol, line = teacher - tol, margin = copy - teacher + tol, pass}."""
    tol = tol_games(teacher_k, n, sd, floor_share)
    return {"copy": int(copy_k), "teacher": int(teacher_k), "tol": tol, "line": int(teacher_k) - tol,
            "margin": int(copy_k) - int(teacher_k) + tol, "pass": int(copy_k) >= int(teacher_k) - tol}


def _same_cells(a: dict, b: dict, what: str) -> list[str]:
    if list(a) != list(b):
        raise ValueError(f"{what}: the two players hold other cells ({list(a)} v {list(b)})")
    if not a:
        raise ValueError(f"{what}: no cell")
    return list(a)


def gate_i(copy: dict, teacher: dict, n: int, controls: dict, no_drop_min_holds: int | None = None,
           sd: float = TOL_SD, floor_share: float = TOL_FLOOR_SHARE) -> dict:
    """The gate I read of one seed (spec section 3). ``copy`` / ``teacher``: {Strike script: holds of n games}, the
    same cells in the same order (for M each cell's own teacher); ``controls``: {name: {"status", ...}} (every one must
    be PASS); ``no_drop_min_holds``: C only, the fewest holds the copy's worst cell needs (515 of 1,000).
    Returns {status, cells, worst, worst_margin, no_drop, reasons}."""
    strikes = _same_cells(copy, teacher, "gate I")
    cells = [{"strike": s, **cell_rule(copy[s], teacher[s], n, sd, floor_share)} for s in strikes]
    worst_s = min(strikes, key=lambda s: (copy[s], strikes.index(s)))
    reasons = [f"control {k} {c['status']}" for k, c in controls.items() if c.get("status") != PASS]
    reasons += [f"{c['strike']}: copy {c['copy']} < teacher {c['teacher']} - TOL {c['tol']} = {c['line']}"
                for c in cells if not c["pass"]]
    no_drop = None
    if no_drop_min_holds is not None:
        ok = copy[worst_s] >= int(no_drop_min_holds)
        no_drop = {"min_holds": int(no_drop_min_holds), "worst": {"strike": worst_s, "k": int(copy[worst_s])},
                   "pass": ok}
        if not ok:
            reasons.append(f"C no-drop: the copy's worst cell {worst_s} {copy[worst_s]} < {no_drop_min_holds}")
    return {"status": FAIL if reasons else PASS, "cells": cells, "n": int(n),
            "worst": {"strike": worst_s, "k": int(copy[worst_s])},
            "worst_margin": min(c["margin"] for c in cells), "no_drop": no_drop, "reasons": reasons,
            "tol_sd": float(sd), "tol_floor_share": float(floor_share)}


def seed_outcome(arm: str, seed_digit: int, read: str, status: str) -> dict:
    """What one seed's gate I verdict means (spec sections 3 and 5, stop rule 2). ValueError for a seed digit the arm
    does not have (C has no follow-up seed 9) or a second read at any seed but the run 0 seed."""
    if arm not in ARMS:
        raise ValueError(f"arm one of {ARMS}, got {arm!r}")
    s = int(seed_digit)
    allowed = (RUN0_SEED, *MAIN_SEEDS) + (() if arm == CONTROL_ARM else (FOLLOW_UP_SEED,))
    if s not in allowed:
        raise ValueError(f"arm {arm}: seed digit one of {allowed}, got {s} (C has no follow-up seed, spec section 5)")
    if read not in READS:
        raise ValueError(f"read one of {READS}, got {read!r}")
    if read == SECOND_READ and s != RUN0_SEED:
        raise ValueError("the fix round and its second read are the run 0 seed's only (spec section 3)")
    if status not in (PASS, FAIL):
        raise ValueError(f"status PASS or FAIL, got {status!r}")
    out = {"arm": arm, "seed_digit": s, "read": read, "status": status, "fix_round": False, "arm_stops": False,
           "every_arm_stops": False, "counts_as_failing_seed": False, "f_job": status == PASS,
           "second_read_seed": None}
    if status == PASS:
        return {**out, "word": PASS, "next": "the copy of record; this seed's F job may start (once B-F1 is built)"}
    if s == RUN0_SEED and read == FIRST_READ:
        return {**out, "word": FAIL, "fix_round": True, "second_read_seed": SECOND_READ_SEED,
                "next": (f"imitation failed at the run 0 seed: the diagnosis read (cells, axes, where in the game), then "
                         f"one announced fix round (a new version of the arm's I gate file) and the second read on "
                         f"fresh starts {SECOND_READ_SEED}")}
    if s == RUN0_SEED:
        every = arm == CONTROL_ARM
        return {**out, "word": FAIL_FINAL, "arm_stops": True, "every_arm_stops": every,
                "next": ("C (2v1) FAIL final: every arm stops (the pipeline cannot copy even where the scripts hold "
                         "the zone); the owner hears" if every else f"arm {arm} stops (imitation failed); the other "
                                                                     f"arms go on")}
    if s == FOLLOW_UP_SEED:
        return {**out, "word": COPY_FAILED_FOLLOW_UP, "arm_stops": True,
                "next": "the arm stops (rule 2's arm stop); two reviewers; the owner as the KEEP-ONLY row"}
    return {**out, "word": COPY_FAILED, "counts_as_failing_seed": True,
            "next": "a failing seed in the 2 of 3 (copy failed); its F job does not run"}


def oracle_control(oracle: dict, teacher: dict, n: int, sd: float = TOL_SD,
                   floor_share: float = TOL_FLOOR_SHARE) -> dict:
    """I-oracle (spec section 6): the teacher put in the copy's place passes gate I's cell rule in every cell. The
    C-only no-drop line is the copy's gate, not the read's check, so it is not applied here (stated in the record)."""
    g = gate_i(oracle, teacher, n, controls={}, sd=sd, floor_share=floor_share)
    return {"status": g["status"], "detail": "the teacher read as a copy passes every cell" if g["status"] == PASS
            else "; ".join(g["reasons"]), "cells": g["cells"]}


def zero_control(zero: dict, teacher: dict, n: int, size: str, sd: float = TOL_SD,
                 floor_share: float = TOL_FLOOR_SHARE) -> dict:
    """I-zero (spec section 6): the untrained zero-mean copy read as a copy gives gate I FAIL overall; at 2v1 its cell v
    strike_high fails (K6's zero <= 50 against 637 - 65 = 572); the other cells are INFO."""
    g = gate_i(zero, teacher, n, controls={}, sd=sd, floor_share=floor_share)
    known = ZERO_KNOWN_CELL.get(str(size))
    cell_ok = True
    if known is not None and known in zero:
        cell_ok = not next(c["pass"] for c in g["cells"] if c["strike"] == known)
    ok = g["status"] == FAIL and cell_ok
    cell_text = "fails" if cell_ok else "PASSES (the read lets a known-bad copy through)"
    return {"status": PASS if ok else FAIL, "cells": g["cells"],
            "detail": f"the zero copy reads gate I {g['status']} overall (known answer FAIL)"
                      + (f"; its cell v {known} {cell_text}" if known else "")}


def k1h_control(in_batch: dict, committed: dict, n: int, n_committed: int, sd: float, floor_games: int) -> dict:
    """K1-h (spec section 6): the teacher held 12 in this job's batch on L2.9's starts within B11's band of the
    committed held-12 counts (B12 / B12x). A batch of n games reads the committed share scaled to n games (micro runs)."""
    strikes = _same_cells(in_batch, committed, "K1-h")
    rows, bad = [], []
    for s in strikes:
        k_ref = round(Fraction(int(committed[s]), int(n_committed)) * int(n))
        band = band_games(k_ref, n, sd, floor_games)
        ok = abs(int(in_batch[s]) - k_ref) <= band
        rows.append({"strike": s, "k": int(in_batch[s]), "k_ref": k_ref, "band": band, "pass": ok})
        if not ok:
            bad.append(s)
    return {"status": FAIL if bad else PASS, "cells": rows,
            "detail": f"teacher held 12 v the committed held-12 counts, band {sd} SD floor {floor_games}; out: {bad}"}
