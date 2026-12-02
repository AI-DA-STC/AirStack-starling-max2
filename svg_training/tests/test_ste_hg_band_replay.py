"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md sections 11 and 18, FROZEN for
the build), build item B11: band-mode replay under the position noise. CPU only.

- T8 (first; confirms section 11's read of the code): the estimate error draws one [N, M, 3] tensor per stream from one
  generator over the whole batch (``models/estimator_effect.py``), so a game's noise depends on its row and on the
  batch's size. Shown on the estimator itself, and on one noisy cell of the blocking game (L2.9's main game, 2v1,
  guard_mirror_z v strike_low) played in a 1-cell and in a 3-cell batch on the same starts: the per-game outcomes differ
  while a same-shape replay is game for game; the counts stay within the band.
- T11: the band arithmetic, ``max(ceil(sd * sqrt(2) * sqrt(n p (1 - p))), floor)`` games, p the reference cell's share
  (section 11's PROPOSED formula; sd 3.5, floor 10 games: the values ``REPLAY_TOL`` is pinned from, written into the
  gate file's ``[controls]`` as ``replay_band_sd`` and ``replay_band_floor_games``): p = 0 and 1 give the floor (a
  different noise draw can move a near-certain cell by a few games), 0.128 and 0.83 the section 11 widths; the noisy
  cell replayed in another batch shape passes the band and fails the exact mode; a count shifted by band + 1 fails and
  by the band passes; without ``replay_mode`` (every gate file before HG) ``replay_ok`` is today's rule, unchanged.
"""
import math
from pathlib import Path

import numpy as np
import pytest
import torch

from svg_training.core.rewards import GUARD_WIN, RUNNING, STRIKE_WIN
from svg_training.models.estimator_effect import EstimatorEffect
from svg_training.ste import exploit, sweep

NOISY = exploit.ROOT / "configs" / "ste_l2" / "blocking_1p15_noise.toml"
SIZE, N, SEED = "2v1", 32, 170777             # a test seed (never 110000, the scoring starts' seed)
CELL = ("guard_mirror_z", "strike_low")       # BEST_2V1's worst pool cell (L2.9: 830 of 1,000)
OTHERS = (("guard_mirror_z", "strike_high"), ("guard_field_z", "strike_low"))
TICKS = 2400                                  # the whole 120 s game: every game ends
BAND_SD, BAND_FLOOR = 3.5, 10                 # section 11 (PROPOSED): 3.5 SD of the difference, a 10-game floor
CUDA_TOL = {"replay_count_tol_cuda_games": 10, "replay_differ_tol_cuda_games": 20}    # velocity_gates.toml's
BAND = {**CUDA_TOL, "replay_mode": "band", "replay_band_sd": BAND_SD, "replay_band_floor_games": BAND_FLOOR}
EXACT = dict(CUDA_TOL)


def starts():
    cfg = sweep.load_game_cfg(NOISY, local_dir=None, use_local=False)[0]
    guards, strikes = sweep.parse_size(SIZE)
    probe = sweep.SweepGame(cfg, 1, N, guards, strikes, "cpu", SEED)
    probe.reset()
    return cfg, exploit.Reference(probe.pos_m.numpy().copy(), probe.start_miss.numpy().copy(), {}, {"seed": SEED})


@pytest.fixture(scope="module")
def played():
    """The cell alone (twice: a same-shape replay) and in the middle of a 3-cell batch, on the same starts and seed."""
    cfg, ref = starts()
    play = lambda cells: exploit.play_cells(cfg, SIZE, ref, list(cells), N, "cpu", SEED, TICKS)   # noqa: E731
    one, again = play([CELL]), play([CELL])
    three = play([OTHERS[0], CELL, OTHERS[1]])
    return {"one": exploit.slice_cell(one, 0, N), "again": exploit.slice_cell(again, 0, N),
            "three": exploit.slice_cell(three, 1, N)}


# ================================================================================================ T8: the code's draw
def test_t8_the_estimator_draws_over_the_whole_batch():
    """The same seed, a batch of 4 games and one of 12: the first 4 games do not get the same position noise."""
    def draws(n):
        est = EstimatorEffect(n, 3, 0, 0.0, 0.0, 0.0, 0.0, "cpu", seed=SEED,
                              error={"pos": (0.0099, 1.2)}, dt_s=0.05)
        est.reset(torch.ones(n, 3, dtype=torch.bool), torch.zeros(n, 3, 3), torch.tensor([[[1.0, 0, 0, 0]]]).expand(
            n, 3, 4).contiguous(), torch.zeros(n, 3, 3), torch.zeros(n, 3, 3))
        return est._err["pos"].clone()
    small, big = draws(4), draws(12)
    assert not torch.equal(small, big[:4]) and not torch.equal(small, big[4:8])
    assert torch.equal(small, draws(4))                       # same shape, same seed: the same draw


def test_t8_a_noisy_cell_in_another_batch_shape_plays_other_games_with_counts_in_the_band(played):
    one, again, three = played["one"], played["again"], played["three"]
    for key in ("outcome", "end_step", "closest_3d_m"):
        assert np.array_equal(one[key], again[key]), key      # the same shape replays game for game (CPU)
    assert not np.array_equal(one["closest_3d_m"], three["closest_3d_m"])        # another noise draw
    differ = int(np.sum(one["outcome"] != three["outcome"]))
    assert differ >= 1, "the noisy cell in another batch shape should change some game outcomes"
    a, b = exploit.counts(one), exploit.counts(three)
    assert a["games"] == b["games"] == N                      # the 120 s clock ends every game
    tol = exploit.band_tol(b["holds"], N, BAND_SD, BAND_FLOOR)
    assert abs(a["holds"] - b["holds"]) <= tol, (a["holds"], b["holds"], tol)


# ================================================================================================ T11: the band
@pytest.mark.parametrize("k, want", [(0, 10), (1000, 10), (128, 53), (830, 59), (516, 79), (288, 71), (280, 71),
                                     (510, 79), (885, 50), (926, 41)])
def test_t11_band_widths_at_1000_games(k, want):
    """Section 11's widths for the K1-r cells (4v3 +- 53, 79, 71, 71, 79, 50; 2v1 +- 10, 10, 41, 59)."""
    assert exploit.band_tol(k, 1000, BAND_SD, BAND_FLOOR) == want
    p = k / 1000
    assert want == max(math.ceil(BAND_SD * math.sqrt(2) * math.sqrt(1000 * p * (1 - p))), BAND_FLOOR)


