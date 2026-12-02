"""HG-I B-I1, the collection (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 2 and 7 row 3; ``ste/imitate.py``):
rows only at the learner's decision ticks (tick % 12 == 0 from each game's start), labels = the teacher on the stored
observations bit for bit (the I-labels control), M's labels follow each game's pool draw, no held-out script ever drawn,
absent rows dropped from the fit, validation games never in the fit, the flier shares (teacher beta, copy half mean, half
sampled at sigma 0.10). CPU, a few games and decisions, the gate file's game (noise on, as the driver plays it)."""
from __future__ import annotations

import pytest
import torch

from svg_training.opponents.scripted import make_strategy
from svg_training.ste import exploit, imitate, pool

ROOT = exploit.ROOT
G2 = ROOT / "configs" / "ste_hg" / "route1_2v1_gates.toml"
G4 = ROOT / "configs" / "ste_hg" / "route1_4v3_gates.toml"
LATE = ("strike_late_low", "strike_late_high")


def _base(path):
    gates = exploit.load_gates(path)
    return gates, exploit.variant_cfg(gates, gates.run0["variant"])


def _members(gates):
    return pool.pool_members(gates.players, "strike", exploit.pool_held_out(gates))


def _collect(gates, cfg, teachers, copy=None, beta=1.0, games=8, decisions=6, seed=171601, **kw):
    names = imitate.teacher_names_by_draw(_members(gates), teachers)
    return imitate.collect_round(cfg, gates.run["size"], _members(gates), names, copy, games=games,
                                 decisions=decisions, hold=12, beta=beta, sigma=0.10, sampled_share=0.5,
                                 validation_share=0.25, seed=seed, strike_seed=171711, round_index=0, device="cpu",
                                 **kw)


@pytest.fixture(scope="module")
def two():
    return _base(G2)


@pytest.fixture(scope="module")
def four():
    return _base(G4)


@pytest.fixture(scope="module")
def data2(two):
    gates, cfg = two
    return _collect(gates, cfg, {s: "guard_mirror_z" for s in _members(gates)}, decisions=8)


def test_rows_only_at_decision_ticks(data2):
    """Every row is a decision state: the game's own tick (from its start) is a multiple of 12, and the first row of
    each game slot is its tick 0."""
    assert data2["obs"].shape[0] == 8 * 8 and data2["obs"].shape[1:] == (2, imitate.OBS_DIM)
    assert bool((data2["tick"] % 12 == 0).all())
    assert data2["tick"][:8].tolist() == [0] * 8
    assert sorted(set(data2["game"].tolist())) == list(range(8))


def test_labels_are_the_teacher_on_the_stored_obs_bit_for_bit(two, data2):
    gates, cfg = two
    script = make_strategy("guard_mirror_z", "guard", cfg, data2["obs"].shape[0], "cpu", 0)
    assert torch.equal(script.act(data2["obs"]), data2["label"])
    names = imitate.teacher_names_by_draw(_members(gates), {s: "guard_mirror_z" for s in _members(gates)})
    assert imitate.recompute_labels(data2, names, cfg, "cpu", chunk=5) == 0       # the I-labels control
    broken = dict(data2, label=data2["label"].clone())
    broken["label"][3, 0, 1] += 1e-3
    assert imitate.recompute_labels(broken, names, cfg, "cpu", chunk=5) == 1


def test_teacher_flown_games_fly_the_label(data2):
    """beta = 1.0: every game flies the teacher held 12, so the flown command is the label on every live row."""
    assert bool((data2["mode"] == imitate.MODE_TEACHER).all())
    live = data2["live"]
    assert torch.equal(data2["flown"][live], data2["label"][live])


def test_m_labels_follow_the_draw_and_no_held_out_script(four):
    gates, cfg = four
    members = _members(gates)
    assert not set(LATE) & set(members) and len(members) == 6
    teachers = {s: ("guard_mark_edge_z" if s == "strike_sacrifice" else "guard_field_z") for s in members}
    data = _collect(gates, cfg, teachers, games=12, decisions=4)
    draws = sorted(set(data["draw"].tolist()))
    assert all(0 <= d < len(members) for d in draws)          # indices into the pool: the late scripts are not in it
    sac = members.index("strike_sacrifice")
    field = make_strategy("guard_field_z", "guard", cfg, 1, "cpu", 0).act(data["obs"])
    mark = make_strategy("guard_mark_edge_z", "guard", cfg, 1, "cpu", 0).act(data["obs"])
    want = torch.where((data["draw"] == sac)[:, None, None], mark, field)
    assert torch.equal(want, data["label"])
    names = imitate.teacher_names_by_draw(members, teachers)
    assert imitate.recompute_labels(data, names, cfg, "cpu", chunk=7) == 0


