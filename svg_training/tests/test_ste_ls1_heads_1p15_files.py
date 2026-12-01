"""LS1.4 at the 1.15 m tag (plan ste_learning/drafts/LS14_1P15_PLAN.md sections 1 to 3, job 0a; owner R51, R57, R58,
R64): the three gate files of the comparison, each its parent with only the named keys changed. Nothing is played.

* ``skills_seed1_gates_1p15.toml`` (route 2, seed 1) = ``skills_gates_1p15.toml`` but [run] task "LS1.4" (R57),
  [run0] opponent "guard_parked_ring" and skills_reach_min 0.916 (R58).
* ``skills_seed2_gates_1p15.toml`` (route 2, seed 2) = the seed-1 file but seed 2's training seeds and run 0 seed; also
  ``skills_seed2_gates.toml`` moved to 1.15 m as ``skills_gates_1p15.toml`` moved ``configs/ste_l3/skills_gates.toml``,
  with R58's run 0.
* ``heads_gates_1p15.toml`` (route 3, both seeds) = the seed-1 file but the route 3 keys of ``heads_gates.toml``
  (skill_source, the two networks of record, variant base_s2, [verdict] order, [run0] per_variant and a FILL_ run 0
  mark, [reading] with the owner's margins of R64); also ``heads_gates.toml`` moved to 1.15 m, with R58's run 0
  opponent, the networks and the margins filled.

The files they come from stay as they are (their shas). The two arms pair by the reader's ``pair_gates``; the networks
of record load against ``tag_1p15``. CPU only."""
import hashlib
import sys
import tomllib

import pytest

from _ste_tools import SCRIPTS
from svg_training.ste import exploit, skill_net, skills
from svg_training.ste.config import load_ste_learning

sys.path.insert(0, str(SCRIPTS))
import ste_exploit_l012 as driver  # noqa: E402
import ste_ls1_read as reader  # noqa: E402

ROOT = exploit.ROOT
LS1 = ROOT / "configs" / "ste_ls1"
SEED1, SEED2, HEADS = (LS1 / f"{n}.toml" for n in ("skills_seed1_gates_1p15", "skills_seed2_gates_1p15",
                                                  "heads_gates_1p15"))
NEW = {"route2 s1": SEED1, "route2 s2": SEED2, "route3": HEADS}
SKILLS_1P15 = LS1 / "skills_gates_1p15.toml"
SKILLS_1P6 = ROOT / "configs" / "ste_l3" / "skills_gates.toml"
SEED2_1P6, HEADS_1P6 = LS1 / "skills_seed2_gates.toml", LS1 / "heads_gates.toml"
# Unchanged by this task: the two 1.15 m files of record (pinned by T95-T102) and the two 1.6 m templates.
PINNED = {"configs/ste_ls1/skills_gates_1p15.toml": "9d5bcf923fc425b3794d8b80120ddae9c7aa53523a01fcb57a261f09445a365b",
          "configs/ste_ls1/distil_gates_1p15.toml": "6563b24bcc6b98d1464cbcc17c33ae0f120dd58839490d1f33ae02b5fbd5c24d",
          "configs/ste_ls1/heads_gates.toml": "ab7690ecb30d66f27a83c36388ba349cc881e7bac48be408bdfb298e6056502a",
          "configs/ste_ls1/skills_seed2_gates.toml": "af81761bc3fbb7674d8c8216659a12f6626fc05704a8d91a50e793b076342bc6"}
GAME = "tag_1p15"
RING = "guard_parked_ring"                       # R58 (a): run 0's opponent at 1.15 m
MARK = 0.916                                     # R58: route 2's run 0 mark at 1.15 m
CEILING_BEST = 966                               # MEASURED (28 Nov 2026 CPU ceiling v guard_parked_ring, free:strike_low
#                                                  x3, of 1,000; run folder not in git): re-measured by job 0b
MARGINS = {"margin_pooled": 0.03, "margin_cell": 0.02}       # FIXED, owner R64 (1 Dec 2026, option B "Middle")
SEED2_SEEDS = {"strike": 140211, "guard": 140212}
SEED2_RUN0 = 140213
SECOND = "base_s2"
NET_MARK = 0.916                                  # job 2: (966 - 50) / 1000, runs/2026-12-01_ste_ls14_ceiling_r3_1p15
HEADS_FILLS = []                                  # the net ceiling's mark set by job 2 (1 Dec 2026): no fill left
NETS = {side: (f"ste_provisional/skill_nets/2026-11-30_ls1_{side}/skill_net_{side}.pt", sha) for side, sha in
        (("guard", "363088883b088fd1c40dadf893f9e160821b3e9548b5147c9f645ccf233b91a3"),
         ("strike", "959fb42ff0f077e163a456a565f7fa4e0e06c3160afd34abc2d6a12723882b14"))}


