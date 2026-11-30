"""Route 3, stage LS1, task LS1-M2-T1: the distillation gate file ``configs/ste_ls1/distil_gates.toml`` and its loader
(``ste/distil.py`` ``load_distil_gates``, ``unfilled_limits``; plan ste_learning/drafts/LS1_TASK_PLAN.md).

* The committed file loads; its pins (skills gate file, cells.toml, the scripts, the game file) hold today.
* Every key of every section is required and no unknown key or section is accepted (a ``tmp_path`` copy written from the
  parsed file, one key removed or one added; the unchanged copy loads, so a refusal is the loader's, not the writer's).
* The owner's keys (``[limits]``, the owner's ``[controls]`` keys) are a ``FILL_`` string or a number;
  ``unfilled_limits`` lists exactly the ``FILL_`` ones; ``end_time_max_ticks`` is required whatever
  ``end_time_gated`` says.
* The near-miss controls: one switch value per moved player, each side's switch players fly in a ``near_miss_cells``
  entry, every entry is a fixed cell or a cells.toml combination against a gated script of the other team.
* The read's alpha and method are the built ones (alpha read from calibration.toml), one ruler (no game count per cell),
  the data-mix rules, new seeds, the smoke on the CPU and inside the schedule, the stop rules of R47.
* The helpers moved out of the calibration script (``perturbed.SWITCHES``; ``cells.load_cells``, ``check_cells``,
  ``side_cells``, ``gated_m``) are the ones the script uses.

LS1-R build merge M6a: the committed file of record is ``configs/ste_ls1/distil_gates_1p15.toml`` (R49, R51); the
1.6 m ``distil_gates.toml`` stays a frozen record that the strict loader refuses. The key tests write the test gate file
(``_ste_ls1.committed_distil``: the 1.6 m file with the build's keys). New:

* ``[net.hidden]``, ``[net.rung]`` and ``[fit.final_epochs]`` are full per-skill tables (every skill of both teams, no
  unknown skill, no default); ``[net]`` arch, features and out_mask are the built ones; ``[fit]`` schedule,
  lr_final, warmup_share and own_row_weight; ``[data] features_check_atol`` and ``features_check_max_tie_share``
  (QC M6a: C9's tie ceiling).
* The committed values: the B result's sizes and epochs, R53 and R54's rungs, R62's smoke device, R59's stop text.

Synthetic owner values come from ``_ste_ls1.STAND_IN`` (constraint 5): no limit is typed here. CPU only, no play."""
import copy
import hashlib
import inspect
import math
import sys
import tomllib
from pathlib import Path

import pytest

from svg_training.opponents import perturbed
from svg_training.opponents.scripted import REGISTRY
from svg_training.ste import cells, distil, exploit, skill_net, skills

import _ste_ls1 as h
from _ste_tools import SCRIPTS
from test_ste_l1side import _seeds

sys.path.insert(0, str(SCRIPTS))
import ste_ls1_calibration as cal  # noqa: E402

ROOT = exploit.ROOT
GATES = ROOT / "configs" / "ste_ls1" / "distil_gates_1p15.toml"     # the file of record since M6a (R49, R51)
GATES_1P6 = ROOT / "configs" / "ste_ls1" / "distil_gates.toml"      # frozen record (R51): refused by the M6a loader
CALIBRATION = ROOT / "configs" / "ste_ls1" / "calibration.toml"
SCRIPTED = ROOT / "source" / "svg_training" / "opponents" / "scripted.py"
SIDES = ("guard", "strike")


# ================================================================================================ helpers
# the gate file's writer lives in tests/_ste_ls1.py (task LS1-M2-T5: one writer for every test of the file)
toml_text = h.toml_text
committed = h.committed_distil
filled = h.filled_distil


def write(tmp_path: Path, data: dict, name: str = "distil_gates.toml") -> Path:
    return h.write_distil_gates(tmp_path, data, name)


def key_paths(table: dict, prefix: tuple = ()) -> list[tuple]:
    """Every key path of a section that the loader requires: the keys, and inside the nested owner and read tables
    (``near_miss``, its ``switch``, ``near_miss_cells``, ``codes``) their keys too."""
    out = []
    for k, v in table.items():
        out.append(prefix + (k,))
        if isinstance(v, dict):
            out += key_paths(v, prefix + (k,))
    return out


