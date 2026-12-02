"""STE task L2.11 (owner ruling R75): the strike dwell, ``partner_rules.win_steps_in_zone`` = K ticks.

Each Strike drone keeps a count of consecutive ticks inside the zone (horizontal distance to the zone centre <= the zone
radius, the game's own zone test): inside and in the game, the count goes up by one; outside, or out of the game, it is
0. The Strike team wins on the tick any live Strike drone's count reaches K. Outcome order unchanged: the reach first,
then the time-out, then no Strike drone left. K = 1 is today's game bit for bit (``tests/test_ste_l211_dwell_n1_golden.py``
against the commit before L2.11, every motion path). The count is ``SvgGame.zone_ticks`` [N, M] long (Guard columns 0),
zeroed when a game starts (``_new_games``: the first games, ``reset``, auto-resets, ``TrainGame.restart``); with K > 1
``info["zone_ticks"]`` holds it at the end of each step, before any reset. The policy does not see it (interface v0.1).

Hand-computed cases on the pure partner rules (``configs/s2_game.toml``: Strike speed 0.5 m/s, so 0.025 m per tick of
0.05 s): zone at the origin, radius 0.5 m; a Strike drone starting at x = 1.0125 m and flying -x at full speed is at
x = 1.0125 - 0.025 k after k ticks, first inside at k = 21 (0.4875 m; 0.5125 m at k = 20), so with K it wins at tick
21 + K - 1. Tier 1 (fitted) and tier 2 (physics, the PyTorch reference world): the same line decides the outcome, checked
against K = 1 on the same play. CPU only; observed in the training simulator, not a flight result.
"""
import pathlib
import sys

import pytest
import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
from svg_training.core.game import GUARD_WIN, RUNNING, STRIKE_WIN, Scenario, SvgGame  # noqa: E402
from svg_training.core.game_config import load_game_cfg  # noqa: E402
from svg_training.core.physics_layer import load_game_physics_params  # noqa: E402
from svg_training.models.rigid_body import TorchRigidBodyWorld  # noqa: E402
from svg_training.ste import sweep  # noqa: E402
from svg_training.ste.exploit_train import TrainGame  # noqa: E402

CFG = load_game_cfg(use_local=False)[0]
ZONE = ((0.0, 0.0), 0.5)
SIDE_M = 8.0
GUARD_PARK = (-3.4, -3.4)          # far from the zone and every Strike path: no push-apart, no interaction
FIRST_INSIDE = 21                  # first tick inside for a start at x = 1.0125 m flying -x at 0.025 m per tick
WEST = (-1.0, 0.0)
EAST = (1.0, 0.0)
STILL = (0.0, 0.0)


def cfg_n(n_ticks, **extra):
    return CFG.replace(**{"rules.win_steps_in_zone": n_ticks, **extra})


def make(cfg, strikes_xy, games=1, cls=SvgGame, world=None):
    sc = Scenario("dwell", SIDE_M, ZONE[0], ZONE[1], (GUARD_PARK, *strikes_xy))
    return cls(cfg, games, 1, len(strikes_xy), device="cpu", scenario=sc, seed=0, world=world)


def act(strike_cmds, games=1):
    """strike_cmds: per Strike drone (vx, vy) in [-1, 1], the same in every game; or a [games, S, 2] tensor."""
    s = torch.as_tensor(strike_cmds, dtype=torch.float32)
    if s.dim() == 2:
        s = s[None].expand(games, -1, -1)
    strike = torch.zeros(s.shape[0], s.shape[1], 4)
    strike[..., :2] = s
    return {"guard": torch.zeros(s.shape[0], 1, 4), "strike": strike}


def play(game, cmds_of_tick, ticks):
    """Step ``ticks`` times with cmds_of_tick(k) (k = 1, 2, ...). Returns the list of StepOut."""
    return [game.step(cmds_of_tick(k)) for k in range(1, ticks + 1)]


# ------------------------------------------------------------------------------------------------ the setting
@pytest.mark.parametrize("bad", [0, -1, -7, True, False, 2.0, "3", None])
def test_win_steps_below_one_or_not_whole_is_refused(bad):
    """N <= 0 is refused, and so is anything but a whole number (a TOML true or 2.0). The message names the key, never
    the value (partner_rules may come from the partner's local file)."""
    with pytest.raises(ValueError, match="win_steps_in_zone") as err:
        make(cfg_n(bad), [(1.0125, 0.0)])
    assert repr(bad) not in str(err.value).replace("win_steps_in_zone", "")


