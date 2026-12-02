"""HG-I build step 1, B12x (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 2, 5 and 7 step 1, FROZEN at
344907a6): the held-12 matrix. Every teacher candidate of a size (the three height scripts, then each parent script the
inclusion rule admits from L2.9's closed-loop cells) against every script of the gated set, held 12 ticks and at hold 1
(B11's band control, as B12), on L2.9's starts; the teachers picked by code from the matrix (S / C: the maximin with
``sweep._maximin``'s ties; M: per cell the highest held-12 hold, ties by candidate order); the committed matrix file's
format (``svg_training.ste.hg_matrix``) and its checks. CPU only; micro games test code paths, never a result."""
import json
import platform
import sys

import pytest

from svg_training.ste import exploit, hg_matrix, sweep

from _ste_hg_matrix_tools import FIXTURES, GATES, HELD, N, fixture_text, loaded, synthetic_matrix, write
from _ste_hg_tools import MICRO_EVAL, micro_text, scratch_shared, set_line
from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_hg_held_line as held_line  # noqa: E402

Z = ["guard_mirror_z", "guard_mark_edge_z", "guard_field_z"]
GATED = {"2v1": ["strike_straight", "strike_flank", "strike_high", "strike_low"],
         "4v3": ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]}
PLAYERS = ["guard_parked_centre", "guard_parked_ring", "guard_mark_edge", "guard_mark_inside", "guard_mirror",
           "guard_field", *Z]


# ================================================================================================ the inclusion rule
def test_the_candidate_order_height_scripts_then_parents():
    """The three height scripts in height_scripts order; then the parents: those of the height scripts in the same
    order, then the other Guard scripts in scripted.REGISTRY order (spec section 2: "height_scripts / scripted list
    order")."""
    assert hg_matrix.height_guards(PLAYERS) == Z
    assert hg_matrix.parent_order(PLAYERS) == ["guard_mirror", "guard_mark_edge", "guard_field", "guard_mark_inside",
                                               "guard_parked_centre", "guard_parked_ring"]


@pytest.mark.parametrize("size, parents", [("2v1", ["guard_mirror", "guard_mark_edge", "guard_field"]), ("4v3", [])])
def test_the_inclusion_rule_on_l29s_cells(size, parents):
    """MEASURED (L2.9's committed reference): at 2v1 the three parents within 50 games of the best v strike_flank
    (guard_mark_edge 998, guard_field 990, guard_mirror 987 against 1000) are candidates, guard_mark_inside (749) is
    not; at 4v3 no parent (at most 32 of 1,000)."""
    gates, ref = loaded(size)
    inc = hg_matrix.reference_inclusion(gates, ref)
    assert [c["guard"] for c in inc["candidates"]] == Z + parents
    assert [c["kind"] for c in inc["candidates"]] == ["height"] * 3 + ["parent"] * len(parents)
    assert inc["inclusion"]["within_games"] == 50
    if size == "2v1":
        flank = inc["inclusion"]["closed_best"]["strike_flank"]
        assert (flank["k"], flank["guards"]) == (1000, ["guard_mirror_z"])
        assert inc["inclusion"]["parents"]["guard_mark_edge"] == {"admitted": True, "cells": ["strike_flank"]}
        assert inc["inclusion"]["parents"]["guard_mark_inside"] == {"admitted": False, "cells": []}


def _closed(best: int, parent: int, other: int = 0) -> dict:
    """Closed-loop counts over PLAYERS x two cells: guard_field_z the best (``best``) in cell "a", guard_mirror at
    ``parent`` there; every other count ``other``; cell "b" all 0 except guard_mirror_z 900."""
    out = {(g, s): (other, N) for g in PLAYERS for s in ("a", "b")}
    out[("guard_field_z", "a")] = (best, N)
    out[("guard_mirror", "a")] = (parent, N)
    out[("guard_mirror_z", "b")] = (900, N)
    return out


@pytest.mark.parametrize("parent, admitted", [(950, True), (949, False), (1000, True), (990, True)])
def test_a_parent_within_50_games_is_added_one_at_51_is_not(parent, admitted):
    inc = hg_matrix.inclusion(_closed(1000, parent), PLAYERS, ["a", "b"])
    names = [c["guard"] for c in inc["candidates"]]
    assert names[:3] == Z
    assert ("guard_mirror" in names) is admitted
    assert inc["inclusion"]["parents"]["guard_mirror"]["admitted"] is admitted


