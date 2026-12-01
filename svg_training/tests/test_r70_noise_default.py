"""STE task L2.8a Position noise on by default (owner ruling R70 point 1, 1 Dec 2026: "noise only in gated runs; unit
tests stay noiseless"). Task plan ste_learning/drafts/HG_TASK_PLAN.md, section "L2.8a".

Checked here (CPU only, no game played):
- the three game files of the noisy blocking game: each equals its parent value for value but for the keys the plan
  names, and its [estimate_error] block equals the l26 file's but for those keys;
- the scan of every gate file (``ste/noise_rule.py``): the gate files that existed before R70 are frozen by path and
  sha256; every other gate file must say ``[run] position_noise``; with "on" every game file it names (any string
  ending in ".toml" anywhere in the file, resolved from svg_training/, failing closed) must have the noise on, unless
  its [games] name is in ``noiseless_game_files``; gate files named by a gate file are scanned as gate files.
"""
from __future__ import annotations

import copy
import tomllib
from pathlib import Path

import pytest

from svg_training.ste import noise_rule, sweep

ROOT = sweep.ROOT
L2 = ROOT / "configs" / "ste_l2"
PARENT = L2 / "ratio_1p15_tag_off.toml"
L26_ERR = L2 / "l26_landing_tag_1p15_err.toml"
MAIN = L2 / "blocking_1p15_noise.toml"
TRUE = L2 / "blocking_1p15_noise_true.toml"
THREE_SIGMA = L2 / "blocking_1p15_noise_3sigma.toml"


def _toml(path: Path) -> dict:
    return tomllib.loads(path.read_text())


def _cfg(path: Path):
    return sweep.load_game_cfg(path, local_dir=None, use_local=False)[0]


# ================================================================================================ the game files
def test_the_parent_has_no_noise_and_the_l26_block_is_the_nominal_one():
    assert "estimate_error" not in _toml(PARENT)
    block = _toml(L26_ERR)["estimate_error"]
    assert block["enabled"] is True and block["commander_reads"] == "true"
    assert block["pos_sigma_m"] == 0.0099 and block["vel_sigma_mps"] == 0.022


def test_the_main_file_is_the_parent_plus_the_l26_noise_reading_the_estimate():
    want = copy.deepcopy(_toml(PARENT))
    want["estimate_error"] = dict(_toml(L26_ERR)["estimate_error"], commander_reads="estimate")
    assert _toml(MAIN) == want
    cfg = _cfg(MAIN)
    assert cfg.estimate_error.enabled and cfg.estimate_error.commander_reads == "estimate"
    assert cfg.tag.mode == "off" and cfg.starling.enabled and cfg.starling.backend == "fitted"


def test_the_true_file_is_the_main_file_but_the_commander_reads_the_true_state():
    want = copy.deepcopy(_toml(MAIN))
    want["estimate_error"]["commander_reads"] = "true"
    assert _toml(TRUE) == want
    assert _toml(TRUE)["estimate_error"] == _toml(L26_ERR)["estimate_error"]      # the l26 block exactly
    assert _cfg(TRUE).estimate_error.commander_reads == "true"


def test_the_3sigma_file_is_the_main_file_with_both_sigmas_times_three():
    want = copy.deepcopy(_toml(MAIN))
    for key in ("pos_sigma_m", "vel_sigma_mps"):
        want["estimate_error"][key] = 3 * want["estimate_error"][key]
    mine = _toml(THREE_SIGMA)
    assert mine.keys() == want.keys() and {k: v for k, v in mine.items() if k != "estimate_error"} == \
        {k: v for k, v in want.items() if k != "estimate_error"}
    err, w = mine["estimate_error"], want["estimate_error"]
    assert err.keys() == w.keys()
    for key in w:
        assert err[key] == pytest.approx(w[key], rel=1e-12, abs=0.0), key            # 3 x 0.0099 is not exact in binary
    assert err["commander_reads"] == "estimate" and err["pos_tau_s"] == w["pos_tau_s"]
    assert _cfg(THREE_SIGMA).estimate_error.pos_sigma_m == pytest.approx(0.0297)