@pytest.mark.parametrize("n_ticks", [1, 2, 40])
def test_whole_numbers_from_one_are_built(n_ticks):
    game = make(cfg_n(n_ticks), [(1.0125, 0.0)])
    assert game.zone_ticks.shape == (1, 2) and game.zone_ticks.dtype == torch.long
    assert not game.zone_ticks.any()


def test_committed_game_files_keep_one_tick_but_the_l211_files():
    """Every committed game file still says 1, but the L2.11 sweep's own six files (tests/test_ste_l211.py checks those
    against their parents)."""
    for path in sorted((ROOT / "configs").rglob("*.toml")):
        if "_dwell" in path.name:
            continue
        for line in path.read_text().splitlines():
            if line.strip().startswith("win_steps_in_zone"):
                assert line.split("=")[1].split("#")[0].strip() == "1", path


# ------------------------------------------------------------------------------------------------ hand-computed
@pytest.mark.parametrize("n_ticks", [1, 2, 10, 20])
def test_straight_flight_wins_n_minus_1_ticks_after_its_first_tick_inside(n_ticks):
    game = make(cfg_n(n_ticks), [(1.0125, 0.0)])
    win_tick = FIRST_INSIDE + n_ticks - 1
    outs = play(game, lambda k: act([WEST]), win_tick)
    assert [int(o.outcome[0]) for o in outs] == [RUNNING] * (win_tick - 1) + [STRIKE_WIN]
    assert int(outs[-1].end_step[0]) == win_tick
    if n_ticks == 1:
        assert all("zone_ticks" not in o.info for o in outs)         # N = 1: today's info keys
        return
    counts = [int(o.info["zone_ticks"][0, 1]) for o in outs]
    assert counts == [0] * (FIRST_INSIDE - 1) + list(range(1, n_ticks + 1))
    assert all(int(o.info["zone_ticks"][0, 0]) == 0 for o in outs)   # a Guard drone never counts
    assert not game.zone_ticks.any()                                 # the game that ended was replaced: count 0


def test_enter_leave_reenter_resets_the_count():
    """N = 5 from x = 0.5125 m: in 2 ticks (0.4875, 0.4625), out 2 (0.4875 still inside, 0.5125 outside), then in:
    counts 1 2 3 0 1 2 3 4 5, the win at tick 9 (a count that did not reset would have won at tick 6)."""
    game = make(cfg_n(5), [(0.5125, 0.0)])
    plan = {1: WEST, 2: WEST, 3: EAST, 4: EAST}
    outs = play(game, lambda k: act([plan.get(k, WEST)]), 9)
    assert [int(o.info["zone_ticks"][0, 1]) for o in outs] == [1, 2, 3, 0, 1, 2, 3, 4, 5]
    assert [int(o.outcome[0]) for o in outs] == [RUNNING] * 8 + [STRIKE_WIN]


def test_a_drone_that_leaves_the_game_inside_drops_to_zero():
    """N = 10; Strike drone A flies in (inside from tick 21) and is dropped out at tick 25 (count 4 at tick 24); Strike
    drone B holds outside, so the game goes on. A's count is 0 from tick 25 and no reach is scored at tick 30."""
    game = make(cfg_n(10), [(1.0125, 0.0), (0.0, 2.0)])
    game.schedule_dropout(torch.tensor([1]), torch.tensor([25]))       # drone 1 = the first Strike drone (A)
    outs = play(game, lambda k: act([WEST, STILL]), 40)
    a = [int(o.info["zone_ticks"][0, 1]) for o in outs]
    assert a[:24] == [0] * 20 + [1, 2, 3, 4]
    assert a[24:] == [0] * 16
    assert not bool(outs[24].info["final_alive"][0, 1])
    assert all(int(o.outcome[0]) == RUNNING for o in outs)


def test_a_drone_tagged_inside_drops_to_zero():
    """K = 40, the study tag on (1-for-1, 1.6 m, pure partner rules): a Guard drone at (-1.5, 0) is 1.6 m from Strike drone
    A (flying -x from 1.0125 m, inside from tick 21) once A is at x <= 0.1 m, tick 37 (count 16 at tick 36); both leave on
    that tick, A's count drops to 0 and no reach is scored. Strike drone B holds at (0, 2.0 m), 2.5 m from the Guard drone,
    so the game goes on."""
    cfg = cfg_n(40, **{"tag.mode": "nearest_pair_1for1"})
    assert cfg.tag.radius_m == 1.6 and cfg.tag.guard_survives_tag_prob == 0.0
    sc = Scenario("tag", SIDE_M, ZONE[0], ZONE[1], ((-1.5, 0.0), (1.0125, 0.0), (0.0, 2.0)))
    game = SvgGame(cfg, 1, 1, 2, device="cpu", scenario=sc, seed=0)
    outs = play(game, lambda k: act([WEST, STILL]), 45)
    a = [int(o.info["zone_ticks"][0, 1]) for o in outs]
    assert a[:36] == [0] * 20 + list(range(1, 17))
    assert bool(outs[36].info["tagged"][0, 1]) and bool(outs[36].info["tagged"][0, 0])
    assert a[36:] == [0] * 9 and all(int(o.outcome[0]) == RUNNING for o in outs)


