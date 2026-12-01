"""R65 filter option B screen at the 1.15 m tag (INFO; owner ruling R65, 1 Dec 2026): the CPU screen's game files and gate
file (configs/ste_l2/optb_1p15_*.toml; spec ste_learning/drafts/OPTB_1P15_SPEC.md).

What is checked here (CPU only): each game file is configs/ste_l011/tag_1p15.toml (T50's 1.15 m game) value for value but
for the keys its header names; the gate file pins every game file by sha256 (equal to the files) and T50's 1.15 m
reference (the one the LS1 1.15 m gate files pin), loads in the sweep driver's loader, plays every group at 3v3 on the
CPU from T44's starts, holds the planned groups (the reference replay of the 30 even-split cells, the 30 option B cells,
T70's cheap known-answer controls), its groups differ only in the named keys, and its worst case fits the cap it states;
the launcher knows its task (L2.1, 0 GPU-h); and the screen at test sizes runs end to end with every control passing,
writes the filter counts, and is read by scripts/ste_optb_1p15_read.py."""
from __future__ import annotations

import copy
import json
import sys
import tomllib
from pathlib import Path

import numpy as np
import pytest

from svg_training.ste import budget, exploit, shared, sweep
from svg_training.ste.run_contract import EXIT_DONE

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_optb_1p15_read as reader  # noqa: E402
import ste_sweep_l011 as screen  # noqa: E402

L2 = ROOT / "configs" / "ste_l2"
GATES = L2 / "optb_1p15_screen_gates.toml"
TAG_1P15 = ROOT / "configs" / "ste_l011" / "tag_1p15.toml"
SKILLS_1P15 = ROOT / "configs" / "ste_ls1" / "skills_gates_1p15.toml"     # the LS1 1.15 m gate file (T50's reference)
OPTION_B = {"share": "guard_yields"}
# file -> (the tables it adds, the [tag] keys it changes); every file adds [filter] (option B)
FILES = {
    "optb_1p15_gy": ({"filter": OPTION_B}, {}),
    "optb_1p15_gy_tag_10m": ({"filter": OPTION_B}, {"radius_m": 10.0}),
    "optb_1p15_gy_tag_0p05": ({"filter": OPTION_B}, {"radius_m": 0.05}),
}
GUARDS = ["guard_parked_centre", "guard_parked_ring", "guard_mark_edge", "guard_mirror", "guard_field"]
STRIKES = ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]
WORST_TICKS = 100 + 200 + 3 * 2400 + 600 + 200 + 600          # 8 batches: fires, reach, replay, gy, same seed, 3 zero


def _cfg(path: Path):
    return sweep.load_game_cfg(path, local_dir=None, use_local=False)[0]


# ================================================================================================ the game files
@pytest.mark.parametrize("name", list(FILES))
def test_each_game_file_is_tag_1p15_but_for_the_keys_its_header_names(name):
    tables, tag = FILES[name]
    want = copy.deepcopy(tomllib.loads(TAG_1P15.read_text()))
    want.update(copy.deepcopy(tables))
    want["tag"].update(tag)
    path = L2 / f"{name}.toml"
    assert tomllib.loads(path.read_text()) == want
    cfg = _cfg(path)                                                              # the loader accepts it
    assert cfg.filter.share == "guard_yields" and not cfg.landing.enabled          # option B, landing off (R65)
    assert cfg.team_size.mode == "fixed" and cfg.dropout_fraction == 0.0
    head = path.read_text().split("\n\n")[0].replace("\n# ", " ")
    assert "Study file: no run of record uses it" in head and "LS1.4 keeps the even split" in head
    marked = head.split("except the lines marked OPTB: ")[1].split(". Values")[0]
    assert marked == ", ".join([f"tag.{k}" for k in tag] + [f"[{k}]" for k in tables])
    share = next(x for x in path.read_text().splitlines() if x.startswith("share = "))
    assert "PROPOSED, P2 OPEN" in share and "no run of record uses it" in share


