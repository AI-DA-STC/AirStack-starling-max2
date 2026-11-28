"""Route 3, LS1-R build merge M5: the skill network's inputs (``ste/skill_features.py``; design
ste_learning/drafts/LS1_REDESIGN.md 3.2, 3.3 and 5.1).

1. Every feature constant is the scripts' own object (module constants, class attributes, the game config).
2. The features never read obs 6, 7, 10, 11 (perturbed, even to inf and nan: features bit-equal).
3. Rows are independent (one row alone, or in another batch, gives the same bits).
4. The features are the pilots' (``tests/data/ste_ls1_features_pilot_golden.pt``, written by
   ``tests/_ste_ls1_features_golden.py`` from the pilot library ``lsr.py``): R1, R2 and the R3 blocks of
   strike_sacrifice and strike_converge.
5. Absent drones read as the placeholder; padded and masked columns are exactly 0; the input mask is per skill.
6. No sort, argsort, topk or eye in the module (they stop the ONNX export); rungs not built (R4, R3 without a block)
   are refused.
7. The zone-line frame.

CPU only; no training. The ONNX check of the features is in tests/test_ste_ls1_skill_net.py (with the network)."""
import ast
import math

import pytest
import torch

from _ste_ls1 import ROOT, SKILLS_GATES, team_obs
from svg_training.core.observations import OBS_DIM, ObsView
from svg_training.opponents import scripted
from svg_training.ste import exploit, skill_features, skills

V = ObsView()
NEVER = (6, 7, 10, 11)
GOLDEN = ROOT / "tests" / "data" / "ste_ls1_features_pilot_golden.pt"
MODULE = ROOT / "source" / "svg_training" / "ste" / "skill_features.py"
SIDES = ("guard", "strike")
ROW_ATOL = 1e-6                # one row alone against the batch (vectorised kernels)
PARITY_ATOL = 1e-6             # the build against the pilot library: same formulas, same order of operations


@pytest.fixture(scope="module")
def gates():
    return exploit.load_gates(SKILLS_GATES)


@pytest.fixture(scope="module")
def cfg(gates):
    return exploit.variant_cfg(gates, "base")


@pytest.fixture(scope="module")
def golden():
    return torch.load(GOLDEN, weights_only=True)


@pytest.fixture(scope="module")
def played(gates):
    """side -> obs [64, 3, OBS_DIM] after 40 ticks of scripted play."""
    return {side: team_obs(gates, side)[1] for side in SIDES}


def names(gates, side):
    return skills.team_skills(gates.players, side)


def build_rungs(side_names):
    """The build's rungs (owner R53, R54): R3 for strike_sacrifice and strike_converge, R2 for every other skill."""
    return {s: ("R3" if s in skill_features.R3_SKILLS else "R2") for s in side_names}


def feats(cfg, gates, side, rungs=None, team_size=3):
    n = names(gates, side)
    width = cfg.pad_guards if side == "guard" else cfg.pad_strikes
    return skill_features.SkillFeatures(cfg, side, n, team_size, width, rungs or build_rungs(n))


def flat(obs):
    rows = obs.reshape(-1, OBS_DIM)
    slot = torch.arange(obs.shape[1]).repeat(obs.shape[0])
    return rows, slot


def bits(t):
    return t.contiguous().view(torch.int32)


# ------------------------------------------------------------------------------------------------ 1
def test_constants_are_the_scripts_own_objects(cfg, gates):
    for name in ("RADIAL_RAMP_M", "SACRIFICE_NO_BEARING_M", "ENTRY_HALF_ANGLE_RAD", "GATHER_ANGLE_RAD",
                 "RUN_IN_COMMIT_M", "STAND_OFF_M", "STEER_RAMP_M"):
        assert getattr(skill_features, name) is getattr(scripted, name), name
    assert skill_features.stand_off_m is scripted._stand_off_m
    assert skill_features.wrap is scripted._wrap
    assert skill_features.unit is scripted._unit
    assert skill_features.slots is scripted._slots
    f = feats(cfg, gates, "strike")
    assert f.wall_margin_m is cfg.arena.wall_margin_m
    assert (f.pad_guards, f.pad_strikes) == (cfg.pad_guards, cfg.pad_strikes)
    assert skill_features.NEVER_READ == NEVER