@pytest.mark.parametrize("path", [MAIN, TRUE, THREE_SIGMA], ids=lambda p: p.name)
def test_each_file_says_why_and_is_noisy_by_the_rule(path):
    head = path.read_text().split("\n\n")[0]
    for word in ("R70", "PROPOSED", "EXPLORATORY", "ratio_1p15_tag_off.toml", "l26_landing_tag_1p15_err.toml",
                 "tests/test_r70_noise_default.py"):
        assert word in head, word
    assert noise_rule.game_file_noise_on(_toml(path))
    assert not noise_rule.game_file_noise_on(_toml(PARENT))


# ================================================================================================ the scan of the gate files
def test_every_gate_file_under_configs_follows_the_rule():
    """The scan the plan asks for, on the repository: the frozen files unchanged, every other gate file says
    position_noise, every .toml string resolves, and every game file of a "on" file has the noise on (or is listed)."""
    assert noise_rule.scan_gate_files(ROOT) == []
    found = {str(p.relative_to(ROOT)) for p in (ROOT / "configs").rglob(noise_rule.GATE_GLOB)}
    assert set(noise_rule.FROZEN_GATE_FILES) <= found and len(noise_rule.FROZEN_GATE_FILES) == 35


def _quiet_game() -> str:
    return "[game]\nobs_view = \"full\"\n\n[arena]\nwalls = \"keep_in\"\n"


def _noisy_game() -> str:
    return _quiet_game() + "\n[estimate_error]\nenabled = true\npos_sigma_m = 0.0099\npos_tau_s = 1.2\n"


def _root(tmp_path: Path, gate: str, name: str = "configs/new_gates.toml") -> Path:
    for rel, text in {"configs/noisy.toml": _noisy_game(), "configs/quiet.toml": _quiet_game(),
                      "params/p.toml": "gain = 1.0\n", name: gate}.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text)
    return tmp_path


def _scan(root: Path, frozen: dict | None = None) -> list[str]:
    return noise_rule.scan_gate_files(root, frozen={} if frozen is None else frozen)


GAMES = '[games]\nnoisy = { file = "configs/noisy.toml", sha256 = "x" }\n'


def test_a_new_gate_file_without_the_key_fails(tmp_path):
    problems = _scan(_root(tmp_path, "[run]\ntask = \"L2.9\"\n" + GAMES))
    assert problems == ["configs/new_gates.toml: no [run] position_noise (R70: every gate file written after R70 says "
                        "\"on\" or \"noiseless\")"]
    assert _scan(_root(tmp_path, '[run]\nposition_noise = "maybe"\n' + GAMES))[0].endswith("got 'maybe'")


def test_on_with_noisy_games_passes_and_a_noiseless_game_fails_unless_listed(tmp_path):
    assert _scan(_root(tmp_path, '[run]\nposition_noise = "on"\n' + GAMES)) == []
    quiet = GAMES + 'quiet = { file = "configs/quiet.toml", sha256 = "x" }\n'
    problems = _scan(_root(tmp_path, '[run]\nposition_noise = "on"\n' + quiet))
    assert problems == ["configs/new_gates.toml: game file configs/quiet.toml (games.quiet.file) has no position noise "
                        "and its [games] name is not in [run] noiseless_game_files (R70)"]
    listed = '[run]\nposition_noise = "on"\nnoiseless_game_files = ["quiet"]\n' + quiet
    assert _scan(_root(tmp_path, listed)) == []
    assert _scan(_root(tmp_path, '[run]\nposition_noise = "noiseless"\n' + quiet)) == []   # labelled INFO only


