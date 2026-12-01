"""Scratch probe 3 (not of record): guard_mirror / guard_field with fixed height layers: Guard i holds 0.85 m (even i) or
1.45 m (odd i), vertical first. No tracking of the Strike drone's height."""
import sys, time, torch
from svg_training.core.game_config import load_game_cfg
from svg_training.core.game import SvgGame
from svg_training.core.play import play_match
from svg_training.core.rewards import GUARD_WIN
from svg_training.opponents import scripted as S
from svg_training.opponents.scripted import make_strategy, STEER_RAMP_M
from svg_training.core.observations import ObsView
V = ObsView()
def layers(base):
    class L(base):
        def act(self, obs):
            a = super().act(obs)
            g = obs.shape[1]
            tz = torch.where(torch.arange(g) % 2 == 0, 0.85, 1.45).to(obs.dtype)[None]
            vz = ((tz - obs[..., 2]) / STEER_RAMP_M).clamp(-1.0, 1.0)
            xy = a[..., :2] * (1.0 - vz ** 2).clamp(min=0.0).sqrt()[..., None]
            return torch.cat((xy, vz[..., None], a[..., 3:]), -1) * obs[..., V.alive:V.alive + 1]
    return L
ZS = {"guard_mirror_layers": layers(S.GuardMirror), "guard_field_layers": layers(S.GuardField)}
cfg, _ = load_game_cfg("configs/ste_l2/ratio_1p15_tag_off.toml", use_local=False)
n = int(sys.argv[1])
for c in sys.argv[2:]:
    size, gname, sname = c.split(":"); g, s = map(int, size.split("v"))
    game = SvgGame(cfg, n, g, s, device="cpu", seed=110000)
    r = play_match(game, ZS[gname]("guard", cfg, n, "cpu", 110101), make_strategy(sname, "strike", cfg, n, "cpu", 110202))
    print(f"{size} {gname} v {sname}: held {int((r.outcome == GUARD_WIN).sum())}/{int((r.outcome != 0).sum())}", flush=True)