def toml(path) -> dict:
    return tomllib.loads(path.read_text())


def sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seeds(g: exploit.ExploitGates) -> list[int]:
    out = [int(s) for v in g.variants.values() for s in v["train_seed"].values()]
    out += [exploit.run0_seed(g, v) for v in g.variants]
    out += [int(g.run["curve_seed"]), int(g.run["clip_seed"]), int(g.pool["seed"])]
    return out


def moved_1p15(old: dict) -> dict:
    """A 1.6 m gate file's dict moved to 1.15 m as skills_gates_1p15.toml moved skills_gates.toml (its [reference] and
    [games], each variant's game, reference_variant and g*), with R58's run 0 opponent. Variant roles are dropped (the
    callers compare them on their own)."""
    new, src = toml_copy(old), toml(SKILLS_1P15)
    new["reference"], new["games"] = src["reference"], src["games"]
    base = src["variants"]["base"]
    for v in new["variants"].values():
        v.update(game=GAME, reference_variant=base["reference_variant"], g_star=base["g_star"])
        v.pop("role")
    new["run0"]["opponent"] = RING
    return new


def toml_copy(d: dict) -> dict:
    import copy
    return copy.deepcopy(d)


def roles_dropped(d: dict) -> dict:
    d = toml_copy(d)
    for v in d["variants"].values():
        v.pop("role")
    return d


@pytest.mark.parametrize("rel", sorted(PINNED))
def test_the_parents_are_unchanged(rel):
    assert sha(ROOT / rel) == PINNED[rel]


# ------------------------------------------------------------------------------------------------ each file's keys
def test_seed1_is_skills_gates_1p15_but_task_and_run0():
    new, old = toml(SEED1), toml(SKILLS_1P15)
    assert (old["run"].pop("task"), new["run"].pop("task")) == ("L5.2", "LS1.4")                  # R57
    assert (old["run0"].pop("opponent"), new["run0"].pop("opponent")) == ("guard_parked_centre", RING)   # R58
    assert "skills_reach_min" not in old["run0"] and new["run0"].pop("skills_reach_min") == MARK  # R58
    assert new == old
    # the recipe fields are the parent's until route 2's 1.15 m pilot (job 1): the T41 recipe and 550 M
    assert new["trainer"]["side_overrides"] == {"strike": {}, "guard": {}}
    assert new["trainer"]["game_steps_per_run"] == 550_000_000


def test_seed2_is_seed1_but_the_seeds():
    new, s1 = toml(SEED2), toml(SEED1)
    assert new["variants"]["base"].pop("train_seed") == SEED2_SEEDS
    assert new["run0"].pop("train_seed") == SEED2_RUN0
    s1["variants"]["base"].pop("train_seed")
    s1["run0"].pop("train_seed")
    assert new == s1


def test_seed2_is_skills_seed2_gates_moved_to_1p15():
    """The 1.6 m seed 2 file moved as the seed-1 file was moved, plus R58's mark: the same seeds, recipe, budget, pool
    and starts; the role is the seed-1 file's."""
    new, old = toml(SEED2), toml(SEED2_1P6)
    want = moved_1p15(old)
    want["run0"]["skills_reach_min"] = MARK                                      # 0.554 at 1.6 m
    assert new["variants"]["base"]["role"] == toml(SEED1)["variants"]["base"]["role"]
    assert roles_dropped(new) == want


