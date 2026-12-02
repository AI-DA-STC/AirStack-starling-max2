"""HG-I B-V (I part): the gate I verdict (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 3, 5, 6 and 7 row 6),
on synthetic gate I results through every branch: the band TOL, the cell rule, C's no-drop line, the controls, the
per-seed words (PASS; FAIL at s = 0 leading to the one fix round; FAIL final at the second read; "copy failed" at
s >= 1 and at 9), and the I-oracle, I-zero and K1-h known answers. CPU only, no game."""
from __future__ import annotations

import pytest

from svg_training.ste import hg_imit_verdict as v

N = 1000


def test_tol_matches_the_spec_table():
    """TOL = max(50, ceil(3 sqrt(2) sqrt(1000 p (1 - p)))) at p = the teacher's share: spec section 3's scale lines
    (2v1 50, 50, 65, 67; 4v3 S 50, 68, 59, 56, 65, 50) and the floor at p = 0 and 1."""
    assert [v.tol_games(k, N) for k in (1000, 1000, 637, 545)] == [50, 50, 65, 67]
    assert [v.tol_games(k, N) for k in (122, 514, 251, 215, 374, 883)] == [50, 68, 59, 56, 65, 50]
    assert v.tol_games(0, N) == v.tol_games(N, N) == 50
    assert v.tol_games(122, N) == 50                      # 44 by the formula, the floor binds


def test_cell_rule_boundary():
    """A count at teacher - TOL passes, at teacher - TOL - 1 fails; a copy above its teacher passes (one-sided)."""
    tol = v.tol_games(545, N)
    assert v.cell_rule(545 - tol, 545, N)["pass"] is True
    assert v.cell_rule(545 - tol - 1, 545, N)["pass"] is False
    assert v.cell_rule(900, 545, N)["pass"] is True
    c = v.cell_rule(500, 545, N)
    assert c["tol"] == tol and c["margin"] == 500 - 545 + tol and c["line"] == 545 - tol


def _counts(strikes, ks):
    return dict(zip(strikes, ks))


S2 = ["strike_straight", "strike_flank", "strike_high", "strike_low"]
S4 = ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]


def test_gate_i_pass_and_fail_by_cell():
    teacher = _counts(S4, [122, 514, 251, 215, 374, 883])
    ok = v.gate_i(teacher, teacher, N, controls={"k": {"status": v.PASS}})
    assert ok["status"] == v.PASS and ok["worst"] == {"strike": "strike_straight", "k": 122}
    copy = dict(teacher, strike_flank=514 - 69)           # TOL 68: one game beyond the band
    bad = v.gate_i(copy, teacher, N, controls={"k": {"status": v.PASS}})
    assert bad["status"] == v.FAIL and [c["strike"] for c in bad["cells"] if not c["pass"]] == ["strike_flank"]


def test_a_failed_control_fails_the_gate():
    teacher = _counts(S2, [1000, 1000, 637, 545])
    res = v.gate_i(teacher, teacher, N, controls={"k1r": {"status": v.FAIL}, "k6": {"status": v.PASS}})
    assert res["status"] == v.FAIL and any("k1r" in r for r in res["reasons"])


def test_c_no_drop_line_at_514_and_515():
    """C only: the copy's worst gated cell >= the no-drop line's min_holds (515 = exploit.hg_no_drop_line's)."""
    teacher = _counts(S2, [1000, 1000, 637, 545])
    at = v.gate_i(_counts(S2, [1000, 1000, 637, 515]), teacher, N, controls={}, no_drop_min_holds=515)
    below = v.gate_i(_counts(S2, [1000, 1000, 637, 514]), teacher, N, controls={}, no_drop_min_holds=515)
    assert at["status"] == v.PASS and at["no_drop"]["pass"] is True
    assert below["status"] == v.FAIL and below["no_drop"]["pass"] is False
    assert all(c["pass"] for c in below["cells"])         # 514 is inside the cell band (545 - 67 = 478): the line fails it


def test_gate_i_refuses_mismatched_cells():
    with pytest.raises(ValueError):
        v.gate_i({"strike_high": 1}, {"strike_low": 1}, N, controls={})


