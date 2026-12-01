"""STE task L2.7 Blocking game team-size ratio test (INFO; owner ruling R68, 1 Dec 2026): the game file, the two gate files,
the task's budget, the reading's arithmetic, and the test end to end at test sizes (spec ste_learning/drafts/
RATIO_TEST_SPEC.md).

Checked here (CPU only): the blocking game file is configs/ste_l011/tag_1p15.toml value for value but for [tag] mode
"off"; the GPU gate file pins it, plays all 15 sizes nGvxS (n 1..5, x 1..3) with every Guard script against every Strike
script, holds the known-answer controls, the no_tags check and the pre-registered [read], and its worst case fits the
cap it states; the CPU control gate file replays T70's 12 tag-off cells from the pinned reference on T44's starts; the
launcher knows task L2.7; the driver's no_tags check fails a game with a tag; and the test at test sizes runs end to end
on the CPU with every control passing, and is read by scripts/ste_ratio_read.py (ratio table, passes, filter counts,
heat map, clips), which withholds its words when a control fails. Observed in the training simulator."""
from __future__ import annotations

import copy
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path

import numpy as np
import pytest

from svg_training.ste import budget, exploit, ratio, shared, sweep
from svg_training.ste.run_contract import EXIT_CONTROL_FAILED, EXIT_DONE

ROOT = sweep.ROOT
sys.path.insert(0, str(ROOT / "scripts"))
import ste_ratio_read as reader  # noqa: E402
import ste_sweep_l011 as driver  # noqa: E402

L2 = ROOT / "configs" / "ste_l2"
GAME = L2 / "ratio_1p15_tag_off.toml"
GATES = L2 / "ratio_test_gates.toml"
CPU_GATES = L2 / "ratio_t70_replay_gates.toml"
T70_REF = L2 / "t70_tag_off_reference.npz"
TAG_1P15 = ROOT / "configs" / "ste_l011" / "tag_1p15.toml"
T44_STARTS = "5aeba7ab2b582f2973034c8203c17ed3e8239fef7029a1f991fe95b82369843c"
GUARDS = ["guard_parked_centre", "guard_parked_ring", "guard_mark_edge", "guard_mark_inside", "guard_mirror",
          "guard_field"]
STRIKES = ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]
SIZES = [f"{n}v{x}" for x in (1, 2, 3) for n in range(1, 6)]


def _cfg(path: Path):
    return sweep.load_game_cfg(path, local_dir=None, use_local=False)[0]


def _cap_h(path: Path) -> float:
    return float(path.read_text().split("--cap-h is the effective-hour cap of the job (")[1].split(")")[0]) \
        if "--cap-h is the effective-hour cap" in path.read_text() else \
        float(path.read_text().split("--cap-h ")[1].split(" ")[0])


# ================================================================================================ the game file
def test_the_game_file_is_tag_1p15_but_for_the_tag_mode():
    want = copy.deepcopy(tomllib.loads(TAG_1P15.read_text()))
    want["tag"]["mode"] = "off"
    assert tomllib.loads(GAME.read_text()) == want
    cfg = _cfg(GAME)
    assert cfg.tag.mode == "off" and cfg.tag.radius_m == 1.15                    # the radius is not read with the tag off
    assert cfg.filter.share == "equal" and not cfg.landing.enabled and cfg.starling.enabled is True
    assert tuple(cfg.arena.height_band_m) == (0.5, 1.8)                          # the lab's goal box: the only height limit
    assert min(cfg.rules.keepout_guard_m, cfg.rules.keepout_strike_m) == 1.1
    assert cfg.team_size.mode == "fixed" and cfg.dropout_fraction == 0.0
    head = GAME.read_text().split("\n\n")[0]
    assert '[tag] mode "nearest_pair_1for1" -> "off"' in head.replace("\n# ", " ")


def test_the_game_file_is_the_tag_off_controls_but_for_unread_or_inert_keys():
    mine = tomllib.loads(GAME.read_text())
    tag_off = tomllib.loads((ROOT / "configs" / "ste_l011" / "tag_off.toml").read_text())
    tag_off["tag"]["radius_m"] = 1.15
    assert mine == tag_off                                                       # L0.11's tag-off control, radius aside
    t70 = tomllib.loads((L2 / "l25_landing_tag_off.toml").read_text())
    t70.pop("landing")
    t70["tag"]["radius_m"] = 1.15
    assert mine == t70                                                           # T70's tag-off game, landing aside


