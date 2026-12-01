"""Scratch probe 2 (not of record): (a) a late-switch Strike script (level until near the zone, then to the band edge);
(b) the same cells with a slow vertical response (tau_z and acc_max_z set to the horizontal fit's values)."""
import sys, time, torch
sys.path.insert(0, sys.argv[1])
from probe import ZS
from svg_training.core.game_config import load_game_cfg
from svg_training.core.game import SvgGame
from svg_training.core.play import play_match
from svg_training.core.rewards import GUARD_WIN
from svg_training.opponents import scripted as S
from svg_training.opponents.scripted import make_strategy, steer, STEER_RAMP_M, BAND_INSET_M
from svg_training.core.observations import ObsView
V = ObsView()
LATE_M = 0.9          # switch when this close to the zone edge (plan view)

class StrikeLate(S._Strike):
    TOP = False
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        lo, hi = self.cfg.arena.height_band_m
        self.edge = hi - BAND_INSET_M if self.TOP else lo + BAND_INSET_M
    def act(self, obs):
        p = obs[..., V.own_pos][..., :2]
        xy = steer(-p)
        r = obs[..., V.zone_radius]
        near = p.norm(dim=-1) < r + LATE_M
        z = obs[..., 2]
        target = torch.where(near, torch.full_like(z, self.edge), torch.full_like(z, 1.2))
        vz = ((target - z) / STEER_RAMP_M).clamp(-1.0, 1.0)
        xy = xy * (1.0 - vz ** 2).clamp(min=0.0).sqrt()[..., None]
        a = torch.cat((xy, vz[..., None], torch.zeros_like(vz[..., None])), -1)
        return a * obs[..., V.alive:V.alive + 1]
class StrikeLateHigh(StrikeLate):
    TOP = True
EXTRA = {"strike_late_low": StrikeLate, "strike_late_high": StrikeLateHigh}

def main():
    game_file = sys.argv[2]; n = int(sys.argv[3])
    cfg, _ = load_game_cfg(game_file, use_local=False)
    for c in sys.argv[4:]:
        size, gname, sname = c.split(":")
        g, s = map(int, size.split("v"))
        game = SvgGame(cfg, n, g, s, device="cpu", seed=110000)
        guard = ZS[gname]("guard", cfg, n, "cpu", 110101) if gname in ZS else make_strategy(gname, "guard", cfg, n, "cpu", 110101)
        strike = EXTRA[sname]("strike", cfg, n, "cpu", 110202) if sname in EXTRA else make_strategy(sname, "strike", cfg, n, "cpu", 110202)
        t = time.time(); r = play_match(game, guard, strike)
        held = int((r.outcome == GUARD_WIN).sum()); fin = int((r.outcome != 0).sum())
        print(f"[{game_file.split('/')[-1]}] {size} {gname} v {sname}: held {held}/{fin}, closest3d min {float(r.closest_cross_3d_m.min()):.3f} m, nonfinite {int(r.nonfinite_actions.sum())}, {time.time()-t:.0f} s", flush=True)
main()
