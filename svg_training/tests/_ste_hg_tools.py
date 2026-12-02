"""Helpers of the HG (R70 point 5 route 1) tests: the real gate files (configs/ste_hg/, build item B10) cut down to a
CPU micro run, the same way configs/ste_l012/smoke_gates.toml cuts L0.12's file down. Only sizes change (device, games,
ticks, updates, reads, reserves); reference, game, players, seeds, recipe values not named here, controls and pool are
the real file's. Numbers of a micro run test the code path, never a result.

The held line (spec section 21, D1): ``micro_text`` fills ``[hg] held_line`` with a synthetic held-12 file of the micro
game count (``held_file``: every cell at every game held, so the closed-loop marks stay the lower and every mark is the
real file's); ``held=False`` puts the held line's FILL mark back (the state B12 runs in, before the FILL).

The FILL (spec section 21 D1-D3, 2 Dec 2026) filled the real files: ``unfilled_text`` puts the FILL marks back into a
copy of a real file (the pre-FILL state), so the refusals of unfilled marks stay tested."""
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


# The pre-FILL marks of exploit.PILOT_FILLS (spec section 20).
PILOT_UNFILL = {"game_steps_per_run": '"FILL_GAME_STEPS"', "reads": '"FILL_RUN0_READS"',
                "half_read": '"FILL_RUN0_HALF_READ"'}
HELD_UNFILL = "FILL_HELD12_SHA"                              # the pre-FILL mark of exploit.HELD_FILLS (section 21 D1)


def unfill_held(text: str, size: str) -> str:
    """The gate text with ``[hg] held_line`` back at its pre-FILL value: the committed file named, its sha256 a mark."""
    return set_line(text, "held_line", f'{{ file = "configs/ste_hg/held12_{size}.json", sha256 = "{HELD_UNFILL}" }}')


def unfilled_text(size: str, pilot: bool = True, held: bool = True, text: str | None = None) -> str:
    """The real gate file of ``size`` (or ``text``) with the FILL marks put back, as it stood before the FILL: the
    pilot's three (``pilot``) and the held line's sha256 (``held``)."""
    text = GATES[size].read_text() if text is None else text
    if pilot:
        for key, mark in PILOT_UNFILL.items():
            text = set_line(text, key, mark)
    return unfill_held(text, size) if held else text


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
               source: Path | None = None, **extra: str) -> str:
    """The real gate file of ``size`` (or ``source``, another gate file of that size: decision 6 = B's shaped file) cut
    to a CPU micro run of ``updates`` updates, run 0 read at ``reads``; with ``held``, its held line filled with a
    synthetic file (``held_file``, in a fresh temporary folder); without, its held line's sha256 a FILL mark
    (``unfill_held``)."""
    text = (source or GATES[size]).read_text()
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
        return with_held(text, held_file(Path(tempfile.mkdtemp(prefix="hg_held_")), size))
    return unfill_held(text, size)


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
