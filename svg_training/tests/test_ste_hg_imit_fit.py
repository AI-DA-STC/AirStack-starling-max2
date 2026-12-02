"""HG-I B-I1, the fit and the copy file (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 3, 6 and 7 row 3;
``ste/imitate.py``): a fit on a tiny synthetic linear teacher reaches near-zero loss; the observation scaler is set from
the rows (mean, variance, count); I-load: the copy file loads into ``make_models``' policy, into
``exploit_train.team_from_modules`` (the scoring loader) and into the ``Learner`` (the fine-tune's module layout) with
the fit's mean actions on stored states (<= 1e-6); the epoch and hidden-size rules on synthetic curves and margins,
ties included. CPU only."""
from __future__ import annotations

import pytest
import torch

from svg_training.opponents.learned import make_models
from svg_training.ste import exploit, exploit_train, imitate

ROOT = exploit.ROOT
G2 = ROOT / "configs" / "ste_hg" / "route1_2v1_gates.toml"
FIT = dict(lr=1e-2, lr_final=1e-4, warmup_share=0.05, batch=256)


def _linear_teacher(rows: int, seed: int = 0):
    gen = torch.Generator().manual_seed(seed)
    obs = torch.randn(rows, imitate.OBS_DIM, generator=gen) * 3.0 + 1.5      # an offset and a scale: the scaler's job
    w = torch.randn(imitate.OBS_DIM, 4, generator=gen) * 0.05
    return obs, torch.tanh((obs - 1.5) / 3.0 @ w)


def test_scaler_is_set_from_the_rows():
    obs, _ = _linear_teacher(500)
    sc = imitate.scaler_from_rows(obs, "cpu")
    assert torch.allclose(sc.running_mean, obs.double().mean(0))
    assert torch.allclose(sc.running_variance, obs.double().var(0))
    assert float(sc.current_count) == 500.0
    out = sc(obs, train=False)
    assert abs(float(out.mean())) < 1e-4 and abs(float(out.std()) - 1.0) < 1e-2
    before = sc.running_mean.clone()
    sc(obs[:10] + 100, train=False)
    assert torch.equal(before, sc.running_mean)                    # read without updating


def test_fit_reaches_near_zero_loss_on_a_linear_teacher():
    obs, label = _linear_teacher(2048)
    pol, sc, info = imitate.fit_slot(obs, label, [32, 32], epochs=60, seed=5, device="cpu", **FIT)
    with torch.no_grad():
        err = (pol.net(sc(obs, train=False)) - label).pow(2).mean()
    assert float(err) < 1e-3 and float(err) < 0.01 * float(label.var()), float(err)   # near zero: R^2 above 0.99
    assert len(info["loss"]) == 60 and info["loss"][-1] < info["loss"][0]
    again, sc2, _ = imitate.fit_slot(obs, label, [32, 32], epochs=60, seed=5, device="cpu", **FIT)
    assert all(torch.equal(a, b) for a, b in zip(pol.state_dict().values(), again.state_dict().values()))


def test_validation_rmse_per_axis():
    obs, label = _linear_teacher(256)
    copy = imitate.random_copy(1, [8], "cpu", seed=1)
    team = imitate.copy_team(copy, "cpu")
    data = {"obs": obs[:, None], "label": label[:, None], "live": torch.ones(256, 1, dtype=torch.bool),
            "validation": torch.ones(256, dtype=torch.bool)}
    r = imitate.validation_rmse(team, [data], "cpu")
    want = (team.act(obs[:, None])[:, 0] - label).pow(2).mean(0).sqrt()
    assert torch.allclose(torch.tensor(r["per_axis"], dtype=torch.float64), want.double(), atol=1e-6)
    assert r["mean"] == pytest.approx(float(want.mean()), abs=1e-6) and r["rows"] == 256


