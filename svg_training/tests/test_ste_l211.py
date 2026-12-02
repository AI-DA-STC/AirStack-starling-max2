"""STE task L2.11 strike-dwell sweep (INFO; owner ruling R75): the budget section, the game and gate files written before
any run (spec ste_learning/drafts/L2_11_SPEC.md, frozen 2 Dec 2026, its freeze notes first).

Checked here (CPU only): [budget_l211] takes the L2.11 launches and books their GPU-hours to itself (builder item 5);
the dwell game files equal their parents but for ``win_steps_in_zone``; the gate files load, pin their game files, pass
the R70 scan, keep L2.9's batches and cell lists per size, run the groups in the spec's order with every group protected,
refuse the run until the pilot fills the projection, draw L2.9's starts per size; and one dwell file runs end to end on the
CPU at test sizes with every control passing (builder item 2). Observed in the training simulator."""
from __future__ import annotations

import argparse
import copy
import dataclasses
import json
import re
import sys
import time
import tomllib
from pathlib import Path

import pytest
import torch

from svg_training.ste import budget, exploit, noise_rule, pauses, shared, sweep
from svg_training.ste.config import load_ste_learning, phase_of
from svg_training.ste.run_contract import EXIT_DONE

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_ratio_read as reader  # noqa: E402
import ste_sweep_l011 as driver  # noqa: E402

L2 = ROOT / "configs" / "ste_l2"
NS = (40, 20, 10)
MAIN = {n: L2 / f"dwell_n{n}_gates.toml" for n in NS}
PILOT = L2 / "dwell_pilot_gates.toml"
L29 = L2 / "ratio_noise_gates.toml"
L29_PILOT = L2 / "ratio_noise_pilot_gates.toml"
TASK = {40: "L2.11.2", 20: "L2.11.3", 10: "L2.11.4"}
BLOCKING = {n: f"configs/ste_l2/blocking_1p15_noise_dwell{n}.toml" for n in NS}
ZONE = {n: f"configs/ste_l2/zone_2p4_tag_off_dwell{n}.toml" for n in NS}
PARENTS = {**{BLOCKING[n]: "configs/ste_l2/blocking_1p15_noise.toml" for n in NS},
           **{ZONE[n]: "configs/ste_l011/zone_2p4_tag_off.toml" for n in NS}}
PARENT_SHA = {"configs/ste_l2/blocking_1p15_noise.toml": "6c784001", "configs/ste_l011/zone_2p4_tag_off.toml": "86613ffd"}
RATIO = "configs/ste_l2/ratio_1p15_tag_off.toml"
SIZES = [f"{n}v{x}" for x in (1, 2, 3) for n in range(1, 6)]
L29_SIZE_ORDER = ["r5v3", "r1v1", "r2v1", "r3v1", "r4v1", "r5v1", "r1v2", "r2v2", "r3v2", "r4v2", "r5v2", "r1v3", "r2v3",
                  "r3v3", "r4v3"]
ORDER = ["ctl_k1_2v1", "ctl_k1_3v2", "ctl_reach_fires_1v1", "ctl_reach_fires_5v3", "ctl_stand_still_1v1",
         "ctl_stand_still_5v3", "r4v3", "r3v2", "ctl_same_seed",
         *[g for g in L29_SIZE_ORDER if g not in ("r4v3", "r3v2")]]


# ================================================================================================ the budget (item 5)
@pytest.fixture()
def empty_ledger(tmp_path, monkeypatch):
    monkeypatch.setenv(shared.SHARED_ENV, str(tmp_path / "shared"))
    monkeypatch.setenv(shared.LEGACY_LOGS_ENV, "")
    monkeypatch.setattr(pauses, "boot_time_s", lambda: 0.0)