def test_a_game_file_named_outside_games_is_caught(tmp_path):
    for gate in ('[run]\nposition_noise = "on"\ngame_file = "configs/quiet.toml"\n',
                 '[run]\nposition_noise = "on"\nnoiseless_game_files = ["quiet"]\n[source]\ncells = [["a", '
                 '"configs/quiet.toml"]]\n',
                 '[run]\nposition_noise = "on"\n[deep.er]\nx = { y = ["configs/quiet.toml"] }\n'):
        problems = _scan(_root(tmp_path, gate))
        assert len(problems) == 1 and "game file configs/quiet.toml" in problems[0], gate   # no [games] name: no pass


def test_an_unresolvable_toml_string_fails_closed(tmp_path):
    problems = _scan(_root(tmp_path, '[run]\nposition_noise = "noiseless"\nother = "configs/missing.toml"\n'))
    assert problems == ["configs/new_gates.toml: run.other names configs/missing.toml, which does not resolve from "
                        "svg_training/ (R70 scan fails closed)"]
    bad = _root(tmp_path, '[run]\nposition_noise = "on"\nx = "configs/broken.toml"\n')
    (bad / "configs" / "broken.toml").write_text("not = = toml\n")
    assert "cannot be read as TOML" in _scan(bad)[0]


def test_a_nested_gate_file_is_scanned_as_a_gate_file(tmp_path):
    root = _root(tmp_path, '[run]\nposition_noise = "on"\n[source]\nskills_gates = "elsewhere/inner_gates.toml"\n')
    (root / "elsewhere").mkdir()
    (root / "elsewhere" / "inner_gates.toml").write_text('[run]\ntask = "x"\nfile = "configs/quiet.toml"\n')
    problems = _scan(root)
    assert problems == ["elsewhere/inner_gates.toml: no [run] position_noise (R70: every gate file written after R70 "
                        "says \"on\" or \"noiseless\")"]
    (root / "elsewhere" / "inner_gates.toml").write_text('[run]\nposition_noise = "on"\nfile = "configs/quiet.toml"\n')
    assert _scan(root) == ["elsewhere/inner_gates.toml: game file configs/quiet.toml (run.file) has no position noise "
                           "and its [games] name is not in [run] noiseless_game_files (R70)"]


def test_another_toml_is_followed_under_the_same_rule(tmp_path):
    root = _root(tmp_path, '[run]\nposition_noise = "on"\n[source]\ncells = "configs/cells.toml"\n')
    (root / "configs" / "cells.toml").write_text('rows = [["configs/quiet.toml"]]\nparams = "params/p.toml"\n')
    assert _scan(root) == ["configs/new_gates.toml: game file configs/quiet.toml (source.cells -> rows.0.0) has no "
                           "position noise and its [games] name is not in [run] noiseless_game_files (R70)"]


def test_a_frozen_file_that_changes_or_goes_fails(tmp_path):
    root = _root(tmp_path, "[run]\ntask = \"old\"\n", name="configs/old_gates.toml")
    sha = sweep.sha256_file(root / "configs" / "old_gates.toml")
    assert _scan(root, {"configs/old_gates.toml": sha}) == []                    # frozen: no key needed
    (root / "configs" / "old_gates.toml").write_text("[run]\ntask = \"old, edited\"\n")
    assert _scan(root, {"configs/old_gates.toml": sha}) == [
        f"configs/old_gates.toml: a frozen pre-R70 gate file changed (sha256 "
        f"{sweep.sha256_file(root / 'configs' / 'old_gates.toml')}, frozen {sha})"]
    assert _scan(root, {"configs/gone_gates.toml": sha})[0] == "configs/gone_gates.toml: a frozen pre-R70 gate file is missing"


# ================================================================================================ tier 2 (lead's addition)
def _physics_game(params: str) -> str:
    return _quiet_game() + f'\n[starling_layer]\nenabled = true\nbackend = "physics"\nphysics_params = "{params}"\n'


