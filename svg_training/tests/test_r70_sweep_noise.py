"""STE task L2.8a Position noise on by default (owner ruling R70 point 1) in the sweep gate format, and L2.8c's control
kind ``cell_count_band`` (task plan ste_learning/drafts/HG_TASK_PLAN.md, "L2.8a" rule items 1-3 and "L2.8c" item 1).

Checked here (CPU only, a few 3-game batches of a few ticks: the code path, never a result):
- ``[run] position_noise`` ("on" | "noiseless") and ``[run] noiseless_game_files`` are optional: every sweep gate file
  that existed before R70 still loads unchanged (their sha256 is frozen by tests/test_r70_noise_default.py);
- a bad value, an unknown name, the list without "on", or a sweep / sensitivity group playing a listed noiseless game:
  the gate file is refused (the driver's exit 2, as any bad gate file); with "on", a noiseless game file in [games]
  that is not listed: refused before any game;
- the driver writes the position-noise setting, the noiseless control groups and, for "noiseless", the label
  "noiseless (R70): INFO only" into the meta and the results' title;
- ``cell_count_band``: a one-cell control group whose hold count must lie in [expect_min, expect_max]; outside, the
  control fails and the run stops (exit 6).
"""
from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path

import numpy as np
import pytest

from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.ste import exploit, noise_rule, shared, sweep
from svg_training.ste.run_contract import EXIT_CONTROL_FAILED, EXIT_DONE, EXIT_REFUSED

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_sweep_l011 as driver  # noqa: E402

L2 = ROOT / "configs" / "ste_l2"
T114 = L2 / "ratio_test_gates.toml"
NOISY = "configs/ste_l2/blocking_1p15_noise.toml"
QUIET = "configs/ste_l2/ratio_1p15_tag_off.toml"
SEP = "# ------------------------------------------------------------------------------------------------ the cut"


def _sweep_format(path: Path) -> bool:
    data = tomllib.loads(path.read_text())
    return "groups" in data and "shortlist" in data


def _game(name: str, file: str) -> str:
    return f'{name} = {{ file = "{file}", sha256 = "{exploit.sha256_file(ROOT / file)}" }}\n'


def _gates(tmp_path: Path, groups: str, protected: list[str], run_extra: str = "", games: str | None = None,
           name: str = "g.toml") -> Path:
    """T114's gate file at test sizes (CPU, 3 games a cell, 120-tick cap) with other [games], groups and [run] keys."""
    text = T114.read_text()
    head, rest = text.split("[[groups]]", 1)
    tail = SEP + rest.split(SEP, 1)[1]
    if games is not None:
        head = re.sub(r"\[games\]\n(#[^\n]*\n)*(\w+ = \{[^\n]*\}\n)+", "[games]\n" + games, head)
    head = head.replace('require_projection = true', 'require_projection = false' + run_extra)
    tail = re.sub(r"protected = \[[^\]]*\]", "protected = [" + ", ".join(f'"{p}"' for p in protected) + "]", tail)
    tail = re.sub(r"candidates = \[[^\]]*\]", "candidates = []", tail)
    tail = re.sub(r"max_variants = \d+", "max_variants = 0", tail)
    tail = re.sub(r'group = "r3v3"', f'group = "{protected[-1]}"', tail)
    text = head + groups + "\n" + tail
    for old, new in {'device = "cuda"': 'device = "cpu"', "games_per_cell = 1000": "games_per_cell = 3",
                     "ticks_cap = 2400                   # = the game": "ticks_cap = 120   # smoke",
                     "cap_check_every_ticks = 100": "cap_check_every_ticks = 2"}.items():
        assert old in text, old
        text = text.replace(old, new)
    out = tmp_path / name
    out.write_text(text)
    return out


def _group(name: str, role: str, game: str, size: str = "1v1", guards="[\"zero\"]", strikes="[\"zero\"]",
           extra: str = "", ticks: int = 3) -> str:
    kind = 'control = "stand_still_never_reaches"\n' if role == "control" and "control =" not in extra else ""
    level = 'factor = "f"\nlevel = "l"\n' if role in ("sweep", "sensitivity") else ""
    return (f'[[groups]]\nname = "{name}"\nrole = "{role}"\n{kind}{level}game = "{game}"\nsize = "{size}"\n'
            f"guards = {guards}\nstrikes = {strikes}\n{extra}ticks = {ticks}\n\n")


GAMES = _game("noisy", NOISY) + _game("quiet", QUIET)


def _run(tmp_path: Path, gates: Path, run: str = "run") -> int:
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp_path / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    try:
        return driver.main(["--gates", str(gates), "--run-dir", str(tmp_path / run), "--cap-h", "1", "--no-clips"])
    finally:
        mp.undo()


