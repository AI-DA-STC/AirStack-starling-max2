"""STE task L2.11: ``scripts/ste_dwell_compare.py`` (spec ste_learning/drafts/L2_11_SPEC.md builder item 3, freeze notes
1 and 2), on run folders the real driver writes: cut-down CPU copies of L2.9's gate file (the N = 1 arm, as T123) and of
the N = 40 file (2 games per cell, 60-tick sweep games, the controls at their own lengths) played once by
``scripts/ste_sweep_l011.py``; each test copies the pair and changes what it checks. CPU only."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

from svg_training.core.rewards import GUARD_WIN, STRIKE_WIN
from svg_training.ste import shared, sweep
from svg_training.ste.run_contract import EXIT_DONE

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_dwell_compare as cmp  # noqa: E402
import ste_sweep_l011 as driver  # noqa: E402

L2 = ROOT / "configs" / "ste_l2"
SIZES = [f"{n}v{x}" for x in (1, 2, 3) for n in range(1, 6)]
COMMIT = "0123456789abcdef0123456789abcdef01234567"


DROPPED = ("ctl_k1_2v1", "ctl_k1_3v2", *(f"i_{a}_{s}" for a in ("true", "3sigma") for s in ("2v1", "3v2", "4v3")))


def _drop_groups(text: str) -> str:
    """The gate file without K1 (two 2,400-tick games) and L2.9's INFO arms: the comparison reads neither."""
    blocks = text.split("\n[[groups]]\n")
    text = blocks[0]
    for b in blocks[1:]:
        if any(f'name = "{g}"' == b.split("\n", 1)[0] for g in DROPPED):
            text += "\n" + (b.split("\n\n", 1)[1] if "\n\n" in b else "")   # keep what follows the group's lines
        else:
            text += "\n[[groups]]\n" + b
    for g in DROPPED:
        text = text.replace(f'"{g}", ', "").replace(f', "{g}"', "")
    return text


def _tiny(src: Path, out: Path) -> Path:
    """A gate file at test sizes, CPU, 2 games per cell, 60-tick sweep games, without K1 and the INFO arms, the
    stand-still controls 20 ticks, a placeholder projection; the reach-fires controls keep their lengths (200 at N = 1,
    300 at N = 40)."""
    text = _drop_groups(src.read_text())
    for old, new in {'device = "cuda"': 'device = "cpu"', "games_per_cell = 1000": "games_per_cell = 2",
                     "ticks_cap = 2400                   # = the game": "ticks_cap = 60   # smoke",
                     "cap_check_every_ticks = 100": "cap_check_every_ticks = 2"}.items():
        assert old in text, old
        text = text.replace(old, new)
    text = text.replace("\nticks = 600", "\nticks = 20")
    head = "\n[projection.seconds_per_batch_tick]\n"
    before, after = text.split(head, 1)
    table, sep, later = after.partition("\n[")
    after = "\n".join(line for line in table.split("\n") if not line.startswith('"')) + sep + later
    path = out / src.name
    path.write_text(before + head + "".join(f'"{s}" = 0.05\n' for s in SIZES) + after)
    return path


@pytest.fixture(scope="module")
def pair(tmp_path_factory):
    """(committed map, N = 1 run folder, N = 40 run folder), played once by the driver for the whole test session: under
    pytest-xdist the workers share one copy through a file lock (the xdist recipe, with the standard library's
    ``fcntl.flock``: no new dependency), so the 40 s play runs once."""
    import fcntl
    import os

    if not os.environ.get("PYTEST_XDIST_WORKER"):                               # one process: a fresh folder each run
        tmp = tmp_path_factory.mktemp("dwell_cmp_pair")
    else:                                                                        # workers of one session share it
        tmp = tmp_path_factory.getbasetemp().parent / "dwell_cmp_pair"
    with open(str(tmp) + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)                                         # released when the file closes
        done = tmp / "done"
        files = {1: tmp / "ratio_noise_gates.toml", 40: tmp / "dwell_n40_gates.toml"}
        runs = {n: tmp / f"run{n}" for n in files}
        if not done.is_file():
            shutil.rmtree(tmp, ignore_errors=True)
            tmp.mkdir(parents=True)
            mp = pytest.MonkeyPatch()
            mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
            mp.setenv(shared.LEGACY_LOGS_ENV, "")
            try:
                for n, src in ((1, L2 / "ratio_noise_gates.toml"), (40, L2 / "dwell_n40_gates.toml")):
                    path = _tiny(src, tmp)
                    assert path == files[n]
                    code = driver.main(["--gates", str(path), "--run-dir", str(runs[n]), "--cap-h", "1", "--no-clips"])
                    assert code == EXIT_DONE
            finally:
                mp.undo()
            done.write_text("ok\n")
    return files, runs[1], runs[40]