def test_a_parent_that_is_the_best_is_added_and_one_cell_is_enough():
    closed = _closed(400, 600)                                       # guard_mirror is the best in cell "a"
    inc = hg_matrix.inclusion(closed, PLAYERS, ["a", "b"])
    assert [c["guard"] for c in inc["candidates"]] == Z + ["guard_mirror"]
    assert inc["inclusion"]["closed_best"]["a"]["guards"] == ["guard_mirror"]
    assert inc["inclusion"]["parents"]["guard_mirror"]["cells"] == ["a"]


def test_admitted_parents_keep_the_parent_order_not_the_count_order():
    closed = _closed(1000, 960)
    closed[("guard_mark_inside", "a")] = (999, N)
    closed[("guard_field", "a")] = (970, N)
    inc = hg_matrix.inclusion(closed, PLAYERS, ["a", "b"])
    assert [c["guard"] for c in inc["candidates"]] == Z + ["guard_mirror", "guard_field", "guard_mark_inside"]


# ================================================================================================ the teacher rules
def _held(table: dict, gated: list) -> dict:
    return {(g, s): (k, N) for g, ks in table.items() for s, k in zip(gated, ks)}


def test_s_rule_is_the_maximin_of_sweep_with_its_ties():
    gated = ["a", "b"]
    t = hg_matrix.pick_teachers(_held({"x": [500, 300], "y": [400, 350], "z": [900, 100]}, gated), ["x", "y", "z"],
                                gated, "4v3")
    assert t["maximin"]["guard"] == "y" and t["maximin"]["worst_k"] == 350 and t["maximin"]["worst_strike"] == "b"
    rows = [{"guard": g, "strike": s, "holds": k, "hold_ci": list(exploit._rate(k, N)["ci"])}
            for (g, s), (k, _) in _held({"x": [500, 300], "y": [400, 350], "z": [900, 100]}, gated).items()]
    assert sweep._maximin(rows, "holds", "hold_ci", "guard", "strike", ["x", "y", "z"]) == (350, "y")


def test_s_rule_tie_on_the_worst_cell_goes_to_candidate_order():
    gated = ["a", "b"]
    held = _held({"x": [500, 300], "y": [900, 300]}, gated)
    assert hg_matrix.pick_teachers(held, ["x", "y"], gated, "4v3")["maximin"]["guard"] == "x"
    assert hg_matrix.pick_teachers(held, ["y", "x"], gated, "4v3")["maximin"]["guard"] == "y"


def test_s_rule_tie_on_counts_goes_to_the_higher_worst_wilson_lower_bound_first(monkeypatch):
    """``_maximin``'s second key: equal worst counts, a higher worst Wilson lower bound wins before the order. One
    game count per matrix, so the bound follows the count; the key is shown with a matrix of unequal game counts."""
    gated = ["a", "b"]
    held = {("x", "a"): (500, N), ("x", "b"): (300, N), ("y", "a"): (900, 999), ("y", "b"): (300, 999)}
    t = hg_matrix.pick_teachers(held, ["x", "y"], gated, "4v3")
    assert t["maximin"]["guard"] == "y"                                  # 300/999 has the higher lower bound


def test_m_rule_per_cell_best_with_ties_by_candidate_order():
    gated = ["a", "b", "c"]
    held = _held({"x": [500, 300, 700], "y": [600, 300, 100], "z": [600, 200, 50]}, gated)
    t = hg_matrix.pick_teachers(held, ["x", "y", "z"], gated, "4v3")
    assert {s: c["guard"] for s, c in t["per_cell"].items()} == {"a": "y", "b": "x", "c": "x"}
    assert t["per_cell"]["a"] == {"guard": "y", "k": 600, "n": N}
    assert t["maximin"]["guard"] == "x" and t["m_is_s"] is False
    assert t["arms"] == {"s4v3": "x", "m4v3": {"a": "y", "b": "x", "c": "x"}}


def test_m_is_s_when_the_per_cell_rule_gives_the_s_teacher_everywhere():
    gated = ["a", "b"]
    t = hg_matrix.pick_teachers(_held({"x": [500, 300], "y": [400, 200]}, gated), ["x", "y"], gated, "4v3")
    assert t["m_is_s"] is True and t["arms"] == {"s4v3": "x", "m4v3": None}


def test_2v1_has_the_control_arm_only():
    gated = GATED["2v1"]
    t = hg_matrix.pick_teachers(_held(HELD["2v1"], gated), list(HELD["2v1"]), gated, "2v1")
    assert t["arms"] == {"c2v1": "guard_mirror_z"}
    assert t["maximin"] == {"guard": "guard_mirror_z", "worst_strike": "strike_low", "worst_k": 545, "n": N,
                            "worst_ci_low": pytest.approx(exploit._rate(545, N)["ci"][0])}
    assert t["worst_of"]["guard_mirror"] == {"strike": "strike_high", "k": 0, "n": N}