# ================================================================================================ the pre-R70 files
def test_every_pre_r70_sweep_gate_file_still_loads_unchanged():
    every = sorted((ROOT / "configs").rglob("*gates*.toml"))
    pre = [p for p in every if str(p.relative_to(ROOT)) in noise_rule.FROZEN_GATE_FILES]
    assert len(pre) == len(noise_rule.FROZEN_GATE_FILES) == 35                   # every frozen file is still there
    swept = [p for p in pre if _sweep_format(p)]
    assert len(swept) == 8                                                       # the other 27 have their own loaders
    for path in swept:
        gates = sweep.load_gates(path)
        assert noise_rule.POSITION_NOISE_KEY not in gates.run and noise_rule.NOISELESS_FILES_KEY not in gates.run
        assert sweep.position_noise(gates) is None and sweep.noiseless_control_groups(gates) == []


# ================================================================================================ the keys
def test_the_two_keys_load_and_are_checked(tmp_path):
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "noisy")
    ok = sweep.load_gates(_gates(tmp_path, groups, ["ctl", "base"],
                                 '\nposition_noise = "on"\nnoiseless_game_files = ["quiet"]', GAMES))
    assert sweep.position_noise(ok) == "on" and sweep.noiseless_control_groups(ok) == ["ctl"]
    assert sweep.load_gates(_gates(tmp_path, groups, ["ctl", "base"], '\nposition_noise = "noiseless"',
                                   GAMES)).run["position_noise"] == "noiseless"
    for extra, words in (('\nposition_noise = "yes"', "position_noise"),
                         ('\nposition_noise = true', "position_noise"),
                         ('\nposition_noise = "on"\nnoiseless_game_files = ["nope"]', "not a [games] name or file"),
                         ('\nposition_noise = "on"\nnoiseless_game_files = "quiet"', "list"),
                         ('\nnoiseless_game_files = ["quiet"]', 'needs position_noise = "on"'),
                         ('\nposition_noise = "noiseless"\nnoiseless_game_files = ["quiet"]',
                          'needs position_noise = "on"')):
        with pytest.raises(ValueError, match=re.escape(words)):
            sweep.load_gates(_gates(tmp_path, groups, ["ctl", "base"], extra, GAMES))


@pytest.mark.parametrize("role", ["sweep", "sensitivity"])
def test_a_non_control_group_playing_a_listed_noiseless_game_is_refused(tmp_path, role):
    extra = "strike_start_dz_m = 0.001\n" if role == "sensitivity" else ""
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "noisy") + _group("bad", role, "quiet",
                                                                                            extra=extra)
    gates = _gates(tmp_path, groups, ["ctl", "base", "bad"],
                   '\nposition_noise = "on"\nnoiseless_game_files = ["quiet"]', GAMES)
    with pytest.raises(ValueError, match=r"group bad .*noiseless game 'quiet'.*R70"):
        sweep.load_gates(gates)
    assert _run(tmp_path, gates) == EXIT_REFUSED and not (tmp_path / "run" / "cells").exists()


def test_an_on_file_naming_an_unlisted_noiseless_game_is_refused_before_any_game(tmp_path, capsys):
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "noisy")
    gates = _gates(tmp_path, groups, ["ctl", "base"], '\nposition_noise = "on"', GAMES)
    loaded = sweep.load_gates(gates)                                             # the structure is fine
    assert sweep.noise_problems(loaded) == [f"game quiet ({QUIET}) has no position noise ([estimate_error] off) and "
                                            f"is not in [run] noiseless_game_files (R70)"]
    assert _run(tmp_path, gates) == EXIT_REFUSED and not (tmp_path / "run" / "cells").exists()
    assert "noiseless_game_files" in capsys.readouterr().err
    noiseless = _gates(tmp_path, groups, ["ctl", "base"], '\nposition_noise = "noiseless"', GAMES, "n.toml")
    assert sweep.noise_problems(sweep.load_gates(noiseless)) == []               # "noiseless" names any file


def test_the_driver_runs_the_scan_on_the_gate_file(tmp_path, capsys):
    """A .toml string outside [games] (here in [read], which the driver otherwise ignores) is caught before any game."""
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "noisy")
    gates = _gates(tmp_path, groups, ["ctl", "base"], '\nposition_noise = "on"\nnoiseless_game_files = ["quiet"]',
                   GAMES)
    gates.write_text(gates.read_text().replace("[read]\n", f'[read]\nside_game = "{QUIET}"\n'))
    assert sweep.noise_problems(sweep.load_gates(gates)) == []                   # [games] alone is fine
    assert _run(tmp_path, gates) == EXIT_REFUSED and not (tmp_path / "run" / "cells").exists()
    assert f"game file {QUIET} (read.side_game) has no position noise" in capsys.readouterr().err


