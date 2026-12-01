"""STE task L2.9 clips (spec ste_learning/drafts/L2_9_SPEC.md "Videos"): the post-read tool ``scripts/ste_l29_clips.py``.

Checked here (CPU only, no Isaac): the spec's fixed pick rules on synthetic outcomes (the best ``_z`` script by maximin
among the three ``_z`` scripts only, the reader's tie rules; its hardest cell's lowest-index hold and lowest-index reach;
without a reach there, the parent against strike_high, its lowest-index reach passing over or under, else its
lowest-index reach; a cell with no hold gives one game; the extra 2-D cells); and on a tiny CPU run of the main gate file
(``tests/test_ste_l29.py``'s ``_tiny``, cut to 2v1, 3v2, 4v3 and the same-seed control, 200-tick games): --plan-only
writes nothing; the replay plays each picked size's whole recorded batch again and every picked game equals the record
(outcome, end tick); a record changed in one picked game is refused (exit 1, no trajectory, no pick file); a replay on
another device than the run's is refused (exit 2); the pick file is accepted by ``scripts/ste_clips3d_picks.py
--plan-only`` and each trajectory's meta carries the record's tags; the 2-D clips are written; nothing is written
outside --out; an --out that is the run folder, inside it or holding it is refused. Observed in the training
simulator."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.ste import ratio, shared, sweep
from svg_training.ste.run_contract import EXIT_DONE
from svg_training.viz import replay3d as r3

import test_ste_l29 as l29t

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_clips3d_picks as picks3d  # noqa: E402
import ste_l29_clips as tool  # noqa: E402
import ste_sweep_l011 as driver  # noqa: E402

Z = ["guard_mirror_z", "guard_mark_edge_z", "guard_field_z"]
GUARDS = ["guard_mark_edge", "guard_field", *Z]
STRIKES = ["strike_straight", "strike_high", "strike_low", "strike_late_low", "strike_late_high"]
TINY_GROUPS = ("r2v1", "ctl_same_seed", "r3v2", "r4v3")
TINY_TICKS = 200


def _holds(table: dict) -> dict:
    """(guard, strike) -> ratio.rate of k holds of 1,000."""
    return {c: ratio.rate(k, 1000) for c, k in table.items()}


def _outcomes(n: int, holds=(), reaches=()) -> np.ndarray:
    o = np.full(n, RUNNING, np.int8)
    o[list(holds)] = GUARD_WIN
    o[list(reaches)] = STRIKE_WIN
    return o


# ================================================================================================ the pick rules
def test_the_best_z_script_is_the_maximin_among_the_z_scripts_only():
    table = {(g, s): 900 for g in GUARDS for s in STRIKES}            # the parents hold best: never chosen
    table.update({("guard_mirror_z", "strike_low"): 400, ("guard_mark_edge_z", "strike_high"): 450,
                  ("guard_field_z", "strike_late_low"): 420, ("guard_field_z", "strike_straight"): 420})
    best = tool.best_z(_holds(table), GUARDS, STRIKES)
    assert best["guard"] == "guard_mark_edge_z" and best["hardest_strike"] == "strike_high" and best["k"] == 450
    # the hardest Strike script on a tie: the list order (equal holds give equal Wilson bounds)
    table[("guard_mark_edge_z", "strike_high")] = 400
    table[("guard_field_z", "strike_late_low")] = 430
    table[("guard_field_z", "strike_straight")] = 430
    best = tool.best_z(_holds(table), GUARDS, STRIKES)
    assert (best["guard"], best["hardest_strike"], best["k"]) == ("guard_field_z", "strike_straight", 430)
    # a tie between _z scripts: the earlier in the gate file's Guard list
    table[("guard_field_z", "strike_late_low")] = 400
    table[("guard_field_z", "strike_straight")] = 900
    assert tool.best_z(_holds(table), GUARDS, STRIKES)["guard"] == "guard_mirror_z"


def test_no_z_script_played_is_refused():
    with pytest.raises(tool.Refused):
        tool.best_z(_holds({("guard_field", "strike_high"): 500}), ["guard_field"], ["strike_high"])


def test_the_parent_drops_the_z_suffix():
    assert tool.parent_of("guard_field_z") == "guard_field"
    assert tool.parent_of("guard_mark_edge_z") == "guard_mark_edge"
    with pytest.raises(ValueError):
        tool.parent_of("guard_field")


def test_the_hardest_cell_gives_its_lowest_index_hold_and_its_lowest_index_reach():
    z = _outcomes(10, holds=(3, 7), reaches=(5, 1))
    labels = np.full((10, 1), "", dtype="<U6")
    got = tool.pick_games(z, _outcomes(10, reaches=(0,)), labels)
    assert [(p["cell"], p["outcome"], p["game"]) for p in got] == [("z", "hold", 3), ("z", "reach", 1)]


def test_a_cell_with_no_hold_gives_one_game():
    got = tool.pick_games(_outcomes(6, reaches=(4, 2)), _outcomes(6), np.full((6, 1), "", dtype="<U6"))
    assert [(p["cell"], p["outcome"], p["game"]) for p in got] == [("z", "reach", 2)]
    assert tool.pick_games(_outcomes(6), _outcomes(6), np.full((6, 1), "", dtype="<U6")) == []


def test_without_a_reach_the_parent_against_strike_high_gives_its_first_over_or_under_reach():
    z = _outcomes(8, holds=(2, 5))
    parent = _outcomes(8, reaches=(1, 3, 4, 6))
    labels = np.full((8, 2), "", dtype="<U6")
    labels[1] = ["around", ""]
    labels[3] = ["clear", "around"]
    labels[4] = ["", "under"]                    # the second Strike drone passed under: the first over/under reach
    labels[6] = ["over", ""]
    got = tool.pick_games(z, parent, labels)
    assert [(p["cell"], p["outcome"], p["game"]) for p in got] == [("z", "hold", 2), ("parent", "reach", 4)]
    assert "over or under" in got[1]["rule"]


def test_without_an_over_or_under_reach_the_parent_gives_its_first_reach_and_without_any_nothing():
    z = _outcomes(8, holds=(0,))
    labels = np.full((8, 1), "", dtype="<U6")
    labels[[3, 6]] = "around"
    got = tool.pick_games(z, _outcomes(8, reaches=(6, 3)), labels)
    assert [(p["cell"], p["outcome"], p["game"]) for p in got] == [("z", "hold", 0), ("parent", "reach", 3)]
    assert "no over or under" in got[1]["rule"]
    assert [p["cell"] for p in tool.pick_games(z, _outcomes(8, holds=(1,)), labels)] == ["z"]


def test_the_extra_2d_cells_are_the_z_script_against_the_four_vertical_scripts_and_the_parent_against_strike_high():
    assert tool.cells_2d("guard_field_z", STRIKES) == [
        ("guard_field_z", "strike_high"), ("guard_field_z", "strike_low"), ("guard_field_z", "strike_late_low"),
        ("guard_field_z", "strike_late_high"), ("guard_field", "strike_high")]
    with pytest.raises(tool.Refused):
        tool.cells_2d("guard_field_z", ["strike_straight", "strike_high"])     # a vertical script not played


def test_the_gpu_estimate_charges_each_batch_its_recorded_ticks_at_the_table_rate():
    est = tool.replay_estimate([{"size": "2v1", "steps_played": 2400, "seconds": 74.0},
                                {"size": "4v3", "steps_played": 2000, "seconds": 450.0}],
                               {"2v1": 0.065, "4v3": 0.222})
    projected = 2400 * 0.065 + 2000 * 0.222
    assert est["projected_s"] == pytest.approx(projected)
    assert est["measured_s"] == pytest.approx(524.0)
    assert est["ask_gpu_h"] == pytest.approx(np.ceil((projected * tool.MARGIN + tool.RESERVE_S) / 360) / 10)


# ================================================================================================ a tiny CPU run
def _tiny_clips(tmp: Path) -> Path:
    """test_ste_l29's tiny main gate file, cut to the three picked sizes and the same-seed control (of r2v1, placed
    after it), 200-tick games (reaches; a hold needs the 2,400-tick clock) and 2-D clips of 2 games, 200 ticks."""
    text = l29t._tiny(tmp).read_text()
    head, *blocks = text.split("\n[[groups]]\n")
    last = blocks[-1]
    cut = last.find("\n[", 1)
    tail, blocks[-1] = last[cut:], last[:cut]
    by = {b.split('name = "', 1)[1].split('"', 1)[0]: b for b in blocks}
    text = head + "".join("\n[[groups]]\n" + by[name] for name in TINY_GROUPS) + tail
    text = text.replace('of_group = "r5v3"', 'of_group = "r2v1"')
    for old, new in {"ticks_cap = 60   # smoke": f"ticks_cap = {TINY_TICKS}   # smoke",
                     "clip_games = 4": "clip_games = 2", "clip_max_ticks = 2400": f"clip_max_ticks = {TINY_TICKS}"
                     }.items():
        assert text.count(old) == 1, old
        text = text.replace(old, new)

    def keep(m):
        return m.group(1) + "[" + ", ".join(f'"{n}"' for n in re.findall(r'"([^"]+)"', m.group(2))
                                          if n in TINY_GROUPS) + "]"
    text = re.sub(r"(?m)^((?:protected|candidates) = )\[([^\]]*)\]", keep, text)
    out = tmp / "ratio_noise_clips_gates.toml"
    out.write_text(text)
    return out


@pytest.fixture(scope="module")
def tiny_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("l29clips")
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    run = tmp / "run"
    try:
        code = driver.main(["--gates", str(_tiny_clips(tmp)), "--run-dir", str(run), "--cap-h", "1", "--no-clips"])
    finally:
        mp.undo()
    assert code == EXIT_DONE
    assert json.loads((run / "results.json").read_text())["controls_all_pass"]
    return run


def _tree(folder: Path) -> dict:
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def test_plan_only_names_the_picks_and_writes_nothing(tiny_run, tmp_path, capsys):
    before = _tree(tiny_run)
    out = tmp_path / "clips"
    assert tool.main(["--run-dir", str(tiny_run), "--out", str(out), "--plan-only"]) == tool.EXIT_DONE
    assert not out.exists() and _tree(tiny_run) == before
    said = capsys.readouterr().out
    for size in tool.SIZES:
        assert f"{size}: best _z script" in said
    assert "replay" in said and "ask --gpu-h" in said


def test_the_replay_matches_the_record_and_the_pick_file_is_accepted(tiny_run, tmp_path, monkeypatch):
    before = _tree(tiny_run)
    out = tmp_path / "clips"
    assert tool.main(["--run-dir", str(tiny_run), "--out", str(out), "--device", "cpu"]) == tool.EXIT_DONE
    assert _tree(tiny_run) == before                                     # the run folder is read only
    assert sorted(p.name for p in tmp_path.iterdir()) == ["clips"]       # nothing beside --out
    rep = json.loads((out / tool.REPLAY_REPORT).read_text())
    assert rep["complete"] and rep["all_equal"]
    pick = json.loads((out / tool.PICK_FILE).read_text())
    assert pick["tick_stride"] == 4 and pick["what"] and pick["trajectories"]
    plan = tool.make_plan(tiny_run)
    recorded = {(p["size"], p["guard"], p["strike"], p["game"]): p for s in plan["sizes"] for p in s["picks"]}
    assert len(pick["trajectories"]) == len(recorded)
    for row in pick["trajectories"]:
        t = r3.load_trajectory(Path(row["npz"]))
        p = recorded[(row["size"], row["guard"], row["strike"], row["game"])]
        assert t.outcome == {"hold": GUARD_WIN, "reach": STRIKE_WIN}[row["outcome"]] == p["outcome_code"]
        assert t.end_step == p["end_step"]                               # the run's own end tick
        assert t.meta["game"] == row["game"] and t.meta["tier"] == 1
        with np.load(tiny_run / "cells" / (p["batch"].replace("/", "__") + ".npz")) as d:
            assert t.meta["tags"] == int(d["tags"][p["global_index"]])     # the 3-D banner reads meta["tags"]
        assert Path(row["npz"]).resolve().is_relative_to(out.resolve())
    for b in rep["batches"]:
        assert b["batch_check"]["equal"] and all(g["equal"] for g in b["games"])
    # the 3-D tool reads the pick file (checks, names, ask) without Isaac
    monkeypatch.chdir(ROOT)
    assert picks3d.main(["--picks", str(out / tool.PICK_FILE), "--out", str(tmp_path / "c3"), "--plan-only"]) == 0
    assert not (tmp_path / "c3").exists()
    # the extra 2-D clips: every GIF named in clips2d.json is inside --out
    c2 = json.loads((out / tool.CLIPS_2D).read_text())
    assert [tuple(c["cell"]) for c in c2["cells"]][:5] == tool.cells_2d(c2["cells"][0]["cell"][0],
                                                                        l29t.STRIKES)
    assert len(c2["cells"]) == 5 * len(tool.SIZES)
    for c in c2["cells"]:
        for g in c["gifs"]:
            assert (out / g["file"]).is_file()


def test_a_record_that_differs_in_a_picked_game_is_refused(tiny_run, tmp_path):
    run = tmp_path / "run"
    shutil.copytree(tiny_run, run)
    plan = tool.make_plan(run)
    p = plan["sizes"][0]["picks"][0]
    npz = run / "cells" / (p["batch"].replace("/", "__") + ".npz")
    d = dict(np.load(npz))
    d["end_step"][p["global_index"]] += 1                               # the record says one tick later
    np.savez_compressed(npz, **d)
    out = tmp_path / "clips"
    assert tool.main(["--run-dir", str(run), "--out", str(out), "--device", "cpu", "--only", "replay"]) \
        == tool.EXIT_MISMATCH
    assert not (out / tool.PICK_FILE).exists() and not (out / "trajectories").exists()
    rep = json.loads((out / tool.REPLAY_REPORT).read_text())
    assert not rep["all_equal"]
    bad = [g for b in rep["batches"] for g in b["games"] if not g["equal"]]
    assert bad and bad[0]["game"] == p["game"] and "end_step" in bad[0]["mismatches"]


def test_a_replay_on_another_device_than_the_run_is_refused(tiny_run, tmp_path):
    out = tmp_path / "clips"
    assert tool.main(["--run-dir", str(tiny_run), "--out", str(out), "--device", "cuda"]) == tool.EXIT_REFUSED
    assert not out.exists()


def test_a_finished_out_is_refused(tiny_run, tmp_path):
    out = tmp_path / "clips"
    out.mkdir()
    (out / tool.PICK_FILE).write_text("{}")
    assert tool.main(["--run-dir", str(tiny_run), "--out", str(out), "--only", "replay"]) == tool.EXIT_REFUSED


@pytest.mark.parametrize("where", ["the run", "inside the run", "holding the run"])
def test_an_out_that_is_the_run_folder_or_inside_it_or_holds_it_is_refused(tiny_run, where):
    out = {"the run": tiny_run, "inside the run": tiny_run / "clips", "holding the run": tiny_run.parent}[where]
    before = _tree(tiny_run)
    assert tool.main(["--run-dir", str(tiny_run), "--out", str(out), "--device", "cpu", "--only", "replay"]) \
        == tool.EXIT_REFUSED
    assert _tree(tiny_run) == before and not (tiny_run / "clips").exists()