def test_the_even_split_and_option_b_games_differ_only_in_the_filter_share():
    even, option_b = _cfg(TAG_1P15), _cfg(L2 / "optb_1p15_gy.toml")
    assert even.filter.share == "equal" and option_b.replace(**{"filter.share": "equal"}) == even
    assert "[filter]" not in TAG_1P15.read_text() and "[landing]" not in TAG_1P15.read_text()   # T50's file untouched


# ================================================================================================ the gate file
def test_the_gate_file_pins_every_file_and_t50s_reference_and_loads_in_the_driver():
    g = sweep.load_gates(GATES)
    assert not sweep.game_file_problems(g)
    for name in FILES:
        assert g.games[name].file == f"configs/ste_l2/{name}.toml"
        assert g.games[name].sha256 == exploit.sha256_file(L2 / f"{name}.toml")
    assert g.games["tag_1p15"].file == "configs/ste_l011/tag_1p15.toml"
    assert g.games["tag_1p15"].sha256 == exploit.sha256_file(TAG_1P15)
    assert g.games["zone_2p4_tag_off"].sha256 == exploit.sha256_file(ROOT / "configs/ste_l011/zone_2p4_tag_off.toml")
    assert g.run["task"] == "L2.1" and g.run["kind"] == "INFO" and g.run["device"] == "cpu"
    assert g.run["games_per_cell"] == 1000 and g.run["ticks_cap"] == 2400 and g.run["seed"] == 110000
    assert g.run["cells_per_batch"] == 30                                         # T50's batch layout
    skills = tomllib.loads(SKILLS_1P15.read_text())["reference"]
    assert {k: g.reference[k] for k in ("file", "sha256", "start_sha256")} == \
        {k: skills[k] for k in ("file", "sha256", "start_sha256")}               # T50's 1.15 m cells, T44's starts
    assert g.reference["variant"] == "tag_1p15"
    assert screen.reference_problem(g) is None                                   # every group can play T44's starts
    assert g.players["guards"] == GUARDS and g.players["strikes"] == STRIKES


def test_the_groups_are_the_reference_replay_option_b_and_t70s_cheap_controls():
    g = sweep.load_gates(GATES)
    plan = {p.spec.name: p for p in sweep.build_plan(g)}
    assert all(sweep.group_game(g, p.spec)[1] == "3v3" for p in plan.values())
    sweeps = {n: (p.spec.game, len(p.cells)) for n, p in plan.items() if p.spec.role == "sweep"}
    assert sweeps == {"gy": ("optb_1p15_gy", 30)}
    ctl = {n: (p.spec.control, p.spec.game, len(p.cells)) for n, p in plan.items() if p.spec.role == "control"}
    assert ctl == {"ctl_tag_fires_3v3": ("tag_fires", "optb_1p15_gy_tag_10m", 1),
                   "ctl_reach_fires_3v3": ("reach_fires", "zone_2p4_tag_off", 1),
                   "ctl_reference_replay": ("reference_replay", "tag_1p15", 30),
                   "ctl_same_seed": ("same_seed_twice", None, 30),
                   "ctl_stand_still": ("stand_still_never_reaches", "optb_1p15_gy", 5),
                   "ctl_still_3v3": ("stand_still_zero_tags", "optb_1p15_gy", 1),
                   "ctl_tiny_tag": ("zero_tags", "optb_1p15_gy_tag_0p05", 5)}
    assert plan["ctl_same_seed"].spec.of_group == "gy"
    assert [p.spec.name for p in sweep.build_plan(g)][:4] == ["ctl_tag_fires_3v3", "ctl_reach_fires_3v3",
                                                             "ctl_reference_replay", "gy"]
    assert sorted(plan["gy"].cells) == sorted(plan["ctl_reference_replay"].cells)          # paired, cell for cell
    assert sum(len(p.cells) for p in plan.values()) == 103 and sum(len(p.batches) for p in plan.values()) == 8
    assert sorted(g.cut["protected"]) == sorted(plan)                            # nothing is cut
    assert g.shortlist["candidates"] == g.shortlist["always"] == ["gy"] and g.shortlist["max_variants"] == 1
    assert set(g.shortlist["info_reference"]) == {"ctl_reference_replay"}
    assert g.clips["group"] == "gy"


