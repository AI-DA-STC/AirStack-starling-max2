"""The sweep driver's filter counts (R65's option B screen at the 1.15 m tag, "with the convergence count"): per game, over
the slot's FIRST game only (as the tag counts), the ticks on which the safety filter did not converge within its sweeps
(``FilterResult.converged`` False), took its push-apart emergency action (``emergency``), or, with option B, fell back to
the even split by its emergency rule (``fallback``, STE L2.1). They are recorded by ``ste/sweep.SweepGame`` from the
command chain's flags of each tick and written by ``play_batch`` beside the other per-game arrays; ``cell_row`` sums them
over the cell's finished games. Recording changes no result: the 1.15 m even-split cells still replay T50's games.

CPU, T44's starts, short games. Observed in the training simulator, not a flight result."""
from __future__ import annotations

import numpy as np
import pytest
import torch

from svg_training.core.play import play_match
from svg_training.core.rewards import RUNNING
from svg_training.ste import exploit, sweep

ROOT = sweep.ROOT
TAG_1P15 = ROOT / "configs" / "ste_l011" / "tag_1p15.toml"
REF = ROOT / "configs" / "ste_l012b" / "screen_reference.npz"      # T50's 1.15 m cells on T44's starts
COUNTS = ("filter_unconverged_ticks", "filter_emergency_ticks", "filter_fallback_ticks")
CELLS = (("guard_mark_edge", "strike_straight"), ("guard_parked_ring", "strike_flank"))


def _cfg(share: str | None = None, sweeps: int | None = None):
    cfg = sweep.load_game_cfg(TAG_1P15, local_dir=None, use_local=False)[0]
    if share is not None:
        cfg = cfg.replace(**{"filter.share": share})
    if sweeps is not None:
        cfg = cfg.replace(**{"starling.filter_iterations": sweeps})
    return cfg


def _starts(n: int):
    ref = exploit.load_reference(REF)
    return torch.as_tensor(ref.starts_m[:n]), torch.as_tensor(ref.start_miss[:n])


def _game(cfg, n: int):
    game = sweep.SweepGame(cfg, len(CELLS), n, 3, 3, "cpu", 110000, fixed_starts=_starts(n))
    guard = sweep.split_players(CELLS, "guard", cfg, n, "cpu", 110000)
    strike = sweep.split_players(CELLS, "strike", cfg, n, "cpu", 110000)
    return game, guard, strike


@pytest.mark.parametrize("share", ["equal", "guard_yields"])
def test_counts_are_the_chains_flags_summed_over_the_first_game(share):
    """An oracle loop: the same game stepped by hand, the chain's flags of each tick summed while the slot's first game
    runs, must equal the game's own counters. Few sweeps (8) so the filter does not always converge."""
    game, guard, strike = _game(_cfg(share, sweeps=8), 4)
    obs = game.reset()
    start = torch.ones(game.num_games, dtype=torch.bool)
    guard.reset(start)
    strike.reset(start)
    want = {k: torch.zeros(game.num_games, dtype=torch.long) for k in COUNTS}
    chain = game._filter_chain()
    for _ in range(120):
        first = ~game.first_done.clone()
        out = game.step({"guard": guard.act(obs["guard"]), "strike": strike.act(obs["strike"])})
        want["filter_unconverged_ticks"] += first & ~chain.converged
        want["filter_emergency_ticks"] += first & chain.emergency
        want["filter_fallback_ticks"] += first & chain.fallback
        guard.reset(out.done)
        strike.reset(out.done)
        obs = out.obs
    for k in COUNTS:
        assert torch.equal(getattr(game, k), want[k]), k
    assert int(want["filter_unconverged_ticks"].sum()) > 0          # the count can see an unconverged tick
    if share == "equal":
        assert int(want["filter_fallback_ticks"].sum()) == 0          # no option B, no fallback


def test_counts_start_at_zero_and_reset_with_the_game():
    game, _, _ = _game(_cfg("guard_yields"), 2)
    game.reset()
    for k in COUNTS:
        assert getattr(game, k).dtype == torch.long and int(getattr(game, k).abs().sum()) == 0


def test_play_batch_writes_the_counts_and_the_cell_rows_sum_them():
    run = {"games_per_cell": 6, "device": "cpu", "seed": 110000, "ticks_cap": 200, "tag_edge_margin_m": 0.01}
    res = sweep.play_batch(_cfg("guard_yields", sweeps=8), "3v3", CELLS, run, fixed_starts=_starts(6))
    pg = res.per_game
    for k in COUNTS:
        assert pg[k].shape == (len(CELLS) * 6,) and pg[k].dtype.kind == "i", k
    for i, row in enumerate(res.rows):
        sl = slice(i * 6, (i + 1) * 6)
        fin = pg["outcome"][sl] != RUNNING
        for k in COUNTS:
            name = k.removesuffix("_ticks")
            assert row[f"{name}_ticks"] == int(pg[k][sl][fin].sum())
            assert row[f"{name}_games"] == int((pg[k][sl][fin] > 0).sum())
        assert row["filter_game_ticks"] == int(pg["end_step"][sl][fin].sum())
        assert row["filter_counted_games"] == int(fin.sum())


def test_recording_changes_no_result_the_1p15_cells_replay_t50():
    """The even split at 1.15 m on T44's first starts, played to the end: every game equals T50's (the reference the
    screen's control group replays), counters and all; the counts themselves are recorded."""
    n = 6
    run = {"games_per_cell": n, "device": "cpu", "seed": 110000, "ticks_cap": 500}
    res = sweep.play_batch(_cfg(), "3v3", CELLS, run, fixed_starts=_starts(n))
    ref = exploit.load_reference(REF)
    for k, (g, s) in enumerate(CELLS):
        mine = exploit.slice_cell(res.per_game, k, n)
        t50 = {f: v[:n] for f, v in ref.cell("tag_1p15", g, s).items()}
        ok, text = exploit.replay_ok(mine, t50, "cpu", {}, ticks_cap=500)
        assert ok, text
    assert np.all(res.per_game["outcome"] != RUNNING)
    assert int(res.per_game["filter_fallback_ticks"].sum()) == 0
