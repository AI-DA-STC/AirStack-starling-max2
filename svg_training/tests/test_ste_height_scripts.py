"""STE task L2.8b (owner ruling R70 point 2): the height scripts. Spec: ste_learning/drafts/HG_TASK_PLAN.md, section
"L2.8b Height scripts".

Three Guard scripts fly the parent's horizontal path and climb or descend to the height of the Strike drone they steer
towards (``guard_mirror_z``, ``guard_mark_edge_z``: the parent's marked drone; ``guard_field_z``: the nearest Strike drone
in plan view). Two Strike scripts fly ``strike_straight`` level and go to a band edge only when a live Guard drone is close
or the zone is near (``strike_late_low``, ``strike_late_high``). Tests 1-9 of the plan, in its order. CPU, the blocking
game file (``configs/ste_l2/ratio_1p15_tag_off.toml``, noiseless); test 9 adds the noise block in code.
"""
import math
import tomllib
from pathlib import Path

import pytest
import torch

from svg_training.core.game import SvgGame
from svg_training.core.game_config import EstimateErrorCfg, load_game_cfg
from svg_training.core.observations import OBS_DIM, SLOT, ObsView
from svg_training.core.play import play_match
from svg_training.opponents import scripted
from svg_training.opponents.scripted import (FIELD_RANGE_M, REGISTRY, STEER_RAMP_M, _pack, _slots, _unit,
                                             make_strategy, steer)

ROOT = Path(__file__).resolve().parents[1]
RATIO_FILE = ROOT / "configs/ste_l2/ratio_1p15_tag_off.toml"
NOISE_SOURCE = ROOT / "configs/ste_l2/l26_landing_tag_1p15_err.toml"
CFG = load_game_cfg(RATIO_FILE, use_local=False)[0]
assert CFG.starling.enabled is True and not CFG.estimate_error.enabled
FLAT = CFG.replace(**{"starling.enabled": False})         # a 2-D game (the pure partner rules)
V = ObsView()
PG, PS = CFG.pad_guards, CFG.pad_strikes
LO, HI = CFG.arena.height_band_m
Z_LO, Z_HI = LO + scripted.BAND_INSET_M, HI - scripted.BAND_INSET_M
CLEAR_M = CFG.rules.keepout_strike_m + scripted.StrikeFlank.MARGIN_M

GUARD_Z = {"guard_mirror_z": "guard_mirror", "guard_mark_edge_z": "guard_mark_edge", "guard_field_z": "guard_field"}
STRIKE_LATE = {"strike_late_low": "strike_straight", "strike_late_high": "strike_straight"}
PARENT = {**GUARD_Z, **STRIKE_LATE}
TEAM = {name: ("guard" if name.startswith("guard") else "strike") for name in PARENT}


def mk(name, cfg=CFG, team=None, n=1):
    return make_strategy(name, team or TEAM.get(name, "guard" if name.startswith("guard") else "strike"), cfg, n, "cpu", 0)


# ------------------------------------------------------------------------------------------------ hand-built observations
def drone(team, xyz, alive=True):
    """One drone's observation [OBS_DIM]: own position (x, y) relative to the zone centre and own height z (world, m)."""
    o = torch.zeros(OBS_DIM)
    o[V.team] = -1.0 if team == "guard" else 1.0
    if not alive:
        return o                                                     # as build_obs: all zeros but the team
    o[0:3] = torch.tensor(xyz)
    o[V.zone_radius], o[V.arena_half], o[V.time_left], o[V.alive] = 1.6, 3.25, 30.0, 1.0
    return o


def put(o, slot, rel_xyz):
    s = V.slot(slot)
    o[s.start:s.start + 3] = torch.tensor(rel_xyz)
    o[s.start + 6] = 1.0