def _drop(data: dict, path: tuple) -> dict:
    data = copy.deepcopy(data)
    node = data
    for k in path[:-1]:
        node = node[k]
    del node[path[-1]]
    return data


def _set(data: dict, path: tuple, value) -> dict:
    data = copy.deepcopy(data)
    node = data
    for k in path[:-1]:
        node = node[k]
    node[path[-1]] = value
    return data


# ================================================================================================ the committed file
def test_the_committed_file_loads_and_its_pins_hold():
    g = distil.load_distil_gates(GATES)
    assert g.sha256 == hashlib.sha256(GATES.read_bytes()).hexdigest() and g.path == str(GATES)
    src = g.source
    assert src["skills_gates_sha256"] == exploit.sha256_file(ROOT / src["skills_gates"])
    assert src["cells_sha256"] == exploit.sha256_file(ROOT / src["cells"])
    assert src["scripted_sha256"] == exploit.sha256_file(SCRIPTED)
    assert src["game_sha256"] == exploit.sha256_file(ROOT / src["game_file"])
    skills_gates = exploit.load_gates(ROOT / src["skills_gates"])
    base = skills_gates.games[skills_gates.variants[distil.VARIANT]["game"]]
    assert (src["game_file"], src["game_sha256"]) == (base.file, base.sha256)
    for side in SIDES:                        # the CellSpec is the pinned skills gate file's
        assert g.specs[side] == cells.cell_spec(skills_gates, side)
    assert g.skills_gates.sha256 == src["skills_gates_sha256"] and g.cells == cells.load_cells(ROOT / src["cells"])


def test_the_round_trip_copy_loads(tmp_path):
    """The writer the key tests use gives a file the loader accepts (so their refusals are the loader's)."""
    for data in (committed(), filled()):
        g = distil.load_distil_gates(write(tmp_path, data))
        assert {k: getattr(g, k) for k in distil.SECTIONS} == data


def test_every_key_is_required(tmp_path):
    data = committed()
    assert set(data) == set(distil.SECTIONS)
    for section, table in data.items():
        assert set(table) == set(distil.SECTIONS[section]), section
        with pytest.raises(ValueError, match=section):
            distil.load_distil_gates(write(tmp_path, _drop(data, (section,))))
        for path in key_paths(table):
            with pytest.raises(ValueError, match=path[-1]):
                distil.load_distil_gates(write(tmp_path, _drop(data, (section,) + path)))


def test_an_unknown_key_or_section_is_refused(tmp_path):
    data = committed()
    with pytest.raises(ValueError, match="extra_section"):
        distil.load_distil_gates(write(tmp_path, {**data, "extra_section": {"a": 1}}))
    for section, table in data.items():
        for path in [()] + [p for p in key_paths(table) if isinstance(_get(table, p), dict)]:
            with pytest.raises(ValueError, match="surplus_key"):
                distil.load_distil_gates(write(tmp_path, _set(data, (section,) + path + ("surplus_key",), "x")))


def _get(table: dict, path: tuple):
    for k in path:
        table = table[k]
    return table