def test_t11_the_floor_keeps_a_near_certain_cell_from_demanding_equality():
    assert exploit.band_tol(0, 1000, BAND_SD, BAND_FLOOR) == BAND_FLOOR
    assert exploit.band_tol(999, 1000, BAND_SD, BAND_FLOOR) == BAND_FLOOR        # 3.5 sqrt(2) sqrt(0.999) < 10
    assert exploit.band_tol(0, 1000, BAND_SD, 0) == 0                            # no floor: exact at p = 0


def test_t11_the_noisy_cell_passes_the_band_and_fails_the_exact_mode(played):
    one, three = played["one"], played["three"]
    good, text = exploit.replay_ok(one, three, "cpu", BAND, ticks_cap=TICKS)
    assert good, text
    assert "band" in text
    bad, _ = exploit.replay_ok(one, three, "cpu", EXACT, ticks_cap=TICKS)
    assert not bad                                            # game for game, the noise breaks it


def _cell(holds: int, n: int) -> dict:
    out = np.full(n, STRIKE_WIN, dtype=np.int8)
    out[:holds] = GUARD_WIN
    return {"outcome": out, "end_step": np.full(n, 100, dtype=np.int16), "tags": np.zeros(n, dtype=np.int8),
            "strikes_left": np.ones(n, dtype=np.int8)}


@pytest.mark.parametrize("k", [0, 128, 830, 1000])
def test_t11_a_count_shifted_by_band_plus_one_fails(k):
    n = 1000
    ref = _cell(k, n)
    tol = exploit.band_tol(k, n, BAND_SD, BAND_FLOOR)
    for shift, ok in ((tol, True), (tol + 1, False)):
        for sign in (1, -1):
            mine_k = k + sign * shift
            if not 0 <= mine_k <= n:
                continue
            good, text = exploit.replay_ok(_cell(mine_k, n), ref, "cpu", BAND)
            assert good is ok, (k, mine_k, tol, text)
    assert exploit.replay_ok(_cell(k, n), ref, "cuda", BAND)[0]                  # the band is the same on any device


def test_t11_the_band_compares_hold_counts_only():
    """Spec section 11 K1-r: "each hold count within REPLAY_TOL" (QC fix round): games the replay leaves unfinished
    instead of reaching move the reach count, not the hold count; the band passes and reports the reaches."""
    n, k = 1000, 830
    ref, mine = _cell(k, n), _cell(k, n)
    mine["outcome"][k:] = RUNNING                                      # every reach of the reference left unfinished
    good, text = exploit.replay_ok(mine, ref, "cpu", BAND)
    assert good and "reaches 0 v 170" in text
    mine = _cell(k - exploit.band_tol(k, n, BAND_SD, BAND_FLOOR) - 1, n)
    assert not exploit.replay_ok(mine, ref, "cpu", BAND)[0]


