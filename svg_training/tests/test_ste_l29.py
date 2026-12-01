"""STE task L2.9 Ratio test with position noise (INFO; owner ruling R70 point 3): the three gate files written before any
run (spec ste_learning/drafts/L2_9_SPEC.md).

Checked here (CPU only): the main gate file (configs/ste_l2/ratio_noise_gates.toml), the K1 control job's
(ratio_noise_k1_gates.toml) and the pilot's (ratio_noise_pilot_gates.toml) load with ste/sweep.py load_gates, pin their
game files and pass the R70 position-noise scan (ste/noise_rule.py) and the driver's noise checks; the main file plays
every size up to 5v3 with the nine Guard and eight Strike scripts (990 cells), K1's two cell_count_band controls on
T114's noiseless game first (the same two in the K1 job), T114's controls, the six INFO arms (not protected), the three
readings ([read] late_info, z_up_info with the late scripts); its projection is empty and the driver refuses it until
the pilot fills it; the pilot file's [pilot] and players equal the main file's, so the pilot's points project the main
plan, and that projection is the driver's own cap check; every game file played at one size draws the same starts; and
the main file at test sizes runs end to end on the CPU with every control passing, read in three readings.
Observed in the training simulator."""
from __future__ import annotations

import argparse
import dataclasses
import json
import re
import sys
from pathlib import Path

import pytest
import torch

from svg_training.ste import exploit, noise_rule, ratio, shared, sweep
from svg_training.ste.run_contract import EXIT_DONE

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_ratio_read as reader  # noqa: E402
import ste_sweep_l011 as driver  # noqa: E402

L2 = ROOT / "configs" / "ste_l2"
MAIN = L2 / "ratio_noise_gates.toml"
K1 = L2 / "ratio_noise_k1_gates.toml"
PILOT = L2 / "ratio_noise_pilot_gates.toml"
T114 = L2 / "ratio_test_gates.toml"
GUARDS = ["guard_parked_centre", "guard_parked_ring", "guard_mark_edge", "guard_mark_inside", "guard_mirror",
          "guard_field", "guard_mirror_z", "guard_mark_edge_z", "guard_field_z"]
Z_GUARDS = ["guard_mirror_z", "guard_mark_edge_z", "guard_field_z"]
STRIKES = ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge",
           "strike_late_low", "strike_late_high"]
LATE = ["strike_late_low", "strike_late_high"]
SIZES = [f"{n}v{x}" for x in (1, 2, 3) for n in range(1, 6)]
GAME_FILES = {"blocking": "configs/ste_l2/blocking_1p15_noise.toml",
              "blocking_true": "configs/ste_l2/blocking_1p15_noise_true.toml",
              "blocking_3sigma": "configs/ste_l2/blocking_1p15_noise_3sigma.toml",
              "ratio": "configs/ste_l2/ratio_1p15_tag_off.toml",
              "zone_2p4_tag_off": "configs/ste_l011/zone_2p4_tag_off.toml"}
K1_GROUPS = {"ctl_k1_2v1": ("2v1", ("guard_mirror",), ("strike_high",), 0, 5),
             "ctl_k1_3v2": ("3v2", ("guard_field",), ("strike_straight",), 766, 870)}
INFO_ARMS = {f"i_{arm}_{size}": (f"blocking_{arm}", size) for arm in ("true", "3sigma") for size in ("2v1", "3v2", "4v3")}


# ================================================================================================ the three files
@pytest.mark.parametrize("path", [MAIN, K1, PILOT], ids=lambda p: p.name)
def test_each_gate_file_loads_pins_its_games_and_passes_the_r70_rule(path):
    g = sweep.load_gates(path)
    assert not sweep.game_file_problems(g)
    assert all(ref.file == GAME_FILES[name] and ref.sha256 == exploit.sha256_file(ROOT / ref.file)
               for name, ref in g.games.items())
    assert g.run["task"] == "L2.9" and g.run["kind"] == "INFO" and g.run["device"] == "cuda"
    assert g.run["seed"] == 110000 and g.run["games_per_cell"] == 1000 and g.run["ticks_cap"] == 2400
    assert sweep.position_noise(g) == "on" and sweep.noise_label(g) is None
    assert noise_rule.scan_gate_file(path, ROOT) == []                          # R70 rule item 4, this file alone
    assert sweep.noise_problems(g) == [] and driver.noise_refusal(path, g) is None
    quiet = set(g.run.get("noiseless_game_files", []))
    for name, ref in g.games.items():                                            # noisy unless listed
        assert noise_rule.game_file_noise_on(sweep.tomllib.loads((ROOT / ref.file).read_text())) == (name not in quiet)
    assert {gr.name for gr in g.groups if gr.game in quiet} == set(sweep.noiseless_control_groups(g))
    assert all(gr.role == "control" for gr in g.groups if gr.game in quiet)