def team_obs(team, own, others=(), others_alive=None, own_alive=None):
    """A whole team's observation [1, k, OBS_DIM]. own: the team's (x, y, z), others: the opposite team's (x, y, z), both
    relative to the zone centre (z world). A drone that is out (alive False) is absent from every other drone's slots."""
    oa = others_alive if others_alive is not None else [True] * len(others)
    wa = own_alive if own_alive is not None else [True] * len(own)
    mate0, other0 = (0, PG) if team == "guard" else (PG, 0)
    rows = []
    for i, p in enumerate(own):
        o = drone(team, p, wa[i])
        if wa[i]:
            for j, q in enumerate(own):
                if j != i and wa[j]:
                    put(o, mate0 + j, [q[c] - p[c] for c in range(3)])
            for j, q in enumerate(others):
                if oa[j]:
                    put(o, other0 + j, [q[c] - p[c] for c in range(3)])
        rows.append(o)
    return torch.stack(rows)[None]


def random_obs(team, n=256, k=None, seed=0, level=False):
    """Fixed-seed observations [n, k, OBS_DIM] with every slot filled at random (present about 70 %, out drones about
    10 %); ``level``: every relative height 0 and own heights inside the band inset."""
    k = k or (PG if team == "guard" else PS)
    g = torch.Generator().manual_seed(seed)
    u = lambda *s: torch.rand(*s, generator=g)                                   # noqa: E731
    o = torch.zeros(n, k, OBS_DIM)
    o[..., 0:2] = (u(n, k, 2) * 2 - 1) * 3.0
    o[..., 2] = (Z_LO + 0.05) + u(n, k) * (Z_HI - Z_LO - 0.1) if level else LO + u(n, k) * (HI - LO)
    o[..., 3:6] = (u(n, k, 3) * 2 - 1) * 0.5
    o[..., V.zone_radius], o[..., V.arena_half], o[..., V.time_left] = 1.6, 3.25, 30.0
    o[..., V.team] = -1.0 if team == "guard" else 1.0
    s = o[..., V.SLOTS_FROM:V.SLOTS_FROM + SLOT * (PG + PS)].view(n, k, PG + PS, SLOT)
    s[..., 0:2] = (u(n, k, PG + PS, 2) * 2 - 1) * 4.0
    s[..., 2] = 0.0 if level else (u(n, k, PG + PS) * 2 - 1) * 1.0
    s[..., 3:6] = (u(n, k, PG + PS, 3) * 2 - 1) * 0.6
    s[..., 6] = (u(n, k, PG + PS) < 0.7).float()
    s[..., :6] *= s[..., 6:7]
    alive = u(n, k) > 0.1
    o[..., V.alive] = alive.float()
    keep = torch.zeros(OBS_DIM, dtype=torch.bool)
    keep[V.team] = True
    return torch.where(alive[..., None] | keep, o, torch.zeros_like(o))


# ------------------------------------------------------------------------------------------------ the parents before L2.8b
# Verbatim copies of the parents' pick code as it stood before the L2.8b refactor (development 87defebb,
# scripted.py:88-101 and :128-145), so the refactor can be checked against it on the same machine, bit for bit.
class _OldMarked:
    def _marked(self, obs):
        pg = self.cfg.pad_guards
        rp, rv, pres = _slots(obs, pg, self.cfg.pad_strikes)
        own_p, own_v = obs[..., V.own_pos][..., :2], obs[..., V.own_vel][..., :2]
        g = obs.shape[1]
        n_live = pres.sum(-1)
        rank = torch.arange(g, device=obs.device)[None, :] % n_live.clamp(min=1)
        pick = pres & ((pres.cumsum(-1) - 1) == rank[..., None])
        w = pick.to(obs.dtype)[..., None]
        strike_p = own_p + (rp * w).sum(-2)
        strike_v = own_v + (rv * w).sum(-2)
        return strike_p, strike_v, n_live > 0, own_p


class _OldMirror(_OldMarked, scripted.GuardMirror):
    pass


class _OldMarkEdge(_OldMarked, scripted.GuardMarkEdge):
    pass


