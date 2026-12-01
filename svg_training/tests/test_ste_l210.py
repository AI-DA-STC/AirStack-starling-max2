"""STE task L2.10 Height scripts on tier 1 and tier 2 (INFO; owner ruling R70 point 4): the two gate files
(configs/ste_l2/l210_tier1_gates.toml, l210_tier2_gates.toml), ``exploit.play_cells``'s pass record and kept games, the
tier-2 driver (scripts/ste_tier2_l210.py) and the reader (scripts/ste_l210_read.py). Spec
ste_learning/drafts/L2_10_SPEC.md, build item 6.

CPU only, no Isaac. Checked here: the gate files load and pin; the K1 bands; both pass the R70 scan; the tier-2 config is
the blocking file plus two keys; a physics config without position noise, or a noiseless file, is refused outside a
control; the starts come from the tier-1 run and a changed start is refused; play_cells keeps its keys bit for bit and
returns the pass record and the kept games; the tier-1 sweep driver and the tier-2 driver end to end on the CPU (the
tier-2 one on the PyTorch reference world) at 2v1, 3v2 and 4v3 (16 games, 60 ticks), every control passing; z_lift on
the real scripts and with a parent named as its _z Guard; the words are L2.6's; the owner flag and the pick rules;
nothing is written outside the run folder; the tier-2 driver's run contract (a stop exits 4 and the same command
resumes at the next unchecked batch, the cap exits 3, a non-finite value 5 and a failed control 6, both never
retried; QC review round 1); the capture's parked-drone fill equals the per-frame loop it replaced."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np
import pytest
import torch

from svg_training.core.game_config import EstimateErrorCfg
from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.ste import exploit, noise_rule, shared, sweep, tier2_train as T
from svg_training.ste.config import load_ste_learning
from svg_training.viz import replay3d as r3

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ste_l210_read as reader  # noqa: E402
import ste_sweep_l011 as sweep_driver  # noqa: E402
import ste_tier12_l26 as l26  # noqa: E402
import ste_tier2_l210 as tool  # noqa: E402

L2 = ROOT / "configs" / "ste_l2"
T1_GATES = L2 / "l210_tier1_gates.toml"
T2_GATES = L2 / "l210_tier2_gates.toml"
SIZES = ("2v1", "3v2", "4v3")
STRIKES = ["strike_straight", "strike_high", "strike_low", "strike_late_low", "strike_late_high"]
GUARDS = {"2v1": ["guard_mirror_z", "guard_mirror"], "3v2": ["guard_field_z", "guard_field"],
          "4v3": ["guard_field_z", "guard_field"]}
N, TICKS = 16, 60                  # the spec's dry-CPU size (build item 6)


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ================================================================================================ the gate files
def test_tier1_gate_file_loads_and_pins_its_game_files():
    g = sweep.load_gates(T1_GATES)
    assert sweep.game_file_problems(g) == []
    assert g.run["task"] == "L2.10" and g.run["device"] == "cpu" and g.run["seed"] == 110000
    assert g.run["games_per_cell"] == 1000 and g.run["ticks_cap"] == 2400
    assert sweep.position_noise(g) == "on" and set(g.run["noiseless_game_files"]) == {"k1", "reach"}
    names = [x.name for x in g.groups]
    controls = [n for n in names if n.startswith("ctl_") and n != "ctl_same_seed"]
    assert names[:len(controls)] == controls                                   # controls first
    assert names[len(controls):] == ["m2v1", "m3v2", "m4v3", "ctl_same_seed", "t2v1", "t3v2", "t4v3"]
    plan = {p.spec.name: p for p in sweep.build_plan(g)}
    main = [c for s in SIZES for c in plan[f"m{s}"].cells]
    assert len(main) == 30 and len(set((s, c) for s in SIZES for c in plan[f"m{s}"].cells)) == 30
    for s in SIZES:
        assert plan[f"m{s}"].cells == tuple((a, b) for a in GUARDS[s] for b in STRIKES)
        assert plan[f"t{s}"].cells == plan[f"m{s}"].cells and len(plan[f"m{s}"].batches) == 1
        assert g.group(f"m{s}").game == "main" and g.group(f"t{s}").game == "true"
        assert g.group(f"ctl_reach_fires_{s}").ticks == 200 and g.group(f"ctl_stand_still_{s}").ticks == 600
        assert set(g.group(f"ctl_stand_still_{s}").guards) == set(GUARDS[s])
    assert g.games["main"].file.endswith("blocking_1p15_noise.toml")
    assert g.games["true"].file.endswith("blocking_1p15_noise_true.toml")
    assert set(g.cut["protected"]) == set(names)


def test_tier1_k1_bands_are_the_specs():
    g = sweep.load_gates(T1_GATES)
    bands = {x.size: (x.guards, x.strikes, x.expect_min, x.expect_max) for x in g.groups
             if x.control == sweep.CELL_COUNT_BAND}
    assert bands == {"2v1": (("guard_mirror",), ("strike_high",), 0, 5),
                     "3v2": (("guard_field",), ("strike_straight",), 766, 870),
                     "4v3": (("guard_field",), ("strike_straight",), 585, 713)}
    for x in g.groups:
        if x.control == sweep.CELL_COUNT_BAND:
            assert x.game == "k1" and g.games["k1"].file.endswith("ratio_1p15_tag_off.toml")
    # 3 SD of the difference of two 1,000-game draws: sqrt(2) x 3 x sqrt(n p (1 - p)), rounded
    for count, lo, hi in ((818, 766, 870), (649, 585, 713)):
        half = round(3 * 2 ** 0.5 * (1000 * count / 1000 * (1 - count / 1000)) ** 0.5)
        assert (count - half, count + half) == (lo, hi)


@pytest.mark.parametrize("path", [T1_GATES, T2_GATES])
def test_both_gate_files_pass_the_r70_scan(path):
    assert noise_rule.scan_gate_file(path, ROOT) == []


def test_tier1_gate_file_noise_rule_of_the_sweep():
    g = sweep.load_gates(T1_GATES)
    assert sweep.noise_problems(g) == []
    assert set(sweep.noiseless_control_groups(g)) == {f"ctl_reach_fires_{s}" for s in SIZES} | \
        {f"ctl_k1_{s}" for s in SIZES}


def test_tier2_gate_file_loads_and_pins_every_file():
    s = tool.load_settings(T2_GATES)
    assert tool.pin_problems(s) == []
    assert s["tier1"]["sha256"] == _sha(ROOT / s["tier1"]["gates"])       # pins the committed tier-1 gate file
    assert s["run"]["position_noise"] == "on" and s["run"]["task"] == "L2.10"
    assert s["job"]["cap_h"] == {"2v1": 0.24, "3v2": 0.32, "4v3": 0.52} and s["job"]["smoke_cap_h"] == 0.10
    assert s["projection"]["fallback_s_per_tick"] == {"2v1": 0.13, "3v2": 0.19, "4v3": 0.32}   # laptop, conservative
    assert s["memory"]["limit_gb"] == 10.5 and s["memory"]["smoke_margin_gb"] == 0.5
    t1 = sweep.load_gates(ROOT / s["tier1"]["gates"])
    for size in SIZES:                                    # the tier-2 cells are the tier-1 main group's, same order
        cells = tool.main_cells(s, size)
        main = next(p for p in sweep.build_plan(t1) if p.spec.name == s["tier1"]["main_groups"][size])
        assert tuple(cells[:10]) == main.cells and cells[10] == (GUARDS[size][0], "strike_straight")
    assert s["games"]["main"]["file"] == t1.games["main"].file


def test_tier2_gate_file_refuses_an_unknown_key(tmp_path):
    bad = tmp_path / "g.toml"
    bad.write_text(T2_GATES.read_text().replace("[memory]\n", "[memory]\nextra = 1\n"))
    with pytest.raises(ValueError, match="extra"):
        tool.load_settings(bad)


# ================================================================================================ the tier-2 config
def test_tier2_config_is_the_blocking_file_plus_two_keys():
    s = tool.load_settings(T2_GATES)
    blocking = exploit.load_game_cfg_file(ROOT / s["games"]["blocking"]["file"])
    cfg = tool.tier2_cfg(s, "main")
    assert sorted(T.cfg_differences(blocking, cfg)) == ["starling.backend", "starling.physics_params"]
    assert cfg.starling.backend == "physics" and cfg.starling.physics_params == s["params"]["nominal"]["file"]
    assert cfg.estimate_error == EstimateErrorCfg()
    main = exploit.load_game_cfg_file(ROOT / s["games"]["main"]["file"])
    assert T.cfg_differences(blocking, main) and all(d.startswith("estimate_error.")
                                                      for d in T.cfg_differences(blocking, main))
    zone = exploit.load_game_cfg_file(ROOT / s["games"]["reach"]["file"])
    assert sorted(T.cfg_differences(zone, tool.tier2_cfg(s, "reach"))) == ["starling.backend",
                                                                           "starling.physics_params"]


def test_condition_check_passes_the_gate_file_and_fails_another_parameter_file(tmp_path):
    s = tool.load_settings(T2_GATES)
    out = tool.condition_check(s)
    assert out["status"] == "PASS" and out["params_differ_besides_error"] == [], out["detail"]
    text = (ROOT / s["params"]["nominal"]["file"]).read_text()
    heavy = tmp_path / "heavier.toml"                          # the nominal file with one more key changed
    heavy.write_text(re.sub(r"(?m)^mass_kg = [0-9.]+", "mass_kg = 0.5", text, count=1))
    assert heavy.read_text() != text
    bad = dict(s, params=dict(s["params"], nominal={"file": str(heavy), "sha256": _sha(heavy)}))
    out = tool.condition_check(bad)
    assert out["status"] == "FAIL" and out["params_differ_besides_error"] == ["airframe"], out["detail"]
    v0 = "params/starling_physics_v0.toml"                    # the blocking file's own: the parameter file not changed
    out = tool.condition_check(dict(s, params=dict(s["params"], nominal={"file": v0, "sha256": _sha(ROOT / v0)})))
    assert out["status"] == "FAIL" and out["differs"] == ["starling.backend"]


# ================================================================================================ the noise rule on tier 2
def test_shared_rule_sees_tier2_noise_only_in_the_nominal_file():
    for params, on in (("params/starling_physics_v1_nominal.toml", True), ("params/starling_physics_v1.toml", False)):
        table = {"starling_layer": {"backend": "physics", "physics_params": params}}
        assert noise_rule.game_noise(table, ROOT) == (on, None)


def test_a_physics_config_without_state_error_is_refused_outside_a_control():
    s = tool.load_settings(T2_GATES)
    assert tool.noise_problem(s, tool.tier2_cfg(s, "main"), "main", control=False) is None
    off = dict(s, params=dict(s["params"], nominal=s["params"]["off"]))      # every state_error_* 0
    cfg = tool.tier2_cfg(off, "main")
    why = tool.noise_problem(off, cfg, "main", control=False)
    assert why is not None and "position noise" in why
    assert tool.noise_problem(off, cfg, "main", control=True) is None       # a control batch may
    assert tool.noise_problem(s, tool.tier2_cfg(s, "reach"), "reach", control=True) is None


def test_a_noiseless_main_file_is_refused_outside_a_control():
    s = tool.load_settings(T2_GATES)
    quiet = dict(s, games=dict(s["games"], main=s["games"]["blocking"]))      # the noiseless blocking file as main
    why = tool.noise_problem(quiet, tool.tier2_cfg(quiet, "main"), "main", control=False)
    assert why is not None and "noiseless" in why


def test_the_driver_refuses_a_noise_off_gate_file(tmp_path, capsys):
    text = T2_GATES.read_text()
    nominal = re.search(r'nominal = \{ file = "[^"]+", sha256 = "[0-9a-f]+" \}', text).group(0)
    off = re.search(r'off = \{ file = "[^"]+", sha256 = "[0-9a-f]+" \}', text).group(0)
    bad = tmp_path / "noise_off_gates.toml"
    bad.write_text(text.replace(nominal, off.replace("off =", "nominal =", 1)))
    code = tool.main(["--settings", str(bad), "--size", "2v1", "--tier1-run", str(tmp_path / "none"),
                      "--run-dir", str(tmp_path / "run"), "--cap-h", "0.1", "--dry-cpu", "--games", "4",
                      "--max-ticks", "10"])
    assert code == 2 and not (tmp_path / "run").exists()
    assert "position noise" in capsys.readouterr().err


# ================================================================================================ projection and caps
def test_worst_case_per_size_and_the_launch_rule():
    s = tool.load_settings(T2_GATES)
    assert tool.worst_seconds(s, "2v1") == pytest.approx(150 + 1.1 * 1.5 * 0.13 * 3200)
    assert tool.worst_seconds(s, "4v3", ticks=100) == pytest.approx(150 + 1.1 * 1.5 * 0.32 * 300)
    assert tool.worst_seconds(s, "4v3", ticks=100) <= s["job"]["smoke_cap_h"] * 3600       # the smoke fits
    assert tool.worst_seconds(s, "2v1") <= 0.24 * 3600 and tool.worst_seconds(s, "4v3") <= 0.52 * 3600
    rates = {"4v3": 0.16}                                   # a smoke measured at half the laptop's 4v3 rate
    assert tool.launch_rate(s, "4v3", rates) == 0.16
    assert tool.launch_rate(s, "3v2", rates) == pytest.approx(0.19 * 0.5)     # scaled by the table's ratio
    assert tool.launch_rate(s, "2v1", {}) == 0.13                           # no measurement: the fallback


def test_a_launch_over_its_cap_is_refused_before_a_game(tmp_path, capsys):
    """The smoke (4v3, 100 ticks of every batch) at the fallback rates projects 308 s: a 0.05 h cap is refused."""
    code = tool.main(["--settings", str(T2_GATES), "--size", "4v3", "--tier1-run", str(tmp_path / "none"),
                      "--run-dir", str(ROOT / "runs" / "never_l210"), "--cap-h", "0.05", "--max-ticks", "100",
                      "--headless"])
    assert code == 2 and not (ROOT / "runs" / "never_l210").exists()
    assert "worst case" in capsys.readouterr().err


def _smoke_folder(path: Path, s_per_tick: float, status: str = "PASS", dry: bool = False) -> Path:
    (path / "games").mkdir(parents=True)
    (path / "run.json").write_text(json.dumps({"dry_cpu": dry, "games": None, "max_ticks": 100, "size": "4v3"}))
    (path / "controls.json").write_text(json.dumps({"memory_main_4v3": {"status": status, "detail": "x"},
                                                    "tier2_4v3": {"status": "PASS", "detail": "x"}}))
    for name, rate in (("reach_4v3", s_per_tick / 2), ("main_4v3", s_per_tick)):
        (path / "games" / f"{name}.json").write_text(json.dumps({"s_per_tick": rate, "games_per_cell": 1000}))
    return path


def test_rates_from_a_smoke_folder(tmp_path):
    s = tool.load_settings(T2_GATES)
    assert tool.rates_from(_smoke_folder(tmp_path / "a", 0.2), s) == {"4v3": 0.2}       # the largest of its batches
    with pytest.raises(ValueError, match="control"):
        tool.rates_from(_smoke_folder(tmp_path / "b", 0.2, status="FAIL"), s)
    with pytest.raises(ValueError, match="dry"):
        tool.rates_from(_smoke_folder(tmp_path / "c", 0.2, dry=True), s)


def test_a_run_of_record_needs_the_smokes_rates(tmp_path):
    code = tool.main(["--settings", str(T2_GATES), "--size", "2v1", "--tier1-run", str(tmp_path / "none"),
                      "--run-dir", str(ROOT / "runs" / "never_l210b"), "--cap-h", "0.24", "--headless"])
    assert code == 2 and not (ROOT / "runs" / "never_l210b").exists()


def test_the_task_caps():
    cfg = load_ste_learning()[0]
    assert cfg.cap_gpu_h("L2.10") == 1.6 and cfg.cap_gpu_h("L2.8") == 0.0
    later = cfg.budget_of("L2.10")
    assert later.task_caps_total_gpu_h() <= later.phase_cap_gpu_h


# ================================================================================================ play_cells (build item 2)
@pytest.fixture(scope="module")
def cells_case():
    s = tool.load_settings(T2_GATES)
    cfg = exploit.load_game_cfg_file(ROOT / s["games"]["main"]["file"])
    game = sweep.SweepGame(cfg, 1, 8, 2, 1, "cpu", 110000)
    game.reset()
    ref = exploit.Reference(game.pos_m.numpy().copy(), game.start_miss.numpy().copy(), {}, {"seed": 110000})
    cells = [("guard_mirror_z", "strike_high"), ("guard_mirror", "strike_straight")]
    plain = exploit.play_cells(cfg, "2v1", ref, cells, 8, "cpu", 110000, 400)
    kept = exploit.play_cells(cfg, "2v1", ref, cells, 8, "cpu", 110000, 400, keep=[0, 3, 8, 9])
    return cfg, ref, cells, plain, kept


OLD_KEYS = ("outcome", "end_step", "tags", "guards_tagged", "guards_removed", "strikes_left", "closest_3d_m",
            "nonfinite_actions", "start_pos_m", "tag_pair_m", "tag_filtered", "tag_pushed")


def test_play_cells_keeps_every_key_and_adds_the_pass_record(cells_case):
    _, _, _, plain, kept = cells_case
    assert set(OLD_KEYS) <= set(plain) and "trajectories" not in plain
    for key in sweep.PASS_KEYS:
        assert plain[key].shape == (16, 1)
    for key in (*OLD_KEYS, *sweep.PASS_KEYS):                # the capture changes no game: equal bit for bit
        assert np.array_equal(plain[key], kept[key], equal_nan=plain[key].dtype.kind == "f"), key
    assert plain["start_sha256"] == kept["start_sha256"] and plain["steps_played"] == kept["steps_played"]


def test_play_cells_pass_record_is_the_sweeps(cells_case):
    cfg, ref, cells, plain, _ = cells_case
    res = sweep.play_batch(cfg, "2v1", tuple(cells), {"games_per_cell": 8, "device": "cpu", "seed": 110000,
                                                      "ticks_cap": 400},
                           fixed_starts=(torch.as_tensor(ref.starts_m), torch.as_tensor(ref.start_miss)))
    for key in ("outcome", "end_step", *sweep.PASS_KEYS):
        assert np.array_equal(plain[key], res.per_game[key]), key


def test_kept_trajectories_match_the_per_game_arrays(cells_case):
    _, _, _, _, kept = cells_case
    trajs = kept["trajectories"]
    assert len(trajs) == 4
    for g, t in zip([0, 3, 8, 9], trajs):
        assert t.meta["global_index"] == g and t.pos_m.shape[1:] == (3, 3)
        if kept["outcome"][g] != RUNNING:
            assert t.outcome == int(kept["outcome"][g]) and t.end_step == int(kept["end_step"][g])
            assert not t.meta.get("unfinished")
        else:
            assert t.outcome == RUNNING and t.meta["unfinished"] and t.end_step == kept["steps_played"]
        assert np.allclose(t.pos_m[0], kept["start_pos_m"][g])


# ================================================================================================ the words and rules
def test_the_words_are_l26s():
    for name in ("predict_word", "group_word", "effect_word", "cross_word"):
        assert getattr(reader, name) is getattr(l26, name)


def _flag_row(strike, k1, k2, arm="main", role="z", size="2v1"):
    return {"size": size, "strike": strike, "arm": arm, "role": role, "t1": (k1, 1000), "t2": (k2, 1000)}


def test_owner_flag_rule_and_its_boundary():
    s = tool.load_settings(T2_GATES)
    rows = [_flag_row("strike_high", 500, 400),                    # exactly -0.100: flagged (the plan's "or more")
            _flag_row("strike_low", 500, 401),                     # -0.099: not flagged
            _flag_row("strike_late_low", 900, 100),                # a late script: shown, never flagged
            _flag_row("strike_high", 900, 100, role="parent"),     # a parent: not flagged
            _flag_row("strike_low", 700, 550, arm="true", size="4v3")]   # the true arm flags too
    flags = reader.owner_flags(rows, s)
    assert [(f["size"], f["strike"], f["arm"]) for f in flags] == [("2v1", "strike_high", "main"),
                                                                    ("4v3", "strike_low", "true")]
    assert reader.predict_word(500, 1000, 400, 1000, 0.10) == l26.INSIDE_T13    # worded inside 0.10 on purpose


def _cell(guard, strike, role, holds, kept):
    return {"guard": guard, "strike": strike, "role": role, "t2_holds": holds, "kept": kept}


def test_pick_rule_first_z_cell_with_both_outcomes_lowest_holds_first():
    H, R = GUARD_WIN, STRIKE_WIN
    cells = [_cell("z", "strike_straight", "z", 300, [(0, H), (1, R)]),
             _cell("z", "strike_high", "z", 100, [(0, H), (1, H)]),           # lowest holds but one outcome only
             _cell("z", "strike_low", "z", 200, [(0, R), (1, R), (2, H)]),
             _cell("p", "strike_straight", "parent", 50, [(0, H), (1, R)])]
    pick = reader.pick_clips(cells, STRIKES)
    assert pick["hold"] == {"guard": "z", "strike": "strike_low", "game": 2}
    assert pick["reach"] == {"guard": "z", "strike": "strike_low", "game": 0}


def test_pick_rule_ties_go_to_the_strike_order_then_parents_then_any():
    H, R = GUARD_WIN, STRIKE_WIN
    tie = [_cell("z", "strike_low", "z", 100, [(0, H), (5, R)]), _cell("z", "strike_high", "z", 100, [(3, R), (4, H)])]
    pick = reader.pick_clips(tie, STRIKES)
    assert pick["hold"]["strike"] == "strike_high" and pick["hold"]["game"] == 4 and pick["reach"]["game"] == 3
    parents = [_cell("z", "strike_high", "z", 0, [(0, R)]), _cell("p", "strike_low", "parent", 10, [(1, R), (2, H)])]
    pick = reader.pick_clips(parents, STRIKES)
    assert pick["hold"] == {"guard": "p", "strike": "strike_low", "game": 2}
    anyof = [_cell("z", "strike_high", "z", 0, [(0, R), (1, R)]), _cell("p", "strike_low", "parent", 900, [(4, H)])]
    pick = reader.pick_clips(anyof, STRIKES)
    assert pick["reach"] == {"guard": "z", "strike": "strike_high", "game": 0}
    assert pick["hold"] == {"guard": "p", "strike": "strike_low", "game": 4}
    none = [_cell("z", "strike_high", "z", 0, [(0, R)]), _cell("p", "strike_low", "parent", 0, [(1, R)])]
    pick = reader.pick_clips(none, STRIKES)
    assert pick["hold"] is None and pick["note"]["hold"] == reader.NOT_KEPT


def test_z_lift_rule_on_made_up_heights():
    s = tool.load_settings(T2_GATES)
    good = {"z_high": 1.50, "z_low": 0.90, "parent_high": 1.21, "parent_low": 1.19}
    assert reader.z_lift_check(good, s["controls"])["status"] == "PASS"
    for key, value in (("z_high", 1.39), ("z_low", 1.01), ("parent_high", 1.26), ("parent_low", 1.14),
                       ("z_high", None)):
        assert reader.z_lift_check(dict(good, **{key: value}), s["controls"])["status"] == "FAIL", key


# ================================================================================================ end to end (CPU)
def _tier1_test_gates(tmp: Path) -> Path:
    """The tier-1 gate file at the test size (16 games, 60-tick games and controls, no K1: its count needs the full
    clock): the code path, never a result."""
    text = T1_GATES.read_text()
    text = re.sub(r'\[\[groups\]\]\nname = "ctl_k1_[^"]+"\n(?:[a-z_]+ = .*\n)+', "", text)
    for old, new in {"games_per_cell = 1000": f"games_per_cell = {N}",
                     "ticks_cap = 2400                   # = the game": f"ticks_cap = {TICKS}   # test",
                     "cap_check_every_ticks = 100": "cap_check_every_ticks = 5",
                     '"ctl_k1_2v1", "ctl_k1_3v2", "ctl_k1_4v3", ': ""}.items():
        assert old in text, old
        text = text.replace(old, new)
    text = text.replace("\nticks = 200", f"\nticks = {TICKS}").replace("\nticks = 600", f"\nticks = {TICKS}")
    out = tmp / "l210_tier1_test_gates.toml"
    out.write_text(text)
    return out


def _tier2_test_gates(tmp: Path, tier1: Path) -> Path:
    text = T2_GATES.read_text()
    old = re.search(r'\[tier1\]\ngates = "[^"]+"\nsha256 = "[0-9a-f]+"', text).group(0)
    text = text.replace(old, f'[tier1]\ngates = "{tier1}"\nsha256 = "{_sha(tier1)}"')
    out = tmp / "l210_tier2_test_gates.toml"
    out.write_text(text)
    return out


def _git_status() -> str:
    """The working tree's changes and the names under runs/ (not in git)."""
    tree = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=all", "--", "."],
                          capture_output=True, text=True, check=True).stdout
    runs = sorted(p.name for p in (ROOT / "runs").iterdir()) if (ROOT / "runs").is_dir() else []
    return tree + "\n".join(runs)


