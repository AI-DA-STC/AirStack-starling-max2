"""Height clips (owner request, 2 Dec 2026): the pick tool ``scripts/ste_height_picks.py``.

Checked here (CPU only, no Isaac): the pick rule on synthetic cells (the qualifying games: the wanted outcome, else for
(d) and (e) the longest games; per drone the height range over the ticks it is in the game; the largest drone range,
ties to the larger sum, then the lower game index); the five fixed picks; and on a tiny CPU run of the L2.9 main gate
file (``tests/test_ste_l29_clips.py``'s, 200-tick games: reaches only, so the "hold, else the longest" branch is used):
--plan-only writes nothing; the replay plays each picked cell's whole batch again, every game equals the record, the
chosen game is the qualifying game with the largest height movement (measured again here), the pick file is accepted
by ``scripts/ste_clips3d_picks.py --plan-only`` (side camera included); picks of a run recorded on another device stay
pending and a later run adds them, keeping the first picks; a pick made already and a complete pick file are refused; a
record changed in a kept game is refused (exit 1); an --out inside the run is refused; nothing is written outside --out.
Observed in the training simulator."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.ste import shared, sweep
from svg_training.ste.run_contract import EXIT_DONE
from svg_training.viz import replay3d as r3

import test_ste_l29_clips as l29c

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_clips3d_picks as picks3d  # noqa: E402
import ste_height_picks as tool  # noqa: E402
import ste_sweep_l011 as driver  # noqa: E402


# ================================================================================================ the rule
def _o(*codes):
    return np.array(codes, np.int8)


def test_qualifying_games_are_the_wanted_outcome():
    o = _o(STRIKE_WIN, GUARD_WIN, STRIKE_WIN, GUARD_WIN, RUNNING)
    e = np.array([40, 2400, 90, 2400, 0])
    assert tool.qualifying(o, e, "hold", None) == ([1, 3], "hold")
    assert tool.qualifying(o, e, "reach", None) == ([0, 2], "reach")
    assert tool.qualifying(o, e, "hold", tool.LONGEST) == ([1, 3], "hold")      # a hold exists: no fallback


def test_without_the_wanted_outcome_the_longest_games_or_none():
    o = _o(STRIKE_WIN, STRIKE_WIN, STRIKE_WIN, RUNNING)
    e = np.array([40, 130, 130, 0])
    assert tool.qualifying(o, e, "hold", tool.LONGEST) == ([1, 2], tool.LONGEST)   # every game at the longest end tick
    assert tool.qualifying(o, e, "hold", None) == ([], "none")
    assert tool.qualifying(_o(RUNNING, RUNNING), np.zeros(2), "hold", tool.LONGEST) == ([], "none")
    with pytest.raises(ValueError):
        tool.qualifying(o, e, "hold", "shortest")


def test_height_range_counts_only_the_ticks_a_drone_is_in_the_game():
    pos = np.zeros((5, 3, 3))
    pos[:, 0, 2] = [1.0, 1.2, 1.6, 1.1, 1.0]          # Guard 0: 0.6 m
    pos[:, 1, 2] = [1.0, 0.6, 0.6, 1.8, 1.8]          # Guard 1: out from tick 3 (its 1.8 m is not counted): 0.4 m
    pos[:, 2, 2] = 1.2                                # Strike: level
    alive = np.ones((5, 3), bool)
    alive[3:, 1] = False
    np.testing.assert_allclose(tool.z_ranges_m(pos, alive), [0.6, 0.4, 0.0])
    assert tool.height_score(pos, alive) == pytest.approx((0.6, 1.0))
    alive[:, 2] = False                               # never in the game: 0
    assert tool.z_ranges_m(pos, alive)[2] == 0.0


def test_the_largest_movement_wins_then_the_sum_then_the_lower_index():
    assert tool.choose([3, 7, 9], [(0.4, 0.5), (0.9, 1.0), (0.2, 2.0)]) == 7
    assert tool.choose([3, 7, 9], [(0.9, 0.5), (0.9, 1.0), (0.2, 2.0)]) == 7      # tie on the largest: the sum
    assert tool.choose([7, 3, 9], [(0.9, 1.0), (0.9, 1.0), (0.2, 2.0)]) == 3      # full tie: the lower game index
    with pytest.raises(ValueError):
        tool.choose([], [])


def test_the_five_picks_are_the_owners_list():
    got = [(p["label"], p["group"][-3:], p["guard"], p["strike"], p["want"], p["else"]) for p in tool.PICKS]
    assert got == [("a", "2v1", "guard_mirror_z", "strike_high", "hold", None),
                   ("b", "2v1", "guard_mirror_z", "strike_low", "hold", None),
                   ("c", "2v1", "guard_mirror", "strike_high", "reach", None),
                   ("d", "4v3", "guard_mark_edge_z", "strike_high", "hold", tool.LONGEST),
                   ("e", "4v3", "guard_mark_edge_z", "strike_low", "hold", tool.LONGEST)]
    assert {p["source"] for p in tool.PICKS[:3]} == {"l210_tier1"} and {p["source"] for p in tool.PICKS[3:]} == {
        "l29_main"}


# ================================================================================================ a tiny CPU run
# the tiny run's 200-tick games: the 2v1 _z cells finish no game, so the 2v1 picks are level scripts' reaches
TEST_PICKS = (
    {"label": "a", "source": "tiny", "group": "r2v1", "guard": "guard_mirror", "strike": "strike_high",
     "want": "reach", "else": None},
    {"label": "c", "source": "tiny", "group": "r2v1", "guard": "guard_mark_edge", "strike": "strike_low",
     "want": "reach", "else": None},
    {"label": "d", "source": "tiny4", "group": "r4v3", "guard": "guard_mark_edge_z", "strike": "strike_low",
     "want": "hold", "else": tool.LONGEST},
)


@pytest.fixture(scope="module")
def tiny_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("height")
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    run = tmp / "run"
    try:
        code = driver.main(["--gates", str(l29c._tiny_clips(tmp)), "--run-dir", str(run), "--cap-h", "1",
                            "--no-clips"])
    finally:
        mp.undo()
    assert code == EXIT_DONE
    return run


@pytest.fixture
def picks(monkeypatch):
    monkeypatch.setattr(tool, "PICKS", TEST_PICKS)


def _tree(folder: Path) -> dict:
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def _args(run, out, *more):
    return ["--source", f"tiny={run}", "--source", f"tiny4={run}", "--out", str(out), *more]


def test_plan_only_names_the_cells_and_writes_nothing(tiny_run, tmp_path, capsys, picks):
    before = _tree(tiny_run)
    out = tmp_path / "picks"
    assert tool.main(_args(tiny_run, out, "--plan-only")) == tool.EXIT_DONE
    assert not out.exists() and _tree(tiny_run) == before
    said = capsys.readouterr().out
    assert "(a) 2v1 guard_mirror v strike_high" in said and "(d) 4v3 guard_mark_edge_z v strike_low" in said
    assert "qualifying" in said and "rule:" in said and "largest height movement" in said


def test_the_replay_equals_the_record_and_picks_the_largest_height_movement(tiny_run, tmp_path, monkeypatch, picks):
    before = _tree(tiny_run)
    out = tmp_path / "picks"
    assert tool.main(_args(tiny_run, out)) == tool.EXIT_DONE
    assert _tree(tiny_run) == before and sorted(p.name for p in tmp_path.iterdir()) == ["picks"]
    rep = json.loads((out / tool.REPLAY_REPORT).read_text())
    assert rep["complete"] and rep["all_equal"] and all(b["equal"] for b in rep["batches"])
    pick = json.loads((out / tool.PICK_FILE).read_text())
    assert pick["tick_stride"] == 4 and pick["pending"] == [] and RULE_WORDS <= set(pick["rule"].split())
    assert [r["label"] for r in pick["trajectories"]] == ["a", "c", "d"]
    gates = sweep.load_gates(tiny_run / "gates.toml")
    n = int(gates.run["games_per_cell"])
    plan = tool.make_plan({k: tool.load_source(k, tiny_run) for k in ("tiny", "tiny4")})
    for row, q in zip(pick["trajectories"], plan["picks"]):
        t = r3.load_trajectory(Path(row["npz"]))
        with np.load(tiny_run / "cells" / (q["batch"].replace("/", "__") + ".npz")) as d:
            gi = q["cell_index"] * n + row["game"]
            assert t.outcome == int(d["outcome"][gi]) and t.end_step == int(d["end_step"][gi]) == row["end_tick"]
            assert t.meta["tags"] == int(d["tags"][gi])
        assert row["game"] in q["games"] and t.meta["tier"] == 1 and t.meta["game"] == row["game"]
        np.testing.assert_allclose(row["z_range_m"], np.round(tool.z_ranges_m(t.pos_m, t.alive), 3))
        assert row["height_movement_m"] == pytest.approx(max(row["z_range_m"]), abs=1e-3)
        assert len(row["z_range_m"]) == t.guards + t.strikes
        # the chosen game is the qualifying game with the largest movement: every other one replayed is not larger
        b = next(b for b in rep["batches"] if b["batch"] == q["batch"])
        p = next(x for x in b["picks"] if x["label"] == row["label"])
        assert p["chosen"] == row["game"] and p["qualifying"] == len(q["games"])
        assert p["top5"][0]["game"] == row["game"] and p["top5"][0]["movement_m"] == pytest.approx(
            row["height_movement_m"], abs=1e-3)
        assert all(x["movement_m"] <= p["top5"][0]["movement_m"] for x in p["top5"])
        assert Path(row["npz"]).resolve().is_relative_to(out.resolve())
    assert plan["picks"][2]["branch"] == tool.LONGEST                     # 200-tick games: no hold, the longest
    # the 3-D tool reads the pick file, the side camera included, without Isaac
    monkeypatch.chdir(ROOT)
    assert picks3d.main(["--picks", str(out / tool.PICK_FILE), "--out", str(tmp_path / "c3"), "--plan-only",
                         "--cameras", "top,3d,side"]) == 0
    assert not (tmp_path / "c3").exists()
    # a complete pick file is not written over
    assert tool.main(_args(tiny_run, out)) == tool.EXIT_REFUSED


RULE_WORDS = {"largest", "height", "movement:", "drone", "range"}


def test_picks_of_another_device_stay_pending_and_a_later_run_adds_them(tiny_run, tmp_path, monkeypatch, picks):
    out = tmp_path / "picks"
    real = tool.load_source

    def as_cuda(name, run_dir):                         # "tiny4" stands for a run recorded on CUDA
        s = real(name, run_dir)
        return {**s, "device": "cuda"} if name == "tiny4" else s
    monkeypatch.setattr(tool, "load_source", as_cuda)
    assert tool.main(_args(tiny_run, out)) == tool.EXIT_DONE
    first = json.loads((out / tool.PICK_FILE).read_text())
    assert [r["label"] for r in first["trajectories"]] == ["a", "c"]
    assert [(x["label"], x["device"]) for x in first["pending"]] == [("d", "cuda")]
    kept = {r["npz"]: (ROOT / r["npz"]).read_bytes() if (ROOT / r["npz"]).is_file() else Path(r["npz"]).read_bytes()
            for r in first["trajectories"]}
    assert tool.main(_args(tiny_run, out)) == tool.EXIT_REFUSED          # a and c are made already
    # the later run (here the CPU stands in for CUDA: the stand-in's device is replayed)
    monkeypatch.setattr(tool, "load_source", lambda name, run_dir: {**real(name, run_dir), "device": "cuda"}
                        if name == "tiny4" else {**real(name, run_dir), "device": "cpu-done"})
    orig = tool.replay_batch
    monkeypatch.setattr(tool, "replay_batch", lambda b, src, device: orig(b, src, "cpu"))
    assert tool.main(_args(tiny_run, out, "--device", "cuda")) == tool.EXIT_DONE
    second = json.loads((out / tool.PICK_FILE).read_text())
    assert [r["label"] for r in second["trajectories"]] == ["a", "c", "d"] and second["pending"] == []
    assert second["trajectories"][:2] == first["trajectories"]            # the first picks kept as they were
    for npz, data in kept.items():
        assert Path(npz).read_bytes() == data
    rep = json.loads((out / tool.REPLAY_REPORT).read_text())
    assert len(rep["batches"]) == 2 and rep["all_equal"]


def test_a_record_that_differs_in_a_kept_game_is_refused(tiny_run, tmp_path, picks):
    run = tmp_path / "run"
    shutil.copytree(tiny_run, run)
    gates = sweep.load_gates(run / "gates.toml")
    plan = tool.make_plan({"tiny": tool.load_source("tiny", run), "tiny4": tool.load_source("tiny4", run)})
    q = plan["picks"][0]
    gi = q["cell_index"] * int(gates.run["games_per_cell"]) + q["games"][0]
    path = run / "cells" / (q["batch"].replace("/", "__") + ".npz")
    with np.load(path) as d:
        data = {k: d[k].copy() for k in d.files}
    data["tags"][gi] += 1                                   # still a qualifying game, but not the game played
    np.savez(path, **data)
    out = tmp_path / "picks"
    assert tool.main(_args(run, out)) == tool.EXIT_MISMATCH
    assert not (out / tool.PICK_FILE).exists() and not (out / "trajectories").exists()
    rep = json.loads((out / tool.REPLAY_REPORT).read_text())
    assert rep["all_equal"] is False


def test_an_out_inside_the_run_or_a_missing_source_is_refused(tiny_run, tmp_path, picks):
    before = _tree(tiny_run)
    assert tool.main(_args(tiny_run, tiny_run / "picks")) == tool.EXIT_REFUSED
    assert tool.main(["--source", f"tiny={tiny_run}", "--out", str(tmp_path / "p")]) == tool.EXIT_REFUSED   # no tiny4
    assert tool.main(["--source", "tiny", "--out", str(tmp_path / "p")]) == tool.EXIT_REFUSED
    assert _tree(tiny_run) == before and not (tmp_path / "p").exists()