# ================================================================================================ the owner's keys
def test_limits_are_numbers_or_fill(tmp_path):
    data = committed()
    g = distil.load_distil_gates(GATES)
    fill = [k for k in distil.LIMIT_KEYS if str(g.limits[k]).startswith(exploit.FILL_MARK)]
    fill += [k for k in distil.CONTROL_SIZE_KEYS if str(_get(g.controls, tuple(k.split(".")))).startswith(
        exploit.FILL_MARK)]
    names = [("limits." if k in distil.LIMIT_KEYS else "controls.") + k for k in fill]
    assert distil.unfilled_limits(g) == names
    assert set(distil.LIMIT_KEYS) == set(data["limits"])
    # filled from STAND_IN: nothing unfilled
    assert distil.unfilled_limits(distil.load_distil_gates(write(tmp_path, filled(data)))) == []
    # each owner key alone FILL_: listed by name, the rest filled
    full = filled(data)
    for k in distil.LIMIT_KEYS:
        one = _set(full, ("limits", k), exploit.FILL_MARK + "OWNER")
        assert distil.unfilled_limits(distil.load_distil_gates(write(tmp_path, one))) == [f"limits.{k}"]
    for k in distil.CONTROL_SIZE_KEYS:
        one = _set(full, ("controls",) + tuple(k.split(".")), exploit.FILL_MARK + "OWNER")
        assert distil.unfilled_limits(distil.load_distil_gates(write(tmp_path, one))) == [f"controls.{k}"]
    # numbers: finite and > 0; bool refused except end_time_gated, which takes a bool or FILL_ only
    for k in distil.LIMIT_KEYS:
        bad = [0, -abs(h.STAND_IN["limits"]["cmd_rmse_max"]), float("nan"), "other text"]
        bad += [1.5] if k == "end_time_gated" else [True]
        for v in bad:
            with pytest.raises(ValueError, match=k):
                distil.load_distil_gates(write(tmp_path, _set(full, ("limits", k), v)))
    for v in (True, False):
        distil.load_distil_gates(write(tmp_path, _set(full, ("limits", "end_time_gated"), v)))
    for k in distil.CONTROL_SIZE_KEYS:
        for v in (0, -h.STAND_IN["controls"]["near_miss"]["bias"], True, float("nan"), "other text"):
            with pytest.raises(ValueError, match=k.split(".")[-1]):
                distil.load_distil_gates(write(tmp_path, _set(full, ("controls",) + tuple(k.split(".")), v)))
    for k in ("permuted_min_miss_cells", "unfitted_min_miss_cells"):      # cell counts: whole numbers
        with pytest.raises(ValueError, match=k):
            distil.load_distil_gates(write(tmp_path, _set(full, ("controls", k), h.STAND_IN["controls"]["near_miss"][
                "bias"])))


def test_end_time_max_ticks_is_required_whatever_end_time_gated_says(tmp_path):
    """The rule (design check, R38): end_time_max_ticks is a number or FILL_ even when end_time_gated is false, so no
    FILL_ survives into a run of record and nothing is typed."""
    full = filled()
    off = _set(full, ("limits", "end_time_gated"), False)
    assert distil.load_distil_gates(write(tmp_path, off)).limits["end_time_gated"] is False
    with pytest.raises(ValueError, match="end_time_max_ticks"):
        distil.load_distil_gates(write(tmp_path, _drop(off, ("limits", "end_time_max_ticks"))))
    unfilled = _set(off, ("limits", "end_time_max_ticks"), exploit.FILL_MARK + "OWNER")
    assert distil.unfilled_limits(distil.load_distil_gates(write(tmp_path, unfilled))) == ["limits.end_time_max_ticks"]


def test_the_near_miss_switch_names_one_value_per_moved_player():
    g = distil.load_distil_gates(GATES)
    switch = g.controls["near_miss"]["switch"]
    assert set(switch) == set(perturbed.SWITCHES) and len(switch) == len(set(perturbed.SWITCHES))
    assert [k for k in distil.CONTROL_SIZE_KEYS if k.startswith("near_miss.switch.")] == \
        [f"near_miss.switch.{k}" for k in perturbed.SWITCHES]
    for key, (team, code, moved, keyword) in perturbed.SWITCHES.items():
        assert code in g.specs[team].players, key                      # a player of that side's [players]
        assert issubclass(moved, REGISTRY[code]), key                  # the moved copy of that very script
        assert inspect.signature(moved).parameters[keyword].kind is inspect.Parameter.KEYWORD_ONLY, key


def test_the_read_alpha_and_method_are_the_built_ones():
    g = distil.load_distil_gates(GATES)
    assert 0 < g.read["alpha"] < 1
    assert g.read["interval"] == cells.NEWCOMBE and g.read["correction"] == cells.BONFERRONI
    assert g.read["alpha"] == tomllib.loads(CALIBRATION.read_text())["intervals"]["alpha"]


def test_the_read_method_accepts_only_the_built_strings(tmp_path):
    data = committed()
    for key in ("interval", "correction"):
        with pytest.raises(ValueError, match=key):
            distil.load_distil_gates(write(tmp_path, _set(data, ("read", key), "holm")))
    for v in (0, 1, -data["read"]["alpha"], True, "0.05"):
        with pytest.raises(ValueError, match="alpha"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("read", "alpha"), v)))


# ================================================================================================ the near-miss cells
def _flies(entry: dict) -> set:
    return set(entry["codes"])