# ------------------------------------------------------------------------------------------------ 2
@pytest.mark.parametrize("side", SIDES)
def test_the_features_never_read_6_7_10_11(side, cfg, gates, played):
    f = feats(cfg, gates, side)
    rows, slot = flat(played[side])
    base = f(rows, slot)
    gen = torch.Generator().manual_seed(4)
    for fill in ("noise", "inf", "nan"):
        other = rows.clone()
        if fill == "noise":
            other[:, list(NEVER)] = torch.randn(rows.shape[0], len(NEVER), generator=gen) * 50
        else:
            other[:, list(NEVER)] = float(fill)
        assert torch.equal(bits(f(other, slot)), bits(base)), fill
    moved = rows.clone()
    moved[:, V.zone_radius] += 0.5                      # a read input (the zone radius, R3's stand-off) does move them
    assert not torch.equal(f(moved, slot), base)


# ------------------------------------------------------------------------------------------------ 3
@pytest.mark.parametrize("side", SIDES)
def test_rows_are_independent(side, cfg, gates, played):
    """Other rows changed, in place: a row's features keep their bits. One row alone or in another order: equal
    within ``ROW_ATOL`` (torch's vectorised atan2 and its scalar tail differ in the last bit; no row reads another)."""
    f = feats(cfg, gates, side)
    rows, slot = flat(played[side])
    base = f(rows, slot)
    gen = torch.Generator().manual_seed(2)
    for i in (0, 7, rows.shape[0] - 1):
        other = rows[torch.randperm(rows.shape[0], generator=gen)].clone()
        other[i] = rows[i]
        oslot = slot[torch.randperm(slot.shape[0], generator=gen)]
        oslot[i] = slot[i]
        assert torch.equal(bits(f(other, oslot)[i]), bits(base[i])), i
        torch.testing.assert_close(f(rows[i:i + 1], slot[i:i + 1])[0], base[i], rtol=0, atol=ROW_ATOL)
    perm = torch.randperm(rows.shape[0], generator=gen)
    torch.testing.assert_close(f(rows[perm], slot[perm]), base[perm], rtol=0, atol=ROW_ATOL)


# ------------------------------------------------------------------------------------------------ 4
def test_the_golden_rows_hold_absent_team_mates(golden, cfg):
    for side in SIDES:
        obs = golden[side]["obs"]
        first = 0 if side == "guard" else cfg.pad_guards
        _, _, pres = scripted._slots(obs[:, None], first, 3)
        assert int(((~pres[:, 0]).sum(-1) > 1).sum()) >= 10, side   # the own slot plus at least one more absent


@pytest.mark.parametrize("side", SIDES)
def test_r1_and_r2_are_the_pilots(side, cfg, gates, golden):
    g = golden[side]
    obs, slot, want = g["obs"], g["slot"], g["r2"]
    n = names(gates, side)
    for rung in ("R1", "R2"):
        f = feats(cfg, gates, side, {s: rung for s in n})
        x = f(obs, slot)
        width = f.widths[0]
        assert all(w == width for w in f.widths)
        assert width == (f.r1_width if rung == "R1" else want.shape[1])
        for k in range(len(n)):
            torch.testing.assert_close(x[:, k, :width], want[:, :width], rtol=0, atol=PARITY_ATOL)


@pytest.mark.parametrize("skill", ["strike_sacrifice", "strike_converge"])
def test_r3_blocks_are_the_pilots(skill, cfg, gates, golden):
    g = golden["strike"]
    f = feats(cfg, gates, "strike")
    k = names(gates, "strike").index(skill)
    x = f(g["obs"], g["slot"])
    r2 = g["r2"].shape[1]
    block = g[f"r3_{skill}"]
    assert f.widths[k] == r2 + block.shape[1]
    torch.testing.assert_close(x[:, k, :r2], g["r2"], rtol=0, atol=PARITY_ATOL)
    torch.testing.assert_close(x[:, k, r2:f.widths[k]], block, rtol=0, atol=PARITY_ATOL)