@pytest.fixture()
def case(pair, tmp_path):
    """Fresh copies of the pair with a clean C (code.json at COMMIT, empty diff) and an EQUAL N1-REPRO report."""
    files, r1, r40 = pair
    one, forty = tmp_path / "t123", tmp_path / "n40"
    shutil.copytree(r1, one)
    shutil.copytree(r40, forty)
    (forty / "code.json").write_text(json.dumps({"first": {"commit": COMMIT, "diff_sha256": cmp.EMPTY_DIFF_SHA256},
                                                 "changes": []}))
    repro = tmp_path / "repro"
    repro.mkdir()
    (repro / "replay3d.json").write_text(json.dumps({"all_equal": True, "complete": True, "commit": COMMIT[:12]}))
    return {"committed": files, "runs": {1: one, 40: forty}, "repro": repro, "out": tmp_path / "out"}


def run(c, **kw) -> int:
    args = dict(groups=None, commit=None, committed=c["committed"], draw=True)
    args.update(kw)
    return cmp.compare(c["runs"], c["repro"], c["out"], **args)


def report(c, stem="dwell_readings") -> dict:
    return json.loads((c["out"] / f"{stem}.json").read_text())


# ================================================================================================ clean
def test_paired_runs_pass_every_check_and_write_the_six_tables_and_two_figures(case):
    assert run(case) == cmp.EXIT_DONE
    r = report(case)
    assert r["clean"] and set(r["checks"]) == {"C-code", "C-pair N=40", "C-mono N=40", "C-dwell N=40", "H2 N=40"}
    assert all(c["status"] == "PASS" for c in r["checks"].values())
    assert r["checks"]["C-pair N=40"]["batches"] == 15
    d = r["checks"]["C-dwell N=40"]
    assert d["reach_fires_games"] == 4 and d["delay_min"] >= 39 and d["exact_share"] > cmp.DWELL_MOST_SHARE
    t = r["tables"]
    assert {row["size"] for row in t["t1"]} == set(SIZES) and {row["n"] for row in t["t1"]} == {1, 40}
    assert set(t["t2"]) == {"1", "40"} and set(t["t4"]["per_n"]) == {"1", "40"}
    assert len(t["t3"]["per_guard"]["40"]) == 9 and len(t["t3"]["cell_table"]["40"]) == 72
    md = (case["out"] / "dwell_readings.md").read_text()
    for head in ("## 1.", "## 2.", "## 3.", "## 4.", "## 5.", "## 6."):
        assert head in md
    # table 3: the 9 x 8 cell table at N = 1 and at N = 40 in the .md (spec "Reading" table 3; QC finding 2 Dec)
    sec3 = md.split("## 3.")[1].split("## 4.")[0]
    for m in ("1", "40"):
        assert f"Cell table, N = {m}" in sec3
        grid = sec3.split(f"Cell table, N = {m}")[1].split("Cell table")[0]
        rows = [ln for ln in grid.splitlines() if ln.startswith("| ") and not ln.startswith("| Guard")]
        assert len(rows) == 9 and all(ln.count("|") == 10 for ln in rows)
    assert all(Path(f).is_file() for f in r["figures"])


