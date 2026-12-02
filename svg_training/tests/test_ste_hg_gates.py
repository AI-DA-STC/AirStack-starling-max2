"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md, FROZEN for the build), build
item B10: the two gate files ``configs/ste_hg/route1_2v1_gates.toml`` (C-2v1, the control size) and
``route1_4v3_gates.toml`` (T-4v3, the training size). Nothing is played.

Both files load; L5.1's recipe is copied value for value (as tests/test_ste_l3_pipeline_gates.py pins its four files):
``[trainer]``, ``[learner]`` and ``[controls]`` equal ``configs/ste_l3/velocity_gates.toml``'s except
``game_steps_per_run`` (filled after the pilot, section 21 D2), ``side_overrides`` (the Guard's {}: the Strike side
is not trained), the game and B11's band keys; the game is L2.9's noisy blocking game (section 5) and the R70 scan
passes; the seeds, pool, held-out scripts, run 0 arms and section 10's gate keys are the spec's (sections 3, 4, 7, 8,
10); the values the pilot and B12 fill (sections 20, 21) are filled with section 21's values, and a copy with the
FILL marks put back lists them; the two files differ only where the sizes do.
"""
import hashlib
import math
import tomllib

import pytest

from svg_training.ste import exploit, noise_rule
from svg_training.ste.config import load_ste_learning

from _ste_hg_tools import unfilled_text, write

HG = exploit.ROOT / "configs" / "ste_hg"
FILES = {"2v1": HG / "route1_2v1_gates.toml", "4v3": HG / "route1_4v3_gates.toml"}
L51 = exploit.ROOT / "configs" / "ste_l3" / "velocity_gates.toml"
GAME = ("configs/ste_l2/blocking_1p15_noise.toml", "6c784001020162d14172942ce5913b04662aa35d0ea719e2cce4792458893ecf")
POOL = {"2v1": ["strike_straight", "strike_flank", "strike_high", "strike_low"],
        "4v3": ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", "strike_converge"]}
LATE = ["strike_late_low", "strike_late_high"]
GUARDS = ["guard_parked_centre", "guard_parked_ring", "guard_mark_edge", "guard_mark_inside", "guard_mirror",
          "guard_field", "guard_mirror_z", "guard_mark_edge_z", "guard_field_z"]          # L2.9's nine, its order
MAIN_SEEDS = {"2v1": [170211, 170212, 170213], "4v3": [170231, 170232, 170233]}             # spec section 7
ARMS = {"2v1": {"R0a": ("strike_high", 170301, 170311, "guard_mirror_z")},
        "4v3": {"R0b": ("strike_straight", 170302, 170312, "guard_field_z"),
                "R0c": ("strike_sacrifice", 170303, 170313, "guard_mark_edge_z")}}
FILLS = ["[trainer] game_steps_per_run", "[run0] reads", "[run0] half_read"]               # spec section 20, the pilot's


@pytest.fixture(scope="module")
def gates():
    return {size: exploit.load_gates(path) for size, path in FILES.items()}


def raw(size: str) -> dict:
    return tomllib.loads(FILES[size].read_text())


def test_both_files_load_on_the_blocking_game_with_the_noise_on(gates):
    for size, g in gates.items():
        assert g.run["size"] == size and g.run["device"] == "cuda" and g.run["eval_games"] == 1000
        assert g.run["ticks_cap"] == 2400 and exploit.game_kind(g) == exploit.GAME_BLOCKING
        assert exploit.position_noise(g) == noise_rule.NOISE_ON and exploit.noise_problems(g) == []
        assert noise_rule.scan_gate_file(FILES[size], exploit.ROOT) == []
        assert list(g.games) == ["blocking"] and (g.games["blocking"].file, g.games["blocking"].sha256) == GAME
        assert exploit.game_file_problems(g) == []
        assert noise_rule.NOISELESS_FILES_KEY not in g.run


def test_the_recipe_is_l51s_copied(gates):
    """Spec section 7 and B10: the three sections equal velocity_gates.toml's except game_steps_per_run,
    side_overrides and B11's band keys (the game is in [games], not in these sections)."""
    l51 = tomllib.loads(L51.read_text())
    for size in FILES:
        d = raw(size)
        for name in ("trainer", "learner", "controls"):
            mine, theirs = dict(d[name]), dict(l51[name])
            for key in ("game_steps_per_run", "side_overrides", *exploit.REPLAY_BAND_KEYS, "replay_mode"):
                mine.pop(key, None)
                theirs.pop(key, None)
            assert mine == theirs, (size, name)
        assert d["trainer"]["side_overrides"] == {"strike": {}, "guard": {}}
        assert d["trainer"]["shaping_weight"] == 0.0 and d["learner"] == {"action": "velocity", "mask_absent": True}
        assert d["trainer"]["decision_ticks"] == 12 and d["trainer"]["num_games"] == 16384