def test_the_repository_scan_covers_the_three_new_files():
    found = {str(p.relative_to(ROOT)) for p in (ROOT / "configs").rglob(noise_rule.GATE_GLOB)}
    new = {str(p.relative_to(ROOT)) for p in (MAIN, K1, PILOT)}
    assert new <= found and not new & set(noise_rule.FROZEN_GATE_FILES)
    assert noise_rule.scan_gate_files(ROOT) == []


# ================================================================================================ the main file
def test_every_size_up_to_5v3_plays_nine_guard_scripts_against_eight_strike_scripts_in_one_batch():
    g = sweep.load_gates(MAIN)
    assert g.players["guards"] == GUARDS and g.players["strikes"] == STRIKES
    assert g.players["one_strike_duplicates"] == ["strike_sacrifice", "strike_converge"]
    assert g.players["z_up_info"] == ["strike_high", "strike_low", *LATE]      # plan L2.8c item 3
    assert g.players["z_up_label"] == sweep.load_gates(T114).players["z_up_label"]
    assert g.run["cells_per_batch"] == 72 and g.reference is None
    plan = {p.spec.name: p for p in sweep.build_plan(g)}
    sweeps = {n: p for n, p in plan.items() if p.spec.role == "sweep"}
    assert sorted(p.spec.size for p in sweeps.values()) == sorted(SIZES)
    for p in sweeps.values():
        assert p.spec.game == "blocking" and p.spec.name == f"r{p.spec.size}" and len(p.batches) == 1
        strikes = [s for s in STRIKES if s not in ("strike_sacrifice", "strike_converge")] \
            if p.spec.size.endswith("v1") else STRIKES
        assert list(p.cells) == [(a, b) for a in GUARDS for b in strikes]
    assert sum(len(p.cells) for p in sweeps.values()) == 5 * 54 + 10 * 72 == 990
    assert g.shortlist["candidates"] == [f"r{s}" for s in SIZES]


def test_k1_runs_first_in_the_main_file_and_alone_in_its_control_job_with_the_plans_bands():
    for path in (MAIN, K1):
        g = sweep.load_gates(path)
        band = {gr.name: (gr.size, gr.guards, gr.strikes, gr.expect_min, gr.expect_max)
                for gr in g.groups if gr.control == sweep.CELL_COUNT_BAND}
        assert band == K1_GROUPS
        assert all(g.group(n).game == "ratio" and g.games["ratio"].file == GAME_FILES["ratio"] for n in band)
        assert "ratio" in g.run["noiseless_game_files"] and set(band) <= set(g.cut["protected"])
        assert [gr.name for gr in g.groups][:2] == list(K1_GROUPS)
    assert [gr.name for gr in sweep.load_gates(K1).groups] == list(K1_GROUPS)
    assert sweep.load_gates(K1).controls["stop_on_fail"] and sweep.load_gates(MAIN).controls["stop_on_fail"]


