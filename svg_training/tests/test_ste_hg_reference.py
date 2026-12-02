"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md, FROZEN for the build), build
item B6: the L2.9 reference files, one per size, and the bars and run 0 marks the code computes from them. CPU only; no
game is played.

T6 (spec section 18): the reference files (``configs/ste_hg/l29_r<size>_reference.npz``, written by
``scripts/ste_l012_reference.py --as-variant blocking`` from L2.9's run folder ``runs/2026-12-02_ste_l29_main``, RTX 5090,
not in git) carry L2.9's starts and cells; the gate files pin their sha256, start sha256 and L2.9's gate sha256; the
bars and marks the code computes (``exploit.hg_bars``, ``exploit.run0_mark``) equal section 9's filled values; the
preflight's star check passes on both gate files with the all-player g* / s* (guard_field_z at 2v1, not BEST_2V1), and
BEST_<size> is read from its own key (``[hg] best_script``).
"""
import sys
import tomllib

import pytest

from svg_training.ste import exploit

from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_exploit_l012 as driver  # noqa: E402

HG = exploit.ROOT / "configs" / "ste_hg"
GATES = {"2v1": HG / "route1_2v1_gates.toml", "4v3": HG / "route1_4v3_gates.toml"}
REFS = {"2v1": HG / "l29_r2v1_reference.npz", "4v3": HG / "l29_r4v3_reference.npz"}
L29_GATES_SHA = "5e06cce74acd107908e0ca28e3ee4bb7a54186a4d776d33e37e676045a35f254"          # spec section 9
START_SHA = {"2v1": "1767997e08ff6b7e5a44b5b0384345faf77c5b3be509f330856f7b92ec82c9e3",     # spec section 9
             "4v3": "07642c5e52325bb348542f1663a1beed03df608f3a8d151ab334a2ec43b1dc45"}
SCORING_SEED = 110000                                                                     # T114's (and L2.9's) starts
CELLS = {"2v1": 9 * 6, "4v3": 9 * 8}            # nine Guard scripts x six (one Strike drone) or eight Strike scripts


@pytest.fixture(scope="module")
def loaded():
    out = {}
    for size, path in GATES.items():
        gates = exploit.load_gates(path)
        out[size] = (gates, exploit.load_reference(exploit.ROOT / gates.reference["file"]))
    return out


def test_t6_the_reference_files_are_l29s_and_pinned(loaded):
    for size, (gates, ref) in loaded.items():
        assert exploit.ROOT / gates.reference["file"] == REFS[size]
        assert exploit.sha256_file(REFS[size]) == gates.reference["sha256"]
        assert ref.start_sha256 == gates.reference["start_sha256"] == START_SHA[size]
        assert ref.meta["start_sha256"] == START_SHA[size]
        assert ref.meta["t44_gates_sha256"] == gates.reference["t44_gates_sha256"] == L29_GATES_SHA
        assert ref.meta["t44_run"] == gates.reference["t44_run"] == "2026-12-02_ste_l29_main"
        assert ref.meta["seed"] == SCORING_SEED and ref.games == 1000
        assert ref.meta["variants"] == ["blocking"] and ref.meta["groups"] == [f"r{size}"]
        assert len(ref.cells) == CELLS[size]
        assert {exploit.ref_variant(gates, v) for v in gates.variants} == {"blocking"}


def _cell(d: dict) -> tuple:
    return d["strike"], d["k"]


def test_t6_the_2v1_bars_equal_section_9(loaded):
    gates, ref = loaded["2v1"]
    bars = exploit.hg_bars(gates, ref)
    assert bars["best"] == exploit.hg_best(gates) == "guard_mirror_z"
    assert bars["best_cells"] == {"strike_straight": 1000, "strike_flank": 1000, "strike_high": 926, "strike_low": 830}
    assert _cell(bars["bar"]) == ("strike_low", 830) and bars["bar"]["n"] == 1000
    assert [round(x, 3) for x in bars["bar"]["ci"]] == [0.805, 0.852]
    assert _cell(bars["bar_held"]) == ("strike_late_low", 600)
    assert [round(x, 3) for x in bars["bar_held"]["ci"]] == [0.569, 0.630]
    assert bars["held_cells"] == {"strike_late_low": 600, "strike_late_high": 777}
    assert bars["bar_all"]["guard"] == "guard_field_z" and _cell(bars["bar_all"]) == ("strike_late_low", 603)
    assert [round(x, 3) for x in bars["bar_all"]["ci"]] == [0.572, 0.633]
    assert {s: (a["guard"], a["k"]) for s, a in bars["per_attacker"].items()} == {
        s: ("guard_mirror_z", k) for s, k in bars["best_cells"].items()}
    assert bars["per_attacker_min"] == 830


def test_t6_the_4v3_bars_equal_section_9(loaded):
    gates, ref = loaded["4v3"]
    bars = exploit.hg_bars(gates, ref)
    assert bars["best"] == exploit.hg_best(gates) == "guard_mark_edge_z"
    assert list(bars["best_cells"].values()) == [128, 516, 288, 280, 510, 885]
    assert list(bars["best_cells"]) == ["strike_straight", "strike_flank", "strike_high", "strike_low",
                                        "strike_sacrifice", "strike_converge"]
    assert _cell(bars["bar"]) == ("strike_straight", 128)
    assert [round(x, 3) for x in bars["bar"]["ci"]] == [0.109, 0.150]
    assert _cell(bars["bar_held"]) == ("strike_late_low", 273) and bars["held_cells"]["strike_late_high"] == 290
    assert [round(x, 3) for x in bars["bar_held"]["ci"]] == [0.246, 0.301]
    assert bars["bar_all"]["guard"] == "guard_mark_edge_z" and _cell(bars["bar_all"]) == ("strike_straight", 128)
    assert (bars["per_attacker"]["strike_straight"]["guard"], bars["per_attacker"]["strike_straight"]["k"]) == \
        ("guard_field_z", 394)
    assert (bars["per_attacker"]["strike_sacrifice"]["guard"], bars["per_attacker"]["strike_sacrifice"]["k"]) == \
        ("guard_mark_edge_z", 510)
    assert bars["per_attacker_min"] == 394


@pytest.mark.parametrize("size, arm, script, mark_script, k, threshold", [
    ("2v1", "R0a", "strike_high", "guard_mirror_z", 926, 0.876),
    ("4v3", "R0b", "strike_straight", "guard_field_z", 394, 0.344),
    ("4v3", "R0c", "strike_sacrifice", "guard_mark_edge_z", 510, 0.460)])
def test_t6_the_run0_marks_equal_section_8(loaded, size, arm, script, mark_script, k, threshold):
    gates, ref = loaded[size]
    assert exploit.run0_side(gates) == exploit.RUN0_GUARD
    a = exploit.run0_arm(gates, arm)
    assert a["script"] == script and a["mark_script"] == mark_script
    mark = exploit.run0_mark(ref, gates, arm)
    assert mark["cell"] == (mark_script, script) and (mark["k"], mark["n"]) == (k, 1000)
    assert round(k / 1000 - float(gates.run0["margin"]), 3) == threshold


def test_t6_the_arms_of_each_size(loaded):
    assert sorted(exploit.run0_arms(loaded["2v1"][0])) == ["R0a"]
    assert sorted(exploit.run0_arms(loaded["4v3"][0])) == ["R0b", "R0c"]


def test_t6_the_star_check_passes_with_the_all_player_pair_and_best_is_its_own_key(loaded):
    """Spec B6: g* / s* are the reference's maximin over EVERY [players] script (the late ones included), not
    BEST_<size> (the maximin over the gated set, ``[hg] best_script``)."""
    for size, (gates, _) in loaded.items():
        assert driver.reference_problem(gates) is None, size
        for v in gates.variants.values():
            assert "train_opponent" not in v                     # the star check runs on both sides
    g2 = loaded["2v1"][0]
    assert {(v["g_star"], v["s_star"]) for v in g2.variants.values()} == {("guard_field_z", "strike_late_low")}
    assert exploit.hg_best(g2) == "guard_mirror_z"
    g4 = loaded["4v3"][0]
    assert {(v["g_star"], v["s_star"]) for v in g4.variants.values()} == {("guard_mark_edge_z", "strike_straight")}


def _edited(tmp_path, size: str, old: str, new: str):
    text = GATES[size].read_text()
    assert text.count(old) == 1, old
    path = tmp_path / f"{size}.toml"
    path.write_text(text.replace(old, new))
    return exploit.load_gates(path)


def test_t6_a_wrong_best_or_mark_script_is_refused_by_the_reference_check(tmp_path):
    gates = _edited(tmp_path, "2v1", 'best_script = "guard_mirror_z"', 'best_script = "guard_field_z"')
    reason = driver.reference_problem(gates)
    assert reason is not None and "best_script" in reason and "guard_mirror_z" in reason, reason
    gates = _edited(tmp_path, "4v3", 'mark_script = "guard_field_z"', 'mark_script = "guard_mark_edge_z"')
    reason = driver.reference_problem(gates)
    assert reason is not None and "R0b" in reason and "guard_field_z" in reason, reason


def test_t6_a_g_star_set_to_best_is_refused(tmp_path):
    """BEST_2V1 (guard_mirror_z) is not the all-player g* (guard_field_z): naming it as g* fails the star check."""
    text = GATES["2v1"].read_text().replace('g_star = "guard_field_z"', 'g_star = "guard_mirror_z"')
    path = tmp_path / "g.toml"
    path.write_text(text)
    reason = driver.reference_problem(exploit.load_gates(path))
    assert reason is not None and "g*, s*" in reason, reason


def test_t6_the_hg_table_is_checked_at_load(tmp_path):
    with pytest.raises(ValueError, match="gated_set"):
        _edited(tmp_path, "2v1", 'gated_set = ["strike_straight", "strike_flank", "strike_high", "strike_low"]',
                'gated_set = ["strike_straight", "strike_flank", "strike_high", "strike_late_low"]')
    with pytest.raises(ValueError, match="no_drop_margin"):
        _edited(tmp_path, "2v1", "no_drop_margin = 0.03", "")
    with pytest.raises(ValueError, match="no_drop_margin"):
        _edited(tmp_path, "4v3", 'role = "train"', 'role = "train"\nno_drop_margin = 0.03')
    with pytest.raises(ValueError, match="best_script"):
        _edited(tmp_path, "4v3", 'best_script = "guard_mark_edge_z"', 'best_script = "strike_straight"')


def test_t6_the_gate_files_carry_the_section_10_values():
    d2, d4 = (tomllib.loads(GATES[s].read_text())["hg"] for s in ("2v1", "4v3"))
    assert d2["role"] == "control" and d2["no_drop_margin"] == 0.03 and d2["defended_ci_low_min"] == 0.5
    assert d4["role"] == "train" and "no_drop_margin" not in d4 and d4["defended_ci_low_min"] == 0.5
    assert d2["pass_seeds"] == d4["pass_seeds"] == 2