def test_a_size_without_arms_is_refused():
    with pytest.raises(ValueError, match="3v2"):
        hg_matrix.pick_teachers(_held({"x": [1]}, ["a"]), ["x"], ["a"], "3v2")


# ============================================================================================= the file and its checks
@pytest.mark.parametrize("size", ["2v1", "4v3"])
def test_the_committed_fixtures_are_the_generator_and_pass_every_check(size):
    """tests/ste_hg_imit_held12_matrix_<size>_synthetic.json (for track B, B-I1): synthetic, not of record, valid
    against the real gate file of its size."""
    assert FIXTURES[size].read_text() == fixture_text(size)
    doc = hg_matrix.load_matrix(FIXTURES[size], gates=loaded(size)[0], of_record=False)
    assert doc["synthetic"] is True and doc["of_record"] is False
    assert [(c["guard"], c["strike"]) for c in doc["cells"]] == hg_matrix.matrix_cells(
        [c["guard"] for c in doc["candidates"]], GATED[size])
    with pytest.raises(ValueError, match="of_record"):
        hg_matrix.load_matrix(FIXTURES[size])


def test_the_fixture_teachers_are_the_specs_expected_picks():
    t4 = json.loads(FIXTURES["4v3"].read_text())["teachers"]
    assert t4["arms"]["s4v3"] == "guard_mark_edge_z" and t4["maximin"]["worst_k"] == 122
    assert t4["arms"]["m4v3"] == {"strike_straight": "guard_field_z", "strike_flank": "guard_field_z",
                                  "strike_high": "guard_field_z", "strike_low": "guard_field_z",
                                  "strike_sacrifice": "guard_mark_edge_z", "strike_converge": "guard_field_z"}
    assert hg_matrix.teacher(json.loads(FIXTURES["4v3"].read_text()), "m4v3", "strike_sacrifice") == "guard_mark_edge_z"
    assert hg_matrix.teacher(json.loads(FIXTURES["4v3"].read_text()), "s4v3") == "guard_mark_edge_z"
    assert hg_matrix.teacher(json.loads(FIXTURES["2v1"].read_text()), "c2v1") == "guard_mirror_z"


def test_the_m_lookup_falls_back_to_s_when_m_is_s_and_refuses_unknowns():
    doc = synthetic_matrix("4v3", held={"guard_mirror_z": [1] * 6, "guard_mark_edge_z": [500] * 6,
                                        "guard_field_z": [2] * 6})
    assert doc["teachers"]["m_is_s"] is True
    with pytest.raises(ValueError, match="M is S"):
        hg_matrix.teacher(doc, "m4v3", "strike_straight")
    with pytest.raises(ValueError, match="c2v1"):
        hg_matrix.teacher(doc, "c2v1")
    fx = json.loads(FIXTURES["4v3"].read_text())
    with pytest.raises(ValueError, match="strike_late_low"):
        hg_matrix.teacher(fx, "m4v3", "strike_late_low")             # held out: never a teacher cell
    with pytest.raises(ValueError, match="strike"):
        hg_matrix.teacher(fx, "m4v3")


def _broken(size, change):
    doc = synthetic_matrix(size)
    change(doc)
    return doc


BREAKS = {
    "kind": lambda d: d.update(kind="hg_held_line"),
    "format": lambda d: d.update(format=2),
    "complete": lambda d: d.update(complete=False),
    "control": lambda d: d.update(controls={"ctl_hold1_band": {"status": "FAIL"}}),
    "noise": lambda d: d.update(position_noise="noiseless"),
    "cell": lambda d: d["cells"].pop(),
    "order": lambda d: d["cells"].reverse(),
    "games": lambda d: d["cells"][0]["held"].update(n=999),
    "held count": lambda d: d["cells"][0]["held"].update(k=N + 1),
    "teachers": lambda d: d["teachers"]["arms"].update(s4v3="guard_field_z"),
    "candidate": lambda d: d["candidates"].append({"guard": "guard_mirror", "kind": "parent", "why": "x"}),
    "size": lambda d: d.update(size="3v2"),
    "host": lambda d: d.update(machine={"host": "some-box", "gpu": "cpu"}),
}