# ------------------------------------------------------------------------------------------------ 5
def test_absent_drones_read_as_the_placeholder(cfg, gates, played):
    f = feats(cfg, gates, "guard", {s: "R1" for s in names(gates, "guard")})
    rows, slot = flat(played["guard"])
    x = f(rows, slot)[:, 0]
    ent = x[:, f.entity_cols].reshape(rows.shape[0], cfg.pad_guards + cfg.pad_strikes, skill_features.ENTITY_WIDTH)
    _, _, pres = scripted._slots(rows[:, None], 0, cfg.pad_guards + cfg.pad_strikes)
    absent = ent[~pres[:, 0]]
    assert absent.shape[0] > 0
    want = torch.tensor([-skill_features.ABSENT_FAR, 0.0, skill_features.ABSENT_FAR, 0.0, 0.0, 0.0])
    assert torch.equal(absent, want.expand_as(absent))
    assert torch.equal(bits(absent[:, 1]), bits(torch.zeros(absent.shape[0])))  # +0, not -0
    assert bool((ent[pres[:, 0]][:, 3] == 1).all())


@pytest.mark.parametrize("side", SIDES)
def test_padding_is_exactly_zero_and_the_mask_is_per_skill(side, cfg, gates, played):
    n = names(gates, side)
    rungs = {s: ("R1" if i % 2 else "R2") for i, s in enumerate(n)}
    if side == "strike":
        rungs["strike_converge"] = "R3"
    f = feats(cfg, gates, side, rungs)
    rows, slot = flat(played[side])
    x = f(rows, slot)
    assert x.shape == (rows.shape[0], len(n), f.d_max) and x.dtype == torch.float32
    assert f.input_mask.shape == (len(n), f.d_max) and f.input_mask.dtype == torch.bool
    assert f.d_max == max(f.widths)
    for k in range(len(n)):
        assert int(f.input_mask[k].sum()) == f.widths[k]
        assert bool(f.input_mask[k, :f.widths[k]].all())
        pad = x[:, k, f.widths[k]:]
        assert torch.equal(bits(pad), bits(torch.zeros_like(pad)))
    assert len(set(f.widths)) == (3 if side == "strike" else 2)
    assert f.raw_cols.shape == f.input_mask.shape
    assert bool(f.raw_cols[:, :OBS_DIM].all()) and bool(f.raw_cols[~f.input_mask].all())


def test_team_size_two_and_a_drone_that_is_out(cfg, gates, played):
    f2 = feats(cfg, gates, "strike", team_size=2)
    f3 = feats(cfg, gates, "strike")
    assert f2.r1_width == f3.r1_width - skill_features.MATE_WIDTH
    rows, slot = flat(played["strike"])
    out = rows.clone()
    out[:, V.alive] = 0.0
    x = f3(out, slot)
    assert torch.isfinite(x).all()


# ------------------------------------------------------------------------------------------------ 6
def test_no_sort_or_eye_in_the_module():
    tree = ast.parse(MODULE.read_text())
    banned = {"sort", "argsort", "topk", "eye", "nonzero", "msort"}
    used = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)} | \
           {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert not (used & banned), used & banned


def test_rungs_not_built_are_refused(cfg, gates):
    n = names(gates, "strike")
    with pytest.raises(ValueError, match="R4"):
        feats(cfg, gates, "strike", dict(build_rungs(n), strike_flank="R4"))
    with pytest.raises(ValueError, match="R3.*strike_flank"):
        feats(cfg, gates, "strike", dict(build_rungs(n), strike_flank="R3"))
    with pytest.raises(ValueError, match="rungs"):
        feats(cfg, gates, "strike", {s: "R2" for s in n[:-1]})
    g = names(gates, "guard")
    with pytest.raises(ValueError, match="R3"):
        feats(cfg, gates, "guard", dict(build_rungs(g), guard_field="R3"))


# ------------------------------------------------------------------------------------------------ 7
def test_the_zone_line_frame(cfg, gates, played):
    f = feats(cfg, gates, "strike")
    rows, _ = flat(played["strike"])
    rows = rows[rows[:, V.alive] > 0.5]
    e1, e2 = f.frame(rows)
    p = rows[:, :2]
    torch.testing.assert_close(e1, -p / p.norm(dim=-1, keepdim=True), rtol=0, atol=1e-6)
    torch.testing.assert_close(e2, torch.stack((-e1[:, 1], e1[:, 0]), -1), rtol=0, atol=0)
    zero = rows[:1].clone()
    zero[:, :2] = 0.0
    z1, z2 = f.frame(zero)
    assert torch.equal(z1, torch.zeros(1, 2)) and torch.isfinite(z2).all()
    assert math.isclose(float(skill_features.ABSENT_FAR), 10.0)