def test_t11_without_replay_mode_the_rule_is_todays(played):
    """Every gate file before HG has no replay_mode: exact on the CPU, the CUDA tolerances on CUDA, as before."""
    one, again, three = played["one"], played["again"], played["three"]
    assert exploit.replay_ok(one, again, "cpu", EXACT)[0]
    assert not exploit.replay_ok(one, three, "cpu", EXACT)[0]
    for mode in (EXACT, {**EXACT, "replay_mode": "exact"}):
        assert exploit.replay_ok(one, three, "cpu", mode) == exploit.replay_ok(one, three, "cpu", EXACT)
    ref = _cell(500, 1000)
    assert exploit.replay_ok(_cell(510, 1000), ref, "cuda", EXACT)[0]           # CUDA: within 10 games ...
    assert not exploit.replay_ok(_cell(511, 1000), ref, "cuda", EXACT)[0]       # ... and not 11


# ================================================================================================ the gate keys
CONTROLS_LINE = "replay_differ_tol_cuda_games = 20\n"


def _gates(tmp_path: Path, extra: str) -> Path:
    src = exploit.ROOT / "configs" / "ste_l3" / "velocity_gates.toml"
    text = src.read_text()
    assert CONTROLS_LINE in text
    p = tmp_path / "gates.toml"
    p.write_text(text.replace(CONTROLS_LINE, CONTROLS_LINE + extra, 1))
    return p


def test_t11_the_band_keys_load_and_are_checked(tmp_path):
    keys = f'replay_mode = "band"\nreplay_band_sd = {BAND_SD}\nreplay_band_floor_games = {BAND_FLOOR}\n'
    g = exploit.load_gates(_gates(tmp_path, keys))
    assert exploit.replay_mode(g.controls) == exploit.REPLAY_BAND
    assert exploit.replay_mode(exploit.load_gates(exploit.ROOT / "configs" / "ste_l3" / "velocity_gates.toml")
                               .controls) == exploit.REPLAY_EXACT
    for bad, why in (('replay_mode = "band"\n', "replay_band_sd"),
                     ('replay_mode = "fuzzy"\nreplay_band_sd = 3.5\nreplay_band_floor_games = 10\n', "replay_mode"),
                     ('replay_band_sd = 3.5\nreplay_band_floor_games = 10\n', "band"),
                     ('replay_mode = "band"\nreplay_band_sd = 0.0\nreplay_band_floor_games = 10\n', "replay_band_sd"),
                     ('replay_mode = "band"\nreplay_band_sd = 3.5\nreplay_band_floor_games = -1\n',
                      "replay_band_floor_games"),
                     ('replay_mode = "band"\nreplay_band_sd = 3.5\nreplay_band_floor_games = 1.5\n',
                      "replay_band_floor_games")):
        with pytest.raises(ValueError, match=why):
            exploit.load_gates(_gates(tmp_path, bad))


def test_t11_the_driver_controls_take_the_gate_files_replay_rule(tmp_path, monkeypatch):
    """ctl_reference_replay and ctl_untrained_is_still (a run's controls and run 0's) call ``replay_ok`` with the gate
    file's [controls], so a band gate file puts both in band mode (spec section 11, K1-r and K6)."""
    import sys
    from types import SimpleNamespace
    from _ste_tools import SCRIPTS
    sys.path.insert(0, str(SCRIPTS))
    import ste_exploit_l012 as driver

    keys = f'replay_mode = "band"\nreplay_band_sd = {BAND_SD}\nreplay_band_floor_games = {BAND_FLOOR}\n'
    gates = exploit.load_gates(_gates(tmp_path, keys))
    seen = []

    def spy(mine, ref, device, controls, ticks_cap=None):
        seen.append(controls)
        return True, "spy"

    monkeypatch.setattr(exploit, "replay_ok", spy)
    monkeypatch.setattr(driver, "plumbing_controls", lambda *a, **k: {})
    n = 3
    ref = SimpleNamespace(cell=lambda *_: {"outcome": np.zeros(n, dtype=np.int8)})
    cells = exploit.eval_cells(gates, "base", "guard")
    pg = {"outcome": np.zeros(len(cells) * n, dtype=np.int8)}
    out = driver.evaluate_controls(gates, "base", "guard", ref, pg, cells, n, "before")
    assert {"ctl_reference_replay", "ctl_untrained_is_still"} <= set(out)
    r0 = exploit.run0_cells(gates)
    driver.run0_controls(gates, ref, {"outcome": np.zeros(len(r0) * n, dtype=np.int8)}, r0, n, "before")
    assert len(seen) == len(exploit.script_cells(gates, "base", "guard")) + 1 + 2
    assert all(exploit.replay_mode(c) == exploit.REPLAY_BAND for c in seen)