# ================================================================================================ the GPU gate file
def test_the_gate_file_pins_the_game_files_and_loads():
    g = sweep.load_gates(GATES)
    assert not sweep.game_file_problems(g)
    assert g.games["ratio"].file == "configs/ste_l2/ratio_1p15_tag_off.toml"
    assert g.games["ratio"].sha256 == exploit.sha256_file(GAME)
    assert g.run["task"] == "L2.7" and g.run["kind"] == "INFO" and g.run["device"] == "cuda"
    assert g.run["games_per_cell"] == 1000 and g.run["ticks_cap"] == 2400 and g.run["seed"] == 110000
    assert g.run["cells_per_batch"] == 36 and g.reference is None                 # every size draws its own starts
    assert g.players["guards"] == GUARDS and g.players["strikes"] == STRIKES
    assert g.players["one_strike_duplicates"] == ["strike_sacrifice", "strike_converge"]
    assert g.players["z_up_info"] == ["strike_high", "strike_low"]


def test_every_size_up_to_5v3_plays_every_guard_script_against_every_strike_script_in_one_batch():
    g = sweep.load_gates(GATES)
    plan = {p.spec.name: p for p in sweep.build_plan(g)}
    sweeps = {n: p for n, p in plan.items() if p.spec.role == "sweep"}
    assert sorted(p.spec.size for p in sweeps.values()) == sorted(SIZES)
    for p in sweeps.values():
        assert p.spec.game == "ratio" and p.spec.name == f"r{p.spec.size}" and len(p.batches) == 1
        strikes = STRIKES[:4] if p.spec.size.endswith("v1") else STRIKES
        assert list(p.cells) == [(a, b) for a in GUARDS for b in strikes]
    assert sum(len(p.cells) for p in sweeps.values()) == 5 * 24 + 10 * 36 == 480
    ctl = {n: (p.spec.control, p.spec.game, sweep.group_game(g, p.spec)[1], len(p.cells))
           for n, p in plan.items() if p.spec.role == "control"}
    assert ctl == {"ctl_reach_fires_1v1": ("reach_fires", "zone_2p4_tag_off", "1v1", 1),
                   "ctl_reach_fires_5v3": ("reach_fires", "zone_2p4_tag_off", "5v3", 1),
                   "ctl_stand_still_1v1": ("stand_still_never_reaches", "ratio", "1v1", 6),
                   "ctl_stand_still_5v3": ("stand_still_never_reaches", "ratio", "5v3", 6),
                   "ctl_same_seed": ("same_seed_twice", None, "5v3", 36)}
    order = [p.spec.name for p in sweep.build_plan(g)]
    assert order[:6] == ["ctl_reach_fires_1v1", "ctl_reach_fires_5v3", "ctl_stand_still_1v1", "ctl_stand_still_5v3",
                         "r5v3", "ctl_same_seed"]                                # a CUDA non-repeat shows early
    assert sorted(g.cut["protected"]) == sorted(plan)                            # nothing is cut
    assert set(g.controls["global_checks"]) == set(sweep.GLOBAL_CHECKS) and "no_tags" in sweep.GLOBAL_CHECKS
    assert g.shortlist["candidates"] == [f"r{s}" for s in SIZES] and g.shortlist["always"] == []
    assert g.clips["group"] == "r3v3"


def test_the_reading_is_pre_registered_in_the_gate_file():
    g = sweep.load_gates(GATES)
    read = ratio.load_read(g.read)
    assert read["defended_line"] == 0.5 and read["defended_on"] == "wilson_low"
    assert read["min_dz_m"] == 0.05 and read["clear_margin_m"] == 0.5
    assert read["t70_reference"] == "configs/ste_l2/t70_tag_off_reference.npz"
    assert read["t70_reference_sha256"] == exploit.sha256_file(T70_REF) and read["t70_group"] == "r3v3"
    assert read["clip_seed"] != g.run["seed"]                                    # clips never on the scoring starts


def test_the_worst_case_fits_the_cap_the_header_states():
    g = sweep.load_gates(GATES)
    plan = sweep.build_plan(g)
    table = g.projection["seconds_per_batch_tick"]
    assert set(table) == set(SIZES)
    worst = sum(p.spec.ticks_cap(g.run) * len(p.batches) * table[sweep.group_game(g, p.spec)[1]] for p in plan)
    projected = worst * g.cut["safety_factor"] + g.clips["reserve_s"]
    assert worst == pytest.approx(2800.0, abs=1.0) and projected == pytest.approx(3680.0, abs=1.0)
    cap_h = _cap_h(GATES)
    assert cap_h == 1.2 and projected <= cap_h * 3600
    cuts, estimate = driver.project_cuts(g, plan, 0, {"done": [], "cut": [], "timing": {}}, cap_h * 3600)
    assert cuts == [] and estimate == pytest.approx(projected)