def test_a_full_hash_and_its_12_character_prefix_are_the_same_commit(case):
    assert run(case, commit=COMMIT) == cmp.EXIT_DONE
    assert report(case)["checks"]["C-code"]["commit"] == COMMIT[:12]


# ================================================================================================ the tripwire
def test_groups_mode_reads_the_batch_files_of_a_running_job(case):
    forty = case["runs"][40]
    (forty / "results.json").unlink()                                            # still running
    for f in (forty / "cells").glob("*"):
        if not f.name.startswith(("r4v3__", "ctl_")):
            f.unlink()                                                           # only r4v3 played so far
    assert run(case) == cmp.EXIT_REFUSED                                         # full mode needs a finished run
    assert run(case, groups=["r4v3"]) == cmp.EXIT_DONE
    r = report(case, "dwell_trip")
    assert set(r["checks"]) == {"C-code", "C-pair N=40", "C-mono N=40"} and r["checks"]["C-pair N=40"]["batches"] == 1
    assert run(case, groups=["r3v2"]) == cmp.EXIT_REFUSED                        # a named batch not on disk
    assert run(case, groups=["ctl_same_seed"]) == cmp.EXIT_REFUSED              # not a sweep group


# ================================================================================================ refusals
def test_c_code_refuses_another_commit_a_diff_or_a_repro_not_equal(case):
    forty, repro = case["runs"][40], case["repro"]
    assert run(case, commit="ffffffffffff") == cmp.EXIT_REFUSED
    good = (forty / "code.json").read_text()
    (forty / "code.json").write_text(json.dumps({"first": {"commit": COMMIT, "diff_sha256": cmp.EMPTY_DIFF_SHA256},
                                                 "changes": [{"commit": "f" * 40, "diff_sha256": cmp.EMPTY_DIFF_SHA256}]}))
    assert run(case) == cmp.EXIT_REFUSED                                         # a resume at another commit
    (forty / "code.json").write_text(json.dumps({"first": {"commit": COMMIT, "diff_sha256": "ab" * 32}, "changes": []}))
    assert run(case) == cmp.EXIT_REFUSED                                         # uncommitted changes
    (forty / "code.json").write_text(good)
    (repro / "replay3d.json").write_text(json.dumps({"all_equal": False, "complete": True, "commit": COMMIT[:12]}))
    assert run(case) == cmp.EXIT_REFUSED
    (repro / "replay3d.json").unlink()
    assert run(case) == cmp.EXIT_REFUSED
    assert not (case["out"] / "dwell_readings.json").exists()                    # nothing written when refused


def test_pins_label_and_controls_refuse(case):
    one, forty = case["runs"][1], case["runs"][40]
    assert cmp.compare({1: one, 10: forty}, case["repro"], case["out"], committed=case["committed"]) == cmp.EXIT_REFUSED
    swapped = {1: case["committed"][1], 40: case["committed"][1]}
    assert run(case, committed=swapped) == cmp.EXIT_REFUSED                      # not the committed N = 40 file
    controls = json.loads((forty / "controls.json").read_text())
    controls["ctl_reach_fires_1v1"]["status"] = "FAIL"
    (forty / "controls.json").write_text(json.dumps(controls))
    assert run(case) == cmp.EXIT_REFUSED
    controls["ctl_reach_fires_1v1"]["status"] = "PASS"
    (forty / "controls.json").write_text(json.dumps(controls))
    with open(one / "gates.toml", "a") as f:
        f.write("\n# edited\n")
    assert run(case) == cmp.EXIT_REFUSED                                         # the pinned sha256 no longer holds


def test_the_label_must_be_the_main_games_n(case, tmp_path):
    """A gate file whose main game plays N = 40 given as N = 20 (its committed file mapped to 20) is refused."""
    committed = {1: case["committed"][1], 20: case["committed"][40]}
    assert cmp.compare({1: case["runs"][1], 20: case["runs"][40]}, case["repro"], case["out"],
                       committed=committed) == cmp.EXIT_REFUSED


