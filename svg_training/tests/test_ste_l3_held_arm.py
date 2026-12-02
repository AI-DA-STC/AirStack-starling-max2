"""STE phase L3, slice 2, test 10 (design note ste_learning/drafts/L3_SLICE2_DESIGN.md §4): the scoring-only
held-command arm, scripts/ste_l3_held_arm.py. Every script of both teams with its command frozen for 12 ticks
(``HeldPlayer``'s command path) against every script of the other team, on T44's starts, beside the same script closed
loop (the reference cell). The control: the same play at hold 1 equals the reference game for game. CPU, 4 games."""
import json
import sys

import pytest

from svg_training.ste import exploit, skills

from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_l3_held_arm as arm  # noqa: E402

GAMES = 4


@pytest.fixture(scope="module")
def done(tmp_path_factory):
    out = tmp_path_factory.mktemp("held") / "arm"
    assert arm.main(["--variant", "base", "--games", str(GAMES), "--out", str(out)]) == 0
    return out


def test_every_script_of_both_teams_is_held_against_every_script_of_the_other(done):
    gates = exploit.load_gates()
    res = json.loads((done / "results.json").read_text())
    assert res["hold_ticks"] == 12 and res["games"] == GAMES and res["complete"]
    assert res["controls"]["hold1_replay"]["status"] == "PASS"
    want = {(side, s, o) for side in ("strike", "guard") for s in skills.team_skills(gates.players, side)
            for o in skills.team_skills(gates.players, "guard" if side == "strike" else "strike")}
    got = {(c["side"], c["script"], c["opponent"]) for c in res["cells"]}
    assert got == want and len(want) == 60
    for c in res["cells"]:
        assert c["held"]["n"] == c["closed"]["n"] == GAMES
        assert c["held_only"] + c["both"] + c["closed_only"] + c["neither"] == GAMES
    assert any(c["differ"] > 0 for c in res["cells"]), "holding the command changed no game: the arm has no power"
    assert (done / "results.md").read_text().startswith("Simulator: training simulator, tier 1")


def test_the_closed_loop_column_is_the_reference_cell(done):
    gates = exploit.load_gates()
    ref = exploit.load_reference(exploit.ROOT / gates.reference["file"])
    for c in json.loads((done / "results.json").read_text())["cells"]:
        cell = (c["opponent"], c["script"]) if c["side"] == "strike" else (c["script"], c["opponent"])
        won = exploit.STRIKE_WIN if c["side"] == "strike" else exploit.GUARD_WIN
        assert c["closed"]["k"] == int((ref.cell("base", *cell)["outcome"][:GAMES] == won).sum()), c


def test_a_finished_folder_and_bad_arguments_are_refused(done, tmp_path):
    assert arm.main(["--variant", "base", "--games", str(GAMES), "--out", str(done)]) == 2
    assert arm.main(["--variant", "nope", "--games", "4", "--out", str(tmp_path / "a")]) == 2
    assert arm.main(["--variant", "base", "--games", "0", "--out", str(tmp_path / "b")]) == 2
    assert arm.main(["--variant", "base", "--games", "100000", "--out", str(tmp_path / "c")]) == 2


def test_a_failed_hold_1_control_publishes_nothing_exit_6(tmp_path, monkeypatch):
    monkeypatch.setattr(exploit, "agreement", lambda a, b: {"differ": 1, "games": len(a["outcome"])})
    out = tmp_path / "arm"
    assert arm.main(["--variant", "base", "--games", "2", "--out", str(out)]) == 6
    assert not (out / "results.json").exists()
    assert json.loads((out / "controls.json").read_text())["hold1_replay"]["status"] == "FAIL"


def test_the_arm_checks_its_inputs_against_the_gate_file_pins(tmp_path, capsys):
    """QC S2: the same input checks as the L0.12 preflight: a missing reference file, a reference of another sha256 or
    a game file that differs from its pin exits 2 with a message (no traceback), nothing played."""
    text = exploit.GATES_FILE.read_text()
    ref_file = exploit.load_gates().reference["file"]
    cases = {"missing": text.replace(f'file = "{ref_file}"', 'file = "configs/ste_l012/no_such_reference.npz"', 1),
             "ref_sha": text.replace(exploit.load_gates().reference["sha256"], "0" * 64, 1)}
    game = next(iter(exploit.load_gates().games.values()))
    cases["game_sha"] = text.replace(game.sha256, "1" * 64, 1)
    for name, body in cases.items():
        assert body != text, name
        g = tmp_path / f"{name}.toml"
        g.write_text(body)
        assert arm.main(["--gates", str(g), "--variant", "base", "--games", "2", "--out", str(tmp_path / name)]) == 2
        err = capsys.readouterr().err
        assert err.startswith("refused:") and "Traceback" not in err, (name, err)
        assert not (tmp_path / name / "controls.json").exists()


