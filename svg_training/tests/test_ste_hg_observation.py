"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md section 5, FROZEN for the
build), build item B7, test T7: the observation pin (no code change expected).

With the position noise on (L2.9's main game, ``configs/ste_l2/blocking_1p15_noise.toml``: the commander copy and the PX4
feedback read the noisy estimate), the policy's observation is v0.1 built from the TRUE state (``core/game.py``
``_obs`` -> ``build_obs(self.cfg, self.pos_m, ...)``): no estimate in it. The scripts read the same tensor. Pinned on
both paths the route 1 driver uses:

- scoring (``ste/exploit.play_cells``): the held learner (``HeldPlayer``, 12 ticks) and a script in the same batch
  receive, tick by tick, slices of the one observation the game built, and that observation equals ``build_obs`` of the
  true state while the estimate differs from the true position (so the test can see the difference);
- training (``ste/exploit_train.DecisionEnv``): each agent's observation is its drone's row of the same ``build_obs`` of
  the true state, and the opponent script reads the other team's rows of it.

CPU, a few games, a few ticks."""
import torch

from svg_training.core.observations import build_obs
from svg_training.opponents.scripted import make_strategy
from svg_training.ste import exploit, exploit_train, sweep

NOISY = exploit.ROOT / "configs" / "ste_l2" / "blocking_1p15_noise.toml"
SIZE, N, TICKS, HOLD = "2v1", 4, 40, 12
SEED = 170777                                     # a test seed (never 110000, the scoring starts' seed)


def noisy_cfg():
    cfg = sweep.load_game_cfg(NOISY, local_dir=None, use_local=False)[0]
    assert cfg.estimate_error.enabled and cfg.estimate_error.commander_reads == "estimate"
    return cfg


def true_obs(game) -> dict:
    """``build_obs`` of the game's true state now."""
    return build_obs(game.cfg, game.pos_m, game.vel_mps, game.yaw, game.alive, game.arenas, game._time_left_s(),
                     game.guards, game.strikes)


def estimate_obs(game) -> dict:
    """The same with the estimated position in place of the true one (what a noisy observation would be)."""
    est = game._starling.model.est_pos_m
    return build_obs(game.cfg, est, game.vel_mps, game.yaw, game.alive, game.arenas, game._time_left_s(),
                     game.guards, game.strikes)


class Recorder:
    """A strategy that records every observation it is given and commands zero (the learner's stand-in)."""

    def __init__(self, team: str, name: str = exploit.EXPLOITER):
        self.team, self.name, self.seen = team, name, []

    def reset(self, games):
        pass

    def act(self, obs):
        self.seen.append(obs.clone())
        return obs.new_zeros(*obs.shape[:2], 4)


class Spy:
    """A script wrapped to record its observations (its commands unchanged); with ``game``, it also records whether
    each observation equals ``build_obs`` of the game's true state at that moment (its team's rows)."""

    def __init__(self, inner, game=None):
        self.inner, self.team, self.name, self.seen, self.game, self.true = inner, inner.team, inner.name, [], game, []

    def reset(self, games):
        self.inner.reset(games)

    def act(self, obs):
        self.seen.append(obs.clone())
        if self.game is not None:
            self.true.append(torch.equal(obs, true_obs(self.game)[self.team]))
        return self.inner.act(obs)


def test_t7_scoring_the_learner_and_the_script_see_the_true_state_observation(monkeypatch):
    cfg = noisy_cfg()
    built = []                                            # (the game's observation, build_obs of truth, of estimate)

    class Watched(exploit.FixedStartsGame):
        def _obs(self):
            o = super()._obs()
            built.append(({k: v.clone() for k, v in o.items()}, true_obs(self), estimate_obs(self)))
            return o

    spies = []
    real = exploit.make_strategy

    def spy_strategy(*a, **k):
        spies.append(Spy(real(*a, **k)))
        return spies[-1]

    monkeypatch.setattr(exploit, "FixedStartsGame", Watched)
    monkeypatch.setattr(exploit, "make_strategy", spy_strategy)
    guards, strikes = sweep.parse_size(SIZE)
    probe = sweep.SweepGame(cfg, 1, N, guards, strikes, "cpu", SEED)
    probe.reset()
    ref = exploit.Reference(probe.pos_m.numpy().copy(), probe.start_miss.numpy().copy(), {}, {"seed": SEED})
    learner = Recorder("guard")
    cells = [(exploit.EXPLOITER, "strike_low"), ("guard_mirror_z", "strike_low")]
    exploit.play_cells(cfg, SIZE, ref, cells, N, "cpu", SEED, TICKS, learner=learner, hold_ticks=HOLD)

    script = [s for s in spies if s.team == "guard"][0]
    assert len(learner.seen) == len(script.seen) == TICKS          # every tick, the held learner too
    pre = len(built) - TICKS - 1         # observations built before play_match's reset (the game's construction)
    assert pre >= 0
    differs = 0
    for t in range(TICKS):
        game_obs, truth, est = built[pre + t]                      # the observation acted on at tick t
        for team in ("guard", "strike"):
            assert torch.equal(game_obs[team], truth[team]), (t, team)        # no estimate in the observation
        differs += int(not torch.equal(truth["guard"], est["guard"]))
        assert torch.equal(learner.seen[t], game_obs["guard"][:N]), t         # the learner's slice
        assert torch.equal(script.seen[t], game_obs["guard"][N:2 * N]), t     # the script's slice: the same tensor
    assert differs >= TICKS - 1          # the noise is on (the estimate moved off the truth after the first tick)


def test_t7_training_the_agents_and_the_opponent_see_the_true_state_observation():
    cfg = noisy_cfg()
    guards, strikes = sweep.parse_size(SIZE)
    game = exploit_train.TrainGame(cfg, N, guards, strikes, device="cpu", seed=SEED)
    opp = Spy(make_strategy("strike_low", "strike", cfg, N, "cpu", SEED), game)
    env = exploit_train.DecisionEnv(game, HOLD, "guard", opp)
    obs, _ = env.reset()
    differs = 0
    for _ in range(3):
        truth = true_obs(game)
        for i, name in enumerate(env.possible_agents):
            assert torch.equal(obs[name], truth["guard"][:, i]), name          # drone i's row of the true observation
        differs += int(not torch.equal(truth["guard"], estimate_obs(game)["guard"]))
        seen_before = len(opp.seen)
        obs, *_ = env.step({a: torch.zeros(N, 4) for a in env.possible_agents})
        assert len(opp.seen) - seen_before == HOLD                             # the script reads every tick
    assert differs >= 2
    assert len(opp.true) == 3 * HOLD and all(opp.true)       # the script read the true-state rows every tick