class _OldField(scripted.GuardField):
    def act(self, obs):
        pg = self.cfg.pad_guards
        own_p = obs[..., V.own_pos][..., :2]
        r = obs[..., V.zone_radius, None]
        rp, _, pres = _slots(obs, pg, self.cfg.pad_strikes)
        dist = rp.norm(dim=-1).masked_fill(~pres, float("inf"))
        near = dist.argmin(-1)
        found = pres.any(-1)
        rel = torch.gather(rp, 2, near[..., None, None].expand(-1, -1, 1, 2))[:, :, 0]
        edge = _unit(own_p + rel) * r
        pull = steer(edge - own_p) * found[..., None]
        tp, _, tpres = _slots(obs, 0, pg)
        d = tp.norm(dim=-1).clamp(min=1e-6)
        mag = (1.0 / d ** 2 - 1.0 / FIELD_RANGE_M ** 2) * (tpres & (d < FIELD_RANGE_M))
        push = -(tp / d[..., None] * mag[..., None]).sum(-2)
        a = pull + push
        a = a / a.norm(dim=-1, keepdim=True).clamp(min=1.0)
        return _pack(a, obs)


OLD = {"guard_mirror": _OldMirror, "guard_mark_edge": _OldMarkEdge, "guard_field": _OldField}


# ------------------------------------------------------------------------------------------------ 1. registry
@pytest.mark.parametrize("name", sorted(PARENT))
def test_1_registered_and_refuse_the_wrong_team(name):
    assert name in REGISTRY
    assert mk(name).team == TEAM[name]
    wrong = "strike" if TEAM[name] == "guard" else "guard"
    with pytest.raises(ValueError, match="plays the"):
        make_strategy(name, wrong, CFG, 1, "cpu", 0)


# ------------------------------------------------------------------------------------------------ 2. level = parent
@pytest.mark.parametrize("parent", sorted(OLD))
@pytest.mark.parametrize("level", [False, True])
def test_2_parents_unchanged_by_the_refactor(parent, level):
    """The parents' actions equal the pre-refactor code bit for bit on fixed-seed observations (any heights)."""
    for cfg in (CFG, FLAT):
        obs = random_obs("guard", seed=11, level=level)
        assert torch.equal(mk(parent, cfg).act(obs), OLD[parent]("guard", cfg, 1, "cpu", 0).act(obs))


@pytest.mark.parametrize("name", sorted(GUARD_Z))
def test_2_level_drones_act_as_the_parent_bit_for_bit(name):
    """Every relative height 0, own heights inside the band inset: each _z script's action is its parent's exactly (the
    late Strike scripts are not _z scripts: they leave the level by design, test 8)."""
    team = TEAM[name]
    for seed in (1, 2, 3):
        obs = random_obs(team, seed=seed, level=True)
        assert torch.equal(mk(name).act(obs), mk(PARENT[name]).act(obs))
    own = [(-1.2, 0.4, 1.2), (0.3, -1.5, 1.2), (1.4, 1.0, 1.2)]
    others = [(-2.7, 0.2, 1.2), (2.0, -1.9, 1.2), (0.5, 2.6, 1.2)]
    obs = team_obs(team, own if team == "guard" else others, others if team == "guard" else own)
    assert torch.equal(mk(name).act(obs), mk(PARENT[name]).act(obs))


GAME_STEPS = 200        # 10 s of game time: the teams meet and most reaches of the level scripts have happened (end steps
                        # about 60 in the probe); 400 steps cost about 8 CPU-minutes for the six pairs, 200 about half