def test_every_near_miss_arm_has_a_cell(tmp_path):
    g = distil.load_distil_gates(GATES)
    for key, (team, code, _, _) in perturbed.SWITCHES.items():
        assert any(code in _flies(e) for e in g.read["near_miss_cells"][team]), key
    data = committed()
    strike = data["read"]["near_miss_cells"]["strike"]
    no_flank = [e for e in strike if "strike_flank" not in _flies(e)]
    assert no_flank and len(no_flank) < len(strike)
    with pytest.raises(ValueError, match="flank_margin_m"):
        distil.load_distil_gates(write(tmp_path, _set(data, ("read", "near_miss_cells", "strike"), no_flank)))
    for side in SIDES:                          # an empty list: the bias, turn and noise arms have no cell either
        with pytest.raises(ValueError, match="rotate_deg"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("read", "near_miss_cells", side), [])))


def test_a_near_miss_cell_is_a_gated_cell_of_its_side(tmp_path):
    data = committed()
    g = distil.load_distil_gates(GATES)
    for side in SIDES:
        entries = data["read"]["near_miss_cells"][side]
        spec = g.specs[side]
        combos = {tuple(c) for c in g.cells["mixed"][side]}
        gated = skills.team_skills(g.skills_gates.players, cells.other(side))
        for e in entries:                       # committed: one code of the side, or a cells.toml combination
            assert (len(e["codes"]) == 1 and e["codes"][0] in spec.players) or tuple(e["codes"]) in combos
            assert e["opponent"] in gated
        first = entries[0]
        wrong = [
            {**first, "codes": [cells.mixed_pool(spec)[0][0]] * (spec.drones - 1)},          # neither form
            {**first, "codes": list(next(c for c in cells.mixed_pool(spec) if c not in combos))},  # not in cells.toml
            {**first, "codes": [g.specs[cells.other(side)].players[0]]},                    # the other team's code
            {**first, "opponent": spec.players[0]},                                          # not the other team
            {**first, "opponent": "guard_mark_inside" if side == "strike" else "no_such_script"},  # info / unknown
            {"codes": first["codes"]},                                                       # a key missing
        ]
        for bad in wrong:
            with pytest.raises(ValueError, match="near_miss_cells"):
                distil.load_distil_gates(write(tmp_path, _set(data, ("read", "near_miss_cells", side),
                                                              entries + [bad])))
        with pytest.raises(ValueError, match="repeated"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("read", "near_miss_cells", side), entries + [first])))


# ================================================================================================ data, seeds, smoke
def test_the_mix_rules(tmp_path):
    g = distil.load_distil_gates(GATES)
    d = g.data
    assert d["uniform_share"] >= d["mix_share"] + d["random_share"]
    assert math.isclose(d["uniform_share"] + d["mix_share"] + d["random_share"], 1.0)
    assert g.dagger["script_share"][0] == 1.0
    assert d["hold"] == g.skills_gates.trainer["decision_ticks"]
    data = committed()
    with pytest.raises(ValueError, match="share"):
        distil.load_distil_gates(write(tmp_path, _set(data, ("data", "mix_share"), d["mix_share"] + d["random_share"])))
    with pytest.raises(ValueError, match="script_share"):
        distil.load_distil_gates(write(tmp_path, _set(data, ("dagger", "script_share"), g.dagger["script_share"][1:])))
    with pytest.raises(ValueError, match="hold"):
        distil.load_distil_gates(write(tmp_path, _set(data, ("data", "hold"), d["hold"] + 1)))


def test_the_seeds_are_new():
    g = distil.load_distil_gates(GATES)
    mine = [g.data["seed"], g.data["pool_seed"], g.fit["seed"], g.report["seed"], g.clips["seed"],
            g.read["noise_seed"]]
    assert len(set(mine)) == len(mine) and all(isinstance(s, int) and not isinstance(s, bool) for s in mine)
    assert _seeds(GATES.read_text()) == set(mine)          # the regex of the other tests sees exactly these
    used = set()
    twin = GATES_1P6                     # R51: the 1.6 m record keeps these seeds on purpose (the same draws at both
    assert _seeds(twin.read_text()) == set(mine)                       # tags), and only these
    for path in (ROOT / "configs").glob("ste_*/*.toml"):
        if path not in (GATES, twin):
            used |= _seeds(path.read_text())
    t44_seed = int(exploit.load_reference(ROOT / g.skills_gates.reference["file"]).meta["seed"])   # the read's starts
    pool_seed = int(g.skills_gates.pool["seed"])                                               # the skills route's pool
    assert not set(mine) & (used | {t44_seed, pool_seed})