def test_teacher_names_by_draw_refuses_a_missing_or_extra_cell(two):
    gates, _ = two
    members = _members(gates)
    with pytest.raises(ValueError):
        imitate.teacher_names_by_draw(members, {s: "guard_mirror_z" for s in members[1:]})
    with pytest.raises(ValueError):
        imitate.teacher_names_by_draw(members, {**{s: "guard_mirror_z" for s in members}, LATE[0]: "guard_mirror_z"})


def test_flier_shares_exact():
    mode, val = imitate.assign_games(40, beta=0.5, sampled_share=0.5, validation_share=0.05, seed=7)
    assert int((mode == imitate.MODE_TEACHER).sum()) == 20
    assert int((mode == imitate.MODE_MEAN).sum()) == 10 and int((mode == imitate.MODE_SAMPLED).sum()) == 10
    assert int(val.sum()) == 2
    again = imitate.assign_games(40, beta=0.5, sampled_share=0.5, validation_share=0.05, seed=7)
    assert torch.equal(mode, again[0]) and torch.equal(val, again[1])
    other = imitate.assign_games(40, beta=0.5, sampled_share=0.5, validation_share=0.05, seed=8)
    assert not torch.equal(mode, other[0])
    m0, _ = imitate.assign_games(10, beta=1.0, sampled_share=0.5, validation_share=0.05, seed=1)
    assert bool((m0 == imitate.MODE_TEACHER).all())


def test_copy_games_half_mean_half_sampled_at_sigma(two):
    """beta = 0: every game is copy-flown; half fly the mean, half sample N(mean, 0.10^2) (clamped to [-1, 1]); labels
    stay the teacher's."""
    gates, cfg = two
    copy = imitate.copy_team(imitate.random_copy(2, [16, 16], "cpu", seed=3), "cpu")
    data = _collect(gates, cfg, {s: "guard_mirror_z" for s in _members(gates)}, copy=copy, beta=0.0, games=16,
                    decisions=6)
    mean = copy.act(data["obs"])
    live = data["live"]
    m_rows = (data["mode"] == imitate.MODE_MEAN)[:, None] & live
    s_rows = (data["mode"] == imitate.MODE_SAMPLED)[:, None] & live
    assert int((data["mode"] == imitate.MODE_MEAN).sum()) == int((data["mode"] == imitate.MODE_SAMPLED).sum()) == 48
    assert torch.allclose(data["flown"][m_rows], mean[m_rows], atol=1e-6)
    noise = data["flown"][s_rows] - mean[s_rows]
    assert 0.07 < float(noise.std()) < 0.13 and abs(float(noise.mean())) < 0.03
    script = make_strategy("guard_mirror_z", "guard", cfg, 1, "cpu", 0)
    assert torch.equal(script.act(data["obs"]), data["label"])


def test_a_copy_is_needed_below_beta_one(two):
    gates, cfg = two
    with pytest.raises(ValueError):
        _collect(gates, cfg, {s: "guard_mirror_z" for s in _members(gates)}, beta=0.5)


def test_absent_and_validation_rows_never_in_the_fit():
    """slot_rows: the fit takes live rows of training games only; the validation rows are live rows of validation games
    only (synthetic data with an absent drone)."""
    r, g = 6, 2
    data = {"obs": torch.arange(r * g * imitate.OBS_DIM, dtype=torch.float32).reshape(r, g, imitate.OBS_DIM),
            "label": torch.zeros(r, g, 4), "live": torch.ones(r, g, dtype=torch.bool),
            "validation": torch.tensor([False, True, False, False, True, False])}
    data["live"][2, 1] = False
    data["live"][4, 1] = False
    obs, _ = imitate.slot_rows([data], 1, validation=False)
    assert obs.shape[0] == 3 and torch.equal(obs[:, 0], data["obs"][[0, 3, 5], 1, 0])
    vobs, _ = imitate.slot_rows([data], 1, validation=True)
    assert vobs.shape[0] == 1 and torch.equal(vobs[0], data["obs"][1, 1])
    o0, _ = imitate.slot_rows([data, data], 0, validation=False)
    assert o0.shape[0] == 8                                        # rounds aggregate


def test_collection_is_reproducible_and_validation_split_by_game(two):
    gates, cfg = two
    t = {s: "guard_mirror_z" for s in _members(gates)}
    a = _collect(gates, cfg, t, games=8, decisions=3)
    b = _collect(gates, cfg, t, games=8, decisions=3)
    assert all(torch.equal(a[k], b[k]) for k in a if isinstance(a[k], torch.Tensor))
    per_game = {int(gm): bool(v) for gm, v in zip(a["game"], a["validation"])}
    assert sum(per_game.values()) == 2                              # 25 % of 8 games, by game index
    for gm, v in zip(a["game"].tolist(), a["validation"].tolist()):
        assert per_game[gm] == v