@pytest.fixture(scope="module")
def e2e(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("l210")
    before = _git_status()
    mp = pytest.MonkeyPatch()
    mp.setenv(shared.SHARED_ENV, str(tmp / "shared"))
    mp.setenv(shared.LEGACY_LOGS_ENV, "")
    try:
        t1_gates = _tier1_test_gates(tmp)
        t1 = tmp / "tier1"
        code1 = sweep_driver.main(["--gates", str(t1_gates), "--run-dir", str(t1), "--cap-h", "1", "--no-clips"])
        t2_gates = _tier2_test_gates(tmp, t1_gates)
        codes, again, runs = {}, {}, {}
        for size in SIZES:
            runs[size] = tmp / f"tier2_{size}"
            args = ["--settings", str(t2_gates), "--size", size, "--tier1-run", str(t1), "--run-dir", str(runs[size]),
                    "--cap-h", "0.1", "--dry-cpu", "--games", str(N), "--max-ticks", str(TICKS)]
            codes[size] = tool.main(args)
            again[size] = tool.main(args)                           # a finished folder: nothing to do
        out = tmp / "read"
        read_args = ["--settings", str(t2_gates), "--tier1-run", str(t1), "--out", str(out), "--test-size",
                     *[f"--tier2-run={s}={runs[s]}" for s in SIZES]]
        code_read = reader.main(read_args)
    finally:
        mp.undo()
    after = _git_status()
    return {"tmp": tmp, "t1": t1, "code1": code1, "t2_gates": t2_gates, "codes": codes, "again": again, "runs": runs,
            "out": out, "code_read": code_read, "read_args": read_args, "before": before, "after": after}


def test_tier1_test_run_passes_every_control(e2e):
    assert e2e["code1"] == 0
    res = json.loads((e2e["t1"] / "results.json").read_text())
    assert res["controls_all_pass"] and res["stopped"] is None, res["controls"]
    assert res["controls"]["paired_starts"]["detail"].startswith("3 start setting(s)")      # one start set per size
    for s in SIZES:
        assert res["controls"][f"ctl_reach_fires_{s}"]["status"] == "PASS"
        assert res["controls"][f"ctl_stand_still_{s}"]["status"] == "PASS"


def test_tier2_dry_run_at_every_size_passes_every_control(e2e):
    for size in SIZES:
        assert e2e["codes"][size] == 0 and e2e["again"][size] == 0, size
        rd = e2e["runs"][size]
        controls = json.loads((rd / "controls.json").read_text())
        assert {v["status"] for v in controls.values()} <= {"PASS", "INFO"}, controls
        for key in ("tier1_run_ok", f"condition_{size}", f"reach_fires_{size}", f"stand_still_{size}",
                    f"tier2_{size}", f"starts_reach_{size}", f"starts_stand_{size}", f"starts_main_{size}"):
            assert controls[key]["status"] == "PASS", key
        for batch in ("reach", "stand", "main"):
            assert any(k.startswith(f"c1a_{batch}_{size}_launch") for k in controls), batch
        assert controls[f"repeat_{size}"]["status"] == "INFO"
        res = json.loads((rd / "results.json").read_text())
        assert res["complete"] is True and res["dry_cpu"] is True and res["size"] == size


def test_reach_fires_and_stand_still_on_the_torch_world(e2e):
    for size in SIZES:
        rd = e2e["runs"][size]
        reach = tool.load_batch(rd / "games" / f"reach_{size}.npz")
        stand = tool.load_batch(rd / "games" / f"stand_{size}.npz")
        assert (reach["outcome"] == STRIKE_WIN).all() and len(reach["outcome"]) == 11 * N
        assert not (stand["outcome"] == STRIKE_WIN).any()
        for name in ("reach", "stand", "main"):
            meta = json.loads((rd / "games" / f"{name}_{size}.json").read_text())
            assert T.batch_tier(meta) == 2 and meta["physics_nonfinite"] == 0
            assert meta["s_per_tick"] > 0 and meta["host"] and "peak_rss_mb" in meta and "device_used_mib" in meta


def test_tier2_plays_the_tier1_starts(e2e):
    for size in SIZES:
        rd = e2e["runs"][size]
        with np.load(rd / "starts.npz") as z:
            starts = z["start_pos_m"]
        t1 = dict(np.load(e2e["t1"] / "cells" / f"m{size}__b00.npz"))
        assert np.array_equal(starts, t1["start_pos_m"][:N])
        main = tool.load_batch(rd / "games" / f"main_{size}.npz")
        assert set(main["start_sha256"]) == {exploit.starts_sha(starts)}
        assert (rd / "starts.sha256").read_text().strip() == exploit.starts_sha(starts)


def test_a_changed_tier1_start_is_refused(e2e, tmp_path):
    import shutil
    bad = tmp_path / "tier1_bad"
    shutil.copytree(e2e["t1"], bad)
    path = bad / "cells" / "m2v1__b00.npz"
    data = dict(np.load(path))
    data["start_pos_m"][0, 0, 0] += 0.01
    np.savez_compressed(path, **data)
    s = tool.load_settings(e2e["t2_gates"])
    assert tool.tier1_problem(s, bad, "2v1") is None                 # the run itself still reads complete
    with pytest.raises(ValueError, match="start"):
        tool.load_tier1_starts(s, bad, "2v1", N)
    code = tool.main(["--settings", str(e2e["t2_gates"]), "--size", "2v1", "--tier1-run", str(bad), "--run-dir",
                      str(tmp_path / "run"), "--cap-h", "0.1", "--dry-cpu", "--games", str(N), "--max-ticks", "10"])
    assert code == 2
    # a started run whose tier-1 starts changed is refused too (starts.npz pinned at the first launch)
    rd = tmp_path / "copy"
    shutil.copytree(e2e["runs"]["2v1"], rd)
    (rd / "results.json").unlink()
    with np.load(rd / "starts.npz") as z:
        arrays = dict(z)
    arrays["start_pos_m"][0, 0, 0] += 0.01
    np.savez_compressed(rd / "starts.npz", **arrays)
    code = tool.main(["--settings", str(e2e["t2_gates"]), "--size", "2v1", "--tier1-run", str(e2e["t1"]),
                      "--run-dir", str(rd), "--cap-h", "0.1", "--dry-cpu", "--games", str(N), "--max-ticks", str(TICKS)])
    assert code == 2


def test_tier1_run_must_be_complete_and_pinned(e2e, tmp_path):
    import shutil
    s = tool.load_settings(e2e["t2_gates"])
    assert tool.tier1_problem(s, e2e["t1"], "2v1") is None
    assert "missing" in tool.tier1_problem(s, tmp_path / "nothing", "2v1")
    bad = tmp_path / "t1"
    shutil.copytree(e2e["t1"], bad)
    (bad / "gates.sha256").write_text("0" * 64 + "\n")
    assert "sha256" in tool.tier1_problem(s, bad, "2v1")
    shutil.copy(e2e["t1"] / "gates.sha256", bad / "gates.sha256")
    controls = json.loads((bad / "controls.json").read_text())
    controls["ctl_same_seed"]["status"] = "FAIL"
    (bad / "controls.json").write_text(json.dumps(controls))
    assert "control" in tool.tier1_problem(s, bad, "2v1")


def test_kept_trajectories_are_written_and_z_lift_holds_on_tier2(e2e):
    s = tool.load_settings(T2_GATES)
    for size in SIZES:
        trajs = reader.load_kept(e2e["runs"][size])
        assert len(trajs) == 11 * N                           # 32 kept per cell, the test plays 16
        heights = reader.z_lift_heights(trajs, size, s, tier=2)
        assert reader.z_lift_check(heights, s["controls"])["status"] == "PASS", (size, heights)
        g_z, g_p = GUARDS[size]                               # a parent named as its _z Guard fails
        swapped = [r3.Trajectory(**{**t.__dict__, "meta": {**t.meta, "guard": {g_z: g_p, g_p: g_z}[t.meta["guard"]]}})
                   for t in trajs]
        bad = reader.z_lift_heights(swapped, size, s, tier=2)
        assert reader.z_lift_check(bad, s["controls"])["status"] == "FAIL", (size, bad)


def test_z_lift_on_tier1_from_the_cpu_capture(e2e):
    s = tool.load_settings(e2e["t2_gates"])
    for size in SIZES:
        heights = reader.tier1_z_lift_heights(s, e2e["t1"], size)
        assert reader.z_lift_check(heights, s["controls"])["status"] == "PASS", (size, heights)


def test_the_reader_writes_every_reading(e2e):
    assert e2e["code_read"] == 0
    res = json.loads((e2e["out"] / "results.json").read_text())
    assert res["test_size"] is True and set(res["sizes"]) == set(SIZES)
    words = {l26.PREDICTS, l26.INSIDE_T13, l26.BEYOND_T13, l26.NO_GAMES}
    for size in SIZES:
        r = res["sizes"][size]
        assert r["z_lift"]["tier1"]["status"] == "PASS" and r["z_lift"]["tier2"]["status"] == "PASS"
        assert len(r["cells"]) == 10 and all(c["word"] in words and c["true_word"] in words for c in r["cells"])
        assert r["group_word"] in (l26.GROUP_PREDICTS, l26.GROUP_INSIDE, l26.GROUP_NOT, l26.GROUP_NO_WORD)
        assert len(r["height_matching"]) == 5 and all("cross" in h for h in r["height_matching"])
        assert set(r["maximin"]) == {"tier1", "tier1_true", "tier2"}
        assert set(r["pick"]) >= {"hold", "reach"}
    assert isinstance(res["owner_flags"], list)
    md = (e2e["out"] / "results.md").read_text()
    assert "observed in the training simulator" in md.lower() and "Owner flag" in md
    picks = json.loads((e2e["out"] / "pick3d.json").read_text())
    for p in picks["trajectories"]:
        assert Path(p["npz"]).is_file() and p["outcome"] in ("hold", "reach")
    gifs = sorted((e2e["out"] / "clips").glob("*.gif")) if (e2e["out"] / "clips").is_dir() else []
    assert len(gifs) == len(picks["trajectories"]) == len(res["clips"])     # one 2-D clip per pick (60 ticks: reaches)


def test_the_reader_refuses_an_incomplete_set(e2e, tmp_path):
    import shutil

    def args(runs: dict, out: Path) -> list[str]:
        return ["--settings", str(e2e["t2_gates"]), "--tier1-run", str(e2e["t1"]), "--out", str(out), "--test-size",
                *[f"--tier2-run={s}={r}" for s, r in runs.items()]]
    three = dict(e2e["runs"])
    assert reader.main(args({s: r for s, r in three.items() if s != "4v3"}, tmp_path / "r1")) == 2   # a size missing
    bad = tmp_path / "t2"
    shutil.copytree(three["4v3"], bad)
    (bad / "results.json").unlink()
    assert reader.main(args({**three, "4v3": bad}, tmp_path / "r2")) == 2      # a tier-2 run not complete
    without = [a for a in args(three, tmp_path / "r3") if a != "--test-size"]
    assert reader.main(without) == 2                                          # dry runs are never a result
    assert not any((tmp_path / r).exists() for r in ("r1", "r2", "r3"))      # nothing written


def test_nothing_written_outside_the_run_folders(e2e):
    assert e2e["before"] == e2e["after"]
    tops = {p.name for p in e2e["tmp"].iterdir()}
    assert tops <= {"tier1", "tier2_2v1", "tier2_3v2", "tier2_4v3", "read", "shared", "l210_tier1_test_gates.toml",
                    "l210_tier2_test_gates.toml"}, tops


# ================================================================================================ run contract (CPU)
def _contract_args(e2e, rd: Path, settings: Path | None = None) -> list[str]:
    """A small dry-CPU tier-2 run at 2v1 (4 games a cell, the test's 60 ticks a batch: every reach game reaches) on the
    end-to-end tier-1 run."""
    return ["--settings", str(settings or e2e["t2_gates"]), "--size", "2v1", "--tier1-run", str(e2e["t1"]),
            "--run-dir", str(rd), "--cap-h", "0.1", "--dry-cpu", "--games", "4", "--max-ticks", str(TICKS)]


def _batch_of(cells) -> str:
    first = tuple(cells[0])
    return "reach" if first == (tool.ZERO, tool.REACH_STRIKE) else "stand" if first[1] == tool.ZERO else "main"


@pytest.fixture
def spy(monkeypatch, tmp_path):
    """Records the batches the driver plays (``exploit.play_cells``); ``before[batch]`` runs before the batch,
    ``after[batch](pg)`` edits its result."""
    monkeypatch.setenv(shared.SHARED_ENV, str(tmp_path / "shared"))
    monkeypatch.setenv(shared.LEGACY_LOGS_ENV, "")
    real = exploit.play_cells
    rec = {"calls": [], "before": {}, "after": {}}

    def play(cfg, size, ref, cells, *args, **kw):
        batch = _batch_of(cells)
        rec["calls"].append(batch)
        if batch in rec["before"]:
            rec["before"][batch]()
        pg = real(cfg, size, ref, cells, *args, **kw)
        return rec["after"][batch](pg) if batch in rec["after"] else pg

    monkeypatch.setattr(exploit, "play_cells", play)
    return rec


def _controls(rd: Path) -> dict:
    return json.loads((rd / "controls.json").read_text())


def test_a_stop_signal_exits_4_and_the_same_command_resumes_at_the_next_unchecked_batch(e2e, spy, tmp_path):
    import os
    import signal
    rd = tmp_path / "run"
    spy["before"]["stand"] = lambda: os.kill(os.getpid(), signal.SIGTERM)       # SIGTERM while the stand batch starts
    assert tool.main(_contract_args(e2e, rd)) == 4
    assert spy["calls"] == ["reach", "stand"] and not (rd / "results.json").exists()
    c = _controls(rd)
    assert c["reach_fires_2v1"]["status"] == "PASS" and "stand_still_2v1" not in c
    reach = (rd / "games" / "reach_2v1.npz").read_bytes()
    spy["calls"].clear()
    spy["before"].clear()
    assert tool.main(_contract_args(e2e, rd)) == 0                              # the same command
    assert spy["calls"] == ["stand", "main"]                                    # reach is not played again
    assert (rd / "games" / "reach_2v1.npz").read_bytes() == reach
    c = _controls(rd)
    assert {"c1a_stand_2v1_launch2", "c1a_main_2v1_launch2"} <= set(c) and "c1a_reach_2v1_launch2" not in c
    assert {v["status"] for v in c.values()} <= {"PASS", "INFO"}
    assert json.loads((rd / "results.json").read_text())["complete"] is True


def test_the_cap_exits_3_and_the_run_resumes(e2e, spy, tmp_path, monkeypatch):
    from svg_training.ste.run_contract import RunGuard
    settings = tmp_path / "l210_tier2_every_tick_gates.toml"        # the cap is asked before every tick
    text = e2e["t2_gates"].read_text()
    assert "cap_check_every_ticks = 100" in text
    settings.write_text(text.replace("cap_check_every_ticks = 100", "cap_check_every_ticks = 1"))
    rd = tmp_path / "run"
    with monkeypatch.context() as mp:
        mp.setattr(RunGuard, "cap_reached", lambda self: True)
        assert tool.main(_contract_args(e2e, rd, settings)) == 3
    assert spy["calls"] == ["reach"] and not (rd / "games" / "reach_2v1.npz").exists()
    assert tool.main(_contract_args(e2e, rd, settings)) == 0
    assert spy["calls"] == ["reach", "reach", "stand", "main"]
    assert json.loads((rd / "results.json").read_text())["complete"] is True


def test_a_non_finite_value_exits_5_and_is_never_retried(e2e, spy, tmp_path):
    rd = tmp_path / "run"
    spy["after"]["main"] = lambda pg: {**pg, "physics_nonfinite": 1}
    assert tool.main(_contract_args(e2e, rd)) == 5
    assert _controls(rd)["tier2_2v1"]["status"] == "NONFINITE" and not (rd / "results.json").exists()
    spy["calls"].clear()
    spy["after"].clear()
    assert tool.main(_contract_args(e2e, rd)) == 5                              # the same command: no retry
    assert spy["calls"] == [] and not (rd / "results.json").exists()


def test_a_failed_control_exits_6_and_the_folder_is_terminal(e2e, spy, tmp_path):
    rd = tmp_path / "run"

    def reach_in_stand(pg):
        outcome = pg["outcome"].copy()
        outcome[0] = STRIKE_WIN
        return {**pg, "outcome": outcome}
    spy["after"]["stand"] = reach_in_stand
    assert tool.main(_contract_args(e2e, rd)) == 6
    assert _controls(rd)["stand_still_2v1"]["status"] == "FAIL" and not (rd / "results.json").exists()
    assert "results.md" in {p.name for p in rd.iterdir()}                      # the controls, no number
    spy["calls"].clear()
    spy["after"].clear()
    assert tool.main(_contract_args(e2e, rd)) == 6                              # terminal: a new run needs a new folder
    assert spy["calls"] == [] and not (rd / "results.json").exists()


# ================================================================================================ capture post-processing
def _park_reference(p: np.ndarray, a: np.ndarray) -> np.ndarray:
    """replay3d._collect's per-frame loop as built (the oracle of the vectorised fill)."""
    p = p.copy()
    for m in range(p.shape[1]):
        last = p[0, m].copy()
        for f in range(p.shape[0]):
            if a[f, m] and np.abs(p[f, m, :2]).max() < r3.PARK_LIMIT_M:
                last = p[f, m].copy()
            else:
                p[f, m] = last
    return p


def test_the_parked_drone_fill_equals_the_per_frame_loop():
    rng = np.random.default_rng(0)
    for frames, drones in ((1, 1), (2, 3), (41, 7), (300, 5)):
        p = rng.normal(0, 3, (frames, drones, 3)).astype(np.float32)
        far = rng.random((frames, drones)) < 0.2
        p[far, 0] = 1000.0                                                     # parked at 1 km
        a = rng.random((frames, drones)) < 0.8
        a[frames // 2:, 0] = False                                             # a drone out for good
        a[0, -1] = False                                                       # out at the first frame
        assert np.array_equal(r3._hold_parked(p, a), _park_reference(p, a)), (frames, drones)