def test_the_band_replay_keys_are_the_specs(gates):
    for g in gates.values():
        assert exploit.replay_mode(g.controls) == exploit.REPLAY_BAND
        assert g.controls["replay_band_sd"] == 3.5 and g.controls["replay_band_floor_games"] == 10


def test_the_pilot_values_are_filled_and_an_unfilled_copy_lists_its_fill_marks(gates, tmp_path):
    """Section 21 (the FILL, 2 Dec 2026): the real files have no mark left; the same file with the marks put back (the
    pre-FILL state, in tmp_path) lists exactly the pilot's three and the held line (the driver's refusals:
    tests/test_ste_hg_run0.py and tests/test_ste_hg_held_mark.py)."""
    assert sorted(exploit.PILOT_FILLS) == sorted(FILLS)
    for size, g in gates.items():
        assert exploit.unfilled(g) == [], size
        copy = exploit.load_gates(write(tmp_path / f"{size}.toml", unfilled_text(size)))
        assert exploit.unfilled(copy) == FILLS + list(exploit.HELD_FILLS), size     # section 21 D1: the held line


def test_each_fill_key_names_the_value_section_21_fills_and_d5(gates):
    """Spec section 21 D1, D2, D3 (the values the lead filled after the pilot and B12) and D5 (the 4v3 header names its
    own cap): 176 updates of the recipe, the reads by the D3 rule, the held line pinned to its committed file; no FILL_
    mark is left outside a comment."""
    updates = 176
    for size, path in FILES.items():
        d, g = raw(size), gates[size]
        assert d["trainer"]["game_steps_per_run"] == 1_107_296_256
        t = d["trainer"]
        assert t["game_steps_per_run"] == updates * t["rollouts"] * t["decision_ticks"] * t["num_games"]
        assert d["run0"]["reads"] == [20, 44, 88, 132, 176] and d["run0"]["half_read"] == 88
        assert d["run0"]["reads"] == [math.ceil(updates * f) for f in (0.11, 0.25, 0.5, 0.75, 1.0)]   # the D3 rule
        assert exploit.guard_run0_reads_problem(g, updates) is None
        held = d["hg"]["held_line"]
        assert held["file"] == f"configs/ste_hg/held12_{size}.json"
        assert held["sha256"] == hashlib.sha256((exploit.ROOT / held["file"]).read_bytes()).hexdigest()
        lines = path.read_text().splitlines()
        assert [x for x in lines if "FILL_" in x.split("#", 1)[0]] == [], size
        for key, value in {"game_steps_per_run": "1_107_296_256", "reads": "[20, 44, 88, 132, 176]",
                           "half_read": "88", "held_line": held["sha256"]}.items():
            line = next(x for x in lines if x.startswith(f"{key} = "))
            code, comment = line.split("#", 1)
            assert value in code and "FILLED" in comment and "21 D" in comment, (size, line)
        assert f"CAP_{size.upper()}" in path.read_text()
    assert "CAP_2V1" not in FILES["4v3"].read_text()


def test_players_pool_and_held_out_scripts(gates):
    for size, g in gates.items():
        assert g.players["guards"] == GUARDS
        assert g.players["strikes"] == POOL[size] + LATE                 # the late scripts stay players: scored
        assert g.pool == {"enabled": True, "seed": 170001, "held_out": LATE}
        assert exploit.pool_held_out(g) == LATE
        assert exploit.hg_gated_set(g) == POOL[size]                     # the gated set is the pool (spec section 3)