@pytest.mark.parametrize("word", list(BREAKS))
def test_a_broken_matrix_is_refused(tmp_path, word):
    doc = _broken("4v3", BREAKS[word])
    problems = hg_matrix.matrix_problems(doc, of_record=False)
    assert problems and any(word in p for p in problems), problems
    path = write(tmp_path / "m.json", json.dumps(doc))
    with pytest.raises(ValueError):
        hg_matrix.load_matrix(path, of_record=False)


@pytest.mark.parametrize("key, value, word", [
    ("games", 8, "games"), ("hold_ticks", 6, "hold_ticks"), ("reference_sha256", "1" * 64, "reference"),
    ("start_sha256", "2" * 64, "start"), ("game", {"file": "x.toml", "sha256": "3" * 64}, "game"),
    ("gated_set", GATED["2v1"], "gated_set")])
def test_a_matrix_not_of_this_gate_file_is_refused(key, value, word):
    gates, _ = loaded("4v3")
    doc = synthetic_matrix("4v3")
    doc[key] = value
    assert any(word in p for p in hg_matrix.matrix_problems(doc, gates=gates, of_record=False))


def test_a_candidate_set_other_than_the_rules_is_refused_against_the_gate_file():
    gates, _ = loaded("2v1")
    doc = synthetic_matrix("2v1")
    doc["candidates"] = doc["candidates"][:3]
    doc["cells"] = doc["cells"][:12]
    doc["teachers"] = hg_matrix.teachers_of_doc(doc)
    assert hg_matrix.matrix_problems(doc, of_record=False) == []           # consistent in itself
    assert any("candidates" in p for p in hg_matrix.matrix_problems(doc, gates=gates, of_record=False))


def test_the_sha256_pin_is_checked(tmp_path):
    path = write(tmp_path / "m.json", fixture_text("2v1"))
    sha = exploit.sha256_file(path)
    assert hg_matrix.load_matrix(path, sha256=sha, of_record=False)["size"] == "2v1"
    with pytest.raises(ValueError, match="sha256"):
        hg_matrix.load_matrix(path, sha256="0" * 64, of_record=False)
    with pytest.raises(ValueError, match="missing"):
        hg_matrix.load_matrix(tmp_path / "none.json", of_record=False)


# ================================================================================================ the matrix job (CPU)
MATRIX_TICKS = 300


def matrix_text(size: str = "2v1", ticks: int = MATRIX_TICKS) -> str:
    """The frozen HG gate file of ``size`` cut to CPU micro games (as B12's tests cut it)."""
    return set_line(micro_text(size, held=False), "ticks_cap", str(ticks))


def run_matrix(gates_path, run_dir, *extra) -> int:
    return held_line.main(["--gates", str(gates_path), "--run-dir", str(run_dir), "--cap-h", "1", "--games",
                           str(MICRO_EVAL), "--device", "cpu", "--matrix", *extra])


