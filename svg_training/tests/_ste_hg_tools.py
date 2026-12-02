"""Helpers of the HG (R70 point 5 route 1) tests: the real gate files (configs/ste_hg/, build item B10) cut down to a
CPU micro run, the same way configs/ste_l012/smoke_gates.toml cuts L0.12's file down. Only sizes change (device, games,
ticks, updates, reads, reserves); reference, game, players, seeds, recipe values not named here, controls and pool are
the real file's. Numbers of a micro run test the code path, never a result."""
import json
import re
from pathlib import Path

from svg_training.ste import exploit, shared

HG = exploit.ROOT / "configs" / "ste_hg"
GATES = {"2v1": HG / "route1_2v1_gates.toml", "4v3": HG / "route1_4v3_gates.toml"}

MICRO_GAMES, MICRO_ROLLOUTS, MICRO_EVAL, MICRO_TICKS = 16, 2, 8, 60
PER_UPDATE = MICRO_ROLLOUTS * 12 * MICRO_GAMES          # rollouts x decision_ticks (the recipe's 12) x games


def set_line(text: str, key: str, value: str, first: str = r"[^\n]*") -> str:
    """Replace the one line ``key = <first>...`` (start of a line) by ``key = value``; fails unless exactly one."""
    pattern = re.compile(rf"^{re.escape(key)} = {first}$", re.MULTILINE)
    found = pattern.findall(text)
    assert len(found) == 1, (key, found)
    return pattern.sub(f"{key} = {value}", text, count=1)


def micro_text(size: str, updates: int = 3, reads: str = "[1, 2, 3]", half_read: int = 3, **extra: str) -> str:
    """The real gate file of ``size`` cut to a CPU micro run of ``updates`` updates, run 0 read at ``reads``."""
    text = GATES[size].read_text()
    text = set_line(text, "device", '"cpu"')
    text = set_line(text, "eval_games", str(MICRO_EVAL))
    text = set_line(text, "ticks_cap", str(MICRO_TICKS))
    text = set_line(text, "curve_games", "4")
    text = set_line(text, "num_games", str(MICRO_GAMES), first=r"16384[^\n]*")      # [trainer], not [pilot]
    text = set_line(text, "rollouts", str(MICRO_ROLLOUTS))
    text = set_line(text, "game_steps_per_run", str(updates * PER_UPDATE))
    text = set_line(text, "curve_every_updates", "1")
    text = set_line(text, "final_reserve_s", "1")
    text = set_line(text, "clip_reserve_s", "1")
    text = set_line(text, "reads", reads)
    text = set_line(text, "half_read", str(half_read))
    text = set_line(text, "read_games", str(MICRO_EVAL))
    for key, value in extra.items():
        text = set_line(text, key, value)
    return text


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def pilot_json(folder: Path) -> Path:
    """A pilot.json for a Guard run or a Guard run 0 (the Guard recipe is T41's: the pilot is named, not read)."""
    return write(folder / "pilot.json", json.dumps({"strike_recipe": {"recipe": None, "note": "no Strike probes"}}))


def scratch_shared(monkeypatch, tmp: Path) -> None:
    monkeypatch.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    monkeypatch.setenv(shared.LEGACY_LOGS_ENV, "")