def test_heads_is_seed1_but_the_route3_keys():
    """The keys of heads_gates.toml's own list (its header): skill_source and skill_net, variant base_s2, [verdict]
    order, [run0] per_variant and skills_reach_min, [reading]. Everything else is route 2 seed 1's at 1.15 m."""
    new, s1 = toml(HEADS), toml(SEED1)
    assert new["learner"].pop("skill_source") == skills.NET_SOURCE
    assert new["learner"].pop("skill_net") == {side: {"file": f, "sha256": h} for side, (f, h) in NETS.items()}
    second = new["variants"].pop(SECOND)
    assert (s1["verdict"].pop("order"), new["verdict"].pop("order")) == (["base"], ["base", SECOND])
    assert new["run0"].pop("per_variant") is True
    assert s1["run0"].pop("skills_reach_min") == MARK and new["run0"].pop("skills_reach_min") == NET_MARK
    assert new.pop("reading") == {**MARGINS, "last_reads": 3, "strike_read": "run0"}
    assert new == s1
    base = new["variants"]["base"]
    own = {"train_seed", "role", "run0_seed"}
    assert {k: v for k, v in second.items() if k not in own} == {k: v for k, v in base.items() if k not in own}
    assert second["train_seed"] == SEED2_SEEDS and second["run0_seed"] == SEED2_RUN0
    assert second["reference_variant"] == GAME                                   # not "base" (heads_gates.toml:63)


def test_heads_is_heads_gates_moved_to_1p15():
    """heads_gates.toml moved to 1.15 m with R58's run 0 opponent, the networks of record and R64's margins; its run 0
    mark is the net ceiling's (job 2, MEASURED 1 Dec 2026)."""
    new, old = toml(HEADS), toml(HEADS_1P6)
    want = moved_1p15(old)
    want["learner"]["skill_net"] = {side: {"file": f, "sha256": h} for side, (f, h) in NETS.items()}
    want["reading"].update(MARGINS)
    assert old["run0"]["skills_reach_min"].startswith("FILL_")
    assert new["run0"]["skills_reach_min"] == NET_MARK
    want["run0"]["skills_reach_min"] = NET_MARK
    assert roles_dropped(new) == want
    assert new["variants"]["base"]["role"] == toml(SEED1)["variants"]["base"]["role"]


# ------------------------------------------------------------------------------------------------ the loaders
@pytest.mark.parametrize("name", sorted(NEW))
def test_each_loads_on_the_1p15_game_and_reference(name):
    g = exploit.load_gates(NEW[name])
    assert exploit.game_file_problems(g) == []
    assert g.run["task"] == "LS1.4" and g.run0["opponent"] == RING
    ref = exploit.load_reference(ROOT / g.reference["file"])
    assert ref.start_sha256 == g.reference["start_sha256"] and sha(ROOT / g.reference["file"]) == g.reference["sha256"]
    for v, var in g.variants.items():
        assert g.games[var["game"]].file == "configs/ste_l011/tag_1p15.toml"
        assert exploit.ref_variant(g, v) == GAME
        assert exploit.star_players(ref, GAME, g.players) == (var["g_star"], var["s_star"])     # preflight's check
        assert ref.meta["seed"] not in var["train_seed"].values()
        assert exploit.run0_seed(g, v) != ref.meta["seed"]
    assert exploit.run0_cells(g)[0] == (RING, exploit.EXPLOITER)
    assert len(set(_seeds(g))) == len(_seeds(g))                                # within a file, every seed its own


def test_unfilled_lists_exactly_the_expected_fills():
    assert exploit.unfilled(exploit.load_gates(SEED1)) == []
    assert exploit.unfilled(exploit.load_gates(SEED2)) == []
    assert exploit.unfilled(exploit.load_gates(HEADS)) == HEADS_FILLS


def test_the_task_is_ls14_in_the_route_budget():
    cfg, _ = load_ste_learning()
    for path in NEW.values():
        g = exploit.load_gates(path)
        assert cfg.budget_of(g.run["task"]).section == "budget_ls"
        assert cfg.cap_gpu_h(g.run["task"]) == 6.5                               # R66 (was 5.5, R57)


def test_the_run0_mark_is_r58s_and_above_the_untrained_cell():
    """R58: 0.916 = (the ceiling's best constant choice - [run0] margin x 1,000) / 1,000, above the Wilson upper bound
    of the untrained team's cell (T50's reference: strike_straight v guard_parked_ring at 1.15 m, 873 of 1,000; the
    ceiling's untrained team flew the same 873)."""
    ref = exploit.load_reference(ROOT / toml(SEED1)["reference"]["file"])
    cell = exploit.counts(ref.cell(GAME, RING, "strike_straight"))
    assert cell["reaches"] == 873 and cell["games"] == 1000
    for path in (SEED1, SEED2):
        g = exploit.load_gates(path)
        assert g.run0["skills_reach_min"] == MARK
        assert round(CEILING_BEST - g.run0["margin"] * g.run["eval_games"]) / g.run["eval_games"] == MARK
        assert MARK > cell["reach_ci"][1]