def test_the_smoke_device_is_the_gpu():
    """Owner R62 (30 Nov 2026): the smoke trains on the GPU (it was the CPU); the test file keeps the 1.6 m smoke on the
    CPU for the CPU suite."""
    assert distil.load_distil_gates(GATES).smoke["device"] == "cuda"
    assert h.committed_distil()["smoke"]["device"] == "cpu"


def test_the_smoke_fits_the_schedule(tmp_path):
    """The smoke rule (design check): ``[smoke] rounds`` are the first entries of ``[dagger] script_share``."""
    data = committed()
    g = distil.load_distil_gates(GATES)
    assert 1 <= g.smoke["rounds"] <= len(g.dagger["script_share"])
    assert "rounds" in distil.SMOKE_RULE and "min(keep_rows" in distil.SMOKE_RULE
    with pytest.raises(ValueError, match="rounds"):
        distil.load_distil_gates(write(tmp_path, _set(data, ("smoke", "rounds"), len(g.dagger["script_share"]) + 1)))


def test_one_ruler():
    """B-6: neither file holds a game count per cell (cells.toml [read] games_per_cell is the one), [read] has no
    control_games, and both pin the same cells.toml."""
    dist, calib = committed(), tomllib.loads(CALIBRATION.read_text())

    def keys(t):
        return {k for k, v in t.items()} | {x for v in t.values() if isinstance(v, dict) for x in keys(v)}
    for data in (dist, calib):
        assert not {"games_per_cell", "control_games"} & keys(data)
    assert "control_games" not in dist["read"]
    assert dist["source"]["cells_sha256"] == calib["source"]["cells_sha256"]
    assert dist["source"]["cells"] == calib["source"]["cells"]


def test_the_clip_codes_are_codes_of_their_side(tmp_path):
    data = committed()
    g = distil.load_distil_gates(GATES)
    for side in SIDES:
        assert g.clips["codes"][side] and set(g.clips["codes"][side]) <= set(g.specs[side].players)
        with pytest.raises(ValueError, match="codes"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("clips", "codes", side),
                                                          [g.specs[cells.other(side)].players[0]])))


# ================================================================================================ the stop rules
def test_the_stop_rules_are_r47s():
    g = distil.load_distil_gates(GATES)
    assert set(g.stop) == set(distil.STOP_KEYS) == {"control_fails", "not_distilled", "fix_round", "one_side_only"}
    assert all(isinstance(v, str) and v.strip() for v in g.stop.values())
    assert "INCONCLUSIVE" in g.stop["control_fails"] and "once" in g.stop["control_fails"]
    assert "no limit is moved" in g.stop["not_distilled"]
    assert g.stop["not_distilled"] == R59_NOT_DISTILLED                 # the owner's wording, word for word (R59)
    assert "R47" in g.stop["fix_round"] and "inputs" in g.stop["fix_round"]
    for item in ("[data]", "[dagger]", "zeroed_inputs", "final_epochs", "[net.hidden]", "[net.rung]"):
        assert item in g.stop["fix_round"], item                        # fix_round agrees with not_distilled
    assert "cannot change [net.rung]" in g.stop["fix_round"]
    assert "R47" in g.stop["one_side_only"] and "DISTILLED on both sides" in g.stop["one_side_only"]
    assert "gate-file variant" not in " ".join(g.stop.values())


# ================================================================================================ the moved helpers
def test_the_calibration_uses_the_moved_helpers():
    """The switch map, the cells.toml reader, the side's cells and m moved out of the calibration script unchanged
    (design check): the script's names are the importable ones, and m is Guard 150, Strike 130 for both reads."""
    assert cal.SWITCHES is perturbed.SWITCHES
    for name in ("load_cells", "check_cells", "side_cells", "gated_m", "gated_opponents", "Cell", "CELLS_KEYS"):
        assert getattr(cal, name) is getattr(cells, name), name
    assert (cal.FIXED, cal.MIXED, cal.INFO) == (cells.FIXED, cells.MIXED, cells.INFO)
    g = distil.load_distil_gates(GATES)
    m = {side: cells.gated_m(g.specs[side], g.cells, g.skills_gates) for side in SIDES}
    assert m == {"guard": 150, "strike": 130}
    for side in SIDES:
        every = cells.side_cells(g.specs[side], g.cells, g.skills_gates)
        assert sum(c.kind != cells.INFO for c in every) == m[side]


