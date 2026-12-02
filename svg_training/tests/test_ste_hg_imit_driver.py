"""HG-I B-I2: the I driver ``scripts/ste_hg_imit.py`` (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 3, 5, 6
and 7 row 4), CPU micro runs. Each micro run plays the real I gate file cut down (``micro``): a copy of the real game
file with a 10 s clock (so games end inside a CPU test and the teacher's holds differ from the zero copy's), a base
route 1 gate file naming it (otherwise the frozen file's bytes) and B12x's synthetic held-12 matrix
(``tests/ste_hg_imit_held12_matrix_<size>_synthetic.json``, ``_ste_hg_matrix_tools``) with its game entry set to the
short game, read and checked by ``hg_matrix.load_matrix`` and its teachers picked by ``hg_matrix``'s rules (no stub);
the driver's ``MATRIX_OF_RECORD`` is False here, as the fixtures are synthetic (not of record). Numbers of a micro run
test the code path, never a result.

Covered: a 2v1 micro run (arm C) and a 4v3 micro run (arm M, 4 slots, ``mask_absent``); resume mid-round equals an
unbroken run; gate I arithmetic and C's no-drop line through the driver (``exploit.hg_no_drop_line`` from the pinned
held file); the oracle passes and the zero copy fails overall and at 2v1 v strike_high; K1-h on the held player
(``exploit.HeldPlayer(.., 12)``); the fix round's second read refuses 171501 and plays 171606; a seed >= 1 or 9 has no
fix round and writes "copy failed"; the I pilot mode (both network sizes, the pilot read on 171603, the two rules filled
into pilot.json, not into a gate file); the 2-D clips pair copy and teacher on the same game index; the refusals."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import torch

from svg_training.ste import exploit, hg_imit_verdict as verdict, hg_matrix, imitate

import _ste_hg_matrix_tools as mt
from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_hg_imit as driver  # noqa: E402

ROOT = exploit.ROOT
GAME = ROOT / "configs" / "ste_l2" / "blocking_1p15_noise.toml"
IMIT = ROOT / "configs" / "ste_hg_imit"
SHORT_TICKS = 200                    # a 10 s game: CPU micro runs end games
READ_GAMES = 48                      # enough games that the 2v1 strike_high cell tells the zero copy from the teacher
GATED = {"2v1": ["strike_straight", "strike_flank", "strike_high", "strike_low"],
         "4v3": ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]}
S_TEACHER = {"2v1": "guard_mirror_z", "4v3": "guard_mark_edge_z"}
M_TEACHERS = {s: ("guard_mark_edge_z" if s == "strike_sacrifice" else "guard_field_z") for s in GATED["4v3"]}
FILE_OF = {"C": "imit_c2v1_gates.toml", "S": "imit_s4v3_gates.toml", "M": "imit_m4v3_gates.toml"}


def set_line(text: str, key: str, value: str) -> str:
    pattern = re.compile(rf"^{re.escape(key)} = [^\n]*$", re.MULTILINE)
    assert len(pattern.findall(text)) == 1, key
    return pattern.sub(f"{key} = {value}", text, count=1)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def matrix_doc(size: str, game: Path, held: dict | None = None) -> dict:
    """B12x's synthetic held-12 matrix of ``size`` (the committed fixture, or ``mt.synthetic_matrix`` with other held
    counts ``held``) with its game entry the micro run's short game, so ``hg_matrix.load_matrix`` checks it against
    the micro base gate file."""
    doc = json.loads(mt.FIXTURES[size].read_text()) if held is None else mt.synthetic_matrix(size, held)
    doc["game"] = {"file": str(game), "sha256": _sha(game)}
    return doc


def set_in(text: str, section: str, key: str, value: str) -> str:
    """Replace ``key = ...`` inside ``[section]`` (before the next table header); fails unless exactly one."""
    head = f"\n[{section}]\n"
    i = text.index(head) + len(head)
    nxt = text.find("\n[", i)
    body = text[i:] if nxt < 0 else text[i:nxt]
    pattern = re.compile(rf"^{re.escape(key)} = [^\n]*$", re.MULTILINE)
    assert len(pattern.findall(body)) == 1, (section, key)
    body = pattern.sub(lambda _: f"{key} = {value}", body, count=1)
    return text[:i] + body + ("" if nxt < 0 else text[nxt:])


MICRO = {("run", "device"): '"cpu"', ("data", "games"): "8", ("data", "ticks"): "24", ("fit", "epochs"): "10",
         ("fit", "hidden"): "[128, 128]", ("fit", "batch"): "64", ("fit", "check_states"): "8",
         ("gate_i", "read_games"): str(READ_GAMES), ("gate_i", "ticks_cap"): str(SHORT_TICKS),
         ("controls", "games"): "4", ("controls", "ticks_cap"): str(SHORT_TICKS), ("videos", "games"): "0",
         ("videos", "max_ticks"): str(SHORT_TICKS), ("caps", "job_gpu_h"): "1.0", ("caps", "pilot_gpu_h"): "1.0"}


def micro(tmp: Path, arm: str, matrix_held: dict | None = None, **edits: str) -> Path:
    """The real I gate file of ``arm`` cut to a CPU micro run in ``tmp`` (module docstring); ``matrix_held`` other
    synthetic held-12 counts of the matrix ({candidate: [k per gated script]}); ``edits`` {"table.key": value} set
    more values."""
    tmp.mkdir(parents=True, exist_ok=True)
    size = imitate.ARMS[arm][0]
    game = tmp / "short_game.toml"
    game.write_text(set_line(GAME.read_text(), "game_steps", f"{SHORT_TICKS}"))
    held_src = json.loads((ROOT / "configs" / "ste_hg" / f"held12_{size}.json").read_text())
    held_src["game"] = {"file": str(game), "sha256": _sha(game)}
    held = tmp / f"held12_{size}.json"
    held.write_text(json.dumps(held_src, indent=1) + "\n")
    text = (ROOT / "configs" / "ste_hg" / f"route1_{size}_gates.toml").read_text()
    text = set_line(text, "blocking", f'{{ file = "{game}", sha256 = "{_sha(game)}" }}')
    text = set_line(text, "held_line", f'{{ file = "{held}", sha256 = "{_sha(held)}" }}')
    base = tmp / f"route1_{size}_base_gates.toml"
    base.write_text(text)
    mat = tmp / f"held12_matrix_{size}.json"
    mat.write_text(json.dumps(matrix_doc(size, game, matrix_held), indent=1) + "\n")
    values = {**MICRO, ("run", "base_gates"): f'"{base}"', ("run", "base_gates_sha256"): f'"{_sha(base)}"',
              ("teacher", "matrix"): f'"{mat}"', ("teacher", "matrix_sha256"): f'"{_sha(mat)}"'}
    if arm == "C":
        values[("hg", "held_line")] = f'{{ file = "{held}", sha256 = "{_sha(held)}" }}'
    values.update({tuple(k.split(".", 1)): v for k, v in edits.items()})
    t = (IMIT / FILE_OF[arm]).read_text()
    for (section, key), value in values.items():
        t = set_in(t, section, key, value)
    out = tmp / f"micro_{arm}_gates.toml"
    out.write_text(t)
    return out


@pytest.fixture(autouse=True)
def synthetic_matrix_admitted(monkeypatch):
    """The fixtures are synthetic (of_record false): the driver admits them in tests only."""
    monkeypatch.setattr(driver, "MATRIX_OF_RECORD", False)


def run(gates: Path, run_dir: Path, *extra: str) -> int:
    return driver.main(["--gates", str(gates), "--run-dir", str(run_dir), "--cap-h", "1.0", "--device", "cpu",
                        *extra])


def results(run_dir: Path, name: str = "results.json") -> dict:
    return json.loads((run_dir / name).read_text())


# ================================================================================================ micro runs
@pytest.fixture(scope="module")
def c_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("c")
    gates = micro(tmp, "C", **{"videos.games": "2", "videos.hard_cells": '["strike_high"]'})
    mp = pytest.MonkeyPatch()
    mp.setattr(driver, "MATRIX_OF_RECORD", False)
    try:
        code = run(gates, tmp / "run", "--seed-digit", "0")
    finally:
        mp.undo()
    return tmp, gates, code


def test_micro_run_2v1_c(c_run):
    tmp, gates, code = c_run
    assert code == driver.EXIT_DONE, (tmp / "run" / "controls.json").read_text()
    r = results(tmp / "run")
    assert r["kind"] == driver.RESULT_KIND and r["complete"] is True and r["arm"] == "C" and r["seed_digit"] == 0
    assert r["read"] == {"seed": 171501, "games": READ_GAMES, "kind": verdict.FIRST_READ, "ticks_cap": SHORT_TICKS}
    assert r["teachers"] == {s: "guard_mirror_z" for s in GATED["2v1"]}
    assert r["of_record"] is False                                  # a CPU micro run is never of record
    controls = r["controls"]
    for name in ("ctl_reference_replay", "ctl_k1h", "ctl_untrained_is_still", "ctl_untrained_holds_at_most",
                 "ctl_i_labels", "ctl_i_load", "ctl_i_oracle", "ctl_i_zero"):
        assert controls[name]["status"] == verdict.PASS, (name, controls[name])
    assert [k for k in controls if k.startswith("ctl_i_labels")] == ["ctl_i_labels"]
    # the zero copy fails gate I overall and its strike_high cell fails (I-zero's known answer)
    z = r["info"]["zero_gate"]
    assert z["status"] == verdict.FAIL
    assert next(c for c in z["cells"] if c["strike"] == "strike_high")["pass"] is False
    # gate I arithmetic and C's no-drop line, by the verdict module on the read's counts
    g = r["gate_i"]
    want = verdict.gate_i(r["counts"]["copy"], r["counts"]["teacher"], READ_GAMES, controls,
                          no_drop_min_holds=r["no_drop"]["min_holds"])
    assert g == want
    line = exploit.hg_no_drop_line(driver_base(gates), driver_ref(gates), json.loads(
        Path(imitate.load_imit_gates(gates)["hg"]["held_line"]["file"]).read_text()))
    assert line["min_holds"] == 515
    assert r["no_drop"]["min_holds"] == -(-Fraction(line["exact"]) * READ_GAMES // 1)
    assert r["outcome"] == verdict.seed_outcome("C", 0, verdict.FIRST_READ, g["status"])


def driver_base(gates: Path):
    return imitate.load_imit_gates(gates).base


def driver_ref(gates: Path):
    b = driver_base(gates)
    return exploit.load_reference(ROOT / b.reference["file"])


def test_micro_run_files_and_provenance(c_run):
    tmp, gates, _ = c_run
    run_dir = tmp / "run"
    r = results(run_dir)
    assert len(r["data"]) == 4 and all((run_dir / d["file"]).is_file() for d in r["data"])
    for d in r["data"]:
        assert exploit.sha256_file(run_dir / d["file"]) == d["sha256"]
    copy = imitate.load_copy(run_dir / r["copy"]["file"])
    assert exploit.sha256_file(run_dir / r["copy"]["file"]) == r["copy"]["sha256"]
    prov = copy["provenance"]
    assert prov["teachers"] == r["teachers"] and prov["gates_sha256"] == imitate.load_imit_gates(gates).sha256
    assert prov["matrix_sha256"] == _sha(Path(imitate.load_imit_gates(gates)["teacher"]["matrix"]))
    assert prov["data_sha256"] == [d["sha256"] for d in r["data"]] and copy["hidden"] == [128, 128]
    assert sorted(copy["modules"]) == ["guard_0", "guard_1"]
    assert r["info"]["validation"]["rows"] > 0 and len(r["info"]["probe"]) == 4


def test_the_2d_clips_pair_copy_and_teacher_on_the_same_game(c_run):
    tmp, _, _ = c_run
    r = results(tmp / "run")
    clips = r["clips"]
    assert clips and all({"cell", "game", "copy", "teacher"} <= set(c) for c in clips)
    for c in clips:
        assert f"game{c['game']}_" in c["copy"] and f"game{c['game']}_" in c["teacher"]
        assert (tmp / "run" / c["copy"]).is_file() and (tmp / "run" / c["teacher"]).is_file()
    assert {c["cell"] for c in clips} <= set(GATED["2v1"])
    assert "strike_high" in {c["cell"] for c in clips}


def test_clip_picks_pair_by_index():
    h, re_ = exploit.GUARD_WIN, exploit.STRIKE_WIN
    assert imitate.clip_picks([re_, h, h], [h, re_, re_]) == [1, 0]
    assert imitate.clip_picks([0, 0], [0, 0]) == []


def test_the_held_player_is_heldplayer_12():
    cfg = exploit.load_game_cfg_file(GAME)
    p = driver.held(driver.make_strategy("guard_mirror_z", "guard", cfg, 2, "cpu", 0), 12)
    assert type(p) is exploit.HeldPlayer and p.hold == 12


@pytest.fixture(scope="module")
def m_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("m")
    gates = micro(tmp, "M")
    mp = pytest.MonkeyPatch()
    mp.setattr(driver, "MATRIX_OF_RECORD", False)
    try:
        code = run(gates, tmp / "run", "--seed-digit", "9")
    finally:
        mp.undo()
    return tmp, gates, code


def test_micro_run_4v3_m_follow_up(m_run):
    tmp, _, code = m_run
    assert code == driver.EXIT_DONE, (tmp / "run" / "controls.json").read_text()
    r = results(tmp / "run")
    assert r["arm"] == "M" and r["teachers"] == M_TEACHERS and r["seed_digit"] == 9
    copy = imitate.load_copy(tmp / "run" / r["copy"]["file"])
    assert sorted(copy["modules"]) == [f"guard_{i}" for i in range(4)]
    assert r["outcome"] == verdict.seed_outcome("M", 9, verdict.FIRST_READ, r["gate_i"]["status"])
    assert r["gate_i"]["status"] == verdict.FAIL                    # a copy of 64 rows does not reproduce the teacher
    assert r["outcome"]["word"] == verdict.COPY_FAILED_FOLLOW_UP and r["outcome"]["fix_round"] is False
    assert r["no_drop"] is None and r["clips"] == driver.NO_CLIPS


def test_resume_mid_round_equals_an_unbroken_run(tmp_path, monkeypatch):
    """Seed 1 (a main seed): stopped before the fit of round 1 (step 2r + phase = 3), resumed by the same command; the
    data, the copy and the read equal an unbroken run's. A main seed's FAIL is "copy failed", no fix round."""
    gates = micro(tmp_path, "C")
    assert run(gates, tmp_path / "a", "--seed-digit", "1") == driver.EXIT_DONE
    monkeypatch.setattr(driver, "STOP_BEFORE_STEP", 3)
    assert run(gates, tmp_path / "b", "--seed-digit", "1") == driver.EXIT_INTERRUPTED
    assert not (tmp_path / "b" / "results.json").exists()
    monkeypatch.setattr(driver, "STOP_BEFORE_STEP", None)
    assert run(gates, tmp_path / "b", "--seed-digit", "1") == driver.EXIT_DONE
    a, b = results(tmp_path / "a"), results(tmp_path / "b")
    assert a["counts"] == b["counts"] and a["gate_i"] == b["gate_i"]
    for da, db in zip(a["data"], b["data"]):
        x, y = imitate.load_data(tmp_path / "a" / da["file"]), imitate.load_data(tmp_path / "b" / db["file"])
        assert all(torch.equal(x[k], y[k]) for k in imitate.DATA_KEYS)
    ca, cb = imitate.load_copy(tmp_path / "a" / a["copy"]["file"]), imitate.load_copy(tmp_path / "b" / b["copy"]["file"])
    for agent in ca["modules"]:
        for part in ("policy", "observation_preprocessor"):
            assert all(torch.equal(ca["modules"][agent][part][k], cb["modules"][agent][part][k])
                       for k in ca["modules"][agent][part])
    assert a["gate_i"]["status"] == verdict.FAIL
    assert a["outcome"]["word"] == verdict.COPY_FAILED and a["outcome"]["fix_round"] is False
    assert a["outcome"]["counts_as_failing_seed"] is True
    assert run(gates, tmp_path / "b", "--seed-digit", "1") == driver.EXIT_DONE          # a finished folder: nothing to do


def test_second_read_refusals_and_171606(tmp_path, c_run):
    gates = micro(tmp_path, "C")
    first_dir, _, _ = c_run
    first = first_dir / "run" / "results.json"
    assert run(gates, tmp_path / "x", "--seed-digit", "0", "--second-read") == driver.EXIT_REFUSED   # no first file
    assert run(gates, tmp_path / "x", "--seed-digit", "1", "--second-read", "--first-results", str(first)) == \
        driver.EXIT_REFUSED                                                                         # s = 0 only
    doc = results(first_dir / "run")
    passed = tmp_path / "passed.json"
    passed.write_text(json.dumps({**doc, "gate_i": {**doc["gate_i"], "status": verdict.PASS}}))
    assert run(gates, tmp_path / "x", "--seed-digit", "0", "--second-read", "--first-results", str(passed)) == \
        driver.EXIT_REFUSED                                                                         # not a FAIL
    failed = tmp_path / "failed.json"
    failed.write_text(json.dumps({**doc, "gate_i": {**doc["gate_i"], "status": verdict.FAIL}}))
    same = micro(tmp_path / "same", "C", **{"gate_i.second_read_seed": "171501"})
    with pytest.raises(ValueError, match="second_read_seed"):
        imitate.load_imit_gates(same)
    assert run(same, tmp_path / "y", "--seed-digit", "0", "--second-read", "--first-results", str(failed)) == \
        driver.EXIT_REFUSED
    unchanged = tmp_path / "unchanged.json"                                        # the fix round is a new file version
    unchanged.write_text(json.dumps({**doc, "gates_sha256": _sha(gates), "gate_i": {**doc["gate_i"],
                                                                                     "status": verdict.FAIL}}))
    reason = driver.problem_of(driver.parse(["--gates", str(gates), "--run-dir", str(tmp_path / "u"), "--cap-h", "1.0",
                                             "--device", "cpu", "--seed-digit", "0", "--second-read",
                                             "--first-results", str(unchanged)]), imitate.load_imit_gates(gates))
    assert reason is not None and "new version" in reason
    assert run(gates, tmp_path / "u", "--seed-digit", "0", "--second-read", "--first-results", str(unchanged)) == \
        driver.EXIT_REFUSED
    assert run(gates, tmp_path / "z", "--seed-digit", "0", "--second-read", "--first-results", str(failed)) == \
        driver.EXIT_DONE
    r = results(tmp_path / "z")
    assert r["read"]["seed"] == 171606 and r["read"]["kind"] == verdict.SECOND_READ
    assert r["outcome"] == verdict.seed_outcome("C", 0, verdict.SECOND_READ, r["gate_i"]["status"])
    if r["gate_i"]["status"] == verdict.FAIL:
        assert r["outcome"]["word"] == verdict.FAIL_FINAL and r["outcome"]["every_arm_stops"] is True


def test_pilot_mode(tmp_path):
    gates = micro(tmp_path, "C", **{"fit.epochs": '"FILL_from_HG-I.P-I"', "fit.hidden": '"FILL_from_HG-I.P-I"',
                                    "caps.job_gpu_h": '"FILL_from_HG-I.P-I"'})
    before = _sha(gates)
    assert run(gates, tmp_path / "run", "--seed-digit", "0") == driver.EXIT_REFUSED     # a run of record: FILL left
    assert run(gates, tmp_path / "pilot", "--pilot") == driver.EXIT_DONE
    p = results(tmp_path / "pilot", "pilot.json")
    assert p["kind"] == driver.PILOT_KIND and p["read"]["seed"] == 171603
    assert set(p["epoch_rmse"]) == {"10", "20", "40"}
    e = imitate.epoch_rule({int(k): v for k, v in p["epoch_rmse"].items()})
    assert p["fills"]["[fit] epochs"] == e
    margins = {tuple(json.loads(k)): v for k, v in p["hidden_read"].items()}
    assert set(margins) == {(128, 128), (256, 256)}
    assert p["fills"]["[fit] hidden"] == imitate.hidden_rule(margins)
    assert set(p["counts"]) == {"copy_128x128", "copy_256x256", "teacher"}
    assert _sha(gates) == before                                    # filled into pilot.json, never into a gate file
    assert p["seeds"] == {"data": 171601, "fit": 171602, "strike": 171601}
    assert all(gate["no_drop"] is None for gate in p["gates"].values())   # the cell rule only, not C's 515 line


def test_pilot_size_rule_is_the_cell_rule_only():
    """Spec section 3: [128, 128] if it passes gate I's cell rule in every cell. A C copy inside TOL in every cell whose
    worst cell is below the 515 line passes the size rule (the 515 line is gate I's of record, not the pilot's)."""
    teacher = dict(zip(GATED["2v1"], [1000, 1000, 637, 545]))
    counts = {"copy_128x128": dict(teacher, strike_low=500), "copy_256x256": dict(teacher, strike_low=470),
              "teacher": teacher}
    hidden = {"copy_128x128": [128, 128], "copy_256x256": [256, 256]}
    sizes = driver.pilot_sizes(counts, hidden, 1000, sd=3.0, floor_share=0.05)
    assert sizes["[128, 128]"]["pass"] is True and sizes["[256, 256]"]["pass"] is False
    assert sizes["[128, 128]"]["gate"]["no_drop"] is None
    assert sizes["[128, 128]"]["worst_margin"] == 500 - 545 + 67
    assert imitate.hidden_rule({tuple(json.loads(k)): v for k, v in sizes.items()}) == [128, 128]


def test_a_matrix_whose_cells_differ_in_n_is_refused(tmp_path):
    """K1-h reads one committed n: every matrix cell's held count is k of the file's games (hg_matrix.matrix_problems;
    else the driver refuses before any game)."""
    gates = micro(tmp_path, "C")
    doc = json.loads(Path(imitate.load_imit_gates(gates)["teacher"]["matrix"]).read_text())
    doc["cells"][-1]["held"]["n"] = 999
    bad = tmp_path / "held12_matrix_bad.json"
    bad.write_text(json.dumps(doc, indent=1) + "\n")
    gates = micro(tmp_path, "C", **{"teacher.matrix": f'"{bad}"', "teacher.matrix_sha256": f'"{_sha(bad)}"'})
    with pytest.raises(ValueError, match="held count is not k of the file's 1000 games"):
        driver.matrix_of(imitate.load_imit_gates(gates))
    assert run(gates, tmp_path / "run", "--pilot") == driver.EXIT_REFUSED


def test_refusals(tmp_path):
    gates = micro(tmp_path, "C")
    assert run(gates, tmp_path / "a", "--seed-digit", "9") == driver.EXIT_REFUSED            # C has no follow-up
    assert run(gates, tmp_path / "a", "--seed-digit", "0", "--pilot") == driver.EXIT_REFUSED  # pilot names no seed
    assert driver.main(["--gates", str(gates), "--run-dir", str(tmp_path / "a"), "--cap-h", "5.0", "--device", "cpu",
                        "--seed-digit", "0"]) == driver.EXIT_REFUSED                         # above [caps] job_gpu_h
    bad_mat = micro(tmp_path / "m", "C", **{"teacher.matrix_sha256": '"' + "0" * 64 + '"'})
    assert run(bad_mat, tmp_path / "b", "--seed-digit", "0") == driver.EXIT_REFUSED
    fill_mat = micro(tmp_path / "f", "C", **{"teacher.matrix_sha256": '"FILL_after_HG-I.0"'})
    assert run(fill_mat, tmp_path / "c", "--pilot") == driver.EXIT_REFUSED                   # the pilot needs the matrix
    if not torch.cuda.is_available():
        assert driver.main(["--gates", str(gates), "--run-dir", str(tmp_path / "d"), "--cap-h", "1.0",
                            "--device", "cuda", "--seed-digit", "0"]) == driver.EXIT_REFUSED   # cuda without a GPU
    m = micro(tmp_path / "ms", "M", matrix_held={"guard_mirror_z": [100] * 6, "guard_mark_edge_z": [500] * 6,
                                                 "guard_field_z": [200] * 6})    # one candidate best in every cell
    t = hg_matrix.load_matrix(imitate.load_imit_gates(m)["teacher"]["matrix"], of_record=False)["teachers"]
    assert t["m_is_s"] is True and t["arms"]["m4v3"] is None
    assert run(m, tmp_path / "e", "--seed-digit", "0") == driver.EXIT_REFUSED                # M is S: M does not run
    assert "M is S" in driver.problem_of(driver.parse(["--gates", str(m), "--run-dir", str(tmp_path / "e"),
                                                      "--cap-h", "1.0", "--device", "cpu", "--seed-digit", "0"]),
                                         imitate.load_imit_gates(m))


def test_the_real_files_are_filled_and_refuse_hours_above_their_job_cap(tmp_path):
    """FILL steps (1) and (2) are done (2 Dec 2026): the committed I files carry no FILL mark, and a run of record asking
    for more hours than the file's [caps] job_gpu_h is refused before anything is written (no game is played here)."""
    for arm in ("C", "S", "M"):
        g = imitate.load_imit_gates(IMIT / FILE_OF[arm])
        assert imitate.unfilled(g) == []
        above = str(float(g["caps"]["job_gpu_h"]) + 0.1)
        why = driver.problem_of(driver.parse(["--gates", str(IMIT / FILE_OF[arm]), "--run-dir", str(tmp_path / arm),
                                              "--cap-h", above, "--device", "cpu", "--seed-digit", "0"]), g)
        assert why is not None and "above the file's [caps] job_gpu_h" in why
        assert driver.main(["--gates", str(IMIT / FILE_OF[arm]), "--run-dir", str(tmp_path / arm), "--cap-h", above,
                            "--device", "cpu", "--seed-digit", "0"]) == driver.EXIT_REFUSED
        assert not (tmp_path / arm).exists() or not any((tmp_path / arm).iterdir())