@pytest.mark.parametrize("arm", ["C", "S", "M"])
def test_seed_words(arm):
    p = v.seed_outcome(arm, 0, v.FIRST_READ, v.PASS)
    assert p["word"] == v.PASS and not p["arm_stops"] and not p["fix_round"]
    f0 = v.seed_outcome(arm, 0, v.FIRST_READ, v.FAIL)
    assert f0["word"] == v.FAIL and f0["fix_round"] is True and f0["second_read_seed"] == v.SECOND_READ_SEED
    assert not f0["arm_stops"]
    final = v.seed_outcome(arm, 0, v.SECOND_READ, v.FAIL)
    assert final["word"] == v.FAIL_FINAL and final["arm_stops"] and not final["fix_round"]
    assert final["every_arm_stops"] is (arm == "C")
    for s in (1, 2, 3):
        cf = v.seed_outcome(arm, s, v.FIRST_READ, v.FAIL)
        assert cf["word"] == v.COPY_FAILED and cf["counts_as_failing_seed"] and not cf["fix_round"]
        assert not cf["f_job"] and not cf["arm_stops"]
    if arm == "C":
        with pytest.raises(ValueError):                   # C has no follow-up seed (spec section 5)
            v.seed_outcome(arm, 9, v.FIRST_READ, v.FAIL)
    else:
        fu = v.seed_outcome(arm, 9, v.FIRST_READ, v.FAIL)
        assert fu["word"] == v.COPY_FAILED_FOLLOW_UP and fu["arm_stops"] and not fu["fix_round"]


def test_second_read_only_at_seed_0():
    for s in (1, 9):
        with pytest.raises(ValueError):
            v.seed_outcome("S", s, v.SECOND_READ, v.FAIL)
    with pytest.raises(ValueError):
        v.seed_outcome("S", 4, v.FIRST_READ, v.FAIL)


def test_oracle_and_zero_known_answers():
    teacher = _counts(S2, [1000, 1000, 637, 545])
    assert v.oracle_control(teacher, teacher, N)["status"] == v.PASS
    worse = dict(teacher, strike_high=637 - 66)
    assert v.oracle_control(worse, teacher, N)["status"] == v.FAIL
    zero = _counts(S2, [0, 0, 0, 0])
    z = v.zero_control(zero, teacher, N, size="2v1")
    assert z["status"] == v.PASS                          # FAIL overall, and v strike_high (637 - 65 = 572 > 0)
    # a "zero" copy that the read lets through is a broken read: the control fails
    assert v.zero_control(teacher, teacher, N, size="2v1")["status"] == v.FAIL
    # at 4v3 only the overall FAIL is the known answer (other cells INFO)
    t4 = _counts(S4, [122, 514, 251, 215, 374, 883])
    z4 = dict(t4, strike_converge=0)
    assert v.zero_control(z4, t4, N, size="4v3")["status"] == v.PASS


def test_k1h_band_on_synthetic_counts():
    """K1-h: the teacher held 12 in this batch within B11's band (3.5 SD, floor 10) of the committed held-12 counts."""
    committed = _counts(S2, [1000, 1000, 637, 545])
    ok = v.k1h_control(committed, committed, N, N, sd=3.5, floor_games=10)
    assert ok["status"] == v.PASS
    band = v.band_games(637, N, 3.5, 10)                   # 3.5 sqrt(2) sqrt(1000 .637 .363) = 75.3 -> 76
    assert band == 76
    edge = v.k1h_control(dict(committed, strike_high=637 - band), committed, N, N, sd=3.5, floor_games=10)
    out = v.k1h_control(dict(committed, strike_high=637 - band - 1), committed, N, N, sd=3.5, floor_games=10)
    assert edge["status"] == v.PASS and out["status"] == v.FAIL
    # a micro batch (n games) reads the committed share scaled to n games
    micro = v.k1h_control(_counts(S2, [4, 4, 3, 2]), committed, 4, N, sd=3.5, floor_games=10)
    assert micro["status"] == v.PASS


def test_hidden_and_epoch_margins_are_per_cell_worst():
    teacher = _counts(S2, [1000, 1000, 637, 545])
    copy = _counts(S2, [990, 1000, 600, 540])
    g = v.gate_i(copy, teacher, N, controls={})
    assert g["worst_margin"] == min(c["margin"] for c in g["cells"])