@pytest.fixture(scope="module")
def matrix_done(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("b12x")
    mp = pytest.MonkeyPatch()
    scratch_shared(mp, tmp)
    g = write(tmp / "gates.toml", matrix_text())
    code = run_matrix(g, tmp / "run")
    mp.undo()
    return tmp, g, code


def test_the_cpu_micro_matrix_runs_and_writes_the_matrix_file(matrix_done):
    tmp, g, code = matrix_done
    assert code == 0
    res = json.loads((tmp / "run" / "results.json").read_text())
    gates = exploit.load_gates(g)
    assert res["kind"] == hg_matrix.MATRIX_KIND and res["format"] == hg_matrix.FORMAT and res["complete"]
    assert res["of_record"] is False and res["synthetic"] is False
    assert (res["size"], res["games"], res["hold_ticks"], res["position_noise"]) == ("2v1", MICRO_EVAL, 12, "on")
    names = [c["guard"] for c in res["candidates"]]
    assert names == Z + ["guard_mirror", "guard_mark_edge", "guard_field"]          # 6 candidates at 2v1
    assert [(c["guard"], c["strike"]) for c in res["cells"]] == hg_matrix.matrix_cells(names, GATED["2v1"])
    assert len(res["cells"]) == 24
    assert all(v["status"] == "PASS" for v in res["controls"].values()) and "ctl_hold1_band" in res["controls"]
    for c in res["cells"]:
        assert c["closed"]["n"] == c["hold1"]["n"] == c["held"]["n"] == MICRO_EVAL
        assert c["hold1"]["status"] == "PASS" and c["roles"]
    assert res["teachers"] == hg_matrix.teachers_of_doc(res)
    assert set(res["teachers"]["arms"]) == {"c2v1"}
    assert "marks_preview" not in res
    assert "host" not in res["machine"] and set(res["machine"]) == {"gpu", "torch", "python"}   # QC: privacy rule
    assert platform.node() not in (tmp / "run" / "results.json").read_text()   # committed byte for byte: no host name
    hg_matrix.load_matrix(tmp / "run" / "results.json", gates=gates, of_record=False)
    md = (tmp / "run" / "results.md").read_text()
    assert md.startswith("Simulator: ") and "held-12 matrix" in md and "Teachers" in md
    assert (tmp / "run" / "per_game.npz").is_file()


def test_the_matrix_and_the_held_line_are_different_runs_on_one_folder(matrix_done, tmp_path):
    tmp, g, _ = matrix_done
    mp = pytest.MonkeyPatch()
    scratch_shared(mp, tmp)
    try:
        assert run_matrix(g, tmp / "run") == 0                              # finished: nothing new
        assert held_line.main(["--gates", str(g), "--run-dir", str(tmp / "run"), "--cap-h", "1", "--games",
                               str(MICRO_EVAL), "--device", "cpu"]) == 2      # the held line on a matrix folder
    finally:
        mp.undo()


def test_the_held_line_without_matrix_is_unchanged(tmp_path, monkeypatch):
    """Without --matrix, B12's run: its cells, its kind, its marks preview (the held line D1 reads)."""
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", matrix_text(ticks=60))
    assert held_line.main(["--gates", str(g), "--run-dir", str(tmp_path / "run"), "--cap-h", "1", "--games",
                           str(MICRO_EVAL), "--device", "cpu"]) == 0
    res = json.loads((tmp_path / "run" / "results.json").read_text())
    assert res["kind"] == exploit.HELD_LINE_KIND and "marks_preview" in res and "teachers" not in res
    assert [(c["guard"], c["strike"]) for c in res["cells"]] == exploit.held_line_cells(exploit.load_gates(g))
    run = json.loads((tmp_path / "run" / "run.json").read_text())
    assert "mode" not in run
    assert run_matrix(g, tmp_path / "run") == 2                              # a matrix on the held line's folder


def test_a_4v3_micro_matrix_has_the_three_height_scripts_and_both_arms(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", matrix_text("4v3", ticks=40))
    assert run_matrix(g, tmp_path / "run") == 0
    res = json.loads((tmp_path / "run" / "results.json").read_text())
    assert [c["guard"] for c in res["candidates"]] == Z and len(res["cells"]) == 18
    assert set(res["teachers"]["arms"]) == {"s4v3", "m4v3"}
    assert res["teachers"] == hg_matrix.teachers_of_doc(res)


def test_a_hold_1_count_out_of_its_band_gates_exit_6_and_publishes_nothing(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    monkeypatch.setattr(exploit, "band_tol", lambda *a, **k: -1)
    g = write(tmp_path / "g.toml", matrix_text(ticks=40))
    assert run_matrix(g, tmp_path / "run") == 6
    assert not (tmp_path / "run" / "results.json").exists()


def test_the_cap_stops_exit_3_and_the_same_command_resumes(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", matrix_text(ticks=200))
    args = ["--gates", str(g), "--run-dir", str(tmp_path / "run"), "--games", str(MICRO_EVAL), "--device", "cpu",
            "--matrix"]
    assert held_line.main([*args, "--cap-h", "1e-9"]) == 3
    assert not (tmp_path / "run" / "results.json").exists()
    assert held_line.main([*args, "--cap-h", "1"]) == 0
    assert json.loads((tmp_path / "run" / "results.json").read_text())["complete"]


def test_a_matrix_file_is_never_a_held_line(matrix_done, tmp_path):
    """The kinds differ: a matrix file pinned as [hg] held_line is refused by the held line's loader."""
    from _ste_hg_tools import with_held
    tmp, _, _ = matrix_done
    path = write(tmp_path / "g.toml", with_held(micro_text("2v1", held=False), tmp / "run" / "results.json"))
    with pytest.raises(ValueError, match="kind"):
        exploit.load_held_line(exploit.load_gates(path))


def test_the_frozen_hg_files_are_untouched():
    """B12x reads the frozen gate files (spec section 5: HG-I.0 reads configs/ste_hg/route1_<size>_gates.toml)."""
    pins = {"route1_2v1_gates.toml": "169eda2ef81c1a3e9c101fc14431bf24c6cc94446798efa8ac2737bcc313b017",
            "route1_4v3_gates.toml": "b75c46539f07631c73213ffa82d092a72e3a57f422e4da5f23c00daaba7a8b00"}
    for name, sha in pins.items():
        assert exploit.sha256_file(GATES[name.split("_")[1]]) == sha