def test_an_l211_launch_is_accepted_and_its_hours_are_booked_to_budget_l211(empty_ledger):
    """``scripts/ste_job.py launch --task L2.11.0`` checks ``budget.check_launch`` (``ste/jobs.py``): accepted within the
    task line, refused above it; a CUDA interval logged for L2.11.0 counts toward [budget_l211], not [budget_l1_l2]."""
    cfg, _ = load_ste_learning()
    dwell = cfg.budget_of("L2.11.0")
    assert dwell.section == "budget_l211" and phase_of("L2.11.0") == "L211"
    usage = budget.check_launch("L2.11.0", 0.5)
    assert usage == budget.Usage(task_cap_gpu_h=0.5, task_used_gpu_h=0.0, phase_cap_gpu_h=7.1, phase_used_gpu_h=0.0)
    with pytest.raises(budget.BudgetError, match=r"task L2\.11\.0.*budget_l211\.task_cap_gpu_h.*asked 0\.6"):
        budget.check_launch("L2.11.0", 0.6)
    now = time.time()
    budget.log_interval("L2.11.0", "l211_repro", budget.CUDA, now - 0.25 * 3600.0, now)
    assert budget.task_gpu_h("L2.11.0") == pytest.approx(0.25, abs=1e-3)
    assert budget.budget_gpu_h(dwell) == pytest.approx(0.25, abs=1e-3)
    assert budget.budget_gpu_h(cfg.budget_of("L2.9")) == 0.0                    # not the L1 + L2 section's hours
    with pytest.raises(budget.BudgetError, match=r"task L2\.11\.0.*used 0\.25"):
        budget.check_launch("L2.11.0", 0.5)                                    # 0.25 used + 0.5 > the 0.5 line
    for task, line in (("L2.11.1", 0.2), ("L2.11.2", 1.8), ("L2.11.3", 1.8), ("L2.11.4", 1.8), ("L2.11.5", 1.0)):
        assert budget.check_launch(task, line).task_cap_gpu_h == line


# ================================================================================================ the game files (item 2)
def _toml(rel: str) -> dict:
    return tomllib.loads((ROOT / rel).read_text())


@pytest.mark.parametrize("rel", sorted(PARENTS), ids=lambda r: Path(r).name)
def test_each_dwell_game_file_is_its_parent_but_for_win_steps_in_zone(rel):
    n = int(re.search(r"dwell(\d+)", rel).group(1))
    parent = PARENTS[rel]
    assert exploit.sha256_file(ROOT / parent).startswith(PARENT_SHA[parent])    # the spec's parents, unchanged
    want = copy.deepcopy(_toml(parent))
    want["partner_rules"]["win_steps_in_zone"] = n
    assert _toml(rel) == want
    cfg = sweep.load_game_cfg(ROOT / rel, local_dir=None, use_local=False)[0]
    assert cfg.rules.win_steps_in_zone == n and cfg.tag.mode == "off"
    assert noise_rule.game_file_noise_on(_toml(rel)) == ("blocking" in rel)     # main noisy, reach-fires noiseless


def test_only_the_dwell_files_say_anything_but_one_tick():
    """Every committed game file keeps win_steps_in_zone = 1 but the six L2.11 files (N = 10, 20, 40)."""
    other = set()
    for path in (ROOT / "configs").rglob("*.toml"):
        if "local" in path.parts:
            continue
        rules = tomllib.loads(path.read_text()).get("partner_rules", {})
        if rules.get("win_steps_in_zone", 1) != 1:
            other.add(str(path.relative_to(ROOT)))
    assert other == set(PARENTS)


# ================================================================================================ the gate files (item 2)
@pytest.mark.parametrize("path", [*MAIN.values(), PILOT], ids=lambda p: p.name)
def test_each_gate_file_loads_pins_its_games_and_passes_the_r70_rule(path):
    g = sweep.load_gates(path)
    assert not sweep.game_file_problems(g)
    assert all(ref.sha256 == exploit.sha256_file(ROOT / ref.file) for ref in g.games.values())
    assert g.run["kind"] == "INFO" and g.run["device"] == "cuda"
    l29 = sweep.load_gates(L29)
    for key in ("seed", "games_per_cell", "cells_per_batch", "ticks_cap", "cap_check_every_ticks", "require_projection",
                "position_noise"):
        assert g.run[key] == l29.run[key], key                                   # L2.9's batch shape and seed
    assert sweep.position_noise(g) == "on" and sweep.noise_label(g) is None
    assert noise_rule.scan_gate_file(path, ROOT) == []
    assert sweep.noise_problems(g) == [] and driver.noise_refusal(path, g) is None
    quiet = set(g.run.get("noiseless_game_files", []))
    for name, ref in g.games.items():
        assert noise_rule.game_file_noise_on(_toml(ref.file)) == (name not in quiet)
    assert all(gr.role == "control" for gr in g.groups if gr.game in quiet)
    assert g.players == l29.players and g.controls == l29.controls
    if path != PILOT:                                                            # a pilot's shortlist is its "base"
        assert g.shortlist == l29.shortlist


