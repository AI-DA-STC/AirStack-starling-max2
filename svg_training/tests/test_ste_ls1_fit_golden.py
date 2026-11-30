"""Route 3, LS1-R build merge M6a: the build's fit (``ste/distil.py``: ``initial_net``, ``feature_stats``, ``fit``) is
the 1.15 m check's fit (``lsr.fit_skill``, the fit that passed the check and its B test; plan
ste_learning/drafts/LS1R_BUILD_1P15_PLAN.md section 2, brief M6a section 1), against
``tests/data/ste_ls1_fit_pilot_golden.pt`` (written by ``tests/_ste_ls1_fit_golden.py`` from the check's own code on 512
rows a team of the check's 1.15 m rows, small sizes in two size groups per team).

1. The initial weights: per skill an ``nn.Linear(d_k, h)`` chain drawn under ``torch.manual_seed(seed)``, in skill order,
   as ``fit_skill`` draws it: every hidden layer and the used part of the first and last layers bit for bit; the first
   layer's rows past the skill's width and the last layer's unused vz column 0 (the pilots have a 2-wide last layer
   except strike_high and strike_low; the build's is 3 wide, the mask zeroes vz).
2. The normaliser: per skill and column the training rows' mean and unbiased std (floored) within ``STATS_TOL``
   (float64 sums against the pilot's float32 ``mean``, ``std``), and the raw columns (all 0 or 1 in the rows) equal.
3. The loss of every step: the same index stream (one CPU generator per size group seeded with the fit seed), the
   schedule, the masked loss with the own-row weight; every golden skill's loss within ``LOSS_TOL`` of the pilot's at
   each of the 200 steps; the final weights within ``FINAL_TOL``, but the first-layer rows of the columns that are
   constant in the rows (zone radius, arena size, an absent slot, the stand-off radius): the pilot's float32 mean leaves a residue of about 1e-8 there,
   so its Adam moves those weights by about lr a step on a gradient of that size, where the build's float64 mean gives
   exactly 0 and no move; their input is 0 (build) or about 1e-6 (pilot), so the loss is the same.

The fixture's sizes are small (two size groups); the fit's settings are the check's (lr, lr_final, warm-up 2 %, own-row
weight 2, fit seed 150003) but 200 steps at batch 256. CPU only."""
import pytest
import torch

import _ste_ls1 as h
from _torch_threads import default_torch_threads  # noqa: F401  (autouse: CPU numerics at the default thread count)
from svg_training.ste import distil, exploit, skill_net

GOLDEN = h.ROOT / "tests" / "data" / "ste_ls1_fit_pilot_golden.pt"
SKILLS_1P15 = h.ROOT / "configs" / "ste_ls1" / "skills_gates_1p15.toml"
STATS_TOL = 1e-6           # float64 sums against the pilot's float32 reductions (relative to max(1, |value|))
LOSS_TOL = 1e-5            # the brief's: per-step loss within 1e-5 (absolute; the losses lie in 0.02 to 0.7)
FINAL_TOL = 1e-4           # the final weights after 200 Adam steps
SIDES = ("guard", "strike")


@pytest.fixture(scope="module")
def golden():
    return torch.load(GOLDEN, weights_only=True)


@pytest.fixture(scope="module")
def sg():
    return exploit.load_gates(SKILLS_1P15)


def _rows(entry) -> distil.Rows:
    r = entry["obs"].shape[0]
    zeros = torch.zeros(r, dtype=torch.long)
    return distil.Rows(obs=entry["obs"], slot=entry["slot"], label=entry["label"], flown=entry["flown"],
                       n_live=zeros.to(torch.int8), held=zeros.to(torch.int16), mode=zeros.to(torch.int8),
                       net_flown=zeros.bool(), near_switch=zeros.bool(), round=zeros.to(torch.int8),
                       game=zeros.to(torch.int32), episode=zeros.to(torch.int32), tick=zeros.to(torch.int16),
                       opponent=zeros.to(torch.int8), team_size=3)


def _net(golden, sg, side):
    entry = golden[side]
    cfg = exploit.variant_cfg(sg, "base")
    spec = distil.cells.cell_spec(sg, side)
    assert list(spec.players) == entry["skills"]
    net_cfg = {"hidden": entry["hidden"], "rung": entry["rung"], "zeroed_inputs": [6, 7, 10, 11]}
    mask = distil.out_mask_from_labels(entry["label"])
    return distil.initial_net(spec, cfg, net_cfg, golden["fit"]["seed"], out_mask=mask), mask


def _skill_layers(net, k):
    """[(weight [n_in, n_out], bias [n_out])] of skill k's own layers, from its size group's stack."""
    g = next(i for i, grp in enumerate(net.groups) if net.skills[k] in grp)
    i = net.groups[g].index(net.skills[k])
    return [(layer.weight[i], layer.bias[i, 0]) for layer in net.group_stack(g)
            if isinstance(layer, skill_net.StackedLinear)]


