"""Helpers of the HG (R70 point 5 route 1) tests: the real gate files (configs/ste_hg/, build item B10) cut down to a
CPU micro run, the same way configs/ste_l012/smoke_gates.toml cuts L0.12's file down. Only sizes change (device, games,
ticks, updates, reads, reserves); reference, game, players, seeds, recipe values not named here, controls and pool are
the real file's. Numbers of a micro run test the code path, never a result.

The held line (spec section 21, D1): ``micro_text`` fills ``[hg] held_line`` with a synthetic held-12 file of the micro
game count (``held_file``: every cell at every game held, so the closed-loop marks stay the lower and every mark is the
real file's), since the real file's FILL mark refuses run 0 and the runs; ``held=False`` keeps the FILL mark."""
import hashlib
import json
import re
import tempfile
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


def held_doc(size: str, games: int = MICRO_EVAL, held: dict | None = None, top: dict | None = None) -> dict:
    """A held line in B12's result format (``scripts/ste_hg_held_line.py``; spec section 21, D1) for the real gate file
    of ``size``: every cell the line needs (``exploit.held_line_cells``) at ``held[(guard, strike)]`` holds of ``games``
    (default: all of them); ``top`` replaces top-level keys (a broken file for the refusal tests)."""
    gates = exploit.load_gates(GATES[size])
    game = next(iter(gates.games.values()))
    held = held or {}
    cells = [{"guard": g, "strike": s, "held": {"k": int(held.get((g, s), games)), "n": games}}
             for g, s in exploit.held_line_cells(gates)]
    doc = {"kind": exploit.HELD_LINE_KIND, "complete": True, "size": size, "games": games,
           "hold_ticks": int(gates.trainer["decision_ticks"]), "position_noise": "on",
           "reference_sha256": gates.reference["sha256"], "start_sha256": gates.reference["start_sha256"],
           "game": {"file": game.file, "sha256": game.sha256},
           "controls": {"ctl_hold1_band": {"status": "PASS", "detail": "synthetic (tests)"}}, "cells": cells}
    doc.update(top or {})
    return doc


def held_file(folder: Path, size: str, games: int = MICRO_EVAL, held: dict | None = None,
              top: dict | None = None) -> Path:
    """``held_doc`` written to ``folder``/held12_<size>.json."""
    return write(Path(folder) / f"held12_{size}.json", json.dumps(held_doc(size, games, held, top), indent=1) + "\n")


def with_held(text: str, path: Path, sha256: str | None = None) -> str:
    """The gate text with ``[hg] held_line`` naming ``path`` and pinning ``sha256`` (default: the file's own)."""
    sha = sha256 or hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return set_line(text, "held_line", f'{{ file = "{path}", sha256 = "{sha}" }}')


def micro_text(size: str, updates: int = 3, reads: str = "[1, 2, 3]", half_read: int = 3, held: bool = True,
               **extra: str) -> str:
    """The real gate file of ``size`` cut to a CPU micro run of ``updates`` updates, run 0 read at ``reads``; with
    ``held``, its held line filled with a synthetic file (``held_file``, in a fresh temporary folder)."""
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
    if held:
        text = with_held(text, held_file(Path(tempfile.mkdtemp(prefix="hg_held_")), size))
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
