"""STE task L2.8c Ratio-test tooling (owner ruling R70; task plan ste_learning/drafts/HG_TASK_PLAN.md, "L2.8c" item 2):
the reader ``scripts/ste_ratio_read.py`` on synthetic run folders (no game is played; CPU only).

Checked here:
- on a synthetic run shaped like T114's (its gate file, every size and cell, made-up per-game arrays), the two readings
  the reader always wrote ("all", "without_z_up") and every other key it wrote are unchanged: the digest of its JSON
  and of its page (less the new caveat line) equal the digests the reader of commit 87defebb gave on the same folder;
- ``[read] late_info``: a third reading without those Strike scripts (sizes, ratio tables, page, a third heat-map panel),
  only when the list is given; its names must be Strike scripts of the gate file;
- ``[read] t70_reference`` and its five companion keys are optional together;
- the whole-table caveat when a Guard script ending in "_z" or a z_up_info Strike script is played;
- the "noiseless (R70): INFO only" label in the title when the gate file says ``position_noise = "noiseless"``.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

from svg_training.core.metrics import wilson_interval
from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.ste import noise_rule, ratio, sweep

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_ratio_read as reader  # noqa: E402

T114 = ROOT / "configs" / "ste_l2" / "ratio_test_gates.toml"
GAMES = 20                                       # games per cell of the synthetic runs
# The reader of commit 87defebb on the synthetic T114-shaped run below (computed once with that reader; see the module
# docstring): sha256 of its readings JSON (sort_keys, the reader's own JSON encoder) and of its page.
GOLDEN_JSON_SHA = "153a9fb06a0590a323cdfabe7179cb9d9c28a428641b1a0eb4b730472b7d5061"
GOLDEN_MD_SHA = "72f827cc6b28fca6da173e226ab2c70ec5c1c00eec3947e39bc1caa94bae2351"
NEW_TOP_KEYS = ("task", "late_info", "caveat", "noise_label", "readings")


def _gate_text(read_extra: str = "", run_extra: str = "", drop_t70: bool = False) -> str:
    text = T114.read_text().replace("games_per_cell = 1000", f"games_per_cell = {GAMES}")
    text = text.replace("require_projection = true", "require_projection = true" + run_extra)
    if drop_t70:
        text = re.sub(r"\nt70_[a-z_0-9]+ = [^\n]*", "", text)
    return text.replace("[read]\n", "[read]\n" + read_extra)


def _run_folder(tmp_path: Path, text: str, name: str = "run") -> Path:
    """A finished run folder of the gate file ``text``: every sweep group's batches with made-up per-game arrays
    (seeded), every control PASS, nothing stopped."""
    run = tmp_path / name
    (run / "cells").mkdir(parents=True)
    (run / "gates.toml").write_text(text)
    (run / "gates.sha256").write_text(hashlib.sha256(text.encode()).hexdigest() + "\n")
    gates = sweep.load_gates(run / "gates.toml")
    rng = np.random.default_rng(20261201)
    for p in sweep.build_plan(gates):
        if p.spec.role != sweep.ROLE_SWEEP:
            continue
        g, s = sweep.parse_size(p.spec.size)
        for i, cells in enumerate(p.batches):
            n = len(cells) * GAMES
            hold_p = np.repeat([0.15 + 0.7 * ((k * 7) % 11) / 10 for k in range(len(cells))], GAMES)
            u = rng.random(n)
            outcome = np.where(u < hold_p, GUARD_WIN, STRIKE_WIN).astype(np.int64)
            outcome[rng.random(n) < 0.03] = RUNNING
            reached = (rng.random((n, s)) < 0.6) & (outcome == STRIKE_WIN)[:, None]
            reached[(outcome == STRIKE_WIN) & ~reached.any(1), 0] = True
            arrays = {"outcome": outcome, "end_step": rng.integers(20, 2400, n),
                      "start_pos_m": rng.random((n, g + s, 3)).astype(np.float32),
                      "reached": reached, "pass_d3_m": rng.random((n, s)) * 2.5, "pass_dh_m": rng.random((n, s)) * 2.0,
                      "pass_dz_m": rng.random((n, s)) * 0.6 - 0.3,
                      sweep.FILTER_ACTIVE_KEY: rng.integers(0, 50, n),
                      "filter_unconverged_ticks": rng.integers(0, 3, n), "filter_emergency_ticks": rng.integers(0, 2, n)}
            stem = run / "cells" / p.batch_id(i).replace("/", "__")
            np.savez_compressed(stem.with_suffix(".npz"), **arrays)
            stem.with_suffix(".json").write_text(json.dumps({"cells": [list(c) for c in cells]}))
    (run / "results.json").write_text(json.dumps({"stopped": None}))
    (run / "controls.json").write_text(json.dumps({"no_tags": {"status": "PASS", "control": "global",
                                                                "detail": "0 tags"}}))
    return run


def _digest(out: dict) -> str:
    return hashlib.sha256(json.dumps(out, indent=1, sort_keys=True, default=reader._jsonable).encode()).hexdigest()


def _old_view(out: dict) -> dict:
    """The readings without the keys L2.8c added (only they may differ on a T114-shaped run)."""
    return {k: v for k, v in out.items() if k not in NEW_TOP_KEYS}


@pytest.fixture(scope="module")
def t114_run(tmp_path_factory):
    run = _run_folder(tmp_path_factory.mktemp("t114"), _gate_text())
    assert reader.main(["--run-dir", str(run), "--no-clips"]) == 0
    return run


# ================================================================================================ T114's two readings unchanged
def test_t114s_two_readings_are_unchanged(t114_run):
    out = json.loads((t114_run / "ratio_readings.json").read_text())
    assert out["late_info"] is None and "without_late" not in out["ratio"]
    assert all("without_late" not in s for s in out["sizes"].values())
    assert _digest(_old_view(out)) == GOLDEN_JSON_SHA
    md = (t114_run / "ratio_readings.md").read_text().splitlines()
    caveat = [line for line in md if line.startswith(reader.CAVEAT_HEAD)]
    assert len(caveat) == 1                                                      # strike_high / strike_low are played
    at = md.index(caveat[0])
    assert md[at + 1] == ""                                                      # the caveat is one paragraph
    kept = "\n".join(md[:at] + md[at + 2:]) + "\n"
    assert hashlib.sha256(kept.encode()).hexdigest() == GOLDEN_MD_SHA
    assert md[0] == "# L2.7 Blocking game team-size ratio test (INFO): readings"


def test_the_heat_map_keeps_two_panels_without_the_list(t114_run):
    out = json.loads((t114_run / "ratio_readings.json").read_text())
    assert [k for k, _ in reader.heatmap_panels(out)] == ["all", "without_z_up"]


# ================================================================================================ the third reading
def test_a_late_info_list_adds_a_third_reading(tmp_path):
    run = _run_folder(tmp_path, _gate_text('late_info = ["strike_flank"]\n'))
    assert reader.main(["--run-dir", str(run), "--no-clips"]) == 0
    out = json.loads((run / "ratio_readings.json").read_text())
    assert out["late_info"] == ["strike_flank"]
    assert set(out["ratio"]) == {"all", "without_late", "without_z_up"}
    for s in out["sizes"].values():
        late = s["without_late"]
        assert late["hardest_strike"] != "strike_flank" and late["word"] in (ratio.DEFENDED, ratio.NOT_DEFENDED,
                                                                              ratio.CANNOT_TELL)
        assert all(p["hardest_strike"] != "strike_flank" for p in late["per_guard"])
    assert [k for k, _ in reader.heatmap_panels(out)] == ["all", "without_late", "without_z_up"]
    md = (run / "ratio_readings.md").read_text()
    assert "## Ratio table: without strike_flank (late scripts)" in md
    assert "without late scripts: best, hardest, hold, word" in md
    assert (run / "figures" / "ratio_heatmap.png").stat().st_size > 10_000
    _check_third_reading_by_hand(run, out, drop=["strike_flank"])


def _check_third_reading_by_hand(run: Path, out: dict, drop: list[str]) -> None:
    """Review item 5: per size, the third reading's maximin over the Strike scripts less ``drop``, recomputed here from
    the per-game arrays: every Guard script's worst hold, the best of them, its Wilson bounds and its word."""
    gates = sweep.load_gates(run / "gates.toml")
    for p in sweep.build_plan(gates):
        if p.spec.role != sweep.ROLE_SWEEP:
            continue
        z = np.load(run / "cells" / f"{p.spec.name}__b00.npz")
        cells = [tuple(c) for c in json.loads((run / "cells" / f"{p.spec.name}__b00.json").read_text())["cells"]]
        holds = {c: int((z["outcome"][k * GAMES:(k + 1) * GAMES] == GUARD_WIN).sum()) for k, c in enumerate(cells)}
        strikes = [s for s in dict.fromkeys(s for _, s in cells) if s not in drop]
        worst = {g: min(holds[(g, s)] for s in strikes) for g in dict.fromkeys(g for g, _ in cells)}
        mine = out["sizes"][p.spec.size]["without_late"]
        k = max(worst.values())
        assert mine["hold"]["k"] == k and mine["hold"]["n"] == GAMES, p.spec.size
        assert worst[mine["best_guard"]] == k and holds[(mine["best_guard"], mine["hardest_strike"])] == k
        assert mine["hardest_strike"] in strikes
        low, high = wilson_interval(k, GAMES)
        assert mine["hold"]["ci"] == pytest.approx([low, high], abs=1e-12)
        line = float(gates.read["defended_line"])
        want = ratio.DEFENDED if low >= line else ratio.NOT_DEFENDED if high < line else ratio.CANNOT_TELL
        assert mine["word"] == want
        assert {r["guard"]: r["k"] for r in mine["per_guard"]} == worst


