"""STE task L2.7 Blocking game team-size ratio test (INFO; owner ruling R68, 1 Dec 2026): how a Strike drone got through.

The sweep's game records, per game and Strike slot, over the slot's FIRST game only (as the tag and filter counts): the
closest 3-D approach to any live Guard drone, and at that tick the horizontal distance and the height difference (Strike
minus Guard) to that Guard drone; and whether the Strike drone was inside the zone on the step its first game ended (the
drone that reached). It also counts the first game's ticks on which the safety filter corrected any drone ("busy").
``ste/ratio.classify_passes`` then names each reach "over", "under", "around" or "clear" by the rule of the spec
(ste_learning/drafts/RATIO_TEST_SPEC.md, "How the Strike drones got through"), with the thresholds of the gate file's
[read] section. Recording only: nothing here changes a game (T70's tag-off cells still replay game for game).

Checked here (CPU): the rule on hand-made trajectories run through the recorder's own per-tick update; the recorder
against a numpy oracle in real games; the busy count against the game's own filter flags; recording changes no result.
Observed in the training simulator, not a flight result."""
from __future__ import annotations

import math

import numpy as np
import pytest
import torch

from svg_training.core.rewards import RUNNING, STRIKE_WIN
from svg_training.ste import exploit, ratio, sweep

ROOT = sweep.ROOT
GAME = ROOT / "configs" / "ste_l2" / "ratio_1p15_tag_off.toml"
T70 = ROOT / "configs" / "ste_l2" / "t70_tag_off_reference.npz"         # T70's tag-off cells on T44's starts
KEEPOUT_M, MIN_DZ_M, CLEAR_MARGIN_M = 1.10, 0.05, 0.5                   # the gate file's [read] values (spec)


def _cfg():
    return sweep.load_game_cfg(GAME, local_dir=None, use_local=False)[0]


# ================================================================================================ the rule, by hand
def _line(start, end, ticks):
    """[ticks + 1, 3] straight line from start to end."""
    a, b = np.asarray(start, dtype=np.float32), np.asarray(end, dtype=np.float32)
    return a + (b - a) * np.linspace(0.0, 1.0, ticks + 1, dtype=np.float32)[:, None]


# name -> (the Guard drone's place, the Strike drone's path start and end, the label the rule must give)
CASES = {
    "over": ((2.0, 0.0, 1.2), (3.5, 0.98, 1.7), (1.0, 0.98, 1.7), "over"),          # 0.98 m in plan, 0.5 m above
    "under": ((2.0, 0.0, 1.2), (3.5, 0.98, 0.7), (1.0, 0.98, 0.7), "under"),        # 0.98 m in plan, 0.5 m below
    "around": ((2.0, 0.0, 1.2), (3.5, 1.15, 1.2), (0.9, 1.15, 1.2), "around"),      # beside it, same height
    "clear": ((-2.5, 0.0, 1.2), (3.0, 0.0, 1.2), (1.4, 0.0, 1.2), "clear"),          # never within 1.60 m of a Guard
    "level_breach": ((2.0, 0.0, 1.2), (3.5, 1.0, 1.2), (1.0, 1.0, 1.2), "around"),  # inside 1.10 m in plan, same height
    "small_dz": ((2.0, 0.0, 1.2), (3.5, 1.09, 1.23), (0.9, 1.09, 1.23), "around"),  # 3 cm higher: not over
    "no_reach": ((2.0, 0.0, 1.2), (3.5, 0.98, 1.7), (2.4, 0.98, 1.7), ""),          # stops outside the zone
}
ZONE_R_M = 1.6


def _hand_made(ticks=60):
    """Every case as one game (1 Guard + 1 Strike drone), stepped through ``sweep.pass_update`` as the game steps it: the
    end-of-step positions, the game ends (done) on the first step a live Strike drone is inside the zone circle."""
    names = list(CASES)
    pos = np.stack([np.concatenate([np.repeat(np.asarray(CASES[n][0], np.float32)[None, None], ticks + 1, 0),
                                    _line(CASES[n][1], CASES[n][2], ticks)[:, None]], axis=1) for n in names], axis=1)
    pos = torch.as_tensor(pos)                                                  # [T+1, N, 2, 3]
    n = len(names)
    alive = torch.ones(n, 2, dtype=torch.bool)
    centre, radius = torch.zeros(n, 2), torch.full((n,), ZONE_R_M)
    state = sweep.pass_state(n, 1, "cpu")
    first = torch.ones(n, dtype=torch.bool)
    for t in range(1, ticks + 1):                                               # frame 0 is the start (not a step)
        p = pos[t]
        done = first & ((p[:, 1:, :2] - centre[:, None]).norm(dim=-1) <= radius[:, None]).any(dim=1)
        state = sweep.pass_update(state, p, alive, 1, first, done, centre, radius)
        first = first & ~done
    return names, state