def _physics_root(tmp_path: Path, gate: str) -> Path:
    root = _root(tmp_path, gate)
    for name, pos, vel, att in (("on", 0.0099, 0.0, 0.0), ("off", 0.0, 0.0, 0.0), ("vel", 0.0, 0.022, 0.0),
                                ("att", 0.0, 0.0, 0.0027)):
        (root / "params" / f"phys_{name}.toml").write_text(
            f"[model]\nmass_kg = 0.5\nstate_error_pos_m = {pos}\nstate_error_pos_tau_s = 1.2\n"
            f"state_error_vel_mps = {vel}\nstate_error_vel_tau_s = 1.3\nstate_error_att_rad = {att}\n"
            f"state_error_att_tau_s = 2.0\n")
        (root / "configs" / f"phys_{name}.toml").write_text(_physics_game(f"params/phys_{name}.toml"))
    return root


def test_a_physics_backend_game_is_noisy_by_its_state_error(tmp_path):
    """Tier 2 refuses [estimate_error] (core/game_config.py); its noise is the physics file's state_error_* sigmas."""
    root = _physics_root(tmp_path, '[run]\nposition_noise = "on"\n')
    on, off = (_toml(root / "configs" / f"phys_{n}.toml") for n in ("on", "off"))
    assert noise_rule.game_file_noise_on(on, root) and not noise_rule.game_file_noise_on(off, root)
    for only in ("vel", "att"):                      # review item 4: POSITION sigma only, as tier 1's pos_sigma_m
        assert not noise_rule.game_file_noise_on(_toml(root / "configs" / f"phys_{only}.toml"), root), only
    assert not noise_rule.game_file_noise_on(_toml(PARENT), ROOT)                # fitted, no [estimate_error]
    nominal = _toml(PARENT)
    nominal["starling_layer"].update(backend="physics", physics_params="params/starling_physics_v1_nominal.toml")
    assert noise_rule.game_file_noise_on(nominal, ROOT)                          # L1.8's nominal state error
    nominal["starling_layer"]["physics_params"] = "params/starling_physics_v1.toml"
    assert not noise_rule.game_file_noise_on(nominal, ROOT)                      # every state_error_* 0


def test_a_physics_game_passes_with_state_error_and_fails_without_unless_listed(tmp_path):
    gate = '[run]\nposition_noise = "on"\n[cells]\ngame = "configs/phys_on.toml"\n'
    assert _scan(_physics_root(tmp_path, gate)) == []
    off = '[run]\nposition_noise = "on"\n[cells]\ngame = "configs/phys_off.toml"\n'
    assert _scan(_physics_root(tmp_path, off)) == [
        "configs/new_gates.toml: game file configs/phys_off.toml (cells.game) has no position noise and its [games] "
        "name is not in [run] noiseless_game_files (R70)"]
    listed = off.replace('"on"\n', '"on"\nnoiseless_game_files = ["configs/phys_off.toml"]\n', 1)   # a path, no [games]
    assert _scan(_physics_root(tmp_path, listed)) == []


def test_a_physics_game_whose_params_file_does_not_resolve_fails_closed(tmp_path):
    root = _root(tmp_path, '[run]\nposition_noise = "on"\nx = "configs/phys_gone.toml"\n')
    (root / "configs" / "phys_gone.toml").write_text(_physics_game("params/nowhere.toml"))
    assert _scan(root) == ["configs/new_gates.toml: game file configs/phys_gone.toml (run.x): its physics parameter "
                           "file params/nowhere.toml does not resolve or read (R70 scan fails closed)"]


def test_noiseless_game_files_may_name_paths(tmp_path):
    quiet = GAMES + 'quiet = { file = "configs/quiet.toml", sha256 = "x" }\n'
    by_path = '[run]\nposition_noise = "on"\nnoiseless_game_files = ["configs/quiet.toml"]\n' + quiet
    assert _scan(_root(tmp_path, by_path)) == []
    other = '[run]\nposition_noise = "on"\nnoiseless_game_files = ["configs/quiet.toml"]\nx = "configs/quiet.toml"\n'
    assert _scan(_root(tmp_path, other)) == []                                   # by path, wherever it is named


