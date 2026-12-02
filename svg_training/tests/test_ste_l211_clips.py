"""STE task L2.11: ``scripts/ste_l211_clips.py`` (spec ste_learning/drafts/L2_11_SPEC.md builder item 4): the pick rule on
arrays, and end to end on two small runs the real driver plays on the CPU (4v3 and its same-seed replay, one cell, 4
games, on test-only copies of the N = 1 and N = 20 main games cut to 100-tick games so a hold is a time-out that
finishes): the picks, the replay checked equal to both records, and the 3-D tool's own loader accepting the pick
file(s). Observed in the training simulator."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.ste import shared, sweep
from svg_training.ste.run_contract import EXIT_DONE

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_clips3d_picks as c3  # noqa: E402
import ste_l211_clips as clips  # noqa: E402
import ste_sweep_l011 as driver  # noqa: E402

H, R = GUARD_WIN, STRIKE_WIN


# ================================================================================================ the pick rule
def test_a_dwell_save_its_first_win_and_the_same_game_from_t123():
    at_n = np.array([R, H, H, R, H])
    at_1 = np.array([R, H, R, R, R])                                   # game 2: held at N, won at N = 1 -> (a)
    picks = clips.pick_games(at_n, at_1)
    assert [(p["pick"], p["run"], p["game"], p["fallback"]) for p in picks] ==         [("a", "n", 2, False), ("b", "n", 0, False), ("c", "1", 2, False)]


def test_a_clock_clipped_save_is_not_a_dwell_save():
    """3 Dec 2026 (R76 (c), the lead): a game won at N = 1 so late that N - 1 more ticks pass the clock is held at N by
    the clock, not the dwell; (a) skips it. Game 1 won at tick 2382 (+ 19 > 2400): skipped; game 2 at tick 115: (a)."""
    at_n, at_1 = np.array([R, H, H]), np.array([R, R, R])
    end_1 = np.array([50, 2382, 115])
    picks = clips.pick_games(at_n, at_1, end_1=end_1, n_ticks=20, ticks_cap=2400)
    assert [(p["pick"], p["game"], p["fallback"]) for p in picks] == [("a", 2, False), ("b", 0, False), ("c", 2, False)]
    assert "clock" in picks[0]["rule"]
    only_clipped = clips.pick_games(np.array([R, H]), np.array([R, R]), end_1=np.array([50, 2390]), n_ticks=20,
                                    ticks_cap=2400)
    assert [(p["pick"], p["game"], p["fallback"]) for p in only_clipped] == [("a", 1, True), ("b", 0, False), ("c", 1, True)]


def test_no_dwell_save_falls_back_to_the_first_hold_and_c_follows_it():
    picks = clips.pick_games(np.array([R, H, H]), np.array([R, H, H]))
    assert [(p["pick"], p["run"], p["game"], p["fallback"]) for p in picks] ==         [("a", "n", 1, True), ("b", "n", 0, False), ("c", "1", 1, True)]


def test_no_hold_gives_b_only_and_nothing_gives_nothing():
    assert [(p["pick"], p["game"]) for p in clips.pick_games(np.array([R, R]), np.array([R, R]))] == [("b", 0)]
    assert clips.pick_games(np.array([RUNNING, RUNNING]), np.array([R, R])) == []


# ================================================================================================ end to end (CPU)

def _gates(tmp: Path, n: int, guards: list[str], strikes: list[str], ticks: int = 100, games: int = 4) -> Path:
    """A minimal gate file of the N run (n = 1: L2.9's file): r4v3 + its same-seed replay, the given scripts, ``games``
    games a cell, CPU, on a test-only copy of the main game cut to ``ticks``-tick games (so holds finish: a hold is a
    time-out)."""
    L2 = ROOT / "configs" / "ste_l2"
    src_game = L2 / ("blocking_1p15_noise.toml" if n == 1 else f"blocking_1p15_noise_dwell{n}.toml")
    game = tmp / f"game_n{n}.toml"
    text = src_game.read_text()
    assert "game_steps = 2400" in text
    game.write_text(text.replace("game_steps = 2400", f"game_steps = {ticks}", 1))
    src = (L2 / ("ratio_noise_gates.toml" if n == 1 else f"dwell_n{n}_gates.toml")).read_text()
    head, rest = src.split("\n[[groups]]\n", 1)
    tail = rest[rest.index("\n# ------------------------------------------------------------------------------------------------ the cut"):]
    sha = hashlib.sha256(game.read_bytes()).hexdigest()
    head = re.sub(r'^blocking = \{ file = "[^"]+", sha256 = "[0-9a-f]+" \}$', f'blocking = {{ file = "{game}", sha256 = "{sha}" }}', head, flags=re.M)
    head = re.sub(r'^blocking_(true|3sigma) = .*\n', "", head, flags=re.M)
    head = re.sub(r'^guards = \[.*\]$', 'guards = ' + json.dumps(guards), head, count=1, flags=re.M)
    head = re.sub(r'^strikes = \[.*\]$', 'strikes = ' + json.dumps(strikes), head, count=1, flags=re.M)
    head = re.sub(r'^one_strike_duplicates = .*$', 'one_strike_duplicates = []', head, flags=re.M)
    head = re.sub(r'^z_up_info = .*$', 'z_up_info = []', head, flags=re.M)
    for old, new in {'device = "cuda"': 'device = "cpu"', "games_per_cell = 1000": f"games_per_cell = {games}",
                     "ticks_cap = 2400": f"ticks_cap = {ticks}", "cap_check_every_ticks = 100": "cap_check_every_ticks = 2"}.items():
        assert old in head, old
        head = head.replace(old, new)
    groups = ('\n[[groups]]\nname = "r4v3"\nrole = "sweep"\nfactor = "team size"\nlevel = "4v3 test"\ngame = "blocking"\n'
              'size = "4v3"\nguards = "all"\nstrikes = "all"\n\n[[groups]]\nname = "ctl_same_seed"\nrole = "control"\n'
              'control = "same_seed_twice"\nof_group = "r4v3"\nof_batch = 0\n')
    tail = re.sub(r'^protected = \[.*\]$', 'protected = ["r4v3", "ctl_same_seed"]', tail, flags=re.M)
    tail = re.sub(r'^candidates = \[.*\]$', 'candidates = ["r4v3"]', tail, flags=re.M)
    tail = re.sub(r'^max_variants = .*$', 'max_variants = 1', tail, flags=re.M)
    tail = re.sub(r'^cells = \[\[.*\]\]$', 'cells = ' + json.dumps([[guards[0], strikes[0]]]), tail, flags=re.M)
    tail = re.sub(r'^group = "r[0-9]v[0-9]"$', 'group = "r4v3"', tail, flags=re.M)
    tail = re.sub(r'^late_info = .*\n', '', tail, flags=re.M)              # optional; the scripts here have no late ones
    lines = []
    in_proj = False
    for line in tail.split("\n"):
        if line.startswith("[projection.seconds_per_batch_tick]"):
            in_proj = True
            lines += [line, '"4v3" = 0.05']
            continue
        if in_proj and line.startswith('"'):
            continue
        if line.startswith("["):
            in_proj = False
        lines.append(line)
    out = tmp / f"clips_n{n}_gates.toml"
    out.write_text(head + "\n" + groups + "\n".join(lines))
    return out


def _pair(tmp_path_factory, name, guards, strikes):
    tmp = tmp_path_factory.mktemp(name)
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    runs = {}
    try:
        for n in (1, 20):
            runs[n] = tmp / f"run{n}"
            path = _gates(tmp, n, guards, strikes)
            assert driver.main(["--gates", str(path), "--run-dir", str(runs[n]), "--cap-h", "1", "--no-clips"]) == EXIT_DONE
    finally:
        mp.undo()
    return tmp, runs


@pytest.fixture(scope="module")
def save_pair(tmp_path_factory):
    """guard_mark_edge_z v strike_flank: game 0 won at N = 1 (tick 90) and held at N = 20 (a dwell save, measured)."""
    return _pair(tmp_path_factory, "l211_save", ["guard_mark_edge_z"], ["strike_flank"])


@pytest.fixture(scope="module")
def held_pair(tmp_path_factory):
    """guard_parked_centre v strike_flank: every game held at both N (the fallback; (c) has (a)'s clip name)."""
    return _pair(tmp_path_factory, "l211_held", ["guard_parked_centre"], ["strike_flank"])


def _main(runs, out, **kw):
    return clips.main(["--dwell-run", str(runs[20]), "--t123", str(runs[1]), "--out", str(out), *kw.get("extra", [])],
                      n_ticks=20)


def test_end_to_end_picks_replays_equal_and_the_3d_loader_accepts(save_pair, tmp_path):
    _, runs = save_pair
    out = tmp_path / "picks"
    assert _main(runs, out) == EXIT_DONE
    rep = json.loads((out / clips.REPLAY_REPORT).read_text())
    assert rep["all_equal"] and len(rep["batches"]) == 2 and {b["run"] for b in rep["batches"]} == {"n", "1"}
    pick = json.loads((out / clips.PICK_FILE).read_text())
    rows = {r["pick"]: r for r in pick["trajectories"]}
    assert set(rows) == {"a", "b", "c"} and not (out / clips.PICK_FILE_N1).exists()
    assert (rows["a"]["outcome"], rows["c"]["outcome"]) == ("hold", "reach") and rows["a"]["game"] == rows["c"]["game"]
    assert rows["a"]["win_steps_in_zone"] == 20 and rows["c"]["win_steps_in_zone"] == 1
    assert Path(rows["a"]["npz"]).name.startswith("n20_4v3_hold_") and Path(rows["c"]["npz"]).name.startswith("n1_4v3_")
    loaded = c3.load_picks(out / clips.PICK_FILE, ROOT)
    assert len(loaded["rows"]) == 3 and loaded["tick_stride"] == clips.TICK_STRIDE
    assert _main(runs, out) == clips.EXIT_REFUSED                               # a finished --out


def test_the_fallback_writes_c_to_its_own_pick_file(held_pair, tmp_path):
    _, runs = held_pair
    out = tmp_path / "picks"
    assert _main(runs, out) == EXIT_DONE
    main = json.loads((out / clips.PICK_FILE).read_text())["trajectories"]
    n1 = json.loads((out / clips.PICK_FILE_N1).read_text())["trajectories"]
    assert [r["pick"] for r in main] == ["a"] and [r["pick"] for r in n1] == ["c"]
    assert main[0]["outcome"] == n1[0]["outcome"] == "hold" and main[0]["game"] == n1[0]["game"]
    for f in (clips.PICK_FILE, clips.PICK_FILE_N1):
        assert len(c3.load_picks(out / f, ROOT)["rows"]) == 1


def test_refusals(save_pair, tmp_path):
    _, runs = save_pair
    swapped = clips.main(["--dwell-run", str(runs[1]), "--t123", str(runs[20]), "--out", str(tmp_path / "x")],
                         n_ticks=20)
    assert swapped == clips.EXIT_REFUSED                                        # the labels' N do not match
    assert _main(runs, runs[20] / "picks") == clips.EXIT_REFUSED                # --out inside a run folder
    assert clips.main(["--dwell-run", str(runs[20]), "--t123", str(runs[1]), "--out", str(tmp_path / "y"),
                       "--device", "cuda"], n_ticks=20) == clips.EXIT_REFUSED  # another device
    assert _main(runs, tmp_path / "plan", extra=["--plan-only"]) == EXIT_DONE
    assert not (tmp_path / "plan").exists()                                     # the plan writes nothing