def test_an_out_inside_a_run_folder_is_refused(case):
    assert cmp.compare(case["runs"], case["repro"], case["runs"][40] / "cmp", committed=case["committed"]) == \
        cmp.EXIT_REFUSED


@pytest.mark.parametrize("bad", [[], ["40=x"], ["1=a", "1=b", "40=c"], ["1=a"], ["40"], ["x=a", "1=b"]])
def test_run_arguments_need_n1_and_another_n(bad):
    with pytest.raises(cmp.Refused):
        cmp.parse_runs(bad)


# ================================================================================================ the checks
def _batch(folder: Path, bid: str) -> tuple[Path, Path]:
    stem = folder / "cells" / bid.replace("/", "__")
    return stem.with_suffix(".json"), stem.with_suffix(".npz")


def _edit_npz(path: Path, **change) -> None:
    with np.load(path) as d:
        data = {k: np.array(d[k]) for k in d.files}
    for k, f in change.items():
        data[k] = f(data[k])
    np.savez_compressed(path.with_suffix(".tmp.npz"), **data)
    path.with_suffix(".tmp.npz").replace(path)


def test_c_pair_fails_on_another_start_and_withholds_every_word(case):
    js, _ = _batch(case["runs"][40], "r3v2/b00")
    meta = json.loads(js.read_text())
    meta["start_sha256"][5] = hashlib.sha256(b"other").hexdigest()
    js.write_text(json.dumps(meta))
    assert run(case) == cmp.EXIT_CHECK_FAILED
    r = report(case)
    assert r["checks"]["C-pair N=40"]["status"] == "FAIL" and "r3v2/b00" in r["checks"]["C-pair N=40"]["detail"]
    assert r["checks"]["C-mono N=40"]["status"] == cmp.NOT_RUN and "tables" not in r
    assert "every word is withheld" in (case["out"] / "dwell_readings.md").read_text()


def test_c_mono_fails_on_a_nesting_violation(case):
    """A game held at N = 1 and won at N: with 2 games a cell, one violation is 50 %, over 1 %. (The tiny games are cut at
    60 ticks, unfinished, so the held game is written in: the check's logic on the driver's own files.)"""
    _, npz1 = _batch(case["runs"][1], "r4v3/b00")
    _, npz = _batch(case["runs"][40], "r4v3/b00")
    _edit_npz(npz1, outcome=lambda o: np.where(np.arange(o.size) == 3, GUARD_WIN, o).astype(o.dtype))
    _edit_npz(npz, outcome=lambda o: np.where(np.arange(o.size) == 3, STRIKE_WIN, o).astype(o.dtype))
    assert run(case) == cmp.EXIT_CHECK_FAILED
    m = report(case)["checks"]["C-mono N=40"]
    assert m["status"] == "FAIL" and m["violations"] == 1 and len(m["cells_over"]) == 1


def test_c_dwell_fails_when_a_reach_fires_win_comes_too_soon(case):
    _, npz = _batch(case["runs"][40], "ctl_reach_fires_1v1/b00")
    _, npz1 = _batch(case["runs"][1], "ctl_reach_fires_1v1/b00")
    with np.load(npz1) as d:
        first = np.array(d["end_step"])
    _edit_npz(npz, end_step=lambda e: (first + 5).astype(e.dtype))               # 5 ticks after N = 1's: < 39
    assert run(case) == cmp.EXIT_CHECK_FAILED
    assert report(case)["checks"]["C-dwell N=40"]["status"] == "FAIL"


def _early_sweep_game(case, game: int = 3) -> None:
    """One sweep game of r4v3/b00 won at both N, its N = 40 win 5 ticks after N = 1's (< N - 1 = 39): a paired game that
    drifted (the filter's early stop, ruling R76), not a dwell fault."""
    _, npz = _batch(case["runs"][40], "r4v3/b00")
    _, npz1 = _batch(case["runs"][1], "r4v3/b00")
    at = lambda v, x: (lambda o: np.where(np.arange(o.size) == game, x, o).astype(o.dtype))  # noqa: E731
    _edit_npz(npz1, outcome=at(None, STRIKE_WIN), end_step=at(None, 10))
    _edit_npz(npz, outcome=at(None, STRIKE_WIN), end_step=at(None, 15))


