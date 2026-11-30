"""Section 2 step 2 of LS1R_BUILD_1P15_PLAN.md (scratch, CPU, not of record): one per-skill fit on this check's 1.15 m
rows with the pilots' exact fit (lsr.fit_skill: 3x128, Linear + ELU, Adam, 2 % warm-up, cosine 1e-3 to 1e-5, own-row
weight 2, masked per-skill loss, batch 8,192, 40,000 steps); 1,000,000 training rows of round 0 and 1,000,000 of round 3
from games with game % 5 != 0 (lsr.load_rows, held-out game % 5 == 0). The pilots' s1fit.py, repointed.

usage (from svg_training/):
  fit2.py <tag> <side> <skill> <rung> [--seed 150003] [--steps 40000] [--n-train 1000000] [--rounds 0,3]
--rounds (step one of the FAIL row: 0,3,4): 1,000,000 training rows from each round listed; default 0,3 (unchanged).
The screen stays the 4.3 screen r7 on rounds 0 and 3 (comparable to the check's fits); with other rounds the json
also records the screen pooled over every listed round (screen_rmse_all_rounds) and each round's row marks.
Writes <run>/nets/<tag>.pt and <run>/s1/<tag>.json (row marks per round, the eligibility screen, timing).
--steps/--n-train other than the defaults are for the tiny test only (the json records them)."""
import argparse
import json
import time

import torch

import lsr

ap = argparse.ArgumentParser()
ap.add_argument("tag"); ap.add_argument("side"); ap.add_argument("skill"); ap.add_argument("rung")
ap.add_argument("--seed", type=int, default=150003); ap.add_argument("--steps", type=int, default=40000)
ap.add_argument("--n-train", type=int, default=1_000_000); ap.add_argument("--out", default=str(lsr.RUN))
ap.add_argument("--rounds", default="0,3")
ap.add_argument("--hidden", default="128,128,128")   # B test (owner R61, 30 Nov): 256,256,256
ap.add_argument("--threads", type=int, default=6)
ap.add_argument("--device", default="cpu")           # B test on the GPU (owner "go", 30 Nov): cuda
a = ap.parse_args()
ROUNDS = tuple(int(x) for x in a.rounds.split(","))
assert 0 in ROUNDS and 3 in ROUNDS and len(set(ROUNDS)) == len(ROUNDS), ROUNDS
assert a.rung in ("R2", "R3")
HIDDEN = [int(x) for x in a.hidden.split(",")]
torch.set_num_threads(a.threads)
from pathlib import Path  # noqa: E402
OUT = Path(a.out)
(OUT / "nets").mkdir(parents=True, exist_ok=True); (OUT / "s1").mkdir(parents=True, exist_ok=True)
t0 = time.time()
train, held = lsr.load_rows(a.side, n_train=a.n_train, rounds=ROUNDS)
print(f"[{a.tag}] {a.side} {a.skill} {a.rung} hidden {a.hidden} steps {a.steps} seed {a.seed} device {a.device} cos batch 8192: "
      f"{train['obs'].shape[0]} training rows (data {lsr.DATA}), held-out rows "
      f"{ {r: int(h['obs'].shape[0]) for r, h in held.items()} }, loaded in {time.time() - t0:.0f} s", flush=True)
assert bool((train["game"] % 5 != 0).all()), "a training row from a held-out game"
net, secs = lsr.fit_skill(train, a.side, a.skill, a.rung, hidden=HIDDEN, steps=a.steps, seed=a.seed,
                          schedule="cos", batch=8192, own_weight=2.0, device=a.device, log=lambda s: print(f"[{a.tag}] {s}", flush=True))
k = lsr.SKILLS[a.side].index(a.skill)
mask = net.out_mask
del train
outs = {r: lsr.skill_out(net, held[r]["obs"], held[r]["slot"], a.side, a.skill, a.rung) for r in ROUNDS}
marks = {r: lsr.row_marks(outs[r], held[r], k, a.skill, mask) for r in ROUNDS}
screen = lsr.screen_value(outs[0], outs[3], held, k, mask)
screen_all = None
if ROUNDS != (0, 3):
    errs = []
    for r in ROUNDS:
        h = held[r]; sel = (h["flown"] == k) & (h["obs"][:, 12] > 0.5)
        errs.append(outs[r][sel] - h["label"][sel, k])
    e = torch.cat(errs)
    screen_all = max(float(e[:, c].pow(2).mean().sqrt()) for c in range(4) if mask[c] > 0)
torch.save(net, OUT / "nets" / f"{a.tag}.pt")
res = {"tag": a.tag, "side": a.side, "skill": a.skill, "rung": a.rung, "hidden": a.hidden, "steps": a.steps,
       "seed": a.seed, "device": a.device, "schedule": "cos", "batch": 8192, "n_train_per_round": a.n_train, "data": str(lsr.DATA),
       "fit_seconds": secs, "screen_rmse": screen, "eligible": screen <= 0.10,
       "marks": {str(r): m for r, m in marks.items()}}
if ROUNDS != (0, 3):
    res["rounds"] = list(ROUNDS); res["screen_rmse_all_rounds"] = screen_all
json.dump(res, open(OUT / "s1" / f"{a.tag}.json", "w"), indent=1)
for r in ROUNDS:
    m = marks[r]
    print(f"[{a.tag}] round {r} ({m['rows']} rows): r2 bias {[round(x, 4) for x in m['r2_bias']]} r3 turn "
          f"{m['r3_turn_deg']:.2f} deg r4 scale {m['r4_scale']:.4f} r5 {[round(x, 4) for x in m['r5_rmse_debiased']]} "
          f"r6 {m['r6_tail']:.4f} r7 {[round(x, 4) for x in m['r7_rmse']]}", flush=True)
print(f"[{a.tag}] screen {screen:.4f} -> {'eligible' if screen <= 0.10 else 'NOT eligible'}"
      + ("" if screen_all is None else f" (pooled over rounds {a.rounds}: {screen_all:.4f})")
      + f"; fit {secs:.0f} s; total {time.time() - t0:.0f} s", flush=True)