# ================================================================================================ M6a: the build's keys
R59_NOT_DISTILLED = ("NOT DISTILLED: no limit is moved. One announced fix round is allowed. It may change only "
                     "`[data]`, `[dagger]`, `[net] hidden`, `[net] zeroed_inputs` and `[fit] final_epochs`; not "
                     "`[net.rung]` (new inputs are a named later build, R47). If it still fails, LS1 stops and the "
                     "record says which skills do not copy and why.")
B_SKILLS = ("guard_mark_edge", "guard_mirror", "strike_converge")      # the 1.15 m check's B test (R61), 3x256


def _all_skills(g) -> list:
    return skills.team_skills(g.skills_gates.players, "guard") + skills.team_skills(g.skills_gates.players, "strike")


def test_the_1p6_record_is_refused_by_the_strict_loader():
    with pytest.raises(ValueError, match="missing key"):
        distil.load_distil_gates(GATES_1P6)


def test_the_committed_build_values():
    g = distil.load_distil_gates(GATES)
    every = _all_skills(g)
    assert list(g.net["hidden"]) == every and list(g.fit["final_epochs"]) == every and list(g.net["rung"]) == every
    for s in every:
        assert g.net["hidden"][s] == ([256] * 3 if s in B_SKILLS else [128] * 3), s
        assert g.fit["final_epochs"][s] == (123 if s in B_SKILLS else 62), s
        assert g.net["rung"][s] == ("R3" if s in ("strike_sacrifice", "strike_converge") else "R2"), s
    assert (g.net["arch"], g.net["features"], g.net["out_mask"]) == (skill_net.ARCH, skill_net.FEATURES,
                                                                     distil.OUT_MASK_RULE)
    assert (g.fit["epochs"], g.fit["lr"], g.fit["lr_final"], g.fit["schedule"], g.fit["warmup_share"],
            g.fit["own_row_weight"], g.fit["batch"]) == (40, 1e-3, 1e-5, "cosine", 0.02, 2.0, 8192)
    assert g.data["features_check_atol"] == 5e-5 and g.data["features_check_max_tie_share"] == 0.001
    text = GATES.read_text()
    for section in ("[net.hidden]", "[net.rung]", "[fit.final_epochs]"):  # every value of the new tables labelled
        block = text.split(f"\n{section}\n")[1].split("\n[")[0]
        lines = [ln for ln in block.splitlines() if "=" in ln and not ln.startswith("#")]
        assert len(lines) == len(every) and all("PROPOSED (" in ln for ln in lines), section
    for key in ("arch", "features", "out_mask", "lr_final", "schedule", "warmup_share", "own_row_weight",
                "features_check_atol", "features_check_max_tie_share"):
        line = next(ln for ln in text.splitlines() if ln.startswith(f"{key} ="))
        assert "PROPOSED (" in line, key


def test_the_owner_keys_are_untouched_by_m6a():
    """R52's limits and control sizes stay as the 1.6 m record's but flips_max_games (test_ste_ls1_1p15_files)."""
    new, old = tomllib.loads(GATES.read_text()), tomllib.loads(GATES_1P6.read_text())
    assert new["controls"] == old["controls"]
    assert {k: v for k, v in new["limits"].items() if k != "flips_max_games"} == \
        {k: v for k, v in old["limits"].items() if k != "flips_max_games"}


@pytest.mark.parametrize("table", [("net", "hidden"), ("net", "rung"), ("fit", "final_epochs")])
def test_the_per_skill_tables_name_every_skill_and_no_other(tmp_path, table):
    data = committed()
    g = distil.load_distil_gates(write(tmp_path, data))
    every = _all_skills(g)
    assert set(_get(data, table)) == set(every)
    for s in (every[0], every[-1]):                                     # one skill of each team missing
        with pytest.raises(ValueError, match=s):
            distil.load_distil_gates(write(tmp_path, _drop(data, table + (s,))))
    with pytest.raises(ValueError, match="guard_mark_inside"):          # an unknown (info-only) script
        distil.load_distil_gates(write(tmp_path, _set(data, table + ("guard_mark_inside",), _get(data, table)[
            every[0]])))