def test_a_physics_game_without_physics_params_reads_the_code_default(tmp_path):
    """Review item 3: an absent physics_params is StarlingLayerCfg's default (params/starling_physics_v0.toml)."""
    from svg_training.core.game_config import StarlingLayerCfg
    game = _toml(PARENT)
    game["starling_layer"]["backend"] = "physics"
    del game["starling_layer"]["physics_params"]
    default = StarlingLayerCfg().physics_params
    assert (ROOT / default).is_file()
    assert noise_rule.game_noise(game, ROOT) == (False, None)                     # v0 has no state error: noiseless
    root = tmp_path
    (root / default).parent.mkdir(parents=True)
    (root / default).write_text("[model]\nstate_error_pos_m = 0.01\n")
    assert noise_rule.game_noise(game, root) == (True, None)


def test_a_frozen_gate_file_named_by_a_new_one_is_checked_under_the_naming_rule():
    """Review item 2: configs/ste_l3/skills_gates.toml (frozen, noiseless games) named by an "on" gate file: its games
    are reported unless the naming file lists them by path."""
    frozen = "configs/ste_l3/skills_gates.toml"
    games = sorted({s for k, s in noise_rule.toml_strings(_toml(ROOT / frozen))
                    if noise_rule.is_game_file(_toml(ROOT / s)) and not noise_rule.game_file_noise_on(_toml(ROOT / s))})
    assert games                                                                  # it does play noiseless games
    import tempfile
    with tempfile.TemporaryDirectory(dir=ROOT / "configs") as tmp:
        gate = Path(tmp) / "probe_gates.toml"
        gate.write_text(f'[run]\nposition_noise = "on"\n[source]\nskills_gates = "{frozen}"\n')
        problems = noise_rule.scan_gate_file(gate, ROOT)
        assert problems and all("source.skills_gates -> " in p for p in problems)
        assert {p.split("game file ")[1].split(" (")[0] for p in problems} == set(games)
        listed = ", ".join(f'"{g}"' for g in games)
        gate.write_text(f'[run]\nposition_noise = "on"\nnoiseless_game_files = [{listed}]\n[source]\n'
                        f'skills_gates = "{frozen}"\n')
        assert noise_rule.scan_gate_file(gate, ROOT) == []
        gate.write_text(f'[run]\nposition_noise = "noiseless"\n[source]\nskills_gates = "{frozen}"\n')
        assert noise_rule.scan_gate_file(gate, ROOT) == []


# ================================================================================================ HG gate files (B2)
HG = ROOT / "configs" / "ste_hg"


def test_every_hg_gate_file_says_noise_on_and_plays_only_noisy_games():
    """R70 point 5 route 1 training (spec ste_learning/drafts/TRAIN_HG_SPEC.md section 5, build item B2): every
    ``configs/ste_hg/*_gates.toml`` says ``[run] position_noise = "on"``, lists no noiseless file, passes the scan, and
    the route 1 driver's own check (``ste/exploit.noise_problems``) finds nothing. The folder is written by build item
    B10; until then there is nothing to check, and once it exists it must hold gate files."""
    from svg_training.ste import exploit
    files = sorted(HG.glob("*_gates.toml")) if HG.is_dir() else []
    if HG.is_dir():
        assert files, f"{HG} holds no *_gates.toml"
    for path in files:
        run = _toml(path)["run"]
        assert run.get(noise_rule.POSITION_NOISE_KEY) == noise_rule.NOISE_ON, path.name
        assert noise_rule.NOISELESS_FILES_KEY not in run, path.name
        assert noise_rule.scan_gate_file(path, ROOT) == [], path.name
        assert exploit.noise_problems(exploit.load_gates(path)) == [], path.name