@pytest.mark.parametrize("strike", ["strike_straight", "strike_flank"])
@pytest.mark.parametrize("guard", sorted(GUARD_Z))
def test_2_level_game_plays_as_the_parent_game_for_game(guard, strike):
    """A short CPU game on the noiseless blocking file, 64 games of 3v2, level Strike scripts, the first GAME_STEPS steps:
    the _z Guard plays every game as its parent (outcome, end step, closest 3-D approach and final positions equal game
    for game; a game still running at the cut has outcome 0 in both)."""
    res, pos = {}, {}
    for name in (guard, GUARD_Z[guard]):
        game = SvgGame(CFG, 64, 3, 2, device="cpu", seed=2808)
        res[name] = play_match(game, make_strategy(name, "guard", CFG, 64, "cpu", 1),
                               make_strategy(strike, "strike", CFG, 64, "cpu", 2), max_steps=GAME_STEPS)
        pos[name] = game.pos_m.clone()
    a, b = res[guard], res[GUARD_Z[guard]]
    assert float(a.closest_cross_3d_m.min()) < CLEAR_M           # the teams met inside the window (the filter acted)
    assert torch.equal(a.outcome, b.outcome) and torch.equal(a.end_step, b.end_step)
    assert torch.equal(a.closest_cross_3d_m, b.closest_cross_3d_m) and a.steps_played == b.steps_played
    assert torch.equal(pos[guard], pos[GUARD_Z[guard]])


# ------------------------------------------------------------------------------------------------ 3. height step
@pytest.mark.parametrize("name", sorted(GUARD_Z))
@pytest.mark.parametrize("dz,vz", [(0.3, 1.0), (0.1, 0.4), (-0.1, -0.4), (-0.3, -1.0)])
def test_3_height_step(name, dz, vz):
    """One Guard drone, one Strike drone dz above (below): vz = clamp(dz / 0.25 m), the parent's xy scaled by
    sqrt(1 - vz^2) (zero at full vertical command), yaw rate 0."""
    obs = team_obs("guard", [(-1.4, 0.3, 1.2)], [(-2.7, 0.9, 1.2 + dz)])
    a = mk(name).act(obs)[0, 0]
    parent = mk(GUARD_Z[name]).act(obs)[0, 0]
    assert parent[:2].norm() > 0.1                                # the parent does move here
    assert float(a[2]) == pytest.approx(vz, abs=1e-5)
    assert torch.allclose(a[:2], parent[:2] * math.sqrt(max(0.0, 1.0 - vz ** 2)), atol=1e-5)
    assert float(a[3]) == 0.0
    if abs(vz) == 1.0:
        assert float(a[:2].abs().max()) == 0.0


# ------------------------------------------------------------------------------------------------ 4. the pick
GUARDS3 = [(-1.3, 0.2, 1.2), (0.6, -1.4, 1.2), (1.0, 1.3, 1.2)]
STRIKES3 = [(-2.6, 0.3, 1.25), (0.9, -2.7, 1.1), (1.8, 2.2, 1.4)]          # rel heights +0.05, -0.1, +0.2


def _vz(z_target, z_own=1.2):
    return max(-1.0, min(1.0, (z_target - z_own) / STEER_RAMP_M))


@pytest.mark.parametrize("name", ["guard_mirror_z", "guard_mark_edge_z"])
def test_4_marked_pick_follows_the_parent(name):
    """Guard i marks live Strike drone (i mod S_live) in slot order (the parent's _marked); an out Strike drone is never
    picked: with Strike 1 out, Guards 0, 1, 2 follow Strike drones 0, 2, 0."""
    a = mk(name).act(team_obs("guard", GUARDS3, STRIKES3))[0]
    assert [float(x) for x in a[:, 2]] == pytest.approx([_vz(s[2]) for s in STRIKES3], abs=1e-5)
    obs = team_obs("guard", GUARDS3, STRIKES3, others_alive=[True, False, True])
    a = mk(name).act(obs)[0]
    assert [float(x) for x in a[:, 2]] == pytest.approx([_vz(STRIKES3[i][2]) for i in (0, 2, 0)], abs=1e-5)
    _, _, _, _, pick = mk(GUARD_Z[name])._marked(obs, with_pick=True)         # the parent's own pick, one-hot
    assert pick[0].nonzero()[:, 1].tolist() == [0, 2, 0]