# ================================================================================================ T12: HG B12
# R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md section 18 row 10, B12, and
# section 21, D1): the held-script line on an HG gate file (the blocking game, tag off, noise on),
# scripts/ste_hg_held_line.py: BEST_<size> against every gated script and each run 0 mark script in its cell, held 12
# ticks AND at hold 1 (the control, in band mode against the reference cell: B11's band_tol, since the batch shape is
# not L2.9's), on L2.9's starts; under the run contract (run folder, cap, resume or refuse; exits 2, 3, 5, 6). Its
# result file is the held line D1 reads ([hg] held_line). CPU micro games (B12_TICKS ticks, MICRO_EVAL games a cell):
# code paths, never a result.
import numpy as np  # noqa: E402

import ste_hg_held_line as held_line  # noqa: E402
from _ste_hg_tools import MICRO_EVAL, micro_text, scratch_shared, set_line, with_held, write  # noqa: E402

B12_TICKS = 300                    # long enough for a reach in a held 2v1 game (about 72-100 ticks), short on the CPU
NOISY_GAME = ('{ file = "configs/ste_l2/blocking_1p15_noise.toml", sha256 = '
              '"6c784001020162d14172942ce5913b04662aa35d0ea719e2cce4792458893ecf" }')
NOISELESS_GAME = ('{ file = "configs/ste_l2/ratio_1p15_tag_off.toml", sha256 = '
                  '"13519bc746484b022bb4641975b7cae42b8567228de61e874278440f743ba181" }')


def b12_text(size: str = "2v1", ticks: int = B12_TICKS) -> str:
    """The real HG gate file cut to CPU micro games; its held line stays a FILL mark (B12 runs before the FILL)."""
    return set_line(micro_text(size, held=False), "ticks_cap", str(ticks))


def b12(gates_path, run_dir, *extra) -> int:
    return held_line.main(["--gates", str(gates_path), "--run-dir", str(run_dir), "--cap-h", "1", "--games",
                           str(MICRO_EVAL), "--device", "cpu", *extra])


