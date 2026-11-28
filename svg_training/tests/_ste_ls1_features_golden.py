"""Writes ``tests/data/ste_ls1_features_pilot_golden.pt``: the LS1-R pilots' own features on a sample of real rows, so
``tests/test_ste_ls1_skill_features.py`` checks that the build's features (``ste/skill_features.py``) are the ones the
pilots flew (task M5 of the LS1-R build, 28 Nov 2026). Not collected by pytest (leading underscore); run once by hand:

    cd svg_training && unset PYTHONPATH && PYTHONPATH=source python tests/_ste_ls1_features_golden.py <runs folder>

Reads (never writes): the pilot library ``records/evidence/2026-11-27_ste_ls1_redesign_pilots/lsr.py`` and the LS1.1
round files ``<runs folder>/2026-11-26_ste_ls11_distil_{guard,strike}/data/round_{0,3}.pt`` (the pilots' rows). Per
team: ``ROWS_PER_ROUND`` rows of round 0 and of round 3 drawn with seed ``SEED`` (the counts of rows with the own drone
out and with a team-mate absent are printed; LS1.1's kept rows happen to hold no drone that is out, and the script does
not filter, so parity on an own-drone-out row is not covered by this fixture). Stored per team: obs [R, 71],
slot [R], the pilot's ``common(obs, slot, team, "R2")`` [R, C2] (R1 is its first C1
columns: R2 only appends) and, for the Strike team, the pilot's ``r3_block`` of strike_sacrifice and strike_converge."""
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
SVG = HERE.parent
sys.path.insert(0, str(SVG / "source"))
import svg_training  # noqa: E402,F401  (this tree's package first: lsr adds another tree's source behind it)

sys.path.insert(0, str(SVG / "records" / "evidence" / "2026-11-27_ste_ls1_redesign_pilots"))
import lsr  # noqa: E402

ROWS_PER_ROUND = 64
SEED = 20261128
OUT = HERE / "data" / "ste_ls1_features_pilot_golden.pt"


def main(runs: Path) -> None:
    g = torch.Generator().manual_seed(SEED)
    out = {"source": "records/evidence/2026-11-27_ste_ls1_redesign_pilots/lsr.py", "seed": SEED}
    for side in ("guard", "strike"):
        obs, slot = [], []
        for r in (0, 3):
            d = torch.load(runs / f"2026-11-26_ste_ls11_distil_{side}/data/round_{r}.pt", map_location="cpu",
                           weights_only=True, mmap=True)
            idx = torch.randperm(d["obs"].shape[0], generator=g)[:ROWS_PER_ROUND].sort().values
            obs.append(d["obs"][idx].clone().float())
            slot.append(d["slot"][idx].clone().long())
            del d
        obs, slot = torch.cat(obs), torch.cat(slot)
        first = 0 if side == "guard" else lsr.PG
        pres = obs[:, 13 + 7 * first + 6: 13 + 7 * (first + lsr.M): 7] > 0.5
        print(side, "rows", obs.shape[0], "out", int((obs[:, 12] < 0.5).sum()),
              "a mate absent", int(((~pres).sum(-1) > 1).sum()))
        entry = {"obs": obs, "slot": slot, "r2": lsr.common(obs, slot, side, "R2")}
        if side == "strike":
            for skill in ("strike_sacrifice", "strike_converge"):
                entry[f"r3_{skill}"] = lsr.r3_block(obs, slot, skill)
        out[side] = entry
    torch.save(out, OUT)
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