@pytest.mark.parametrize("n", NS)
def test_the_main_files_games_tasks_and_budget_lines(n):
    g = sweep.load_gates(MAIN[n])
    assert {k: v.file for k, v in g.games.items()} == {"blocking": BLOCKING[n], "ratio": RATIO, "zone_2p4_tag_off": ZONE[n]}
    assert g.games["ratio"] == sweep.load_gates(L29).games["ratio"]              # K1: T114's noiseless game, N = 1
    assert g.run["noiseless_game_files"] == ["ratio", "zone_2p4_tag_off"]
    assert g.run["task"] == TASK[n] and driver.gates_cap_h(g) == 1.8               # the run's [budget_l211] line
    assert sweep.variant_cfg(g, "blocking").rules.win_steps_in_zone == n
    assert sweep.variant_cfg(g, "zone_2p4_tag_off").rules.win_steps_in_zone == n
    assert sweep.variant_cfg(g, "ratio").rules.win_steps_in_zone == 1
    assert g.read == sweep.load_gates(L29).read and g.pilot == sweep.load_gates(L29).pilot
    assert noise_rule.scan_gate_files(ROOT) == [] and not {str(p.relative_to(ROOT)) for p in MAIN.values()} & set(
        noise_rule.FROZEN_GATE_FILES)


@pytest.mark.parametrize("n", NS)
def test_every_size_plays_l29s_cells_in_l29s_batches(n):
    """Per size the planned batches equal L2.9's cell lists (the pairing with T123, the N = 1 arm, by construction)."""
    mine = {p.spec.name: p for p in sweep.build_plan(sweep.load_gates(MAIN[n]))}
    l29 = {p.spec.name: p for p in sweep.build_plan(sweep.load_gates(L29))}
    for size in SIZES:
        a, b = mine[f"r{size}"], l29[f"r{size}"]
        assert a.spec.size == b.spec.size and a.spec.game == b.spec.game == "blocking" and a.spec.role == "sweep"
        assert list(a.cells) == list(b.cells) and [list(x) for x in a.batches] == [list(x) for x in b.batches]
        assert len(a.batches) == 1
    assert sum(len(mine[f"r{s}"].cells) for s in SIZES) == 990


@pytest.mark.parametrize("n", NS)
def test_the_groups_run_in_the_specs_order_all_protected_with_its_control_changes(n):
    g = sweep.load_gates(MAIN[n])
    plan = sweep.build_plan(g)
    assert [p.spec.name for p in plan] == ORDER and sorted(g.cut["protected"]) == sorted(ORDER)
    assert not [p for p in plan if p.spec.role == "sensitivity"]                  # L2.9's INFO arms removed
    l29 = sweep.load_gates(L29)
    for name in ("ctl_k1_2v1", "ctl_k1_3v2", "ctl_stand_still_1v1", "ctl_stand_still_5v3"):
        assert g.group(name) == l29.group(name), name
    for name in ("ctl_reach_fires_1v1", "ctl_reach_fires_5v3"):
        assert g.group(name) == dataclasses.replace(l29.group(name), ticks=300), name   # 200 -> 300 (spec)
    assert g.group("ctl_same_seed") == dataclasses.replace(l29.group("ctl_same_seed"), of_group="r3v2")
    ctl = {p.spec.name: (sweep.group_game(g, p.spec), len(p.cells)) for p in plan if p.spec.role == "control"}
    assert ctl["ctl_same_seed"] == (("blocking", "3v2"), 72)
    assert ctl["ctl_reach_fires_1v1"] == (("zone_2p4_tag_off", "1v1"), 1)
    assert g.clips["group"] == "r4v3" and g.clips["games"] == 2
    assert [tuple(c) for c in g.clips["cells"]] == [("guard_mark_edge_z", "strike_straight"),
                                                    ("guard_field_z", "strike_sacrifice"), ("guard_field", "strike_straight")]
    r4v3 = {p.spec.name: p for p in plan}["r4v3"]
    assert all(tuple(c) in r4v3.cells for c in g.clips["cells"])
    assert {k: v for k, v in g.clips.items() if k not in ("cells", "group")} == \
        {k: v for k, v in l29.clips.items() if k not in ("cells", "group")}


# The pilot (L2.11.1, runs/2026-12-02_ste_l211_pilot, RTX 5090 only, at C0 62171337): seconds per tick at 72 cells x 1.5,
# rounded up to three decimals (MEASURED; spec "Pilot, caps and GPU-hours"); one table, the same in the three files.
FILLED = {"1v1": 0.057, "2v1": 0.064, "3v1": 0.076, "4v1": 0.089, "5v1": 0.116, "1v2": 0.063, "2v2": 0.076, "3v2": 0.088,
          "4v2": 0.110, "5v2": 0.237, "1v3": 0.073, "2v3": 0.086, "3v3": 0.103, "4v3": 0.218, "5v3": 0.308}


