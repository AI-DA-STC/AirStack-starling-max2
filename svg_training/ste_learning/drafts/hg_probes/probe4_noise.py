"""Scratch probe 4 (not of record, 1 Dec 2026, advisor reproduction): the blocking game with tier 1 nominal estimate error
on (noise_estimate.toml: commander reads the estimate; noise_true.toml: commander reads the true state), 200 games a cell,
T114 seeds. Run from svg_training/: PYTHONPATH=source python ste_learning/drafts/hg_probes/probe4_noise.py <toml> 200 2v1:guard_mirror:strike_straight ..."""
import sys, time, torch
sys.path.insert(0, "ste_learning/drafts/hg_probes")
from probe import ZS
from svg_training.core.game_config import load_game_cfg
from svg_training.core.game import SvgGame
from svg_training.core.play import play_match
from svg_training.core.rewards import GUARD_WIN
from svg_training.opponents.scripted import make_strategy
torch.set_num_threads(4)
gf = sys.argv[1]; n = int(sys.argv[2])
cfg, _ = load_game_cfg(gf, use_local=False)
print("est", cfg.estimate_error, flush=True)
for c in sys.argv[3:]:
    size, gname, sname = c.split(":"); g, s = map(int, size.split("v"))
    game = SvgGame(cfg, n, g, s, device="cpu", seed=110000)
    guard = ZS[gname]("guard", cfg, n, "cpu", 110101) if gname in ZS else make_strategy(gname, "guard", cfg, n, "cpu", 110101)
    strike = make_strategy(sname, "strike", cfg, n, "cpu", 110202)
    t = time.time(); r = play_match(game, guard, strike)
    print(f"[{gf.split('/')[-1]}] {size} {gname} v {sname}: held {int((r.outcome == GUARD_WIN).sum())}/{int((r.outcome != 0).sum())}, closest3d min {float(r.closest_cross_3d_m.min()):.3f}, {time.time()-t:.0f}s", flush=True)