def test_the_worst_case_fits_the_cap_the_header_states():
    g = sweep.load_gates(GATES)
    plan = sweep.build_plan(g)
    ticks = sum(p.spec.ticks_cap(g.run) * len(p.batches) for p in plan)
    assert ticks == WORST_TICKS
    rate = g.projection["seconds_per_batch_tick"]["3v3"]
    projected = ticks * rate * g.cut["safety_factor"] + g.clips["reserve_s"]
    text = GATES.read_text()
    cap_h = float(text.split("--cap-h is the effective-hour cap of the job (")[1].split(")")[0])
    assert projected <= cap_h * 3600
    assert screen.project_cuts(g, plan, 0, {"done": [], "cut": [], "timing": {}}, cap_h * 3600) == \
        ([], pytest.approx(projected))


def test_the_launcher_knows_the_task_and_asks_no_gpu_hours():
    g = sweep.load_gates(GATES)
    usage = budget.check_launch(g.run["task"], 0.0)
    assert usage.task_cap_gpu_h == 0.0
    with pytest.raises(budget.BudgetError):
        budget.check_launch(g.run["task"], 0.01)                                  # a CPU task: no GPU-hours


# ================================================================================================ end to end (CPU)
def _tiny(tmp_path: Path) -> Path:
    """The gate file at test sizes (4 games per cell, short games): a test of the code path, never a result."""
    text = GATES.read_text()
    for old, new in {"games_per_cell = 1000": "games_per_cell = 4",
                     "ticks_cap = 2400                   # = the game": "ticks_cap = 300   # smoke",
                     "\nticks = 100": "\nticks = 3", "cap_check_every_ticks = 100": "cap_check_every_ticks = 2"}.items():
        assert old in text, old
        text = text.replace(old, new)
    text = text.replace("\nticks = 200", "\nticks = 60", 1).replace("\nticks = 200", "\nticks = 3", 1)   # reach fires; still
    text = text.replace("\nticks = 600", "\nticks = 40")                         # stand still; tiny tag
    text = text.replace("[run]\n", '[run]\nposition_noise = "noiseless"\n', 1)   # R70: a unit test plays noiseless games
    out = tmp_path / "optb_gates.toml"
    out.write_text(text)
    return out


@pytest.fixture(scope="module")
def tiny_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("optb")
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    out = tmp / "run"
    code = screen.main(["--gates", str(_tiny(tmp)), "--run-dir", str(out), "--cap-h", "1", "--no-clips"])
    mp.undo()
    return code, out


def test_the_screen_runs_on_the_cpu_with_every_control_passing(tiny_run):
    code, out = tiny_run
    assert code == EXIT_DONE
    result = json.loads((out / "results.json").read_text())
    assert result["controls_all_pass"], result["controls"]
    assert result["controls"]["ctl_reference_replay"]["status"] == "PASS"       # the 1.15 m cells replay T50's games
    groups = {g["name"]: g for g in result["groups"]}
    assert len(groups["gy"]["rows"]) == 30 and len(groups["ctl_reference_replay"]["rows"]) == 30
    assert result["shortlist"]["shortlist"] == ["gy"]
    starts = exploit.load_reference(ROOT / sweep.load_gates(GATES).reference["file"]).starts_m[:4]
    for name in ("gy", "ctl_reference_replay"):
        z = np.load(out / "cells" / f"{name}__b00.npz")
        assert np.array_equal(z["start_pos_m"][:4], starts)                       # T44's, loaded
        for key in sweep.FILTER_COUNT_KEYS:                                         # the convergence count is written
            assert key in z.files and z[key].shape == z["outcome"].shape
        assert int(z["filter_fallback_ticks"].sum()) == 0 or name == "gy"          # no fallback with the even split


def test_the_reader_reads_the_tiny_run(tiny_run):
    _, out = tiny_run
    assert reader.main(["--run-dir", str(out)]) == 0
    read = json.loads((out / "optb_1p15_readings.json").read_text())
    assert read["reading2"]["available"] and len(read["reading1"]["cells"]) == 30
    assert set(read["driver_shortlist"]) == {"gy", "ctl_reference_replay"}       # H, R, g*, s* quoted (None at test size)
    assert read["plumbing"]["games"] == 30 * 4