def _emptied(path: Path, tmp_path: Path) -> Path:
    """A copy of a main file with its projection table emptied again, as the file was written before the pilot."""
    head, tail = path.read_text().split("\n[projection.seconds_per_batch_tick]\n", 1)
    rest = tail.split("\n[", 1)
    out = tmp_path / path.name
    out.write_text(head + "\n[projection.seconds_per_batch_tick]\n" + ("\n[" + rest[1] if len(rest) > 1 else ""))
    return out


@pytest.mark.parametrize("n", NS)
def test_the_projection_is_the_pilots_and_the_driver_refuses_the_run_without_it(n, tmp_path):
    """2 Dec 2026: the pilot filled the three main files' tables before their first launch (as L2.9's,
    tests/test_ste_l29.py); the refusal is now checked on a copy with the table emptied again."""
    g = sweep.load_gates(MAIN[n])
    assert g.projection == {"seconds_per_batch_tick": FILLED} and g.run["require_projection"] is True
    emptied = _emptied(MAIN[n], tmp_path)
    g = sweep.load_gates(emptied)
    assert g.projection == {"seconds_per_batch_tick": {}}
    args = argparse.Namespace(gates=emptied, run_dir=tmp_path / "run", cap_h=1.8, pilot=False, expect_gates_sha256=None)
    reason = driver.preflight(args, g)
    assert reason is not None and "fill it from the pilot" in reason


@pytest.mark.parametrize("n", NS)
def test_each_runs_cap_from_the_pilot_is_within_its_1p8_line(n):
    """Spec "Cap per N run": the driver's projection of the whole plan with the filled table, x 1.1 + 600 s, rounded up
    to 0.1 h, must be at most the run's task line (1.8 GPU-h)."""
    g = sweep.load_gates(MAIN[n])
    pts = [{"size": s, "cells": 72, "seconds_per_tick": v} for s, v in g.projection["seconds_per_batch_tick"].items()]
    cap = driver.project_grid(g, pts)[0]["with_margin_gpu_h"]
    assert 0 < cap <= 1.8


def test_the_cap_rule_counts_45000_batch_ticks():
    """Spec "Cap per N run": 15 x 2,400 + same seed 2,400 + K1 4,800 + reach fires 600 + stand still 1,200 = 45,000."""
    for path in MAIN.values():
        g = sweep.load_gates(path)
        plan = sweep.build_plan(g)
        assert sum(p.spec.ticks_cap(g.run) * len(p.batches) for p in plan) == 45000
        unit = [{"size": s, "cells": 72, "seconds_per_tick": 1.0} for s in SIZES]
        grid = driver.project_grid(g, unit)
        assert grid[0]["projected_s"] == pytest.approx(45000.0) and not grid[0]["missing_sizes"]


def test_the_pilot_file_times_n40_with_the_main_files_players_and_pilot(tmp_path):
    pilot = sweep.load_gates(PILOT)
    assert pilot.run["task"] == "L2.11.1" and driver.gates_cap_h(pilot) == 0.2
    assert pilot.group("base").game == "blocking" and pilot.games["blocking"].file == BLOCKING[40]
    l29p = sweep.load_gates(L29_PILOT)
    assert {k: v for k, v in pilot.run.items() if k != "task"} == {k: v for k, v in l29p.run.items() if k != "task"}
    assert [dataclasses.replace(gr, level="") for gr in pilot.groups] == [dataclasses.replace(gr, level="") for gr in l29p.groups]
    assert (pilot.pilot, pilot.players, pilot.clips, pilot.cut) == (l29p.pilot, l29p.players, l29p.clips, l29p.cut)
    for path in MAIN.values():
        main = sweep.load_gates(path)
        assert pilot.pilot == main.pilot and pilot.players == main.players and pilot.games["blocking"] == \
            sweep.load_gates(MAIN[40]).games["blocking"]
        assert pilot.clips["reserve_s"] == main.clips["reserve_s"]
    assert len(driver.pilot_cells(pilot)) == 72
    args = argparse.Namespace(gates=PILOT, run_dir=tmp_path / "run", cap_h=0.2, pilot=True, expect_gates_sha256=None)
    assert driver.preflight(args, pilot) in (None, "the gate file plays on cuda and PyTorch sees no GPU")