def test_two_strike_drones_count_independently():
    """N = 10; A from x = 1.0125 m flying -x (inside from tick 21), B from y = 1.0625 m flying -y (inside from tick 23:
    1.0625 - 0.025 k <= 0.5 for k >= 22.5). A reaches 10 at tick 30 and wins; B is at 8 then."""
    game = make(cfg_n(10), [(1.0125, 0.0), (0.0, 1.0625)])
    outs = play(game, lambda k: act([WEST, (0.0, -1.0)]), 30)
    a = [int(o.info["zone_ticks"][0, 1]) for o in outs]
    b = [int(o.info["zone_ticks"][0, 2]) for o in outs]
    assert a == [0] * 20 + list(range(1, 11))
    assert b == [0] * 22 + list(range(1, 9))
    assert [int(o.outcome[0]) for o in outs] == [RUNNING] * 29 + [STRIKE_WIN]


def test_batched_games_keep_their_own_counts():
    """Three games in one batch, N = 10: game 0 flies in at once (wins at tick 30, then restarts with its count 0),
    game 1 holds still (never inside), game 2 waits 5 ticks then flies in (inside from tick 26, wins at tick 35)."""
    game = make(cfg_n(10), [(1.0125, 0.0)], games=3)

    def cmds(k):
        c = torch.zeros(3, 1, 2)
        c[0, 0] = torch.tensor(WEST)
        if k > 5:
            c[2, 0] = torch.tensor(WEST)
        return act(c)
    outs = play(game, cmds, 35)
    counts = torch.stack([o.info["zone_ticks"][:, 1] for o in outs])            # [T, 3], end of each step
    assert counts[:, 0].tolist() == [0] * 20 + list(range(1, 11)) + [0] * 5    # game 0's new game: back outside
    assert counts[:, 1].tolist() == [0] * 35
    assert counts[:, 2].tolist() == [0] * 25 + list(range(1, 11))
    ends = torch.stack([o.end_step for o in outs])
    assert ends[29].tolist() == [30, 0, 0] and ends[34].tolist() == [0, 0, 35]
    assert int(outs[29].outcome[0]) == STRIKE_WIN and int(outs[34].outcome[2]) == STRIKE_WIN
    assert game.zone_ticks[:, 1].tolist() == [0, 0, 0]                          # game 2 restarted after its win


# ------------------------------------------------------------------------------------------------ resets
def test_restart_mid_dwell_zeroes_only_the_restarted_games():
    game = make(cfg_n(10), [(1.0125, 0.0)], games=2, cls=TrainGame)
    play(game, lambda k: act([WEST], games=2), 25)
    assert game.zone_ticks[:, 1].tolist() == [5, 5]
    game.restart(torch.tensor([True, False]))
    assert game.zone_ticks[:, 1].tolist() == [0, 5]
    out = game.step(act([WEST], games=2))
    assert out.info["zone_ticks"][:, 1].tolist() == [0, 6]                    # game 0 is back at its start


def test_reset_mid_dwell_zeroes_every_game():
    game = make(cfg_n(10), [(1.0125, 0.0)], games=2)
    play(game, lambda k: act([WEST], games=2), 25)
    game.reset()
    assert not game.zone_ticks.any()
    game.reset(seed=4)
    assert not game.zone_ticks.any()


# ------------------------------------------------------------------------------------------------ outcome order
@pytest.mark.parametrize("game_ticks, outcome", [(30, STRIKE_WIN), (29, GUARD_WIN)])
def test_reach_comes_before_the_time_out(game_ticks, outcome):
    """N = 10, inside from tick 21: the count reaches 10 at tick 30. A game of 30 ticks: the reach on the time-out tick
    is a Strike win (reach first). A game of 29 ticks: the drone is inside with 9 at the time-out, a Guard win (a case
    N = 1 cannot have)."""
    game = make(cfg_n(10, **{"rules.game_steps": game_ticks}), [(1.0125, 0.0)])
    outs = play(game, lambda k: act([WEST]), game_ticks)
    assert [int(o.outcome[0]) for o in outs] == [RUNNING] * (game_ticks - 1) + [outcome]
    assert int(outs[-1].info["zone_ticks"][0, 1]) == game_ticks - FIRST_INSIDE + 1


