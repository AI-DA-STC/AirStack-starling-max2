"""Scratch probe (not of record): height-matching variants of the existing Guard scripts in the blocking game.
Each Guard adds a vertical command towards the height of the Strike drone it marks (mark/mirror: its marked drone;
field: the nearest Strike drone in plan view), vertical first (as strike_high does), xy scaled by sqrt(1 - vz^2)."""
import sys, time, torch
from svg_training.core.game_config import load_game_cfg
from svg_training.core.game import SvgGame
from svg_training.core.play import play_match
from svg_training.core.rewards import GUARD_WIN
from svg_training.opponents import scripted as S
from svg_training.opponents.scripted import make_strategy, _slots, STEER_RAMP_M
from svg_training.core.observations import ObsView, SLOT
V = ObsView()

def strike_rel_z(obs, cfg):
    start = V.SLOTS_FROM + SLOT * cfg.pad_guards
    s = obs[..., start:start + SLOT * cfg.pad_strikes].reshape(*obs.shape[:2], cfg.pad_strikes, SLOT)
    return s[..., 2], s[..., 0:2], s[..., 6] > 0.5          # rel z [N,G,S], rel xy, present

def with_height(base_cls, pick):
    class Z(base_cls):
        def act(self, obs):
            a = super().act(obs)
            rz, rxy, pres = strike_rel_z(obs, self.cfg)
            g = obs.shape[1]
            if pick == "marked":
                n_live = pres.sum(-1)
                rank = torch.arange(g, device=obs.device)[None, :] % n_live.clamp(min=1)
                one = pres & ((pres.cumsum(-1) - 1) == rank[..., None])
            else:   # nearest in plan view
                d = rxy.norm(dim=-1).masked_fill(~pres, float("inf"))
                one = torch.nn.functional.one_hot(d.argmin(-1), pres.shape[-1]).bool() & pres
            dz = (rz * one.to(rz.dtype)).sum(-1)
            vz = (dz / STEER_RAMP_M).clamp(-1.0, 1.0) * pres.any(-1)
            xy = a[..., :2] * (1.0 - vz ** 2).clamp(min=0.0).sqrt()[..., None]
            out = torch.cat((xy, vz[..., None], a[..., 3:]), -1)
            return out * obs[..., V.alive:V.alive + 1]
    Z.__name__ = base_cls.__name__ + "Z"
    return Z

ZS = {"guard_mirror_z": with_height(S.GuardMirror, "marked"), "guard_field_z": with_height(S.GuardField, "nearest"),
      "guard_mark_edge_z": with_height(S.GuardMarkEdge, "marked")}

def main():
    cfg, _ = load_game_cfg("configs/ste_l2/ratio_1p15_tag_off.toml", use_local=False)
    n = int(sys.argv[1]); cells = [c.split(":") for c in sys.argv[2:]]
    for size, gname, sname in cells:
        g, s = int(size.split("v")[0]), int(size.split("v")[1])
        game = SvgGame(cfg, n, g, s, device="cpu", seed=110000)
        guard = ZS[gname]("guard", cfg, n, "cpu", 110101) if gname in ZS else make_strategy(gname, "guard", cfg, n, "cpu", 110101)
        strike = make_strategy(sname, "strike", cfg, n, "cpu", 110202)
        t = time.time()
        r = play_match(game, guard, strike)
        held = int((r.outcome == GUARD_WIN).sum()); fin = int((r.outcome != 0).sum())
        print(f"{size} {gname} v {sname}: held {held}/{fin} games ({n} slots), closest3d min {float(r.closest_cross_3d_m.min()):.3f} m, "
              f"breach {int(r.rule_breach.sum())}, nonfinite {int(r.nonfinite_actions.sum())}, {time.time()-t:.0f} s", flush=True)

if __name__ == "__main__":
    main()