def test_4_field_pick_is_the_nearest_in_plan_view():
    """guard_field_z follows the Strike drone nearest in plan view (the parent's argmin), whatever the heights; an out
    Strike drone is never picked (the next nearest then is)."""
    guards = [(-1.3, 0.0, 1.2)]
    strikes = [(-2.0, 0.0, 1.0), (-2.4, 0.5, 1.4), (2.5, 0.0, 1.3)]          # nearest 0, then 1
    a = mk("guard_field_z").act(team_obs("guard", guards, strikes))[0, 0]
    assert float(a[2]) == pytest.approx(_vz(1.0), abs=1e-5)
    a = mk("guard_field_z").act(team_obs("guard", guards, strikes, others_alive=[False, True, True]))[0, 0]
    assert float(a[2]) == pytest.approx(_vz(1.4), abs=1e-5)
    _, near, found = mk("guard_field").act(team_obs("guard", guards, strikes), with_pick=True)
    assert near.tolist() == [[0]] and found.tolist() == [[True]]


# ------------------------------------------------------------------------------------------------ 5. clamp
@pytest.mark.parametrize("name", sorted(GUARD_Z))
@pytest.mark.parametrize("own_z,strike_z,target", [(1.65, 1.79, Z_HI), (0.65, 0.51, Z_LO), (1.78, 1.79, Z_HI),
                                                   (0.52, 0.51, Z_LO)])
def test_5_target_clamped_to_the_band_inset(name, own_z, strike_z, target):
    obs = team_obs("guard", [(-1.4, 0.3, own_z)], [(-2.7, 0.9, strike_z)])
    a = mk(name).act(obs)[0, 0]
    assert float(a[2]) == pytest.approx(_vz(target, own_z), abs=1e-5)


# ------------------------------------------------------------------------------------------------ 6. Starling layer off
@pytest.mark.parametrize("name", sorted(PARENT))
def test_6_starling_layer_off_is_the_parent_exactly(name):
    team = TEAM[name]
    for seed in (4, 5):
        obs = random_obs(team, seed=seed)                                # heights all over the band
        assert torch.equal(mk(name, FLAT).act(obs), mk(PARENT[name], FLAT).act(obs))


# ------------------------------------------------------------------------------------------------ 7. out drones
@pytest.mark.parametrize("name", sorted(PARENT))
def test_7_out_drones_get_zero_actions(name):
    team = TEAM[name]
    obs = random_obs(team, seed=6)
    out = obs[..., V.alive] < 0.5
    assert out.any() and (~out).any()
    for cfg in (CFG, FLAT):
        a = mk(name, cfg).act(obs)
        assert float(a[out].abs().max()) == 0.0
        assert torch.isfinite(a).all() and float(a[~out].abs().max()) > 0.0


# ------------------------------------------------------------------------------------------------ 8. late Strike scripts
LATE_EDGE = {"strike_late_low": (Z_LO, -1.0), "strike_late_high": (Z_HI, 1.0)}


def _strike_obs(own_xyz, guards=(), guards_alive=None):
    return team_obs("strike", [own_xyz], guards, others_alive=guards_alive)


@pytest.mark.parametrize("name", sorted(STRIKE_LATE))
def test_8_late_scripts_hold_height_far_out(name):
    """No Guard drone within the clearance and the zone far: vz 0 and the action is strike_straight's exactly."""
    far = (-2.75, 0.0, 1.2)
    radius = 1.6
    assert math.hypot(*far[:2]) >= radius + scripted.LATE_SWITCH_M
    guards = [(2.5, 2.5, 1.2), (-2.75 + CLEAR_M + 0.05, 0.0, 1.2)]           # one far, one just outside the clearance
    obs = _strike_obs(far, guards)
    a = mk(name).act(obs)
    assert torch.equal(a, mk("strike_straight").act(obs))
    assert float(a[0, 0, 2]) == 0.0


