"""STE task L2.8b (owner ruling R70 point 2): the height scripts. Spec: ste_learning/drafts/HG_TASK_PLAN.md, section
"L2.8b Height scripts".

Three Guard scripts fly the parent's horizontal path and climb or descend to the height of the Strike drone they steer
towards (``guard_mirror_z``, ``guard_mark_edge_z``: the parent's marked drone; ``guard_field_z``: the nearest Strike drone
in plan view). Two Strike scripts fly ``strike_straight`` level and go to a band edge only when a live Guard drone is close
or the zone is near (``strike_late_low``, ``strike_late_high``). Tests 1-9 of the plan, in its order. CPU, the blocking
game file (``configs/ste_l2/ratio_1p15_tag_off.toml``, noiseless); test 9 adds the noise block in code.

The scripts live in ``opponents/height_scripts.py``, not appended to ``scripted.py`` as the plan said: the LS1 files and
gate files pin ``scripted.py``'s sha256 (``configs/ste_ls1/*.toml`` ``scripted_sha256``), so the parents stay untouched and
the "parents unchanged" part of test 2 becomes "scripted.py is byte for byte the pinned file".
"""
import subprocess
import sys
import math
import tomllib
from pathlib import Path

import pytest
import torch

from svg_training.core.game import SvgGame
from svg_training.core.game_config import EstimateErrorCfg, load_game_cfg
from svg_training.core.observations import OBS_DIM, SLOT, ObsView
from svg_training.core.play import play_match
from svg_training.opponents import height_scripts, scripted
from svg_training.opponents.scripted import REGISTRY, STEER_RAMP_M, _slots, make_strategy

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


# ------------------------------------------------------------------------------------------------ 1. registry
@pytest.mark.parametrize("name", sorted(PARENT))
def test_1_registered_and_refuse_the_wrong_team(name):
    assert name in REGISTRY
    assert mk(name).team == TEAM[name]
    wrong = "strike" if TEAM[name] == "guard" else "guard"
    with pytest.raises(ValueError, match="plays the"):
        make_strategy(name, wrong, CFG, 1, "cpu", 0)


def test_1_registered_by_importing_scripted_alone():
    """Any import of the scripted module runs the package's __init__, which registers the height scripts."""
    code = ("from svg_training.opponents.scripted import REGISTRY, make_strategy; "
            "assert all(n in REGISTRY for n in %r)" % sorted(PARENT))
    subprocess.run([sys.executable, "-c", code], check=True, cwd=ROOT,
                   env={"PYTHONPATH": str(ROOT / "source"), "CUDA_VISIBLE_DEVICES": "", "PATH": "/usr/bin:/bin"})


# ------------------------------------------------------------------------------------------------ 2. level = parent
def test_2_parents_unchanged_scripted_is_the_pinned_file():
    """The parents are untouched: scripted.py is byte for byte the file the LS1 gate files pin."""
    import hashlib
    pin = tomllib.loads((ROOT / "configs/ste_ls1/distil_gates.toml").read_text())
    want = [v for k, v in _flat(pin) if k == "scripted_sha256"]
    assert want and hashlib.sha256((ROOT / "source/svg_training/opponents/scripted.py").read_bytes()).hexdigest() == want[0]


def _flat(d, out=None):
    out = [] if out is None else out
    for k, v in d.items():
        _flat(v, out) if isinstance(v, dict) else out.append((k, v))
    return out