def test_the_launcher_knows_the_task_and_its_cap():
    assert budget.check_launch("L2.7", 1.2).task_cap_gpu_h == 1.2
    assert budget.check_launch("L2.7", 0.0).task_cap_gpu_h == 1.2                 # the CPU control job asks nothing
    with pytest.raises(budget.BudgetError):
        budget.check_launch("L2.7", 1.3)


# ================================================================================================ the CPU control job
def test_the_cpu_control_job_replays_t70s_tag_off_cells_on_t44s_starts():
    g = sweep.load_gates(CPU_GATES)
    assert not sweep.game_file_problems(g) and driver.reference_problem(g) is None
    assert g.run["device"] == "cpu" and g.run["task"] == "L2.7" and g.run["cells_per_batch"] == 12
    assert g.games["ratio"] == sweep.load_gates(GATES).games["ratio"]            # the same game file
    assert g.reference["file"] == "configs/ste_l2/t70_tag_off_reference.npz"
    assert g.reference["sha256"] == exploit.sha256_file(T70_REF) and g.reference["start_sha256"] == T44_STARTS
    ref = exploit.load_reference(T70_REF)
    assert ref.start_sha256 == T44_STARTS and ref.meta["groups"] == ["ctl_tag_off_landing"]
    assert "T70" in ref.meta["source"] and ref.meta["seed"] == 110000
    plan = sweep.build_plan(g)
    assert [p.spec.name for p in plan] == ["ctl_t70_replay"] and plan[0].spec.control == "reference_replay"
    assert list(plan[0].cells) == [(a, b) for a in ("guard_parked_centre", "guard_parked_ring") for b in STRIKES]
    assert set(ref.cells) == {("ratio", a, b) for a, b in plan[0].cells}       # T70's batch, in T70's order
    worst = 2400 * g.projection["seconds_per_batch_tick"]["3v3"] * g.cut["safety_factor"] + g.clips["reserve_s"]
    assert worst <= _cap_h(CPU_GATES) * 3600


# ================================================================================================ the loader and the words
def test_the_read_section_is_checked(tmp_path):
    good = sweep.load_gates(GATES).read
    for change, match in (({"extra": 1}, "unknown"), ({"defended_on": "median"}, "defended_on"),
                          ({"defended_line": 1.5}, "defended_line"), ({"min_dz_m": -0.1}, "min_dz_m")):
        with pytest.raises(ValueError, match=match):
            ratio.load_read({**good, **change})
    with pytest.raises(ValueError, match="missing"):
        ratio.load_read({k: v for k, v in good.items() if k != "clip_seed"})
    with pytest.raises(ValueError, match=r"\[read\]"):
        ratio.load_read(None)
    bad = tmp_path / "g.toml"
    bad.write_text(GATES.read_text().replace("[read]\n", "read = 3\n[not_read]\n"))
    with pytest.raises(ValueError):
        sweep.load_gates(bad)
    assert sweep.load_gates(L2 / "optb_1p15_screen_gates.toml").read is None     # older gate files: no [read]


def test_the_words_and_the_ratio_table():
    v = ratio.verdict(560, 1000, 0.5)                                            # 56.0 % (52.9-59.0)
    assert v["wilson_low"] == "defended" and v["point"] == "defended"
    v = ratio.verdict(510, 1000, 0.5)                                            # 51.0 % (47.9-54.1): straddles
    assert v["wilson_low"] == "cannot tell" and v["point"] == "defended"
    v = ratio.verdict(440, 1000, 0.5)
    assert v["wilson_low"] == "not defended" and v["point"] == "not defended"
    words = {(1, 1): ratio.verdict(100, 1000, 0.5), (2, 1): ratio.verdict(600, 1000, 0.5),
             (3, 1): ratio.verdict(510, 1000, 0.5), (4, 1): ratio.verdict(700, 1000, 0.5),
             (1, 2): ratio.verdict(0, 1000, 0.5)}
    rows = ratio.ratio_table(words, "wilson_low", [1, 2, 3, 4], [1, 2])
    assert rows[0] == {"strikes": 1, "smallest_guards": 2, "not_defended_above": [3], "not_played": []}
    assert rows[1] == {"strikes": 2, "smallest_guards": None, "not_defended_above": [], "not_played": [2, 3, 4]}