# ================================================================================================ meta and title
def test_the_driver_writes_the_setting_and_the_noiseless_controls_into_the_meta(tmp_path):
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "noisy")
    gates = _gates(tmp_path, groups, ["ctl", "base"], '\nposition_noise = "on"\nnoiseless_game_files = ["quiet"]',
                   GAMES)
    assert _run(tmp_path, gates) == EXIT_DONE
    result = json.loads((tmp_path / "run" / "results.json").read_text())
    meta = result["meta"]
    assert meta["position_noise"] == "on" and meta["noiseless_game_files"] == ["quiet"]
    assert meta["noiseless_control_groups"] == ["ctl"] and meta["noise_label"] is None
    md = (tmp_path / "run" / "results.md").read_text()
    assert noise_rule.NOISELESS_LABEL not in md and "Noiseless control groups (R70): ctl" in md
    lines = md.splitlines()
    assert lines[lines.index("## Controls (read these first)") - 2].startswith("Position noise (R70): on.")


def test_a_noiseless_run_is_labelled_info_only(tmp_path):
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "quiet")
    gates = _gates(tmp_path, groups, ["ctl", "base"], '\nposition_noise = "noiseless"', GAMES)
    assert _run(tmp_path, gates) == EXIT_DONE
    result = json.loads((tmp_path / "run" / "results.json").read_text())
    assert result["meta"]["noise_label"] == noise_rule.NOISELESS_LABEL == "noiseless (R70): INFO only"
    assert result["noise_label"] == noise_rule.NOISELESS_LABEL
    title = (tmp_path / "run" / "results.md").read_text().splitlines()[0]
    assert title == f"# L2.7 scripted screen (INFO): results [{noise_rule.NOISELESS_LABEL}]"   # older asserts still hold


def test_a_new_gate_file_without_the_key_is_refused(tmp_path, capsys):
    """Review item 1: the driver scans every gate file it is given; one without [run] position_noise is refused unless
    it is a frozen pre-R70 file (path and sha256)."""
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "quiet")
    gates = _gates(tmp_path, groups, ["ctl", "base"], "", GAMES)
    assert _run(tmp_path, gates) == EXIT_REFUSED and not (tmp_path / "run" / "cells").exists()
    assert "no [run] position_noise" in capsys.readouterr().err


def test_a_frozen_gate_file_still_passes_the_noise_check():
    for rel in ("configs/ste_l2/ratio_test_gates.toml", "configs/ste_l2/ratio_t70_replay_gates.toml",
                "configs/ste_l011/gates.toml"):
        assert rel in noise_rule.FROZEN_GATE_FILES
        assert driver.noise_refusal(ROOT / rel, sweep.load_gates(ROOT / rel)) is None
    cpu = ROOT / "configs/ste_l2/ratio_t70_replay_gates.toml"                    # the whole pre-flight, on the CPU
    args = driver.parse(["--gates", str(cpu), "--run-dir", "/nonexistent/run", "--cap-h", "1"])
    assert driver.preflight(args, sweep.load_gates(cpu)) is None


# ================================================================================================ control cell_count_band (L2.8c)
def _band(name: str = "k1", guards='["zero"]', strikes='["strike_straight"]', lo: int = 0, hi: int = 0,
          size: str = "1v1", ticks: int = 200, game: str = "reach") -> str:
    return (f'[[groups]]\nname = "{name}"\nrole = "control"\ncontrol = "cell_count_band"\ngame = "{game}"\n'
            f'size = "{size}"\nguards = {guards}\nstrikes = {strikes}\nexpect_min = {lo}\nexpect_max = {hi}\n'
            f"ticks = {ticks}\n\n")


BAND_GAMES = GAMES + _game("reach", "configs/ste_l011/zone_2p4_tag_off.toml")
BAND_ON = '\nposition_noise = "on"\nnoiseless_game_files = ["reach", "quiet"]'   # K1-like: a control on noiseless files