@pytest.mark.parametrize("noise", [False, True])
def test_the_oracle_equals_the_teacher_game_for_game_in_the_same_rows(noise):
    """I-oracle on the CPU (spec section 6): the teacher put in the copy's place, played in the same batch rows as the
    teacher was, gives the teacher's games one for one, noiseless and noise-on (the noise draw depends on the row)."""
    cfg = exploit.load_game_cfg_file(GAME)
    if not noise:
        cfg = cfg.replace(**{"estimate_error.enabled": False})
    n, strikes = 6, ["strike_high", "strike_low"]

    def batch(label: str) -> dict:
        cells = [(f"{label}@{s}", s) for s in strikes]
        players = {f"{label}@{s}": driver.held(driver.make_strategy("guard_mirror_z", "guard", cfg, n, "cpu", 7), 12)
                   for s in strikes}
        return imitate.play_seed_cells(cfg, "2v1", cells, n, "cpu", 171603, 120, players)
    a, b = batch("teacher"), batch("oracle")
    assert (a["outcome"] == b["outcome"]).all() and (a["end_step"] == b["end_step"]).all()
    assert a["start_sha256"] == b["start_sha256"] and len(set(a["start_sha256"])) == 1


def test_c_no_drop_line_from_the_pinned_held_file_at_514_and_515():
    """C's gate I line: exploit.hg_no_drop_line on the frozen route 1 2v1 file and its pinned held12_2v1.json = 515 of
    1,000; the copy's worst cell at 515 passes, at 514 fails (cells inside their bands)."""
    base = exploit.load_gates(ROOT / "configs" / "ste_hg" / "route1_2v1_gates.toml")
    ref = exploit.load_reference(ROOT / base.reference["file"])
    line = exploit.hg_no_drop_line(base, ref, exploit.load_held_line(base))
    assert line["min_holds"] == 515 and line["exact"] == "103/200"
    assert -(-Fraction(line["exact"]) * 1000 // 1) == 515
    teacher = dict(zip(GATED["2v1"], [1000, 1000, 637, 545]))
    ok = verdict.gate_i(dict(teacher, strike_low=515), teacher, 1000, {}, no_drop_min_holds=515)
    bad = verdict.gate_i(dict(teacher, strike_low=514), teacher, 1000, {}, no_drop_min_holds=515)
    assert ok["status"] == verdict.PASS and bad["status"] == verdict.FAIL
    assert imitate.load_imit_gates(IMIT / FILE_OF["C"])["hg"]["held_line"] == base.hg["held_line"]


# ================================================================================================ the merged interface
def test_the_teachers_come_from_hg_matrix_on_the_synthetic_fixtures():
    """One implementation (the hgi-a / hgi-b merge): the driver's teachers are ``imitate.teachers_from_matrix`` on
    ``hg_matrix.teacher``; on B12x's synthetic fixtures they are the expected ones (2v1 C guard_mirror_z; 4v3 S
    guard_mark_edge_z; M per cell, guard_mark_edge_z v strike_sacrifice), and the I arm names are hg_matrix's."""
    assert set(imitate.ARM_FILE_NAMES.values()) == {a for arms in hg_matrix.ARMS.values() for a in arms}
    assert all(imitate.ARMS[arm][0] in hg_matrix.ARMS and name in hg_matrix.ARMS[imitate.ARMS[arm][0]]
               for arm, name in imitate.ARM_FILE_NAMES.items())
    docs = {size: hg_matrix.load_matrix(mt.FIXTURES[size], of_record=False) for size in ("2v1", "4v3")}
    assert imitate.teachers_from_matrix(docs["2v1"], "C", GATED["2v1"]) == {s: S_TEACHER["2v1"] for s in GATED["2v1"]}
    assert imitate.teachers_from_matrix(docs["4v3"], "S", GATED["4v3"]) == {s: S_TEACHER["4v3"] for s in GATED["4v3"]}
    assert imitate.teachers_from_matrix(docs["4v3"], "M", GATED["4v3"]) == M_TEACHERS
    with pytest.raises(ValueError, match="size"):
        imitate.teachers_from_matrix(docs["4v3"], "C", GATED["2v1"])
    with pytest.raises(ValueError, match="gated set"):
        imitate.teachers_from_matrix(docs["2v1"], "C", GATED["2v1"][::-1])
    assert not hasattr(driver, "held_line")                          # no teacher functions read from scripts/


def test_the_driver_refuses_a_synthetic_matrix_by_default(tmp_path, monkeypatch):
    """A run reads the matrix of record: with ``MATRIX_OF_RECORD`` at its default the synthetic fixture is refused."""
    gates = micro(tmp_path, "C")
    monkeypatch.setattr(driver, "MATRIX_OF_RECORD", True)
    with pytest.raises(ValueError, match="of_record"):
        driver.matrix_of(imitate.load_imit_gates(gates))


def test_the_i_files_name_the_matrix_files_b12x_writes():
    """The I gate files' [teacher] matrix is B12x's committed path, configs/ste_hg_imit/held12_matrix_<size>.json, and
    their base gate file is the frozen route 1 file the HG-I.0 matrix job reads."""
    for arm, name in FILE_OF.items():
        g = imitate.load_imit_gates(IMIT / name)
        assert g["teacher"]["matrix"] == f"configs/ste_hg_imit/held12_matrix_{g.size}.json"
        assert g["run"]["base_gates"] == f"configs/ste_hg/route1_{g.size}_gates.toml"