def test_t114s_controls_then_5v3_and_its_same_seed_replay_and_the_info_arms_last_and_cuttable():
    g = sweep.load_gates(MAIN)
    plan = sweep.build_plan(g)
    order = [p.spec.name for p in plan]
    assert order[:8] == [*K1_GROUPS, "ctl_reach_fires_1v1", "ctl_reach_fires_5v3", "ctl_stand_still_1v1",
                         "ctl_stand_still_5v3", "r5v3", "ctl_same_seed"]
    ctl = {p.spec.name: (p.spec.control, sweep.group_game(g, p.spec), len(p.cells)) for p in plan
           if p.spec.role == "control" and p.spec.control != sweep.CELL_COUNT_BAND}
    assert ctl == {"ctl_reach_fires_1v1": ("reach_fires", ("zone_2p4_tag_off", "1v1"), 1),
                   "ctl_reach_fires_5v3": ("reach_fires", ("zone_2p4_tag_off", "5v3"), 1),
                   "ctl_stand_still_1v1": ("stand_still_never_reaches", ("blocking", "1v1"), 9),
                   "ctl_stand_still_5v3": ("stand_still_never_reaches", ("blocking", "5v3"), 9),
                   "ctl_same_seed": ("same_seed_twice", ("blocking", "5v3"), 72)}
    assert set(g.controls["global_checks"]) == set(sweep.GLOBAL_CHECKS)
    assert g.run["noiseless_game_files"] == ["ratio", "zone_2p4_tag_off"]
    info = {p.spec.name: p for p in plan if p.spec.role == "sensitivity"}
    assert order[-6:] == list(info) and set(info) == set(INFO_ARMS)
    for name, p in info.items():
        assert (p.spec.game, p.spec.size) == INFO_ARMS[name] and p.spec.strike_start_dz_m == 0
        assert list(p.cells) == [(a, b) for a in Z_GUARDS for b in STRIKES
                                 if not (p.spec.size.endswith("v1") and b in ("strike_sacrifice", "strike_converge"))]
    assert sorted(g.cut["protected"]) == sorted(set(order) - set(info))          # only the INFO arms may be cut


def test_the_reading_is_pre_registered_with_three_readings_and_no_t70_comparison():
    g = sweep.load_gates(MAIN)
    read = ratio.load_read(g.read)
    assert read["late_info"] == LATE and set(read["late_info"]) <= set(g.players["z_up_info"])
    assert not ratio.T70_KEYS & set(read)                                         # a noisy game is not T70's
    t114 = ratio.load_read(sweep.load_gates(T114).read)
    for key in ("defended_line", "defended_on", "min_dz_m", "clear_margin_m", "clip_seed", "clip_games",
                "clip_max_ticks", "clip_speed", "clip_fps", "clip_dpi"):
        assert read[key] == t114[key], key                                        # T114's reading, unchanged
    assert read["clip_seed"] != g.run["seed"]
    assert [k for k, _ in reader.readings(g, read)] == [reader.ALL, reader.WITHOUT_LATE, reader.WITHOUT_Z]
    assert reader.caveat(GUARDS, STRIKES, g.players["z_up_info"]) is not None
    r3v2 = {p.spec.name: p for p in sweep.build_plan(g)}["r3v2"]
    assert g.clips["group"] == "r3v2" and all(tuple(c) in r3v2.cells for c in g.clips["cells"])


def test_the_projection_is_empty_and_the_driver_refuses_the_run_until_the_pilot_fills_it(tmp_path):
    """2 Dec 2026: the pilot (runs/2026-12-02_ste_l29_pilot, RTX 5090) filled the main file's table before its first
    launch; the refusal is now checked on a copy with the table emptied again, as the file was written."""
    g = sweep.load_gates(MAIN)
    assert set(g.projection["seconds_per_batch_tick"]) == set(SIZES) and g.run["require_projection"] is True
    text = MAIN.read_text()
    head, tail = text.split("\n[projection.seconds_per_batch_tick]\n", 1)
    rest = tail.split("\n[", 1)
    emptied = tmp_path / MAIN.name
    emptied.write_text(head + "\n[projection.seconds_per_batch_tick]\n" + ("\n[" + rest[1] if len(rest) > 1 else ""))
    g = sweep.load_gates(emptied)
    assert g.projection == {"seconds_per_batch_tick": {}}
    args = argparse.Namespace(gates=emptied, run_dir=tmp_path / "run", cap_h=1.0, pilot=False, expect_gates_sha256=None)
    reason = driver.preflight(args, g)
    assert reason is not None and "fill it from the pilot" in reason