def test_hand_made_passes_get_the_label_the_rule_gives():
    names, state = _hand_made()
    d3, dh, dz, reached = (x.numpy() for x in state)                          # sweep.PASS_KEYS order
    labels = ratio.classify_passes(reached, d3, dh, dz, keepout_m=KEEPOUT_M, min_dz_m=MIN_DZ_M,
                                   clear_margin_m=CLEAR_MARGIN_M)
    assert labels.shape == (len(names), 1)
    assert {n: str(labels[i, 0]) for i, n in enumerate(names)} == {n: CASES[n][3] for n in names}
    i = names.index("over")
    assert dh[i, 0] == pytest.approx(0.98, abs=1e-5) and dz[i, 0] == pytest.approx(0.5, abs=1e-5)
    assert d3[i, 0] == pytest.approx(math.hypot(0.98, 0.5), abs=1e-4)          # the closest tick is beside the Guard
    assert not reached[names.index("no_reach"), 0] and reached[names.index("clear"), 0]


def test_the_rule_reads_its_thresholds_and_names_no_drone_that_did_not_reach():
    reached = np.array([[True, True, False]])
    d3, dh, dz = np.array([[1.12, 1.12, 1.12]]), np.array([[0.98, 0.98, 0.98]]), np.array([[0.5, -0.5, 0.5]])
    lab = ratio.classify_passes(reached, d3, dh, dz, keepout_m=1.10, min_dz_m=0.05, clear_margin_m=0.5)
    assert lab.tolist() == [["over", "under", ""]]
    lab = ratio.classify_passes(reached, d3, dh, dz, keepout_m=0.95, min_dz_m=0.05, clear_margin_m=0.5)
    assert lab.tolist() == [["around", "around", ""]]                           # 0.98 m in plan is not inside 0.95 m
    lab = ratio.classify_passes(reached, d3, dh, dz, keepout_m=1.10, min_dz_m=0.6, clear_margin_m=0.5)
    assert lab.tolist() == [["around", "around", ""]]                           # 0.5 m is below a 0.6 m height floor
    lab = ratio.classify_passes(reached, d3, dh, dz, keepout_m=1.10, min_dz_m=0.05, clear_margin_m=0.01)
    assert lab.tolist() == [["clear", "clear", ""]]                             # 1.12 m > 1.10 + 0.01 m: unopposed
    inf = ratio.classify_passes(np.array([[True]]), np.array([[np.inf]]), np.zeros((1, 1)), np.zeros((1, 1)),
                                keepout_m=1.10, min_dz_m=0.05, clear_margin_m=0.5)
    assert inf.tolist() == [["clear"]]                                          # no live Guard drone at all


def test_pass_counts_count_reaching_drones_of_finished_games_by_label():
    pg = {"outcome": np.array([STRIKE_WIN, STRIKE_WIN, 2, RUNNING], dtype=np.int8),
          "reached": np.array([[True, False], [True, True], [False, False], [True, False]]),
          "pass_d3_m": np.array([[1.12, 3.0], [1.12, 3.0], [1.5, 1.5], [1.12, 1.12]]),
          "pass_dh_m": np.array([[0.98, 3.0], [1.2, 3.0], [1.5, 1.5], [0.98, 0.98]]),
          "pass_dz_m": np.array([[0.5, 0.0], [0.0, 0.0], [0.0, 0.0], [-0.5, 0.0]])}
    c = ratio.pass_counts(pg, keepout_m=1.10, min_dz_m=0.05, clear_margin_m=0.5)
    assert c == {"reaching_drones": 3, "over": 1, "under": 0, "around": 1, "clear": 1, "reach_games": 2}
    assert ratio.pass_counts({"outcome": pg["outcome"]}, keepout_m=1.10, min_dz_m=0.05, clear_margin_m=0.5) == {}


# ================================================================================================ the recorder in real games
class _Seen(sweep.SweepGame):
    """The sweep's game that also keeps every step's end positions and alive flags before the auto-reset (the oracle's
    input) and the first-game and done masks of each step."""

    def reset(self, seed=None):
        self.seen = []
        return super().reset(seed)

    def _new_games(self, mask):
        if getattr(self, "seen", None) is not None and getattr(self, "_stepping", False):
            self.seen.append((self.pos_m.clone(), self.alive.clone(), (~self.first_done).clone(), mask.clone()))
        super()._new_games(mask)

    def step(self, actions):
        self._stepping = True
        try:
            return super().step(actions)
        finally:
            self._stepping = False


CELLS = (("guard_mark_edge", "strike_high"), ("guard_parked_ring", "strike_low"), ("guard_mirror", "strike_flank"))