def test_the_last_strike_drone_leaving_inside_is_a_guard_win():
    """N = 10: the only Strike drone is dropped out inside the zone at tick 25 (count 4 before): no Strike drone left."""
    game = make(cfg_n(10), [(1.0125, 0.0)])
    game.schedule_dropout(torch.tensor([1]), torch.tensor([25]))
    outs = play(game, lambda k: act([WEST]), 25)
    assert int(outs[-1].outcome[0]) == GUARD_WIN
    assert int(outs[-1].info["zone_ticks"][0, 1]) == 0


# ------------------------------------------------------------------------------------------------ who reached
def _sweep_game(k_ticks):
    """The L2.9 blocking game's fixed arena (6.5 m, zone at the centre, radius 1.6 m) on the pure partner rules (the
    Starling layer and the position noise off), one game, 1 Guard drone parked in a corner and two Strike drones placed by
    hand: A at x = 1.6125 m (inside from tick 1 flying -x), B at y = 1.7375 m (inside from tick 6 flying -y:
    1.7375 - 0.025 k <= 1.6 for k >= 5.5)."""
    cfg = load_game_cfg(ROOT / "configs" / "ste_l2" / "blocking_1p15_noise_true.toml", use_local=False)[0]
    cfg = cfg.replace(**{"starling.enabled": False, "estimate_error.enabled": False, "rules.win_steps_in_zone": k_ticks})
    z = cfg.arena.start_height_m
    starts = torch.tensor([[[-2.9, -2.9, z], [1.6125, 0.0, z], [0.0, 1.7375, z]]])
    game = sweep.SweepGame(cfg, 1, 1, 1, 2, "cpu", 0, fixed_starts=(starts, torch.zeros(1, dtype=torch.bool)))
    game.reset()
    assert game.arenas.zone_centre_m.tolist() == [[0.0, 0.0]] and abs(float(game.arenas.zone_radius_m[0]) - 1.6) < 1e-6
    return game


@pytest.mark.parametrize("k_ticks, win_tick, reached", [(10, 10, [True, False]), (1, 1, [True, False]),
                                                        (3, 3, [True, False])])
def test_the_sweep_marks_only_the_drones_that_completed_the_reach(k_ticks, win_tick, reached):
    """K = 10: A reaches 10 at tick 10 and wins; B is inside then too, with 5: only A reached (the pass record before
    L2.11 marked every live Strike drone inside on the winning step: A and B). K = 1 and 3: B is still outside."""
    game = _sweep_game(k_ticks)
    for k in range(1, win_tick + 1):
        out = game.step(act([WEST, (0.0, -1.0)]))
    assert int(out.outcome[0]) == STRIKE_WIN and int(out.end_step[0]) == win_tick
    if k_ticks == 10:
        assert out.info["zone_ticks"][0, 1:].tolist() == [10, 5]                # both inside, only A at K
    assert game.reached[0].tolist() == reached


def test_a_time_out_with_a_drone_inside_short_of_k_marks_no_reach():
    """K = 10 in a game of 8 ticks: A is inside with 8 at the time-out, a Guard win, and no drone reached."""
    game = _sweep_game(10)
    game = sweep.SweepGame(game.cfg.replace(**{"rules.game_steps": 8}), 1, 1, 1, 2, "cpu", 0,
                           fixed_starts=(game._fixed_starts[0], game._fixed_starts[1]))
    game.reset()
    for _ in range(8):
        out = game.step(act([WEST, (0.0, -1.0)]))
    assert int(out.outcome[0]) == GUARD_WIN
    assert game.reached[0].tolist() == [False, False]


def test_pass_update_reads_scored_when_given_and_the_zone_test_without():
    """``scored`` overrides the position test (both drones inside, only one scored); without it, today's test."""
    pos = torch.tensor([[[3.0, 3.0, 1.2], [0.1, 0.0, 1.2], [0.0, 0.2, 1.2]]])
    alive, first, done = torch.ones(1, 3, dtype=torch.bool), torch.ones(1, dtype=torch.bool), torch.ones(1, dtype=torch.bool)
    centre, radius = torch.zeros(1, 2), torch.ones(1)
    state = sweep.pass_state(1, 2, "cpu")
    assert sweep.pass_update(state, pos, alive, 1, first, done, centre, radius)[3].tolist() == [[True, True]]
    scored = torch.tensor([[True, False]])
    assert sweep.pass_update(state, pos, alive, 1, first, done, centre, radius, scored)[3].tolist() == [[True, False]]