# ================================================================================================ the pilot and the cap
def test_the_pilot_file_times_the_main_files_players_on_its_noisy_game(tmp_path):
    main, pilot = sweep.load_gates(MAIN), sweep.load_gates(PILOT)
    assert pilot.pilot == main.pilot and pilot.players == main.players
    assert pilot.group("base").game == "blocking" and pilot.games["blocking"] == main.games["blocking"]
    assert main.pilot["sizes"] == SIZES and main.pilot["cells_per_batch"] == [main.run["cells_per_batch"]]
    assert len(driver.pilot_cells(pilot)) == 72 and set(driver.pilot_cells(pilot)) == {(a, b) for a in GUARDS for b in STRIKES}
    assert pilot.clips["reserve_s"] == main.clips["reserve_s"]
    with pytest.raises(KeyError):                                                 # the main file cannot run --pilot
        main.group("base")
    args = argparse.Namespace(gates=PILOT, run_dir=tmp_path / "run", cap_h=0.2, pilot=True,
                              expect_gates_sha256=None)
    assert driver.preflight(args, pilot) in (None, "the gate file plays on cuda and PyTorch sees no GPU")


def test_the_cap_rule_is_the_drivers_own_projection_of_the_main_plan():
    """Spec "Pilot and cap": with the pilot's rates (x 1.5) in the table, the main job's cap is the driver's projection of
    every batch to its tick cap, x the safety factor, + the clip reserve (project_cuts at launch: a smaller cap cuts the
    INFO arms, and one below the protected groups alone is refused). 59,200 batch-ticks in all."""
    g = sweep.load_gates(MAIN)
    plan = sweep.build_plan(g)
    ticks = sum(p.spec.ticks_cap(g.run) * len(p.batches) for p in plan)
    assert ticks == 15 * 2400 + 2400 + 2 * 2400 + 2 * 200 + 2 * 600 + 6 * 2400 == 59200
    unit = [{"size": s, "cells": 72, "seconds_per_tick": 1.0} for s in SIZES]
    grid = driver.project_grid(g, unit)
    assert grid[0]["projected_s"] == pytest.approx(59200.0) and not grid[0]["missing_sizes"]
    rates = {s: 0.01 * (k + 1) for k, s in enumerate(SIZES)}                     # any filled table
    filled = dataclasses.replace(g, projection={"seconds_per_batch_tick": rates})
    pts = [{"size": s, "cells": 72, "seconds_per_tick": r} for s, r in rates.items()]
    cap_s = driver.project_grid(filled, pts)[0]["with_margin_gpu_h"] * 3600
    cuts, estimate = driver.project_cuts(filled, plan, 0, {"done": [], "cut": [], "timing": {}}, cap_s)
    assert cuts == [] and estimate == pytest.approx(cap_s)
    cuts, _ = driver.project_cuts(filled, plan, 0, {"done": [], "cut": [], "timing": {}}, cap_s - 1)
    assert cuts and set(cuts) <= set(INFO_ARMS)                                   # short of it: INFO arms go first


def test_the_k1_jobs_worst_case_fits_its_cap():
    g = sweep.load_gates(K1)
    table = g.projection["seconds_per_batch_tick"]
    t114 = sweep.load_gates(T114).projection["seconds_per_batch_tick"]
    assert table == {"2v1": t114["2v1"], "3v2": t114["3v2"]}                     # T114's rates on the same game
    worst = sum(p.spec.ticks_cap(g.run) * len(p.batches) * table[p.spec.size] for p in sweep.build_plan(g))
    assert worst * g.cut["safety_factor"] + g.clips["reserve_s"] <= 0.2 * 3600
    assert "--cap-h 0.2" in K1.read_text()


# ================================================================================================ paired starts
@pytest.mark.parametrize("size", ["2v1", "3v2", "4v3"])
def test_every_game_file_played_at_a_size_draws_the_same_starts(size):
    """K1's noiseless file, the noisy main file and the two INFO files: the noise block does not touch the start draw, so
    the paired_starts control holds with K1 and the INFO arms at the same size (CPU draw; the CUDA draw follows the same
    code path)."""
    g = sweep.load_gates(MAIN)
    n, x = sweep.parse_size(size)
    starts = []
    for name in ("ratio", "blocking", "blocking_true", "blocking_3sigma"):
        game = sweep.SweepGame(sweep.variant_cfg(g, name), 2, 8, n, x, "cpu", int(g.run["seed"]), 0.0)
        game.reset()
        assert torch.equal(game.pos_m[:8], game.pos_m[8:])                       # tiled over the cells
        starts.append(game.pos_m[:8].clone())
    assert all(torch.equal(starts[0], s) for s in starts[1:])