def test_the_best_guard_is_the_maximin_with_its_hardest_strike():
    r = ratio.rate
    holds = {("a", "s1"): r(900, 1000), ("a", "s2"): r(300, 1000), ("b", "s1"): r(500, 1000),
             ("b", "s2"): r(450, 1000), ("c", "s1"): r(450, 1000), ("c", "s2"): r(990, 1000)}
    b = ratio.best_guard(holds, ["a", "b", "c"], ["s1", "s2"])
    assert b["best"]["guard"] == "b" and b["best"]["hardest_strike"] == "s2" and b["best"]["k"] == 450
    assert ratio.best_guard(holds, ["a", "b", "c"], ["s1"])["best"]["guard"] == "a"   # one Strike script only
    tie = ratio.best_guard({("b", "s1"): r(450, 1000), ("c", "s1"): r(450, 1000)}, ["b", "c"], ["s1"])
    assert tie["best"]["guard"] == "b"                                           # a full tie goes to the listed order


# ================================================================================================ no_tags
def _gate_text(groups: str, protected: list[str], extra_games: str = "") -> str:
    """The GPU gate file at test sizes with other groups: CPU, 3 games a cell, short games."""
    text = GATES.read_text()
    head, rest = text.split("[[groups]]", 1)
    tail = "# ------------------------------------------------------------------------------------------------ the cut" \
        + rest.split("# ------------------------------------------------------------------------------------------------ the cut", 1)[1]
    head = head.replace("[confounds]", extra_games + "\n[confounds]")
    head = head.replace("[run]\n", '[run]\nposition_noise = "noiseless"\n', 1)   # R70: a unit test plays noiseless games
    tail = re.sub(r"protected = \[[^\]]*\]", "protected = [" + ", ".join(f'"{p}"' for p in protected) + "]", tail)
    text = head + groups + "\n" + tail
    for old, new in {'device = "cuda"': 'device = "cpu"', "games_per_cell = 1000": "games_per_cell = 3",
                     "ticks_cap = 2400                   # = the game": "ticks_cap = 120   # smoke",
                     "cap_check_every_ticks = 100": "cap_check_every_ticks = 2", "clip_games = 4": "clip_games = 2",
                     "clip_max_ticks = 2400": "clip_max_ticks = 150", "clip_dpi = 50": "clip_dpi = 30"}.items():
        assert old in text, old
        text = text.replace(old, new)
    return text


def test_the_no_tags_check_fails_a_game_with_a_tag(tmp_path):
    tag_on = (f'tag_on = {{ file = "configs/ste_l011/tag_10m.toml", sha256 = '
              f'"{exploit.sha256_file(ROOT / "configs/ste_l011/tag_10m.toml")}" }}\n')
    groups = ('[[groups]]\nname = "r3v3"\nrole = "sweep"\nfactor = "team size"\nlevel = "x"\ngame = "tag_on"\n'
              'size = "3v3"\nguards = ["zero"]\nstrikes = ["zero"]\nticks = 3\n')
    text = _gate_text(groups, ["r3v3"], tag_on)
    text = re.sub(r"candidates = \[[^\]]*\]", 'candidates = ["r3v3"]', text)
    gates = tmp_path / "tags.toml"
    gates.write_text(text)
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp_path / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    try:
        code = driver.main(["--gates", str(gates), "--run-dir", str(tmp_path / "run"), "--cap-h", "1", "--no-clips"])
    finally:
        mp.undo()
    controls = json.loads((tmp_path / "run" / "controls.json").read_text())
    assert code == EXIT_CONTROL_FAILED and controls["no_tags"]["status"] == "FAIL"   # a 10 m tag fires at once
    assert controls["no_tags"]["detail"].startswith("9 tags in 3 games")


# ================================================================================================ end to end (CPU)
def _tiny(tmp_path: Path) -> Path:
    """The GPU gate file at test sizes (CPU, 3 games per cell, 120-tick games): the code path, never a result."""
    text = GATES.read_text()
    for old, new in {'device = "cuda"': 'device = "cpu"', "games_per_cell = 1000": "games_per_cell = 3",
                     "ticks_cap = 2400                   # = the game": "ticks_cap = 120   # smoke",
                     "cap_check_every_ticks = 100": "cap_check_every_ticks = 2", "clip_games = 4": "clip_games = 2",
                     "clip_max_ticks = 2400": "clip_max_ticks = 150", "clip_dpi = 50": "clip_dpi = 30"}.items():
        assert old in text, old
        text = text.replace(old, new)
    text = text.replace("\nticks = 200", "\nticks = 60").replace("\nticks = 600", "\nticks = 40")
    text = text.replace("[run]\n", '[run]\nposition_noise = "noiseless"\n', 1)   # R70: a unit test plays noiseless games
    out = tmp_path / "ratio_gates.toml"
    out.write_text(text)
    return out


