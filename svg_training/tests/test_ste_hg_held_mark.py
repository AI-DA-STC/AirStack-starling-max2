"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md), section 21 D1 (the lead's
amendment before the FILL, 2 Dec 2026): the run 0 marks and the C-2v1 no-drop line take the decision rate into
account. Each run 0 arm's mark = min(closed-loop mark, HELD12 share of the same mark script in the same cell - the arm's
margin); the C-2v1 no-drop line = min(BAR_2V1 - M_MARGIN, HELD12 share of BEST_2V1 in its worst gated cell - M_MARGIN).
HELD12 is B12's run of record (``scripts/ste_hg_held_line.py``), committed and pinned by sha256 in ``[hg] held_line``;
computed by code, never typed. A FILL_ mark refuses run 0 and the runs until filled (the pilot still runs); the real
files are filled (2 Dec 2026), so the refusals run on copies with the mark put back (``_ste_hg_tools.unfilled_text``).
CPU only."""
import json
import sys

import pytest

from svg_training.ste import exploit

from _ste_hg_tools import (GATES, MICRO_EVAL, held_doc, held_file, micro_text, pilot_json, scratch_shared, set_line,
                           unfilled_text, with_held, write)
from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_exploit_l012 as driver  # noqa: E402

N = 1000                                   # the run of record's games (B12 and L2.9's cells)


@pytest.fixture(scope="module")
def loaded():
    out = {}
    for size, path in GATES.items():
        gates = exploit.load_gates(path)
        out[size] = (gates, exploit.load_reference(exploit.ROOT / gates.reference["file"]))
    return out


# ================================================================================================ the gate key
def test_d1_both_gate_files_name_their_held_line_and_pin_its_sha(loaded):
    """The FILL (section 21 D1, 2 Dec 2026): each file pins its committed held line (B12's run of record) by its sha256;
    the loader accepts it, and the marks and the no-drop line follow from it by code: R0a 587, R0b 344 (the closed loop
    is the lower), R0c 324 of 1,000, the C-2v1 no-drop line 0.515."""
    assert exploit.HELD_FILLS == ("[hg] held_line.sha256",)
    marks = {}
    for size, (gates, ref) in loaded.items():
        line = gates.hg["held_line"]
        assert line["file"] == f"configs/ste_hg/held12_{size}.json"
        assert line["sha256"] == exploit.sha256_file(exploit.ROOT / line["file"])
        assert "[hg] held_line.sha256" not in exploit.unfilled(gates)
        doc = exploit.load_held_line(gates)
        assert doc["kind"] == exploit.HELD_LINE_KIND and doc["size"] == size and doc["games"] == N
        assert doc["machine"]["host"] == "rtx5090-workstation"           # the privacy rule: no user name committed
        for arm in gates.run0["arms"]:
            mark = exploit.run0_mark(ref, gates, arm, held=doc)
            rd = exploit.guard_read((0, N), (mark["k"], mark["n"]), (0, N), gates.run0["margin"],
                                    closed=(mark["closed"]["k"], mark["closed"]["n"]), source=mark["source"])
            marks[arm] = (rd["min_holds"], mark["n"], mark["source"])
    assert marks == {"R0a": (587, N, exploit.MARK_HELD12), "R0b": (344, N, exploit.MARK_CLOSED),
                     "R0c": (324, N, exploit.MARK_HELD12)}
    gates, ref = loaded["2v1"]
    line = exploit.hg_no_drop_line(gates, ref, exploit.load_held_line(gates))
    assert line["line"] == pytest.approx(0.515) and line["min_holds"] == 515 and line["source"] == exploit.MARK_HELD12


def test_d1_the_cells_the_held_line_needs(loaded):
    """BEST_<size> against each gated script, then each run 0 arm's mark script in its cell (once)."""
    g2, g4 = loaded["2v1"][0], loaded["4v3"][0]
    assert exploit.held_line_cells(g2) == [("guard_mirror_z", s) for s in
                                           ("strike_straight", "strike_flank", "strike_high", "strike_low")]
    assert exploit.held_line_cells(g4) == [("guard_mark_edge_z", s) for s in
                                           ("strike_straight", "strike_flank", "strike_high", "strike_low",
                                            "strike_sacrifice", "strike_converge")] + [("guard_field_z",
                                                                                         "strike_straight")]


@pytest.mark.parametrize("bad", [{"file": "x.json"}, {"file": "x.json", "sha256": "abc"},
                                 {"file": 3, "sha256": "FILL_X"}, {"file": "x.json", "sha256": "0" * 64, "more": 1}])
def test_d1_the_key_is_checked_at_load(tmp_path, bad):
    inner = ", ".join(f'{k} = {json.dumps(v)}' for k, v in bad.items())
    text = set_line(GATES["2v1"].read_text(), "held_line", f"{{ {inner} }}")
    with pytest.raises(ValueError, match="held_line"):
        exploit.load_gates(write(tmp_path / "g.toml", text))


def test_d1_the_key_is_required_in_hg(tmp_path):
    text = set_line(GATES["4v3"].read_text(), "held_line", "")
    with pytest.raises(ValueError, match="held_line"):
        exploit.load_gates(write(tmp_path / "g.toml", text.replace("\nheld_line = \n", "\n")))


# ================================================================================================ the file and its pin
def _gates_with(tmp_path, size="2v1", sha=None, top=None):
    f = held_file(tmp_path, size, games=N, top=top)
    text = GATES[size].read_text()
    return exploit.load_gates(write(tmp_path / "g.toml", with_held(text, f, sha))), f


def test_d1_a_filled_and_matching_held_line_loads(tmp_path):
    gates, f = _gates_with(tmp_path)
    doc = exploit.load_held_line(gates)
    assert doc["kind"] == exploit.HELD_LINE_KIND and exploit.held_share(doc, "guard_mirror_z", "strike_high") == (N, N)
    assert "[hg] held_line.sha256" not in exploit.unfilled(gates)


def test_d1_an_unfilled_held_line_is_refused_by_the_loader(tmp_path):
    """The real file with its held line's FILL mark put back (the pre-FILL state, in tmp_path)."""
    for size in GATES:
        gates = exploit.load_gates(write(tmp_path / f"{size}.toml", unfilled_text(size, pilot=False)))
        assert exploit.unfilled(gates) == list(exploit.HELD_FILLS)
        with pytest.raises(ValueError, match="not filled"):
            exploit.load_held_line(gates)


def test_d1_a_sha_mismatch_and_a_missing_file_are_refused(tmp_path):
    gates, f = _gates_with(tmp_path, sha="0" * 64)
    with pytest.raises(ValueError, match="sha256"):
        exploit.load_held_line(gates)
    gates, f = _gates_with(tmp_path)
    f.write_text(f.read_text().replace('"games": 1000', '"games": 1000 '))          # one byte more: another sha
    with pytest.raises(ValueError, match="sha256"):
        exploit.load_held_line(gates)
    f.unlink()
    with pytest.raises(ValueError, match="missing"):
        exploit.load_held_line(gates)


@pytest.mark.parametrize("top, word", [
    ({"games": 999}, "games"), ({"hold_ticks": 1}, "hold_ticks"), ({"position_noise": "noiseless"}, "noise"),
    ({"reference_sha256": "1" * 64}, "reference"), ({"start_sha256": "2" * 64}, "start"),
    ({"game": {"file": "configs/ste_l2/ratio_1p15_tag_off.toml", "sha256": "3" * 64}}, "game"),
    ({"size": "4v3"}, "size"), ({"complete": False}, "complete"), ({"kind": "results"}, "kind"),
    ({"controls": {"ctl_hold1_band": {"status": "FAIL"}}}, "control"),
    ({"cells": []}, "cell")])
def test_d1_a_held_line_that_is_not_b12s_run_of_record_for_this_file_is_refused(tmp_path, top, word):
    gates, _ = _gates_with(tmp_path, top=top)
    with pytest.raises(ValueError, match=word):
        exploit.load_held_line(gates)


def _cells_with(size, change):
    """The synthetic held line's cells with ``change`` applied to the first cell's ``held`` (a broken count)."""
    cells = held_doc(size, N)["cells"]
    cells[0] = {**cells[0], "held": {**cells[0]["held"], **change}}
    return cells


@pytest.mark.parametrize("change", [{"n": 999}, {"n": 8}, {"k": N + 1}, {"k": -1}])
def test_d1_a_held_cell_off_the_files_games_is_refused(tmp_path, change):
    """QC round (B12 finding 3): every cell's held count is of the file's games (n = games, 0 <= k <= n)."""
    gates, _ = _gates_with(tmp_path, top={"cells": _cells_with("2v1", change)})
    with pytest.raises(ValueError, match="games"):
        exploit.load_held_line(gates)


# ================================================================================================ the min rule
def _held(size, games=N, **cells):
    return held_doc(size, games, {tuple(k.split("__")): v for k, v in cells.items()})


@pytest.mark.parametrize("held_k, used, at, below", [
    (900, (900, N), 850, 849),            # held below the closed loop (926): the held mark is used
    (950, (926, N), 876, 875),            # held above: the closed-loop mark stays
    (926, (926, N), 876, 875)])           # equal: the closed loop (the same number either way)
def test_d1_r0a_mark_is_the_lower_of_closed_loop_and_held(loaded, held_k, used, at, below):
    gates, ref = loaded["2v1"]
    doc = _held("2v1", guard_mirror_z__strike_high=held_k)
    mark = exploit.run0_mark(ref, gates, "R0a", held=doc)
    assert mark["cell"] == ("guard_mirror_z", "strike_high") and (mark["k"], mark["n"]) == used
    assert (mark["closed"]["k"], mark["held12"]["k"]) == (926, held_k)
    assert mark["source"] == (exploit.MARK_HELD12 if held_k < 926 else exploit.MARK_CLOSED)
    rd = exploit.guard_read((at, N), (mark["k"], mark["n"]), (0, N), 0.05, closed=(926, N), source=mark["source"])
    assert rd["pass"] and rd["min_holds"] == at and rd["mark_source"] == mark["source"]
    assert rd["closed_loop_mark"]["min_holds"] == 876 and rd["closed_loop_mark"]["k"] == 926      # INFO
    assert not exploit.guard_read((below, N), (mark["k"], mark["n"]), (0, N), 0.05, closed=(926, N))["pass"]


def test_d1_the_closed_loop_mark_alone_without_a_held_line(loaded):
    gates, ref = loaded["2v1"]
    mark = exploit.run0_mark(ref, gates, "R0a")
    assert (mark["cell"], mark["k"], mark["n"]) == (("guard_mirror_z", "strike_high"), 926, N)
    rd = exploit.guard_read((876, N), (926, N), (0, N), 0.05)
    assert rd["mark_source"] == exploit.MARK_CLOSED and rd["closed_loop_mark"] is None and rd["pass"]


def test_d1_the_4v3_marks_both_ways_exact_in_games(loaded):
    """R0b held below its closed loop (guard_field_z v strike_straight 394), R0c above (guard_mark_edge_z v
    strike_sacrifice 510); 0.344 - 0.05 is 0.29399999999999998 in floats: the compare is in games."""
    gates, ref = loaded["4v3"]
    doc = _held("4v3", guard_field_z__strike_straight=344, guard_mark_edge_z__strike_sacrifice=700)
    b = exploit.run0_mark(ref, gates, "R0b", held=doc)
    c = exploit.run0_mark(ref, gates, "R0c", held=doc)
    assert (b["k"], b["source"], c["k"], c["source"]) == (344, exploit.MARK_HELD12, 510, exploit.MARK_CLOSED)
    assert exploit.guard_read((294, N), (344, N), (0, N), 0.05, closed=(394, N))["pass"]
    assert not exploit.guard_read((293, N), (344, N), (0, N), 0.05, closed=(394, N))["pass"]
    assert exploit.guard_read((460, N), (510, N), (0, N), 0.05, closed=(510, N))["min_holds"] == 460


def test_d1_a_held_line_without_the_arms_cell_is_refused(loaded):
    gates, ref = loaded["4v3"]
    doc = held_doc("4v3", N)
    doc["cells"] = [c for c in doc["cells"] if c["guard"] != "guard_field_z"]
    with pytest.raises(ValueError, match="guard_field_z"):
        exploit.run0_mark(ref, gates, "R0b", held=doc)


# ================================================================================================ the no-drop line
@pytest.mark.parametrize("cells, line, source, cell", [
    ({}, 800, exploit.MARK_CLOSED, "strike_straight"),         # every held cell 1,000: a tie, the earlier gated cell
    ({"guard_mirror_z__strike_low": 812}, 782, exploit.MARK_HELD12, "strike_low"),
    ({"guard_mirror_z__strike_high": 790, "guard_mirror_z__strike_low": 900}, 760, exploit.MARK_HELD12, "strike_high"),
    ({"guard_mirror_z__strike_low": 830}, 800, exploit.MARK_CLOSED, "strike_low"),
    ({"guard_mirror_z__strike_low": 845}, 800, exploit.MARK_CLOSED, "strike_low")])
def test_d1_the_c2v1_no_drop_line_is_the_lower_of_the_two(loaded, cells, line, source, cell):
    """BAR_2V1 - M_MARGIN = 830 - 30 = 800 of 1,000; the held line's is BEST_2V1's worst held-12 gated cell - 30."""
    gates, ref = loaded["2v1"]
    out = exploit.hg_no_drop_line(gates, ref, _held("2v1", **cells))
    assert out["min_holds"] == line and out["source"] == source and out["n"] == N
    assert out["closed_loop"]["min_holds"] == 800 and out["closed_loop"]["cell"] == ["guard_mirror_z", "strike_low"]
    assert out["held12"]["cell"] == ["guard_mirror_z", cell]
    assert exploit.hg_no_drop_line(gates, ref)["min_holds"] == 800                   # no held line: the closed loop
    assert exploit.hg_no_drop_line(loaded["4v3"][0], loaded["4v3"][1]) is None       # the training size has none


# ================================================================================================ the driver
def _args(path, tmp, *mode):
    return driver.parse(["--gates", str(path), "--run-dir", str(tmp / "r"), "--cap-h", "1", *mode])


def test_d1_an_unfilled_held_line_refuses_run0_and_runs_but_not_the_pilot(tmp_path):
    path = write(tmp_path / "g.toml", micro_text("2v1", held=False))          # the held line's FILL mark put back
    gates = exploit.load_gates(path)
    assert exploit.unfilled(gates) == list(exploit.HELD_FILLS)
    for mode in (("--run0", "--arm", "R0a", "--pilot-json", str(pilot_json(tmp_path))),
                 ("--variant", "blocking_s1", "--side", "guard", "--pilot-json", str(pilot_json(tmp_path)))):
        reason = driver.preflight(_args(path, tmp_path, *mode), gates)
        assert reason is not None and "not filled" in reason and "held_line" in reason, (mode, reason)
    assert driver.preflight(_args(path, tmp_path, "--pilot"), gates) is None


def test_d1_a_held_line_off_its_pin_refuses_every_mode(tmp_path):
    f = held_file(tmp_path, "2v1")
    path = write(tmp_path / "g.toml", with_held(micro_text("2v1", held=False), f, "0" * 64))
    gates = exploit.load_gates(path)
    for mode in (("--run0", "--arm", "R0a", "--pilot-json", str(pilot_json(tmp_path))), ("--pilot",)):
        reason = driver.preflight(_args(path, tmp_path, *mode), gates)
        assert reason is not None and "held_line" in reason and "sha256" in reason, (mode, reason)
    path = write(tmp_path / "h.toml", micro_text("2v1"))
    assert driver.preflight(_args(path, tmp_path, "--run0", "--arm", "R0a", "--pilot-json",
                                  str(pilot_json(tmp_path))), exploit.load_gates(path)) is None


def test_d1_the_guard_run0_reads_against_the_mark_used_with_the_closed_loop_as_info(tmp_path, monkeypatch):
    """A micro run 0 whose held line holds 4 of 8 v strike_high (below 926 of 1,000): the mark used is 4/8 - 0.05."""
    scratch_shared(monkeypatch, tmp_path)
    f = held_file(tmp_path, "2v1", held={("guard_mirror_z", "strike_high"): 4})
    g = write(tmp_path / "g.toml", with_held(micro_text("2v1", updates=1, reads="[1]", half_read=1, held=False), f))
    assert driver.main(["--run0", "--arm", "R0a", "--gates", str(g), "--run-dir", str(tmp_path / "r"), "--cap-h", "1",
                        "--no-videos", "--pilot-json", str(pilot_json(tmp_path))]) == 0
    out = json.loads((tmp_path / "r" / driver.RUN0_FILE).read_text())
    assert out["mark_source"] == exploit.MARK_HELD12 and (out["script"]["k"], out["script"]["n"]) == (4, MICRO_EVAL)
    assert out["closed_loop_mark"]["k"] == 926 and out["held12_mark"]["k"] == 4
    assert out["threshold"] == pytest.approx(0.45)
    rd = out["reads"][0]
    assert rd["mark_source"] == exploit.MARK_HELD12 and rd["closed_loop_mark"]["k"] == 926
    assert rd["min_holds"] == 4                    # ceil((4/8 - 0.05) x 8) = ceil(3.6)
    assert out["held_line"]["sha256"] == exploit.sha256_file(f)
