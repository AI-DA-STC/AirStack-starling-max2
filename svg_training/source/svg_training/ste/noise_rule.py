"""STE task L2.8a Position noise on by default (owner ruling R70 point 1, 1 Dec 2026: "noise only in gated runs; unit
tests stay noiseless"; task plan ste_learning/drafts/HG_TASK_PLAN.md, "L2.8a").

The rule: every run with a gate file plays a game file whose ``[estimate_error]`` is on (tier 1's position noise). A
gated run without noise says so in its gate file (``[run] position_noise = "noiseless"``) and is labelled
:data:`NOISELESS_LABEL`, INFO only.

- :func:`game_file_noise_on`: a game file's table has the position noise on (``[estimate_error] enabled = true`` and
  ``pos_sigma_m`` above 0).
- :func:`is_game_file`: a TOML table is a game file (it has ``[game]`` and ``[arena]``).
"""
from __future__ import annotations

POSITION_NOISE_KEY = "position_noise"          # [run] position_noise, optional in a sweep gate file (ste/sweep.py)
NOISELESS_FILES_KEY = "noiseless_game_files"   # [run] noiseless_game_files: [games] names a "on" file may still play
NOISE_ON, NOISELESS = "on", "noiseless"
POSITION_NOISE_VALUES = (NOISE_ON, NOISELESS)
NOISELESS_LABEL = "noiseless (R70): INFO only"


def is_game_file(table: dict) -> bool:
    """A complete game file (``core/game_config.load_game_cfg``) has ``[game]`` and ``[arena]``."""
    return isinstance(table, dict) and isinstance(table.get("game"), dict) and isinstance(table.get("arena"), dict)


def game_file_noise_on(table: dict) -> bool:
    """True when the game file's ``[estimate_error]`` is enabled with a position sigma above 0 (tier 1's position noise
    reaches the drone, ``core/game_config.EstimateErrorCfg``); absent, disabled or a zero sigma is noiseless."""
    err = table.get("estimate_error") if isinstance(table, dict) else None
    if not isinstance(err, dict) or err.get("enabled") is not True:
        return False
    sigma = err.get("pos_sigma_m", 0)
    return isinstance(sigma, (int, float)) and not isinstance(sigma, bool) and sigma > 0