def test_heads_reading_is_r64():
    g = exploit.load_gates(HEADS)
    assert g.reading == {**MARGINS, "last_reads": 3, "strike_read": "run0"}
    text = HEADS.read_text()
    assert "R64" in text and "FIXED" in text


@pytest.mark.parametrize("name", sorted(NEW))
def test_each_header_names_its_rulings_and_the_open_fill_step(name):
    text = NEW[name].read_text()
    head = text[:text.index("\n[run]")]
    for word in ("R57", "R58", "LS14_1P15_PLAN.md", "FILL STEP", "job 1"):
        assert word in head, (name, word)
    for line in ("side_overrides = { strike = {}, guard = {} }", "game_steps_per_run = 550_000_000"):
        row = next(ln for ln in text.splitlines() if ln.startswith(line))
        assert "job 1" in row, row                                               # the open fill, on the line itself


# ------------------------------------------------------------------------------------------------ the arms pair
def test_the_arms_pair_by_the_reader():
    heads, s1, s2 = (exploit.load_gates(p) for p in (HEADS, SEED1, SEED2))
    reader.pair_gates(heads, "base", s1, "base", "s1")
    reader.pair_gates(heads, SECOND, s2, "base", "s2")
    assert exploit.run0_seed(heads, "base") == exploit.run0_seed(s1, "base")
    assert exploit.run0_seed(heads, SECOND) == exploit.run0_seed(s2, "base") == SEED2_RUN0


@pytest.mark.parametrize("other", [SKILLS_1P6, SKILLS_1P15])
def test_a_1p6_or_pre_r58_route2_file_does_not_pair(other):
    """The 1.6 m route 2 file (another game file, the parked centre Guard) and the pinned 1.15 m file (the parked
    centre Guard) are refused as route 3's partner."""
    with pytest.raises(reader.Refused, match="game file|run0"):
        reader.pair_gates(exploit.load_gates(HEADS), "base", exploit.load_gates(other), "base", "s1")


def test_route2_seed1s_pilot_table_serves_seed2_not_heads():
    """Route 2 seed 2 reads route 2 seed 1's 1.15 m pilot (the reader's PILOT_RAN_UNDER): the learner tables are equal;
    heads' table carries the networks."""
    s1, s2, heads = (exploit.load_gates(p) for p in (SEED1, SEED2, HEADS))
    assert skills.learner_table(s1.learner) == skills.learner_table(s2.learner)
    table = skills.learner_table(heads.learner)
    assert table["skill_source"] == skills.NET_SOURCE
    assert table["skill_net_sha256"] == {side: h for side, (_, h) in NETS.items()}


# ------------------------------------------------------------------------------------------------ the networks
def test_the_networks_of_record_are_the_bundled_ones():
    sums = dict(reversed(line.split()) for line in (ROOT / "ste_provisional" / "SHA256SUMS").read_text().splitlines()
                if line.strip())
    for side, (file, h) in NETS.items():
        assert sums[file.removeprefix("ste_provisional/")] == h
        assert sha(ROOT / file) == h


@pytest.mark.parametrize("variant", ["base", SECOND])
@pytest.mark.parametrize("side", ["guard", "strike"])
def test_each_network_loads_against_tag_1p15(side, variant):
    g = exploit.load_gates(HEADS)
    entry, game = g.learner.skill_net[side], g.games[g.variants[variant]["game"]]
    guards, strikes = exploit.sweep.parse_size(g.run["size"])
    assert skill_net.net_problems(skills.net_file(entry), sha256=entry["sha256"], team=side,
                                  skills=skills.team_skills(g.players, side),
                                  team_size=guards if side == "guard" else strikes,
                                  cfg=exploit.variant_cfg(g, variant), game_file=str(game.file),
                                  game_sha256=game.sha256) == []


def test_the_drivers_net_check_passes():
    assert driver.net_file_problems(exploit.load_gates(HEADS)) == []
    assert driver.net_file_problems(exploit.load_gates(SEED1)) == []            # not a net file: nothing to check