def test_the_band_check_on_synthetic_outcomes():
    holds_3 = np.array([GUARD_WIN, GUARD_WIN, STRIKE_WIN, GUARD_WIN, STRIKE_WIN])
    assert sweep.check_cell_count_band(holds_3, 3, 3) == (True, "3 holds in 5 games, band 3-3")
    assert sweep.check_cell_count_band(holds_3, 0, 5)[0] and sweep.check_cell_count_band(holds_3, 2, 4)[0]
    assert sweep.check_cell_count_band(holds_3, 4, 5) == (False, "3 holds in 5 games, outside the band 4-5")
    assert sweep.check_cell_count_band(holds_3, 0, 2) == (False, "3 holds in 5 games, outside the band 0-2")
    unfinished = np.array([GUARD_WIN, RUNNING, STRIKE_WIN])
    assert sweep.check_cell_count_band(unfinished, 0, 3) == (False, "1 of 3 games unfinished: the count cannot be read")
    assert sweep.check_cell_count_band(np.array([], dtype=np.int64), 0, 0)[0] is False   # no game is no count


def test_the_band_group_loads_with_its_own_keys_and_one_cell(tmp_path):
    base = _group("base", "sweep", "noisy")
    gates = sweep.load_gates(_gates(tmp_path, _band(lo=0, hi=2) + base, ["k1", "base"], "", BAND_GAMES))
    spec = gates.group("k1")
    assert spec.control == "cell_count_band" and (spec.expect_min, spec.expect_max) == (0, 2)
    assert [len(p.cells) for p in sweep.build_plan(gates) if p.spec.name == "k1"] == [1]
    for group, words in ((_band(guards='["zero", "guard_mirror"]'), "exactly one cell"),
                         (_band(guards='"all"'), "exactly one cell"),
                         (_band(strikes='["strike_sacrifice"]'), "exactly one cell"),   # a one-Strike duplicate: none
                         (_band(lo=2, hi=1), "expect_min <= expect_max"),
                         (_band(lo=-1, hi=1), "expect_min <= expect_max"),
                         (_band(lo=0, hi=4), "games_per_cell"),
                         (_band().replace("expect_min = 0\n", ""), "missing key(s)"),
                         (_band().replace("expect_min = 0\n", "expect_min = 0.5\n"), "whole numbers"),
                         (_band() .replace('control = "cell_count_band"\n', 'control = "zero_tags"\n'), "unknown key(s)")):
        with pytest.raises(ValueError, match=re.escape(words)):
            sweep.load_gates(_gates(tmp_path, group + base, ["k1", "base"], "", BAND_GAMES))


def test_a_count_inside_the_band_passes_and_outside_stops_the_run(tmp_path):
    base = _group("base", "sweep", "noisy")
    ok = _gates(tmp_path, _band(lo=0, hi=0) + base, ["k1", "base"], BAND_ON, BAND_GAMES, "ok.toml")
    assert _run(tmp_path, ok, "ok") == EXIT_DONE                                 # still Guards: every game a reach
    controls = json.loads((tmp_path / "ok" / "controls.json").read_text())
    assert controls["k1"] == {"status": "PASS", "control": "cell_count_band", "detail": "0 holds in 3 games, band 0-0"}
    bad = _gates(tmp_path, _band(lo=1, hi=3) + base, ["k1", "base"], BAND_ON, BAND_GAMES, "bad.toml")
    assert _run(tmp_path, bad, "bad") == EXIT_CONTROL_FAILED                     # before the sweep group is played
    controls = json.loads((tmp_path / "bad" / "controls.json").read_text())
    assert controls["k1"]["status"] == "FAIL" and "outside the band 1-3" in controls["k1"]["detail"]
    assert not (tmp_path / "bad" / "cells" / "base__b00.json").exists()


def test_noiseless_game_files_may_name_a_games_file_by_path(tmp_path):
    groups = _group("ctl", "control", "quiet") + _group("base", "sweep", "noisy")
    gates = _gates(tmp_path, groups, ["ctl", "base"], f'\nposition_noise = "on"\nnoiseless_game_files = ["{QUIET}"]',
                   GAMES)
    loaded = sweep.load_gates(gates)
    assert sweep.noiseless_control_groups(loaded) == ["ctl"] and sweep.noise_problems(loaded) == []
    bad = _group("ctl", "control", "quiet") + _group("base", "sweep", "quiet")
    with pytest.raises(ValueError, match=r"group base .*noiseless game 'quiet'"):
        sweep.load_gates(_gates(tmp_path, bad, ["ctl", "base"],
                                f'\nposition_noise = "on"\nnoiseless_game_files = ["{QUIET}"]', GAMES, "b.toml"))
    with pytest.raises(ValueError, match="not a \\[games\\] name or file"):
        sweep.load_gates(_gates(tmp_path, groups, ["ctl", "base"],
                                '\nposition_noise = "on"\nnoiseless_game_files = ["configs/x.toml"]', GAMES, "c.toml"))
