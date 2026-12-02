"""Helpers of the HG-I B12x tests (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 2 and 7 step 1): synthetic
held-12 matrices in the committed matrix file's format (``svg_training.ste.hg_matrix``, its module docstring), built on
the real HG gate files' values (size, games, hold, noise, reference, starts, game file, gated set) so that a synthetic
matrix also passes the checks against the gate file. The held counts are invented for tests; they are not a
measurement (``synthetic`` true, ``of_record`` false).

The two committed fixtures (``FIXTURES``) are ``synthetic_matrix(size)`` written by ``fixture_text``; a test pins the
files to the generator, so ``python tests/_ste_hg_matrix_tools.py`` (from ``svg_training/``, PYTHONPATH=source) rewrites
them after a deliberate format change. Track B (B-I1, the teacher lookup) may copy them."""
import json
import sys
from pathlib import Path

from svg_training.core.metrics import wilson_interval
from svg_training.ste import exploit, hg_matrix

TESTS = Path(__file__).resolve().parent
HG = exploit.ROOT / "configs" / "ste_hg"
GATES = {"2v1": HG / "route1_2v1_gates.toml", "4v3": HG / "route1_4v3_gates.toml"}
FIXTURES = {size: TESTS / f"ste_hg_imit_held12_matrix_{size}_synthetic.json" for size in GATES}
N = 1000

# Invented held-12 counts per (candidate, Strike script), gated-set order. 4v3: S's maximin is guard_mark_edge_z (worst
# 122 v strike_straight; guard_field_z 0 and guard_mirror_z 40 v strike_sacrifice), M's per-cell teacher is
# guard_field_z in five cells and guard_mark_edge_z v strike_sacrifice (M is not S). 2v1: the C teacher is
# guard_mirror_z (worst 545 v strike_low); the three admitted parents hold 0 v strike_high.
HELD = {
    "4v3": {"guard_mirror_z": [150, 350, 240, 230, 40, 800],
            "guard_mark_edge_z": [122, 514, 251, 215, 374, 883],
            "guard_field_z": [404, 700, 380, 390, 0, 900]},
    "2v1": {"guard_mirror_z": [1000, 1000, 637, 545],
            "guard_mark_edge_z": [990, 985, 600, 500],
            "guard_field_z": [995, 990, 610, 520],
            "guard_mirror": [10, 980, 0, 0],
            "guard_mark_edge": [30, 990, 0, 0],
            "guard_field": [0, 985, 0, 0]},
}


def _rate(k: int, n: int) -> dict:
    lo, hi = wilson_interval(k, n)
    return {"k": int(k), "n": int(n), "rate": k / n, "ci": [lo, hi]}


def loaded(size: str):
    gates = exploit.load_gates(GATES[size])
    return gates, exploit.load_reference(exploit.ROOT / gates.reference["file"])


def synthetic_matrix(size: str, held: dict | None = None, games: int = N) -> dict:
    """A complete matrix document of ``size`` in the committed format: candidates and inclusion from the real
    reference (``hg_matrix.reference_inclusion``), the closed-loop and hold-1 columns the reference's counts, the held
    column ``held`` ({candidate: [k per gated script]}, default ``HELD[size]``), teachers by
    ``hg_matrix.pick_teachers``.
    ``games`` other than 1,000 scales nothing: the counts must then be given."""
    gates, ref = loaded(size)
    held = HELD[size] if held is None else held
    rv = exploit.ref_variant(gates, gates.verdict["order"][0])
    gated = exploit.hg_gated_set(gates)
    inc = hg_matrix.reference_inclusion(gates, ref)
    names = [c["guard"] for c in inc["candidates"]]
    assert list(held) == names, (list(held), names)
    cells, counts = [], {}
    for g in names:
        for j, s in enumerate(gated):
            k_ref = exploit.counts(exploit.truncated({k: v[:games] for k, v in ref.cell(rv, g, s).items()},
                                                     int(gates.run["ticks_cap"])))["holds"]
            k = int(held[g][j])
            counts[(g, s)] = (k, games)
            cells.append({"guard": g, "strike": s, "roles": [hg_matrix.role_of(c) for c in inc["candidates"]
                                                             if c["guard"] == g],
                          "closed": _rate(k_ref, games),
                          "hold1": {**_rate(k_ref, games), "band": exploit.band_tol(k_ref, games, 3.5, 10),
                                    "k_ref": k_ref, "status": "PASS"},
                          "held": _rate(k, games), "held_minus_closed": (k - k_ref) / games,
                          "held_v_hold1": {"both": min(k, k_ref), "held_only": max(0, k - k_ref),
                                           "hold1_only": max(0, k_ref - k),
                                           "neither": games - max(k, k_ref), "differ": abs(k - k_ref),
                                           "closest_differ": 0}})
    game = gates.games[exploit.train_game(gates, gates.run0["variant"])]
    return {
        "kind": hg_matrix.MATRIX_KIND, "format": hg_matrix.FORMAT,
        "what": (f"SYNTHETIC test fixture of the HG-I B12x held-12 matrix ({size}): the format of "
                 f"configs/ste_hg_imit/held12_matrix_{size}.json with invented held counts; not a measurement"),
        "synthetic": True,
        "simulator": "none: synthetic test fixture", "size": size, "games": games,
        "hold_ticks": int(gates.trainer["decision_ticks"]), "device": "cpu", "position_noise": "on",
        "noise_label": None, "gates_sha256": gates.sha256, "gate_file": f"configs/ste_hg/route1_{size}_gates.toml",
        "reference_sha256": gates.reference["sha256"], "start_sha256": gates.reference["start_sha256"],
        "reference_label": exploit.reference_label(gates), "game": {"file": game.file, "sha256": game.sha256},
        "ticks_cap": int(gates.run["ticks_cap"]), "gated_set": gated,
        "inclusion": inc["inclusion"], "candidates": inc["candidates"],
        "controls": {"ctl_hold1_band": {"status": "PASS", "phase": "hold1", "detail": "synthetic (tests)"}},
        "cells": cells, "teachers": hg_matrix.pick_teachers(counts, names, gated, size),
        "machine": {"gpu": "none: synthetic"}, "code": None, "effective_s": 0.0, "cap_h": 0.0,
        "of_record": False, "complete": True,
    }


def fixture_text(size: str) -> str:
    return json.dumps(synthetic_matrix(size), indent=1) + "\n"


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


if __name__ == "__main__":                  # rewrite the committed fixtures (a deliberate format change only)
    for s, p in FIXTURES.items():
        p.write_text(fixture_text(s))
        print(f"wrote {p}")
    sys.exit(0)
