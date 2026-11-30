"""Writes ``tests/data/ste_ls1_fit_pilot_golden.pt``: the 1.15 m check's own fit (``lsr.fit_skill``, the fit that passed
the check and its B test) on a small fixture of the check's rows, so ``tests/test_ste_ls1_fit_golden.py`` checks that
the build's fit (``ste/distil.py``, LS1-R build merge M6a) is the same fit: initial weights, normaliser and the loss
of every step. Not collected by pytest (leading underscore); run once by hand:

    cd svg_training && unset PYTHONPATH && PYTHONPATH=source python tests/_ste_ls1_fit_golden.py <runs folder>

Reads (never writes): the check's library ``records/evidence/2026-11-28_ste_ls1r_check_1p15/code/lsr.py`` and the
check's 1.15 m rows ``<runs folder>/2026-11-28_ste_ls1r_check_1p15/data/{guard,strike}/round_{0,3}.pt``. Per team:
``ROWS_PER_ROUND`` rows of round 0 and of round 3 drawn with seed ``SEED``; every skill of ``GOLDEN`` fitted by
``lsr.fit_skill`` itself (CPU, ``STEPS`` steps, batch ``BATCH``, the check's lr, cosine schedule, 2 % warm-up and
own-row weight; fit seed ``FIT_SEED``) at the small sizes of ``HIDDEN`` (two size groups per team, as the B result's
3x256 and 3x128 groups). The loss of every step is read from ``Tensor.backward`` (the loop calls it once per step on
its scalar loss) and the initial weights from ``SkillMLP.__init__``: ``fit_skill`` runs unchanged. Stored per team:
the rows (obs, slot, label, flown), the per-skill sizes and rungs, and per golden skill the pilot's initial state
(weights, mean, std, raw columns), the loss of every step and the final state. No path is stored."""
import os
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
SVG = HERE.parent
sys.path.insert(0, str(SVG / "source"))
import svg_training  # noqa: E402,F401  (this tree's package first: lsr adds another tree's source behind it)

ROWS_PER_ROUND = 256
SEED = 20261130
FIT_SEED = 150003                     # the check's fit seed (fit2.py default)
STEPS = 200
BATCH = 256
BIG, SMALL = [12, 12, 12], [8, 8, 8]  # stand-ins for the B result's 3x256 and 3x128 (small: a small file)
HIDDEN = {
    "guard": {"guard_parked_centre": SMALL, "guard_parked_ring": SMALL, "guard_mark_edge": BIG, "guard_mirror": BIG,
              "guard_field": SMALL},
    "strike": {"strike_straight": SMALL, "strike_flank": SMALL, "strike_high": SMALL, "strike_low": SMALL,
               "strike_sacrifice": SMALL, "strike_converge": BIG},
}
RUNGS = {"guard": {s: "R2" for s in HIDDEN["guard"]},
         "strike": {s: ("R3" if s in ("strike_sacrifice", "strike_converge") else "R2") for s in HIDDEN["strike"]}}
GOLDEN = {"guard": ["guard_mirror", "guard_field", "guard_parked_ring"],
          "strike": ["strike_converge", "strike_sacrifice", "strike_high"]}
OUT = HERE / "data" / "ste_ls1_fit_pilot_golden.pt"


def fit_one(lsr, train, side, skill):
    """``lsr.fit_skill`` unchanged, with the loss of every step and the initial state captured."""
    losses, init = [], {}
    backward, mlp_init = torch.Tensor.backward, lsr.SkillMLP.__init__

    def record(self, *a, **k):
        losses.append(float(self.detach()))
        return backward(self, *a, **k)

    def capture(self, *a, **k):
        mlp_init(self, *a, **k)
        init.update({k_: v.detach().clone() for k_, v in self.state_dict().items()})

    torch.Tensor.backward, lsr.SkillMLP.__init__ = record, capture
    try:
        net, _ = lsr.fit_skill(train, side, skill, RUNGS[side][skill], hidden=HIDDEN[side][skill], steps=STEPS,
                               seed=FIT_SEED, schedule="cos", batch=BATCH, own_weight=2.0, log=lambda s: None,
                               device="cpu")
    finally:
        torch.Tensor.backward, lsr.SkillMLP.__init__ = backward, mlp_init
    assert len(losses) == STEPS, len(losses)
    return {"init": init, "loss": torch.tensor(losses, dtype=torch.float64),
            "final": {k: v.detach().clone() for k, v in net.state_dict().items()}}


def main(runs: Path) -> None:
    os.environ["LSR_DATA"] = str(runs / "2026-11-28_ste_ls1r_check_1p15" / "data")
    sys.path.insert(0, str(SVG / "records" / "evidence" / "2026-11-28_ste_ls1r_check_1p15" / "code"))
    import lsr  # noqa: E402
    torch.set_num_threads(4)
    g = torch.Generator().manual_seed(SEED)
    out = {"source": "records/evidence/2026-11-28_ste_ls1r_check_1p15/code/lsr.py (fit_skill)", "seed": SEED,
           "fit": {"steps": STEPS, "batch": BATCH, "lr": 1e-3, "lr_final": 1e-5, "warmup_share": 0.02,
                   "own_row_weight": 2.0, "seed": FIT_SEED, "std_floor": 0.01}}
    for side in ("guard", "strike"):
        parts = {k: [] for k in ("obs", "slot", "label", "flown")}
        for r in (0, 3):
            d = torch.load(Path(os.environ["LSR_DATA"]) / side / f"round_{r}.pt", map_location="cpu",
                           weights_only=True, mmap=True)
            idx = torch.randperm(d["obs"].shape[0], generator=g)[:ROWS_PER_ROUND].sort().values
            for k in parts:
                parts[k].append(d[k][idx].clone())
            del d
        train = {k: torch.cat(v) for k, v in parts.items()}
        train["obs"], train["slot"], train["flown"] = train["obs"].float(), train["slot"].long(), train["flown"].long()
        entry = {**train, "skills": list(lsr.SKILLS[side]), "hidden": HIDDEN[side], "rung": RUNGS[side],
                 "golden": {}}
        for skill in GOLDEN[side]:
            entry["golden"][skill] = fit_one(lsr, train, side, skill)
            print(side, skill, "loss first / last", float(entry["golden"][skill]["loss"][0]),
                  float(entry["golden"][skill]["loss"][-1]), flush=True)
        out[side] = entry
    torch.save(out, OUT)
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