@pytest.mark.parametrize("name", sorted(STRIKE_LATE))
@pytest.mark.parametrize("why", ["guard", "zone"])
def test_8_late_scripts_switch_on_a_guard_or_the_zone(name, why):
    """A live Guard drone inside keepout + 0.3 m in plan view (any height), or the zone nearer than its radius +
    LATE_SWITCH_M: vz towards the band edge, vertical first (here full vertical, no horizontal part)."""
    edge, sign = LATE_EDGE[name]
    if why == "guard":
        own = (-2.75, 0.0, 1.2)
        obs = _strike_obs(own, [(-2.75 + CLEAR_M - 0.05, 0.0, 1.6)])
    else:
        own = (-(1.6 + scripted.LATE_SWITCH_M - 0.05), 0.0, 1.2)
        obs = _strike_obs(own, [(2.5, 2.5, 1.2)])
    a = mk(name).act(obs)[0, 0]
    assert float(a[2]) == pytest.approx(sign, abs=1e-6) and float(a[:2].abs().max()) == 0.0
    # part way: 0.1 m from the edge height, vz = sign * 0.4, horizontal part strike_straight's * sqrt(0.84)
    obs = obs.clone()
    obs[0, 0, 2] = edge - sign * 0.1
    a = mk(name).act(obs)[0, 0]
    straight = mk("strike_straight").act(obs)[0, 0]
    assert float(a[2]) == pytest.approx(sign * 0.4, abs=1e-5)
    assert torch.allclose(a[:2], straight[:2] * math.sqrt(0.84), atol=1e-5)
    # at the edge height: vz 0, flies straight in
    obs[0, 0, 2] = edge
    a = mk(name).act(obs)[0, 0]
    assert abs(float(a[2])) < 1e-6 and torch.allclose(a[:2], mk("strike_straight").act(obs)[0, 0, :2], atol=1e-6)


@pytest.mark.parametrize("name", sorted(STRIKE_LATE))
def test_8_late_scripts_ignore_an_out_guard(name):
    """A Guard drone that is out (absent from the slots) never switches them; stateless: the same observation after a
    switch gives the held height again (no latch)."""
    s = mk(name)
    near_guard = [(-2.75 + 0.5, 0.0, 1.2)]
    a = s.act(_strike_obs((-2.75, 0.0, 1.2), near_guard, guards_alive=[False]))[0, 0]
    assert float(a[2]) == 0.0
    assert float(s.act(_strike_obs((-2.75, 0.0, 1.2), near_guard))[0, 0, 2]) != 0.0
    a2 = s.act(_strike_obs((-2.75, 0.0, 1.2), near_guard, guards_alive=[False]))[0, 0]
    assert torch.equal(a, a2)


# ------------------------------------------------------------------------------------------------ 9. noise reaches z
def noise_cfg():
    """The blocking file + the l26 [estimate_error] block with commander_reads "estimate" (the main noise game of R70
    point 1, built here so this test needs no new config file)."""
    table = tomllib.loads(NOISE_SOURCE.read_text())["estimate_error"]
    assert table["enabled"] is True
    return CFG.replace(estimate_error=EstimateErrorCfg(**{**table, "commander_reads": "estimate"}))


def _still_true_z(cfg, steps=400):
    game = SvgGame(cfg, 32, 3, 3, device="cpu", seed=2809)
    still = {"guard": torch.zeros(32, 3, 4), "strike": torch.zeros(32, 3, 4)}
    zs = []
    for _ in range(steps):
        out = game.step(still)
        assert not out.done.any()
        zs.append(game.pos_m[..., 2].clone())                       # the TRUE height (the game's state)
    return torch.stack(zs)                                          # [T, N, M]


def test_9_noise_reaches_the_true_height():
    """Positive control: 32 games of still drones on the noise game, 20 s: each drone's TRUE height wanders with a
    standard deviation between 0.3 and 3 cm (catches the noise off and wrong units); the noiseless file: no wander."""
    z = _still_true_z(noise_cfg())
    sd = z.std(0)                                                   # [N, M] per drone, m
    assert float(sd.min()) >= 0.003 and float(sd.max()) <= 0.03, (float(sd.min()), float(sd.max()))
    assert float(_still_true_z(CFG, steps=40).std(0).max()) == 0.0