@pytest.fixture(scope="module")
def tiny_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("ratio")
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    out = tmp / "run"
    try:
        code = driver.main(["--gates", str(_tiny(tmp)), "--run-dir", str(out), "--cap-h", "1", "--no-clips"])
    finally:
        mp.undo()
    return code, out


def test_the_test_runs_on_the_cpu_with_every_control_passing(tiny_run):
    code, out = tiny_run
    assert code == EXIT_DONE
    result = json.loads((out / "results.json").read_text())
    assert result["controls_all_pass"], result["controls"]
    assert set(result["controls"]) >= {"ctl_reach_fires_1v1", "ctl_reach_fires_5v3", "ctl_stand_still_1v1",
                                       "ctl_stand_still_5v3", "ctl_same_seed", "no_tags", "paired_starts"}
    assert result["controls"]["paired_starts"]["detail"].startswith("15 start setting(s)")   # one start set per size
    groups = {g["name"]: g for g in result["groups"]}
    for s in SIZES:
        assert len(groups[f"r{s}"]["rows"]) == (24 if s.endswith("v1") else 36)
        z = np.load(out / "cells" / f"r{s}__b00.npz")
        for key in (*sweep.PASS_KEYS, sweep.FILTER_ACTIVE_KEY, *sweep.FILTER_COUNT_KEYS):
            assert key in z.files, key
        assert z["reached"].shape == (len(groups[f"r{s}"]["rows"]) * 3, int(s[-1]))
        assert int(z["tags"].sum()) == 0
    assert sum(r["reaching_drones"] for g in groups.values() if g["role"] == "sweep" for r in g["rows"]) > 0


def test_the_reader_reads_the_tiny_run(tiny_run):
    _, out = tiny_run
    assert reader.main(["--run-dir", str(out)]) == 0
    read = json.loads((out / "ratio_readings.json").read_text())
    assert read["readable"] and read["controls_all_pass"] and set(read["sizes"]) == set(SIZES)
    for s in read["sizes"].values():
        assert s["all"]["best_guard"] in GUARDS and s["all"]["word"] in ("defended", "not defended", "cannot tell")
        assert s["without_z_up"]["hardest_strike"] not in ("strike_high", "strike_low")
        p = s["passes_all_cells"]
        assert p["reaching_drones"] == sum(p[c] for c in ratio.PASS_CLASSES)
        assert 0 < s["busy_all_cells"]["games"] <= len(s["cells"]) * 3            # finished games (120-tick smoke)
    rows = read["ratio"]["all"]["wilson_low"]
    assert [r["strikes"] for r in rows] == [1, 2, 3]
    assert read["t70"]["available"] is False                                     # a CPU draw: not T44's starts
    assert (out / "figures" / "ratio_heatmap.png").stat().st_size > 10_000
    gifs = sorted((out / "videos").glob("ratio_*.gif"))
    assert gifs and all(g.stat().st_size > 0 for g in gifs)
    assert any(c.startswith("videos/ratio_3v3_") for c in read["clips"])
    md = (out / "ratio_readings.md").read_text()
    assert "## Ratio table: every Strike script" in md and "## How the Strike drones got through" in md
    assert "## How often the safety filter was busy" in md and "observed in the training simulator" in md.lower()


def test_the_reader_withholds_its_words_when_a_control_failed(tiny_run, tmp_path):
    _, out = tiny_run
    bad = tmp_path / "run"
    shutil.copytree(out, bad, ignore=shutil.ignore_patterns("videos", "figures", "*.lock"))
    controls = json.loads((bad / "controls.json").read_text())
    controls["ctl_same_seed"]["status"] = "FAIL"
    (bad / "controls.json").write_text(json.dumps(controls))
    assert reader.main(["--run-dir", str(bad), "--no-clips"]) == 0
    read = json.loads((bad / "ratio_readings.json").read_text())
    assert not read["readable"] and read["ratio"] is None
    assert reader.NOT_READ in (bad / "ratio_readings.md").read_text()
    (bad / "gates.toml").write_text((bad / "gates.toml").read_text() + "\n# changed\n")
    assert reader.main(["--run-dir", str(bad), "--no-clips"]) == 2              # not the pinned gate file