def _play(cfg, size, n=3, ticks=200):
    g, s = sweep.parse_size(size)
    game = _Seen(cfg, len(CELLS), n, g, s, "cpu", 110000)
    gp = sweep.split_players(CELLS, "guard", cfg, n, "cpu", 110000)
    sp = sweep.split_players(CELLS, "strike", cfg, n, "cpu", 110000)
    obs = game.reset()
    every = torch.ones(game.num_games, dtype=torch.bool)
    gp.reset(every)
    sp.reset(every)
    busy = torch.zeros(game.num_games, dtype=torch.long)
    outcome = torch.zeros(game.num_games, dtype=torch.int8)
    for _ in range(ticks):
        first = ~game.first_done.clone()
        out = game.step({"guard": gp.act(obs["guard"]), "strike": sp.act(obs["strike"])})
        busy += first & out.info["filter_corrected"].any(dim=1)
        outcome = torch.where(first & out.done, out.outcome, outcome)
        gp.reset(out.done)
        sp.reset(out.done)
        obs = out.obs
    return game, g, busy, outcome


@pytest.mark.parametrize("size", ["2v1", "3v2"])
def test_the_recorder_equals_a_numpy_oracle_and_the_busy_count_the_filter_flags(size):
    cfg = _cfg()
    game, g, busy, outcome = _play(cfg, size)
    centre = game.arenas.zone_centre_m.numpy()
    radius = game.arenas.zone_radius_m.numpy()
    n, s = game.num_games, game.strikes
    d3 = np.full((n, s), np.inf)
    dh, dz = np.zeros((n, s)), np.zeros((n, s))
    reached = np.zeros((n, s), dtype=bool)
    for pos, alive, first, done in game.seen:
        p, a, f, dn = pos.numpy().astype(np.float64), alive.numpy(), first.numpy(), done.numpy()
        for i in range(n):
            if not f[i]:
                continue
            for k in range(s):
                if not a[i, g + k]:
                    continue
                for j in range(g):
                    if not a[i, j]:
                        continue
                    rel = p[i, g + k] - p[i, j]
                    dist = float(np.linalg.norm(rel))
                    if dist < d3[i, k] - 1e-6:
                        d3[i, k], dh[i, k], dz[i, k] = dist, float(np.linalg.norm(rel[:2])), float(rel[2])
                inside = np.linalg.norm(p[i, g + k, :2] - centre[i]) <= radius[i]
                reached[i, k] |= bool(dn[i] and inside)
    assert np.allclose(game.pass_d3_m.numpy(), d3, atol=1e-5)
    assert np.allclose(game.pass_dh_m.numpy(), dh, atol=1e-5) and np.allclose(game.pass_dz_m.numpy(), dz, atol=1e-5)
    assert np.array_equal(game.reached.numpy(), reached)
    finished = (~torch.isinf(torch.as_tensor(d3))).numpy().any()
    assert finished                                                             # the oracle saw the drones meet
    won = (outcome == STRIKE_WIN).numpy()
    assert np.array_equal(reached.any(axis=1), won)                             # a drone reached exactly in reach games
    assert torch.equal(game.filter_active_ticks, busy) and int(busy.sum()) > 0  # the filter worked in these games


def test_play_batch_writes_the_pass_arrays_and_the_rows_count_them():
    cfg = _cfg()
    run = {"games_per_cell": 3, "device": "cpu", "seed": 110000, "ticks_cap": 150}
    res = sweep.play_batch(cfg, "2v2", CELLS, run)
    pg = res.per_game
    for key in sweep.PASS_KEYS:
        assert pg[key].shape == (len(CELLS) * 3, 2), key
    assert pg["reached"].dtype == bool and pg[sweep.FILTER_ACTIVE_KEY].shape == (len(CELLS) * 3,)
    for i, row in enumerate(res.rows):
        sl = slice(i * 3, (i + 1) * 3)
        fin = pg["outcome"][sl] != RUNNING
        assert row["reaching_drones"] == int(pg["reached"][sl][fin].sum())
        assert row["filter_active_ticks"] == int(pg[sweep.FILTER_ACTIVE_KEY][sl][fin].sum())
        assert row["filter_active_games"] == int((pg[sweep.FILTER_ACTIVE_KEY][sl][fin] > 0).sum())


def test_recording_changes_no_result_t70s_tag_off_cells_replay_game_for_game():
    """T70's tag-off cells (landing on and inert, even split, CPU, T44's starts) on the blocking game file, the first six
    starts, 300 ticks: every game equals T70's (a game T70 ended later must be unfinished here)."""
    n, ticks = 6, 300
    ref = exploit.load_reference(T70)
    starts = torch.as_tensor(ref.starts_m[:n]), torch.as_tensor(ref.start_miss[:n])
    cells = (("guard_parked_ring", "strike_flank"), ("guard_parked_centre", "strike_high"))
    run = {"games_per_cell": n, "device": "cpu", "seed": 110000, "ticks_cap": ticks}
    res = sweep.play_batch(_cfg(), "3v3", cells, run, fixed_starts=starts)
    for k, (g, s) in enumerate(cells):
        mine = exploit.slice_cell(res.per_game, k, n)
        t70 = {f: v[:n] for f, v in ref.cell("ratio", g, s).items()}
        ok, text = exploit.replay_ok(mine, t70, "cpu", {}, ticks_cap=ticks)
        assert ok, text
    assert int(res.per_game["tags"].sum()) == 0
    assert res.per_game["reached"].any()                                      # straight-in reaches were recorded
