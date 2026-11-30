import sys, numpy as np, torch
from pathlib import Path
sys.path.insert(0, "source")
from svg_training.ste import skill_net, exploit
path = Path("runs/2026-11-30_ste_ls11r_distil_1p15_strike/skill_net_strike.pt")
pm = skill_net.read_skill_net_meta(path); cfg = exploit.load_game_cfg_file(Path(pm["game_file"]))
net, _ = skill_net.load_skill_net(path, team="strike", skills=list(pm["skills"]), cfg=cfg, device="cpu")
print("in_mean/in_std shape", net.in_mean.shape, net.in_std.shape, "feat_mean", net.feat_mean.shape)
OBS = skill_net.OBS_DIM
for c in range(net.k):
    mean = net.feat_mean[c, OBS:].abs(); std = net.feat_std[c, OBS:]; msk = net.in_mask[c, OBS:] if net.in_mask.dim()==2 else None
    ratio = (mean/std)
    i = int(ratio.argmax())
    print(net.skills[c], "extra feats", mean.numel(), "worst |mean|/std", f"{ratio.max():.1f}", "at", i, f"mean {net.feat_mean[c,OBS+i]:.3g} std {std[i]:.3g}", "min std", f"{std.min():.3g}")
r = (net.in_mean.abs()/net.in_std); print("raw obs worst |mean|/std", f"{r.max():.1f}", "min std", f"{net.in_std.min():.3g}")