def test_the_main_seeds_are_three_variants_of_one_game(gates):
    for size, g in gates.items():
        assert list(g.variants) == g.verdict["order"] == ["blocking_s1", "blocking_s2", "blocking_s3"]
        assert [v["train_seed"]["guard"] for v in g.variants.values()] == MAIN_SEEDS[size]
        assert {v["game"] for v in g.variants.values()} == {"blocking"}
        assert {exploit.ref_variant(g, v) for v in g.variants} == {"blocking"}
        seeds = [s for v in g.variants.values() for s in v["train_seed"].values()]
        seeds += [g.run["curve_seed"], g.run["clip_seed"], g.pool["seed"], g.run0["read_seed"]]
        seeds += [a[k] for a in g.run0["arms"].values() for k in ("seed", "follow_up_seed")]
        assert len(seeds) == len(set(seeds)) and 110000 not in seeds
        assert (g.run["curve_seed"], g.run["clip_seed"], g.run0["read_seed"]) == (170900, 170950, 170320)


def test_the_run0_arms_are_the_specs(gates):
    for size, g in gates.items():
        assert exploit.run0_side(g) == exploit.RUN0_GUARD and g.run0["margin"] == 0.05
        assert g.run0["read_games"] == 1000 and g.run0["variant"] == "blocking_s1"
        got = {name: (a["script"], a["seed"], a["follow_up_seed"], a["mark_script"])
               for name, a in exploit.run0_arms(g).items()}
        assert got == ARMS[size]
    assert exploit.run0_arm(gates["2v1"], "R0a")["zero_hold_max_games"] == 50       # K6 (spec section 11)
    assert all("zero_hold_max_games" not in a for a in exploit.run0_arms(gates["4v3"]).values())   # INFO at 4v3


def test_the_section_10_gate_keys(gates):
    h2, h4 = gates["2v1"].hg, gates["4v3"].hg
    assert h2["role"] == "control" and h2["no_drop_margin"] == 0.03 and h2["best_script"] == "guard_mirror_z"
    assert h4["role"] == "train" and "no_drop_margin" not in h4 and h4["best_script"] == "guard_mark_edge_z"
    for h in (h2, h4):
        assert h["defended_ci_low_min"] == 0.5 and h["pass_seeds"] == 2


def test_the_two_files_differ_only_where_the_sizes_do():
    def core(size):
        d = raw(size)
        d["run"].pop("size")
        d.pop("reference")
        d["players"].pop("strikes")
        d.pop("variants")
        d["run0"].pop("arms")
        d.pop("hg")
        return d
    assert core("2v1") == core("4v3")


def test_each_task_of_the_launches_has_its_budget_line(gates):
    cfg, _ = load_ste_learning()
    for g in gates.values():
        assert cfg.budget_of(g.run["task"]).section == "budget_hg"
    for task in ("HG.0", "HG.1", "HG.2", "HG.3", "HG.4", "HG.5"):
        assert cfg.budget_of(task).section == "budget_hg"


BEST = {"2v1": "guard_mirror_z", "4v3": "guard_mark_edge_z"}                                 # spec section 9


def test_k1r_replays_best_against_each_gated_script(gates):
    """Spec section 11 K1-r (QC fix round): the run of record's replay control is BEST_<size> against each script of
    the gated set (4 cells at 2v1, 6 at 4v3), not every Guard script against s*. The batch plays those cells beside the
    run's own (eval_cells first, unchanged; no cell twice)."""
    for size, g in gates.items():
        want = [(BEST[size], s) for s in POOL[size]]
        assert exploit.k1r_cells(g) == want
        for variant in g.variants:
            own = exploit.eval_cells(g, variant, "guard")
            batch = exploit.batch_cells(g, variant, "guard")
            assert batch[:len(own)] == own and len(set(batch)) == len(batch) and set(want) <= set(batch)
            assert exploit.replay_cells(g, variant, "guard") == want
    assert len(exploit.batch_cells(gates["2v1"], "blocking_s1", "guard")) == 11 + 4      # s* = strike_late_low
    assert len(exploit.batch_cells(gates["4v3"], "blocking_s1", "guard")) == 11 + 5      # BEST v s* is already there


def test_without_hg_the_batch_and_the_replay_are_unchanged():
    g = exploit.load_gates(L51)
    assert g.hg is None and exploit.k1r_cells(g) == []
    for variant in g.variants:
        for side in ("guard", "strike"):
            assert exploit.batch_cells(g, variant, side) == exploit.eval_cells(g, variant, side)
            assert exploit.replay_cells(g, variant, side) == exploit.script_cells(g, variant, side)