@pytest.fixture(scope="module")
def copy2():
    """A two-slot copy fitted on synthetic rows, with its stored check states."""
    obs, label = _linear_teacher(512, seed=3)
    data = {"obs": torch.stack([obs, obs.flip(0)], dim=1), "label": torch.stack([label, label.flip(0)], dim=1),
            "live": torch.ones(512, 2, dtype=torch.bool), "validation": torch.zeros(512, dtype=torch.bool)}
    return imitate.fit_copy([data], hidden=[16, 16], epochs=3, seed=9, device="cpu", provenance={"note": "test"},
                            check_states=8, **FIT)


def test_copy_file_round_trip_and_i_load(tmp_path, copy2):
    """I-load: the copy file, loaded through make_models' policy, team_from_modules and the Learner, gives the fit's
    mean actions on the stored check states within 1e-6."""
    path = tmp_path / "copy.pt"
    sha = imitate.save_copy(path, copy2)
    assert sha == exploit.sha256_file(path)
    back = imitate.load_copy(path)
    assert back["hidden"] == [16, 16] and back["provenance"]["note"] == "test"
    obs, want = back["check_obs"], back["check_mean"]
    assert obs.shape == (8, 2, imitate.OBS_DIM) and want.shape == (8, 2, 4)
    team = exploit_train.team_from_modules("guard", back["modules"], back["hidden"], "cpu")
    assert float((team.act(obs) - want).abs().max()) <= 1e-6
    models = make_models(sorted(back["modules"]), back["hidden"], "cpu")
    for i, a in enumerate(sorted(back["modules"])):
        models[a]["policy"].load_state_dict(back["modules"][a]["policy"])
        sc = imitate.scaler_from_state(back["modules"][a]["observation_preprocessor"], "cpu")
        with torch.no_grad():
            got = models[a]["policy"].net(sc(obs[:, i], train=False))
        assert float((got - want[:, i]).abs().max()) <= 1e-6
    check = imitate.i_load_check(back, exploit.load_gates(G2), "cpu", seed=4)
    assert check["status"] == imitate.PASS and check["max_abs"] <= 1e-6, check


def test_i_load_check_catches_a_changed_copy(copy2):
    bad = {**copy2, "check_mean": copy2["check_mean"] + 1e-3}
    assert imitate.i_load_check(bad, exploit.load_gates(G2), "cpu", seed=4)["status"] == imitate.FAIL


def test_epoch_rule():
    assert imitate.epoch_rule({10: 0.105, 20: 0.101, 40: 0.100}) == 10          # exactly 5 % above: within
    assert imitate.epoch_rule({10: 0.1051, 20: 0.101, 40: 0.100}) == 20
    assert imitate.epoch_rule({10: 0.2, 20: 0.2, 40: 0.1}) == 40
    assert imitate.epoch_rule({10: 0.1, 20: 0.1, 40: 0.1}) == 10                # ties: the smallest
    with pytest.raises(ValueError):
        imitate.epoch_rule({10: 0.1, 20: 0.1})                                  # 40 is the stop: required


def test_hidden_rule():
    small, big = (128, 128), (256, 256)
    assert imitate.hidden_rule({small: {"pass": True, "worst_margin": 1}, big: {"pass": True, "worst_margin": 9}}) \
        == [128, 128]
    assert imitate.hidden_rule({small: {"pass": False, "worst_margin": -3}, big: {"pass": True, "worst_margin": 2}}) \
        == [256, 256]
    assert imitate.hidden_rule({small: {"pass": False, "worst_margin": -3}, big: {"pass": False, "worst_margin": -1}}) \
        == [256, 256]
    assert imitate.hidden_rule({small: {"pass": False, "worst_margin": -2}, big: {"pass": False, "worst_margin": -5}}) \
        == [128, 128]
    assert imitate.hidden_rule({small: {"pass": False, "worst_margin": -2}, big: {"pass": False, "worst_margin": -2}}) \
        == [128, 128]                                                           # a tie: the recipe's size