def _pilot_layers(state):
    names = sorted({k.rsplit(".", 1)[0] for k in state if k.startswith("mlp.")}, key=lambda n: int(n.split(".")[1]))
    return [(state[f"{n}.weight"].t(), state[f"{n}.bias"]) for n in names]


@pytest.mark.parametrize("side", SIDES)
def test_the_initial_weights_are_the_pilots(golden, sg, side):
    net, mask = _net(golden, sg, side)
    for skill, g in golden[side]["golden"].items():
        k = net.skills.index(skill)
        d_k = net.features.widths[k]
        mine, pilot = _skill_layers(net, k), _pilot_layers(g["init"])
        assert len(mine) == len(pilot)
        (w0, b0), (p0, q0) = mine[0], pilot[0]
        assert p0.shape[0] == d_k and torch.equal(w0[:d_k], p0) and torch.equal(b0, q0), skill
        assert bool((w0[d_k:] == 0).all())
        for (w, b), (p, q) in zip(mine[1:-1], pilot[1:-1]):
            assert torch.equal(w, p) and torch.equal(b, q), skill
        (wl, bl), (pl, ql) = mine[-1], pilot[-1]
        out = pl.shape[1]
        assert out == (3 if bool(mask[k, 2]) else 2), skill
        assert torch.equal(wl[:, :out], pl) and torch.equal(bl[:out], ql), skill
        assert bool((wl[:, out:] == 0).all()) and bool((bl[out:] == 0).all())
    assert torch.equal(net.out_mask, mask.float())


def test_without_a_mask_the_start_keeps_every_channel(golden, sg):
    """C4's network (``initial_net`` with no mask): the mask all ones, so every last layer is drawn 3 wide."""
    entry = golden["strike"]
    spec = distil.cells.cell_spec(sg, "strike")
    net = distil.initial_net(spec, exploit.variant_cfg(sg, "base"), {"hidden": entry["hidden"], "rung": entry["rung"],
                                                                   "zeroed_inputs": [6, 7, 10, 11]}, 150003)
    assert torch.equal(net.out_mask, torch.ones(net.k, skill_net.COMMAND_DIM))
    for k in range(net.k):
        wl, bl = _skill_layers(net, k)[-1]
        assert bool((wl[:, 2] != 0).any()) and bool(bl[2] != 0)


@pytest.mark.parametrize("side", SIDES)
def test_the_normaliser_is_the_pilots(golden, sg, side):
    net, _ = _net(golden, sg, side)
    mean, std, raw = distil.feature_stats(net, _rows(golden[side]), "cpu")
    floor = golden["fit"]["std_floor"]
    for skill, g in golden[side]["golden"].items():
        k = net.skills.index(skill)
        d_k = net.features.widths[k]
        init = g["init"]
        assert torch.equal(raw[k, :d_k], init["raw"]), skill
        assert bool(raw[k, d_k:].all())                                   # the padding: all 0, left raw
        for mine, want in ((mean[k, :d_k], init["mean"]), (std[k, :d_k].clamp(min=floor), init["std"])):
            scale = want.abs().clamp(min=1.0)
            assert float(((mine - want).abs() / scale).max()) <= STATS_TOL, skill


@pytest.mark.parametrize("side", SIDES)
def test_every_step_loss_is_the_pilots(golden, sg, side):
    net, _ = _net(golden, sg, side)
    f = golden["fit"]
    seen = {}

    def record(group, step, losses):
        for skill, value in zip(group, losses):
            seen.setdefault(skill, []).append(value)

    out = distil.fit(net, _rows(golden[side]), 1, f["lr"], f["batch"], f["seed"], "cpu", std_floor=f["std_floor"],
                     lr_final=f["lr_final"], warmup_share=f["warmup_share"], own_row_weight=f["own_row_weight"],
                     steps=f["steps"], record=record)
    assert set(out["steps"].values()) == {f["steps"]}
    _, std, raw = distil.feature_stats(net, _rows(golden[side]), "cpu")
    for skill, g in golden[side]["golden"].items():
        got = torch.tensor(seen[skill], dtype=torch.float64)
        assert got.shape == g["loss"].shape
        worst = float((got - g["loss"]).abs().max())
        assert worst <= LOSS_TOL, (skill, worst)
        k = net.skills.index(skill)
        constant = (std[k] == 0) & ~raw[k]                                # normalised, yet constant in the rows
        for layer, ((w, b), (p, q)) in enumerate(zip(_skill_layers(net, k), _pilot_layers(g["final"]))):
            n_in, n_out = p.shape
            keep = ~constant[:n_in] if layer == 0 else torch.ones(n_in, dtype=torch.bool)
            assert float((w[:n_in, :n_out][keep] - p[keep]).abs().max()) <= FINAL_TOL, skill
            assert float((b[:n_out] - q).abs().max()) <= FINAL_TOL, skill