@pytest.mark.parametrize("level", [False, True])
def test_2_the_picks_are_the_parents_own(level):
    """_marked_pick reproduces the parent's _marked (marked position and found) bit for bit; _nearest_pick picks the
    present Strike slot of least plan-view distance (the parent's argmin), on fixed-seed observations."""
    g = mk("guard_mirror")
    for seed in (11, 12):
        obs = random_obs("guard", seed=seed, level=level)
        sp, _, found, own_p = g._marked(obs)
        pick, f2 = height_scripts._marked_pick(obs, CFG)
        rp, _, pres = _slots(obs, PG, PS)
        assert torch.equal(found, f2) and (pick.sum(-1) == found.long()).all()
        assert torch.equal(own_p + (rp * pick.to(obs.dtype)[..., None]).sum(-2), sp)
        near, f3 = height_scripts._nearest_pick(obs, CFG)
        dist = rp.norm(dim=-1).masked_fill(~pres, float("inf"))
        assert torch.equal(f3, pres.any(-1)) and (near.sum(-1) == f3.long()).all()
        picked = (dist * near).nan_to_num(0.0).sum(-1)
        assert torch.equal(picked[f3], dist.amin(-1)[f3])
        parent_near = torch.nn.functional.one_hot(dist.argmin(-1), PS).bool() & pres   # GuardField.act's own argmin
        assert torch.equal(near, parent_near)


def test_2_nearest_pick_exact_tie_takes_the_parents_slot():
    """Two Strike drones at exactly the same plan-view distance (mirror images about the Guard's line), different
    heights: the pick is the slot the parent's argmin takes (the first), and guard_field_z flies to that one's height."""
    guards = [(-1.3, 0.0, 1.2)]
    strikes = [(-2.0, 0.5, 1.0), (-2.0, -0.5, 1.4), (2.5, 0.0, 1.3)]
    obs = team_obs("guard", guards, strikes)
    rp, _, pres = _slots(obs, PG, PS)
    dist = rp.norm(dim=-1).masked_fill(~pres, float("inf"))
    assert float(dist[0, 0, 0]) == float(dist[0, 0, 1])                  # an exact tie
    near, _ = height_scripts._nearest_pick(obs, CFG)
    assert torch.equal(near, torch.nn.functional.one_hot(dist.argmin(-1), PS).bool() & pres)
    assert near[0, 0].nonzero()[:, 0].tolist() == [0]
    assert float(mk("guard_field_z").act(obs)[0, 0, 2]) == pytest.approx(_vz(1.0), abs=1e-5)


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
    pick, _ = height_scripts._marked_pick(obs, CFG)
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
    near, found = height_scripts._nearest_pick(team_obs("guard", guards, strikes), CFG)
    assert near[0, 0].nonzero()[:, 0].tolist() == [0] and found.tolist() == [[True]]


# ------------------------------------------------------------------------------------------------ 5. clamp
@pytest.mark.parametrize("name", sorted(GUARD_Z))
@pytest.mark.parametrize("own_z,strike_z,target", [(1.65, 1.79, Z_HI), (0.65, 0.51, Z_LO), (1.78, 1.79, Z_HI),
                                                   (0.52, 0.51, Z_LO)])
def test_5_target_clamped_to_the_band_inset(name, own_z, strike_z, target):
    obs = team_obs("guard", [(-1.4, 0.3, own_z)], [(-2.7, 0.9, strike_z)])
    a = mk(name).act(obs)[0, 0]
    assert float(a[2]) == pytest.approx(_vz(target, own_z), abs=1e-5)


@pytest.mark.parametrize("name", sorted(GUARD_Z))
def test_5_no_live_strike_gives_no_vertical_command_even_outside_the_inset(name):
    """Every Strike drone out, Guards at 0.52 m and 1.78 m (outside the clamp inset 0.6-1.7 m): vz 0, not a pull back
    into the inset (the clamp acts on a picked Strike drone's height only)."""
    obs = team_obs("guard", [(-1.4, 0.3, 0.52), (0.6, -1.4, 1.78)], STRIKES3, others_alive=[False, False, False])
    a = mk(name).act(obs)
    assert float(a[0, :, 2].abs().max()) == 0.0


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
    assert math.hypot(*far[:2]) >= radius + height_scripts.LATE_SWITCH_M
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
        assert height_scripts.LATE_SWITCH_M == 0.9                       # PROPOSED, R70 plan v2: a change shows here
        own = (-(1.6 + height_scripts.LATE_SWITCH_M - 0.05), 0.0, 1.2)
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