def test_c_dwell_r76_a_drifted_sweep_game_within_the_cell_limit_passes_and_is_counted(case, monkeypatch):
    """R76 (owner, 3 Dec 2026): the sweep clause allows up to DWELL_SWEEP_SHARE of a cell's games; the fixture plays 2
    games per cell, so the limit is widened here to let one drifted game sit inside it."""
    monkeypatch.setattr(cmp, "DWELL_SWEEP_SHARE", 0.5)
    _early_sweep_game(case)
    assert run(case) == cmp.EXIT_DONE
    d = report(case)["checks"]["C-dwell N=40"]
    assert d["status"] == "PASS" and d["sweep_early"] == 1 and d["sweep_cells_over"] == []
    assert d["original_clause"] == "FAIL" and d["sweep_limit_share"] == 0.5


def test_c_dwell_r76_counts_per_cell_not_per_batch(case, monkeypatch):
    """One drifted game in each of two cells (2 games per cell, limit widened to 1 game per cell): each cell is within
    its limit, so it passes; a count over the whole batch (2 > 1) would fail it (QC note, 3 Dec 2026)."""
    monkeypatch.setattr(cmp, "DWELL_SWEEP_SHARE", 0.5)
    _early_sweep_game(case, game=0)                                               # cell 0
    _early_sweep_game(case, game=3)                                               # cell 1
    assert run(case) == cmp.EXIT_DONE
    d = report(case)["checks"]["C-dwell N=40"]
    assert d["status"] == "PASS" and d["sweep_early"] == 2 and d["sweep_cells_over"] == []


def test_c_dwell_r76_a_cell_over_the_limit_fails(case):
    assert cmp.DWELL_SWEEP_SHARE == 0.01                                          # R76: as C-mono's limit
    _early_sweep_game(case)                                                       # 1 of 2 games: over 1 %
    assert run(case) == cmp.EXIT_CHECK_FAILED
    d = report(case)["checks"]["C-dwell N=40"]
    assert d["status"] == "FAIL" and d["sweep_early"] == 1 and len(d["sweep_cells_over"]) == 1


# ================================================================================================ H2
def _readings(k_centre: int, k_ring_late: int = 0, cell_k: int = 0) -> dict:
    def per(k):
        return [{"guard": "guard_parked_centre", "hardest_strike": "strike_straight", "k": k, "n": 1000},
                {"guard": "guard_parked_ring", "hardest_strike": "strike_flank", "k": 0, "n": 1000}]
    late = per(k_centre)
    late[1] = dict(late[1], k=k_ring_late)
    size = {"all": {"per_guard": per(k_centre)}, "without_late": {"per_guard": late},
            "without_z_up": {"per_guard": per(k_centre)},
            "cells": [{"guard": "guard_parked_ring", "strike": "strike_high", "k": cell_k, "n": 1000}]}
    return {"sizes": {"4v3": size}, "readings": [["all", ""], ["without_late", ""], ["without_z_up", ""]]}


READ = {"defended_line": 0.5, "defended_on": "wilson_low"}


def test_h2_fires_on_a_parked_script_defended_in_reading_1():
    assert cmp.h2(_readings(600), 40, READ)["status"] == "FAIL"
    assert cmp.h2(_readings(500), 40, READ)["status"] == "PASS"                  # cannot tell: silent


def test_h2_info_flags_stop_nothing():
    h = cmp.h2(_readings(0, k_ring_late=700, cell_k=150), 40, READ)
    assert h["status"] == "PASS" and len(h["info"]) == 2
    assert any("reading 2 or 3 only" in x for x in h["info"]) and any("150 of 1000" in x for x in h["info"])