# ================================================================================================ end to end (CPU)
def _tiny(tmp_path: Path) -> Path:
    """The main gate file at test sizes (CPU, 2 games per cell, 60-tick games, a placeholder projection): the code path,
    never a result. K1 stays first and keeps the full 2,400-tick game (its band needs finished games: a cut game fails it,
    ste/sweep.py); only its bands widen to the 2 games played (0-2), so it is played and checked inside the main file."""
    text = MAIN.read_text()
    for old, new in {'device = "cuda"': 'device = "cpu"', "games_per_cell = 1000": "games_per_cell = 2",
                     "ticks_cap = 2400                   # = the game": "ticks_cap = 60   # smoke",
                     "cap_check_every_ticks = 100": "cap_check_every_ticks = 2"}.items():
        assert old in text, old
        text = text.replace(old, new)
    for old, new in {"expect_max = 5\n": "expect_max = 2\nticks = 2400\n",
                     "expect_min = 766 ": "expect_min = 0 ", "expect_max = 870\n": "expect_max = 2\nticks = 2400\n"}.items():
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    text = text.replace("\nticks = 200", "\nticks = 30").replace("\nticks = 600", "\nticks = 20")
    head = "\n[projection.seconds_per_batch_tick]\n"
    assert text.count(head) == 1
    before, after = text.split(head, 1)                 # drop the pilot's filled lines (2 Dec 2026), keep what follows
    table, sep, later = after.partition("\n[")
    after = "\n".join(line for line in table.split("\n") if not line.startswith('"')) + sep + later
    text = before + head + "".join(f'"{s}" = 0.05\n' for s in SIZES) + after
    out = tmp_path / "ratio_noise_gates.toml"
    out.write_text(text)
    return out


@pytest.fixture(scope="module")
def tiny_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("l29")
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    out = tmp / "run"
    try:
        code = driver.main(["--gates", str(_tiny(tmp)), "--run-dir", str(out), "--cap-h", "1", "--no-clips"])
    finally:
        mp.undo()
    return code, out


def test_the_main_file_runs_on_the_cpu_with_every_control_passing_and_paired_starts_over_every_file(tiny_run):
    code, out = tiny_run
    assert code == EXIT_DONE
    result = json.loads((out / "results.json").read_text())
    assert result["controls_all_pass"], result["controls"]
    for name in K1_GROUPS:                                                       # K1 played and checked in the main file
        assert result["controls"][name]["status"] == "PASS"
        assert re.fullmatch(r"[0-2] holds in 2 games, band 0-2", result["controls"][name]["detail"])
    assert result["controls"]["paired_starts"]["detail"].startswith("15 start setting(s)")   # INFO arms paired too
    assert result["meta"]["position_noise"] == "on" and result["noise_label"] is None
    assert result["meta"]["noiseless_control_groups"] == [*K1_GROUPS, "ctl_reach_fires_1v1", "ctl_reach_fires_5v3"]
    groups = {g["name"]: g for g in result["groups"]}
    assert all(len(groups[f"r{s}"]["rows"]) == (54 if s.endswith("v1") else 72) for s in SIZES)
    assert all(len(groups[n]["rows"]) == (18 if n.endswith("v1") else 24) for n in INFO_ARMS)


def test_the_reader_reads_three_readings_with_the_height_caveat(tiny_run):
    code, out = tiny_run
    assert code == EXIT_DONE
    assert reader.main(["--run-dir", str(out), "--no-clips"]) == 0
    read = json.loads((out / "ratio_readings.json").read_text())
    assert [k for k, _ in read["readings"]] == [reader.ALL, reader.WITHOUT_LATE, reader.WITHOUT_Z]
    assert read["late_info"] == LATE and read["caveat"] and read["noise_label"] is None
    assert sorted(read["sizes"]) == sorted(SIZES)                               # the INFO arms are not sizes
    assert read["t70"]["available"] is False