@pytest.fixture(scope="module")
def b12_done(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("b12")
    mp = pytest.MonkeyPatch()
    scratch_shared(mp, tmp)
    g = write(tmp / "gates.toml", b12_text())
    code = b12(g, tmp / "run")
    mp.undo()
    return tmp, g, code


def _json(path):
    return json.loads(path.read_text())


def test_t12_the_band_hold_1_control_passes_on_a_cpu_micro_cell(b12_done):
    tmp, g, code = b12_done
    assert code == 0
    controls = _json(tmp / "run" / "controls.json")
    assert controls and all(v["status"] == "PASS" for v in controls.values()), controls
    assert "band" in controls["ctl_hold1_band"]["detail"]
    res = _json(tmp / "run" / "results.json")
    gates = exploit.load_gates(g)
    assert res["kind"] == exploit.HELD_LINE_KIND and res["complete"] and res["of_record"] is False
    assert (res["size"], res["games"], res["hold_ticks"], res["position_noise"]) == ("2v1", MICRO_EVAL, 12, "on")
    assert [(c["guard"], c["strike"]) for c in res["cells"]] == exploit.held_line_cells(gates)
    high = next(c for c in res["cells"] if c["strike"] == "strike_high")
    assert any("R0a" in r for r in high["roles"]) and any("BEST_2V1" in r for r in high["roles"])
    for c in res["cells"]:
        assert c["closed"]["n"] == c["hold1"]["n"] == c["held"]["n"] == MICRO_EVAL
        assert c["hold1"]["status"] == "PASS" and c["hold1"]["band"] >= 10 and len(c["held"]["ci"]) == 2
        p = c["held_v_hold1"]
        assert p["both"] + p["held_only"] + p["hold1_only"] + p["neither"] == MICRO_EVAL
    assert set(res["marks_preview"]["run0"]) == {"R0a"} and res["marks_preview"]["no_drop"] is not None
    assert (tmp / "run" / "results.md").read_text().startswith("Simulator: ")
    assert (tmp / "run" / "per_game.npz").is_file()


def test_t12_the_result_file_is_the_held_line_d1_reads(b12_done, tmp_path):
    """End to end: the B12 result, pinned by its sha256 in [hg] held_line, loads and gives the run 0 mark."""
    tmp, _, _ = b12_done
    path = write(tmp_path / "g.toml", with_held(micro_text("2v1", held=False), tmp / "run" / "results.json"))
    gates = exploit.load_gates(path)
    doc = exploit.load_held_line(gates)
    ref = exploit.load_reference(exploit.ROOT / gates.reference["file"])
    mark = exploit.run0_mark(ref, gates, "R0a", held=doc)
    k = next(c["held"]["k"] for c in doc["cells"] if c["strike"] == "strike_high")
    assert mark["held12"] == {"k": k, "n": MICRO_EVAL} and mark["closed"]["k"] == 926


def test_t12_held_12_differs_from_hold_1_on_a_noiseless_cell(tmp_path, monkeypatch):
    """On the noiseless twin of the game, hold 1 is the closed-loop script game for game (the same batch played by
    name), and holding the command 12 ticks changes games. A noiseless result is INFO (R70) and not a held line."""
    scratch_shared(monkeypatch, tmp_path)
    text = set_line(set_line(b12_text(), "blocking", NOISELESS_GAME), "position_noise", '"noiseless"')
    g = write(tmp_path / "g.toml", text)
    assert b12(g, tmp_path / "run") == 0
    res = _json(tmp_path / "run" / "results.json")
    assert res["position_noise"] == "noiseless" and "INFO" in res["noise_label"]
    assert sum(c["held_v_hold1"]["differ"] for c in res["cells"]) > 0, "holding changed no game: no power"
    gates = exploit.load_gates(g)
    ref = exploit.load_reference(exploit.ROOT / gates.reference["file"])
    cells = exploit.held_line_cells(gates)
    closed = exploit.play_cells(exploit.variant_cfg(gates, "blocking_s1"), "2v1", ref, cells, MICRO_EVAL, "cpu",
                                int(ref.meta["seed"]), B12_TICKS)
    pg = np.load(tmp_path / "run" / "per_game.npz")
    for k in range(len(cells)):
        mine = exploit.slice_cell(closed, k, MICRO_EVAL)
        assert np.array_equal(pg["hold1_outcome"][k], mine["outcome"]), cells[k]
        assert np.array_equal(pg["hold1_end_step"][k], mine["end_step"]), cells[k]
    with pytest.raises(ValueError, match="noise"):
        exploit.load_held_line(exploit.load_gates(write(tmp_path / "h.toml", with_held(
            micro_text("2v1", held=False), tmp_path / "run" / "results.json"))))


def test_t12_a_hold_1_count_out_of_its_band_gates_exit_6(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    monkeypatch.setattr(exploit, "band_tol", lambda *a, **k: -1)          # no count is inside a band of -1
    g = write(tmp_path / "g.toml", b12_text(ticks=60))
    assert b12(g, tmp_path / "run") == 6
    controls = _json(tmp_path / "run" / "controls.json")
    assert controls["ctl_hold1_band"]["status"] == "FAIL"
    assert not (tmp_path / "run" / "results.json").exists()
    monkeypatch.undo()
    scratch_shared(monkeypatch, tmp_path)
    assert b12(g, tmp_path / "run") == 6                                   # terminal: the same folder ends with 6


def test_t12_the_cap_stops_exit_3_and_the_same_command_resumes(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", b12_text(ticks=200))
    args = ["--gates", str(g), "--run-dir", str(tmp_path / "run"), "--games", str(MICRO_EVAL), "--device", "cpu"]
    assert held_line.main([*args, "--cap-h", "1e-9"]) == 3
    assert (tmp_path / "run" / "progress.json").is_file() and not (tmp_path / "run" / "results.json").exists()
    assert held_line.main([*args, "--cap-h", "1"]) == 0
    assert _json(tmp_path / "run" / "results.json")["complete"]


def test_t12_refusals_and_a_finished_folder(b12_done, tmp_path, capsys):
    tmp, g, _ = b12_done
    l012 = exploit.GATES_FILE
    run = tmp_path / "r"
    for argv in (["--gates", str(l012)],                                  # not an HG gate file
                 ["--gates", str(g), "--games", "0"], ["--gates", str(g), "--games", "100000"],
                 ["--gates", str(g), "--hold", "1"],
                 ["--gates", str(g), "--expect-gates-sha256", "0" * 64]):
        code = held_line.main([*argv, "--run-dir", str(run), "--cap-h", "1", "--device", "cpu"])
        assert code == 2, argv
        assert capsys.readouterr().err.startswith("refused:")
    before = (tmp / "run" / "results.json").read_text()
    mp = pytest.MonkeyPatch()
    scratch_shared(mp, tmp)
    try:
        assert b12(g, tmp / "run") == 0                                    # finished: nothing new
        assert held_line.main(["--gates", str(g), "--run-dir", str(tmp / "run"), "--cap-h", "1", "--games", "4",
                               "--device", "cpu"]) == 2                    # another game count on the folder
        other = write(tmp_path / "other.toml", g.read_text() + "\n# another file\n")
        assert b12(other, tmp / "run") == 2                                # the gate file changed since the launch
    finally:
        mp.undo()
    assert (tmp / "run" / "results.json").read_text() == before
    job = write(tmp_path / "j" / "job.json", json.dumps({"gpu_h": 0.2}))
    assert b12(g, job.parent) == 2                                         # a GPU job on the CPU
