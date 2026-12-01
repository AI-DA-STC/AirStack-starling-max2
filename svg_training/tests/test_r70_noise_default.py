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