def test_the_per_skill_values_are_checked(tmp_path):
    data = committed()
    s = "guard_mirror"
    for bad in ([], [0, 128], [128.0], "128", 128, [True]):
        with pytest.raises(ValueError, match="hidden"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("net", "hidden", s), bad)))
    for bad in (0, -1, 1.5, True, "62"):
        with pytest.raises(ValueError, match="final_epochs"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("fit", "final_epochs", s), bad)))
    for skill, bad in ((s, "R4"), (s, "R3"), ("strike_flank", "R3"), (s, "r2"), (s, 2)):
        with pytest.raises(ValueError, match="rung"):                   # R3 only where M5 built a block (R53)
            distil.load_distil_gates(write(tmp_path, _set(data, ("net", "rung", skill), bad)))
    distil.load_distil_gates(write(tmp_path, _set(data, ("net", "rung", "strike_flank"), "R1")))


def test_the_new_net_and_fit_keys_are_checked(tmp_path):
    data = committed()
    for key, bad in (("arch", "shared_v1"), ("features", "frame_v0"), ("out_mask", "all_ones")):
        with pytest.raises(ValueError, match=key):
            distil.load_distil_gates(write(tmp_path, _set(data, ("net", key), bad)))
    for key, bads in (("schedule", ["constant", "cos"]), ("lr_final", [0, -1e-5, True, "1e-5"]),
                      ("warmup_share", [-0.1, 1.5, True]), ("own_row_weight", [0, -2.0, True])):
        for bad in bads:
            with pytest.raises(ValueError, match=key):
                distil.load_distil_gates(write(tmp_path, _set(data, ("fit", key), bad)))
    with pytest.raises(ValueError, match="lr_final"):                   # the cosine ends below where it starts
        distil.load_distil_gates(write(tmp_path, _set(data, ("fit", "lr_final"), data["fit"]["lr"] * 2)))
    for bad in (0, -5e-5, True, "5e-5"):
        with pytest.raises(ValueError, match="features_check_atol"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("data", "features_check_atol"), bad)))
    for bad in (-0.001, 1.5, True, "0.001"):                                # a share in [0, 1]
        with pytest.raises(ValueError, match="features_check_max_tie_share"):
            distil.load_distil_gates(write(tmp_path, _set(data, ("data", "features_check_max_tie_share"), bad)))


# ================================================================================================ LS1-R build merge M6b
C1_CUDA_KEYS = ("c1_count_tol_cuda_games", "c1_differ_tol_cuda_games")


def test_the_read_plays_on_the_gpu_with_c1s_own_cuda_tolerances():
    """Owner R63 (30 Nov 2026): the read (LS1.2) plays on the GPU; C1's CUDA tolerances are this file's own ``[read]``
    keys (both 0, PROPOSED: lead, 30 Nov, R63; not the skills gate file's ``[controls]``), ``chunk_cells`` re-measured
    on the GPU. The test file keeps the 1.6 m read on the CPU for the CPU suite, with the same two keys."""
    g = distil.load_distil_gates(GATES)
    assert g.read["device"] == "cuda"
    assert {k: g.read[k] for k in C1_CUDA_KEYS} == {k: 0 for k in C1_CUDA_KEYS}
    text = GATES.read_text()
    for key in C1_CUDA_KEYS + ("chunk_cells",):
        line = next(x for x in text.splitlines() if x.startswith(f"{key} = "))
        assert "PROPOSED (lead, 30 Nov 2026" in line and "R63" in line, line
    test_file = h.committed_distil()
    assert test_file["read"]["device"] == "cpu" and test_file["smoke"]["device"] == "cpu"
    assert {k: test_file["read"][k] for k in C1_CUDA_KEYS} == {k: 0 for k in C1_CUDA_KEYS}


def test_c1s_cuda_tolerances_are_whole_game_counts_from_zero(tmp_path):
    """A count of games, 0 allowed (0: no game may differ); refused below 0, a fraction, a bool or a string."""
    data = committed()
    for key in C1_CUDA_KEYS:
        assert distil.load_distil_gates(write(tmp_path, _set(data, ("read", key), 3))).read[key] == 3
        for bad in (-1, 0.5, True, "0"):
            with pytest.raises(ValueError, match=key):
                distil.load_distil_gates(write(tmp_path, _set(data, ("read", key), bad)))