def test_the_late_list_must_name_strike_scripts_of_the_gate_file(tmp_path):
    for bad, words in (('late_info = ["strike_nowhere"]\n', "not Strike scripts"), ('late_info = "strike_flank"\n',
                                                                                     "list"),
                       ("late_info = []\n", "list")):
        run = _run_folder(tmp_path, _gate_text(bad), name=f"r{abs(hash(bad))}")
        with pytest.raises(ValueError, match=words):
            reader.read_run(run)
        assert reader.main(["--run-dir", str(run), "--no-clips"]) == 2


# ================================================================================================ t70 optional
def test_the_t70_comparison_is_optional_as_a_whole(tmp_path):
    run = _run_folder(tmp_path, _gate_text(drop_t70=True))
    out = reader.read_run(run)
    assert out["t70"] == {"available": False, "detail": "no [read] t70_reference"}
    assert "t70_reference" not in out["read"]
    assert reader.main(["--run-dir", str(run), "--no-clips"]) == 0                # review item 6: the page too
    md = (run / "ratio_readings.md").read_text()
    assert "Not compared: no [read] t70_reference." in md and "(not compared)" not in md
    assert "## Ratio table: every Strike script" in md
    good = sweep.load_gates(T114).read
    with pytest.raises(ValueError, match="t70"):
        ratio.load_read({k: v for k, v in good.items() if k != "t70_group"})   # all six or none
    assert ratio.load_read({k: v for k, v in good.items() if not k.startswith("t70_")})["defended_line"] == 0.5


# ================================================================================================ caveat and label
def test_the_caveat_names_what_triggers_it():
    assert reader.caveat(["guard_mirror"], ["strike_straight"], ["strike_high"]) is None
    line = reader.caveat(["guard_mirror", "guard_field_z"], ["strike_straight"], ["strike_high"])
    assert line.startswith(reader.CAVEAT_HEAD) and "guard_field_z" in line
    assert "height results rest on tier 1's unfitted vertical response" in line
    line = reader.caveat(["guard_mirror"], ["strike_straight", "strike_high"], ["strike_high", "strike_low"])
    assert "strike_high" in line and "strike_low" not in line


def test_a_noiseless_run_has_the_label_in_its_title(tmp_path):
    run = _run_folder(tmp_path, _gate_text(run_extra='\nposition_noise = "noiseless"'))
    assert reader.main(["--run-dir", str(run), "--no-clips"]) == 0
    out = json.loads((run / "ratio_readings.json").read_text())
    assert out["noise_label"] == noise_rule.NOISELESS_LABEL
    title = (run / "ratio_readings.md").read_text().splitlines()[0]
    assert title == f"# L2.7 Blocking game team-size ratio test (INFO) [{noise_rule.NOISELESS_LABEL}]: readings"
