"""R65 option B screen at 1.15 m: the reading script (scripts/ste_optb_1p15_read.py) on a tiny synthetic run folder (CPU,
seconds). Every number is made up so that each word of the spec (ste_learning/drafts/OPTB_1P15_SPEC.md) has a known
answer: the plumbing check P-b and its withholding, reading 1 (option B on v off, Wilson words and the paired readout),
reading 2 (the convergence count) and reading 3 (the wall-shortfall count)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.ste import sweep

sys.path.insert(0, str(sweep.ROOT / "scripts"))
import ste_optb_1p15_read as read  # noqa: E402

GUARDS = ["guard_parked_centre", "guard_parked_ring", "guard_mark_edge", "guard_mirror", "guard_field"]
STRIKES = ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]
FULL = [(g, s) for g in GUARDS for s in STRIKES]
N = 200
LOWERED = ("guard_mark_edge", "strike_straight")          # option B lowers this cell's hold: 160 -> 100
UNCONV = ("guard_field", "strike_flank")                   # option B raises this cell's unconverged games: 0 -> 120
CLOSE = ("guard_parked_ring", "strike_flank")              # option B: 3 games breach 1.10 m, 7 games fall back


def _games(holds: int, *, end=50, closest=1.15, unconverged=0, fallback=0, breach=0, counts=True) -> dict:
    out = np.full(N, STRIKE_WIN, dtype=np.int8)
    out[:holds] = GUARD_WIN
    close = np.full(N, closest, dtype=np.float32)
    close[:breach] = 0.8
    pg = {"outcome": out, "end_step": np.full(N, end, dtype=np.int64), "closest_3d_m": close}
    if counts:
        unc = np.zeros(N, dtype=np.int64)
        unc[:unconverged] = 2
        fb = np.zeros(N, dtype=np.int64)
        fb[:fallback] = 5
        pg.update(filter_unconverged_ticks=unc, filter_emergency_ticks=np.zeros(N, dtype=np.int64),
                  filter_fallback_ticks=fb)
    return pg


def _write(run: Path, name: str, games: list[dict]) -> None:
    (run / "cells").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(run / "cells" / f"{name}__b00.npz", **{k: np.concatenate([g[k] for g in games]) for k in games[0]})
    rows = [{"guard": g, "strike": s, "games": N, "edge_tag_share": 0.1, "pushed_tag_share": 0.02} for g, s in FULL]
    (run / "cells" / f"{name}__b00.json").write_text(json.dumps({"cells": [list(c) for c in FULL], "rows": rows}))


def make_run(tmp_path: Path, *, option_b_reaches: bool = True, counts: bool = True) -> Path:
    run = tmp_path / "run"
    off, on = [], []
    for c in FULL:
        off.append(_games(160, counts=counts))
        if not option_b_reaches:
            on.append(_games(160, counts=counts))
        elif c == LOWERED:
            on.append(_games(100, counts=counts))
        elif c == UNCONV:
            on.append(_games(160, end=51, unconverged=120, counts=counts))
        elif c == CLOSE:
            on.append(_games(160, breach=3, fallback=7, counts=counts))
        else:
            on.append(_games(160, counts=counts))
    _write(run, read.OFF, off)
    _write(run, read.ON, on)
    (run / "results.json").write_text(json.dumps({"shortlist": {
        "variants": [{"variant": "gy", "H": 0.5, "R": 0.5, "g_star": "guard_mirror", "s_star": "strike_straight"}],
        "info_reference": [{"variant": read.OFF, "H": 0.645, "R": 0.355, "g_star": "guard_field",
                            "s_star": "strike_straight"}]}}))
    return run


def test_plumbing_holds_and_reading1_words_and_paired_counts(tmp_path):
    out = read.read_run(make_run(tmp_path))
    assert out["plumbing"]["holds"] and out["withheld"] == [] and out["option_b_label"] is None
    assert out["plumbing"]["games_differ"] == 60 + N + 3          # 60 outcomes, 200 end steps, 3 closest approaches
    r1 = out["reading1"]
    words = {(c["guard"], c["strike"]): c["word"] for c in r1["cells"]}
    assert words[LOWERED] == "option B lowers it"
    assert sum(w == "no change detected" for w in words.values()) == 29
    assert r1["paired_total"]["hold_to_reach"] == 60 and r1["paired_total"]["reach_to_hold"] == 0
    assert r1["paired_total"]["same_outcome_end_step_changed"] == N
    assert out["driver_shortlist"]["gy"]["g_star"] == "guard_mirror"
    assert out["driver_shortlist"][read.OFF]["H"] == 0.645


def test_reading2_counts_and_words(tmp_path):
    r2 = read.read_run(make_run(tmp_path))["reading2"]
    assert r2["available"]
    cell = next(c for c in r2["cells"] if (c["guard"], c["strike"]) == UNCONV)
    assert cell["on"]["unconverged"] == {"games": 120, "ticks": 240} and cell["off"]["unconverged"]["games"] == 0
    assert cell["word"] == "option B raises the share of games with an unconverged filter tick"
    assert r2["pooled"]["gy"]["unconverged"] == {"games": 120, "ticks": 240}
    assert r2["pooled"]["gy"]["games"] == 30 * N and r2["pooled"]["gy"]["game_ticks"] == 29 * 50 * N + 51 * N
    assert r2["pooled_word"] == "option B raises the share of games with an unconverged filter tick"
    assert r2["words_by_guard"]["guard_field"] == {"option B raises the share of games with an unconverged filter tick": 1,
                                                    "no change detected": 5}


def test_reading3_wall_shortfall_count(tmp_path):
    r3 = read.read_run(make_run(tmp_path))["reading3"]
    cell = next(c for c in r3["cells"] if (c["guard"], c["strike"]) == CLOSE)
    assert cell["fallback_games"] == 7 and cell["on"]["breach_games"] == 3 and cell["off"]["breach_games"] == 0
    assert cell["breach_word"] == "breach of the 1.10 m filter distance in 3 games"
    assert r3["breach_games"] == {"gy": 3, read.OFF: 0} and r3["fallback_games"] == 7
    assert abs(r3["closest_min_m"]["gy"] - 0.8) < 1e-6 and abs(r3["closest_min_m"][read.OFF] - 1.15) < 1e-6
    assert "cannot develop in a tag-on game" in r3["not_measurable"]


def test_unfinished_games_are_not_counted(tmp_path):
    run = make_run(tmp_path)
    z = dict(np.load(run / "cells" / "gy__b00.npz"))
    k = FULL.index(UNCONV)
    z["outcome"][k * N:k * N + 20] = RUNNING                 # 20 of the 120 unconverged games did not finish
    np.savez_compressed(run / "cells" / "gy__b00.npz", **z)
    cell = next(c for c in read.read_run(run)["reading2"]["cells"] if (c["guard"], c["strike"]) == UNCONV)
    assert cell["on"]["games"] == N - 20 and cell["on"]["unconverged"]["games"] == 100


def test_a_failed_plumbing_check_withholds_the_words(tmp_path):
    out = read.read_run(make_run(tmp_path, option_b_reaches=False))
    assert not out["plumbing"]["holds"] and out["option_b_label"] == read.P_B_WORDS and out["withheld"]
    assert out["reading1"]["withheld"] and out["reading2"]["pooled_word"] is None
    assert all(c["word"] is None for c in out["reading2"]["cells"])
    page = read.render(out)
    assert "(withheld)" in page and read.P_B_WORDS in page


def test_a_run_without_the_counts_says_not_recorded(tmp_path):
    out = read.read_run(make_run(tmp_path, counts=False))
    assert not out["reading2"]["available"] and out["reading2"]["pooled_word"] is None
    assert "not recorded" in read.render(out)


def test_main_writes_the_page_and_the_json(tmp_path):
    run = make_run(tmp_path)
    assert read.main(["--run-dir", str(run)]) == 0
    page = (run / "optb_1p15_readings.md").read_text()
    assert page.startswith("# R65 option B screen at 1.15 m: readings (INFO)")
    for title in ("Plumbing check", "Reading 1: option B on and off", "Reading 2: the convergence count",
                  "Reading 3: the wall-shortfall count"):
        assert title in page
    assert json.loads((run / "optb_1p15_readings.json").read_text())["spec"] == read.SPEC