# ------------------------------------------------------------------------------------------------ observation
def test_the_policy_does_not_see_the_count():
    """Interface v0.1 unchanged: with N = 10 the observations equal N = 1's on the same play (until N = 1 ends at 21)."""
    one, ten = make(cfg_n(1), [(1.0125, 0.0)]), make(cfg_n(10), [(1.0125, 0.0)])
    for k in range(1, FIRST_INSIDE + 1):
        o1, o10 = one.step(act([WEST])), ten.step(act([WEST]))
        if k == FIRST_INSIDE:
            break
        assert o1.obs.keys() == o10.obs.keys()
        for name in o1.obs:
            assert torch.equal(o1.obs[name], o10.obs[name]), name
    assert int(o1.outcome[0]) == STRIKE_WIN and int(o10.outcome[0]) == RUNNING
    assert int(o10.info["zone_ticks"][0, 1]) == 1
    # the observation of the N = 10 game holds no count: its tensors are the same shapes as N = 1's
    assert {k: v.shape for k, v in o1.obs.items()} == {k: v.shape for k, v in o10.obs.items()}


def test_the_observation_and_the_critic_state_do_not_read_the_count():
    """A non-zero count changes neither the policy's observation nor the critic's state (interface v0.1)."""
    game = make(cfg_n(10), [(1.0125, 0.0), (0.0, 2.0)], games=2)
    play(game, lambda k: act([WEST, STILL], games=2), 25)
    assert game.zone_ticks[:, 1].tolist() == [5, 5]
    obs, state = game._obs(), game.state()
    game.zone_ticks = torch.full_like(game.zone_ticks, 7)
    assert all(torch.equal(obs[k], v) for k, v in game._obs().items()) and torch.equal(state, game.state())
    game.zone_ticks = torch.zeros_like(game.zone_ticks)
    assert all(torch.equal(obs[k], v) for k, v in game._obs().items()) and torch.equal(state, game.state())


# ------------------------------------------------------------------------------------------------ tier 1 and tier 2
def _layer_cfg(backend, n_ticks):
    kw = {"starling.enabled": True, "starling.filter_iterations": 50, "rules.win_steps_in_zone": n_ticks}
    if backend == "physics":
        kw["starling.backend"] = "physics"
    return CFG.replace(**kw)


def _layer_game(backend, n_ticks):
    cfg = _layer_cfg(backend, n_ticks)
    world = None
    if backend == "physics":
        p = load_game_physics_params(cfg)
        world = TorchRigidBodyWorld(1, 2, p.airframe, p.physics_dt_s, "cpu")
    return make(cfg, [(1.3, 0.0)], world=world)


def _toward_centre(game):
    """A Strike command toward the zone centre at the start height (proportional, norm capped at 1); Guard still."""
    target = torch.tensor([0.0, 0.0, CFG.arena.start_height_m])
    d = (target - game.pos_m[:, 1]) * 2.0
    s = torch.zeros(game.num_games, 1, 4)
    s[:, 0, :3] = d / d.norm(dim=-1, keepdim=True).clamp(min=1.0)
    return {"guard": torch.zeros(game.num_games, 1, 4), "strike": s}


@pytest.mark.parametrize("backend", ["fitted", "physics"])
def test_tier1_and_tier2_honour_the_dwell(backend):
    """The Starling layer (tier 1, fitted) and the physics layer (tier 2, the PyTorch reference world): the same play
    with N = 1 ends at the first tick inside, t1; with N = 6 the drone (holding at the zone centre) counts 1..6 from
    t1 and wins at t1 + 5, the motion before t1 the same as N = 1's."""
    one = _layer_game(backend, 1)
    t1, pos_one = None, []
    for k in range(1, 200):
        out = one.step(_toward_centre(one))
        if bool(out.done[0]):
            t1 = k
            break
        pos_one.append(one.pos_m.clone())
    assert t1 is not None and int(out.outcome[0]) == STRIKE_WIN
    six = _layer_game(backend, 6)
    counts, outcomes = [], []
    for k in range(1, t1 + 6):
        out = six.step(_toward_centre(six))
        if k < t1:
            assert torch.equal(six.pos_m, pos_one[k - 1]), k
        counts.append(int(out.info["zone_ticks"][0, 1]))
        outcomes.append(int(out.outcome[0]))
    assert counts == [0] * (t1 - 1) + [1, 2, 3, 4, 5, 6]
    assert outcomes == [RUNNING] * (t1 + 4) + [STRIKE_WIN]