@pytest.mark.parametrize("size", ["2v1", "3v2", "4v3"])
def test_the_dwell_files_draw_l29s_starts(size):
    """Every game file played at a size (K1's, L2.9's main and the three dwell files) draws the same starts: the dwell key
    does not touch the start draw, so paired_starts holds in each run and C-pair holds against T123 (CPU draw)."""
    l29 = sweep.load_gates(L29)
    n_g, n_s = sweep.parse_size(size)
    starts = []
    for gates, name in [(l29, "ratio"), (l29, "blocking"), *[(sweep.load_gates(MAIN[n]), "blocking") for n in NS]]:
        game = sweep.SweepGame(sweep.variant_cfg(gates, name), 2, 8, n_g, n_s, "cpu", int(gates.run["seed"]), 0.0)
        game.reset()
        starts.append(game.pos_m[:8].clone())
    assert all(torch.equal(starts[0], s) for s in starts[1:])


# ================================================================================================ end to end (CPU)
def _tiny(tmp_path: Path, n: int = 40) -> Path:
    """The N-file at test sizes (CPU, 2 games per cell, 60-tick sweep games, a placeholder projection): the code path,
    never a result. K1 keeps the full 2,400-tick game (bands widened to the 2 games played) and the reach-fires controls
    keep their 300 ticks (a dwell of N ticks needs them: the Strike drone must fly in, then stay N ticks)."""
    text = MAIN[n].read_text()
    for old, new in {'device = "cuda"': 'device = "cpu"', "games_per_cell = 1000": "games_per_cell = 2",
                     "ticks_cap = 2400                   # = the game": "ticks_cap = 60   # smoke",
                     "cap_check_every_ticks = 100": "cap_check_every_ticks = 2"}.items():
        assert old in text, old
        text = text.replace(old, new)
    for old, new in {"expect_max = 5\n": "expect_max = 2\nticks = 2400\n",
                     "expect_min = 766 ": "expect_min = 0 ", "expect_max = 870\n": "expect_max = 2\nticks = 2400\n"}.items():
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    text = text.replace("\nticks = 600", "\nticks = 20")
    out = tmp_path / MAIN[n].name
    out.write_text(text)
    (tmp_path / "emptied").mkdir(exist_ok=True)
    text = _emptied(out, tmp_path / "emptied").read_text()     # the pilot's table out, the smoke's rates in
    head = "\n[projection.seconds_per_batch_tick]\n"
    assert text.count(head) == 1
    text = text.replace(head, head + "".join(f'"{s}" = 0.05\n' for s in SIZES))
    out.write_text(text)
    return out


@pytest.fixture(scope="module")
def tiny_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("l211")
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    out = tmp / "run"
    try:
        code = driver.main(["--gates", str(_tiny(tmp)), "--run-dir", str(out), "--cap-h", "1", "--no-clips"])
    finally:
        mp.undo()
    return code, out


def test_the_n40_file_runs_on_the_cpu_with_every_control_passing(tiny_run):
    code, out = tiny_run
    assert code == EXIT_DONE
    result = json.loads((out / "results.json").read_text())
    assert result["controls_all_pass"], result["controls"]
    for name in ("ctl_reach_fires_1v1", "ctl_reach_fires_5v3", "ctl_stand_still_1v1", "ctl_stand_still_5v3",
                 "ctl_same_seed", "ctl_k1_2v1", "ctl_k1_3v2", "paired_starts", "no_tags"):
        assert result["controls"][name]["status"] == "PASS", (name, result["controls"][name])
    assert result["meta"]["position_noise"] == "on"
    groups = {g["name"]: g for g in result["groups"]}
    assert [g["name"] for g in result["groups"]] == ORDER
    assert all(len(groups[f"r{s}"]["rows"]) == (54 if s.endswith("v1") else 72) for s in SIZES)
    code_json = json.loads((out / "code.json").read_text())
    assert len(code_json["first"]["commit"]) == 40 and code_json["changes"] == []   # C-code reads it (freeze note 1)


def test_the_unchanged_reader_reads_the_n40_run(tiny_run):
    """The reader (scripts/ste_ratio_read.py, unchanged) reads a dwell run: L2.9's three readings, every size."""
    code, out = tiny_run
    assert code == EXIT_DONE
    assert reader.main(["--run-dir", str(out), "--no-clips"]) == 0
    read = json.loads((out / "ratio_readings.json").read_text())
    assert [k for k, _ in read["readings"]] == [reader.ALL, reader.WITHOUT_LATE, reader.WITHOUT_Z]
    assert sorted(read["sizes"]) == sorted(SIZES) and read["task"] == TASK[40]
