"""STE task L2.8b (owner ruling R70 point 2): the height scripts. Spec: ste_learning/drafts/HG_TASK_PLAN.md, section
"L2.8b Height scripts".

Three Guard scripts fly their parent's horizontal path and climb or descend to the height of the Strike drone the parent
steers towards (``guard_mirror_z``, ``guard_mark_edge_z``: the parent's marked drone; ``guard_field_z``: the nearest
Strike drone in plan view). Two Strike scripts fly ``strike_straight`` level and go to a band edge only when a live
Guard drone is close or the zone is near (``strike_late_low``, ``strike_late_high``). The vertical command is
``scripted._StrikeHeight``'s: vz = clamp(dz / STEER_RAMP_M, -1, 1), vertical first (the horizontal part scaled by
sqrt(1 - vz^2)), yaw rate 0; no deadband (a deadband would leave a height gap). With the Starling layer off (a 2-D game)
each script returns exactly its parent's action; drones that are out get zeros.

Why a module of its own, not appended to ``scripted.py`` as the plan said: the LS1 skill-net files and gate files
(``configs/ste_ls1/*.toml`` ``scripted_sha256``, ``ste/skill_net.scripted_sha256``) pin the bytes of ``scripted.py``,
so any edit there, even an append, makes the LS1 pipeline refuse its frozen files. ``scripted.py`` is unchanged; this
module adds its five names to ``scripted.REGISTRY`` when the package is imported (``opponents/__init__.py``). The picks
are the parents' own expressions, repeated here (``_marked_pick``, ``_nearest_pick``); tests check them against the
parents bit for bit."""
from __future__ import annotations

import torch
from torch import Tensor

from ..core.game_config import GameCfg
from ..core.observations import SLOT
from .scripted import (BAND_INSET_M, REGISTRY, STEER_RAMP_M, GuardField, GuardMarkEdge, GuardMirror, StrikeFlank,
                       _Guard, _pack, _slots, _Strike, _V, steer)

LATE_SWITCH_M = 0.9      # strike_late_*: switch height when nearer the zone edge than this, plan view (PROPOSED, R70 plan v2;
                         # the scratch probe's value)


def _strike_rel_z_m(obs: Tensor, cfg: GameCfg) -> Tensor:
    """[N, M, S] each Strike slot's height relative to the own drone (slot field 2, m; 0 where absent)."""
    start = _V.SLOTS_FROM + SLOT * cfg.pad_guards
    return obs[..., start:start + SLOT * cfg.pad_strikes].reshape(*obs.shape[:2], cfg.pad_strikes, SLOT)[..., 2]


def _vertical_first(xy: Tensor, vz: Tensor, obs: Tensor) -> Tensor:
    """xy [N, M, 2], vz [N, M] in [-1, 1] -> actions [N, M, 4]: xy scaled by sqrt(1 - vz^2), yaw rate 0; out drones zero."""
    xy = xy * (1.0 - vz ** 2).clamp(min=0.0).sqrt()[..., None]
    a = torch.cat((xy, vz[..., None], torch.zeros_like(vz[..., None])), dim=-1)
    return a * obs[..., _V.alive:_V.alive + 1]


def _marked_pick(obs: Tensor, cfg: GameCfg) -> tuple[Tensor, Tensor]:
    """The parent's mark (``scripted._Guard._marked``): Guard i marks live Strike drone (i mod S_live) in slot order.
    Returns (one-hot over the Strike slots [N, G, S] bool, found [N, G] bool)."""
    _, _, pres = _slots(obs, cfg.pad_guards, cfg.pad_strikes)
    n_live = pres.sum(-1)
    rank = torch.arange(obs.shape[1], device=obs.device)[None, :] % n_live.clamp(min=1)
    return pres & ((pres.cumsum(-1) - 1) == rank[..., None]), n_live > 0


def _nearest_pick(obs: Tensor, cfg: GameCfg) -> tuple[Tensor, Tensor]:
    """The parent's pull target (``scripted.GuardField``): the Strike drone nearest in plan view (argmin over the present
    slots). Returns (one-hot [N, G, S] bool, found [N, G] bool)."""
    rp, _, pres = _slots(obs, cfg.pad_guards, cfg.pad_strikes)
    near = rp.norm(dim=-1).masked_fill(~pres, float("inf")).argmin(-1)
    return torch.nn.functional.one_hot(near, cfg.pad_strikes).bool() & pres, pres.any(-1)


class _GuardHeight(_Guard):
    """The parent's action (PARENT) plus a vertical command to the height of the Strike drone the parent steers towards
    (PICK), clamped to the band inset (lo + BAND_INSET_M to hi - BAND_INSET_M); vertical first. No live Strike drone:
    vz 0."""
    PARENT: type = _Guard
    PICK = staticmethod(_marked_pick)

    def __init__(self, team: str, cfg: GameCfg, num_games: int, device, seed: int = 0):
        super().__init__(team, cfg, num_games, device, seed)
        lo, hi = cfg.arena.height_band_m
        self.z_min_m, self.z_max_m = lo + BAND_INSET_M, hi - BAND_INSET_M
        self.three_d = cfg.starling.enabled is True       # a Python bool from the config, read once

    def act(self, obs: Tensor) -> Tensor:
        a = self.PARENT.act(self, obs)
        if not self.three_d:
            return a
        pick, found = self.PICK(obs, self.cfg)
        own_z = obs[..., 2]                                                          # [N, G] world m
        rel_z = (_strike_rel_z_m(obs, self.cfg) * pick.to(obs.dtype)).sum(-1)
        z_target = (own_z + rel_z).clamp(self.z_min_m, self.z_max_m)
        vz = ((z_target - own_z) / STEER_RAMP_M).clamp(-1.0, 1.0) * found
        return _vertical_first(a[..., :2], vz, obs)


class GuardMirrorZ(_GuardHeight, GuardMirror):
    """guard_mirror at the height of the Strike drone it marks."""
    PARENT = GuardMirror


class GuardMarkEdgeZ(_GuardHeight, GuardMarkEdge):
    """guard_mark_edge at the height of the Strike drone it marks."""
    PARENT = GuardMarkEdge


class GuardFieldZ(_GuardHeight, GuardField):
    """guard_field at the height of the Strike drone nearest in plan view (the parent's own pull target)."""
    PARENT = GuardField
    PICK = staticmethod(_nearest_pick)


class _StrikeLate(_Strike):
    """strike_straight's path, holding its height (vz 0) until a live Guard drone is within keepout_strike_m +
    StrikeFlank.MARGIN_M in plan view (strike_flank's clearance) or the zone centre is nearer than zone radius +
    LATE_SWITCH_M in plan view; then to BAND_INSET_M inside the band floor (or top, TOP), vertical first. Stateless, no
    latch: outside both triggers it holds height again."""
    TOP = False

    def __init__(self, team: str, cfg: GameCfg, num_games: int, device, seed: int = 0):
        super().__init__(team, cfg, num_games, device, seed)
        lo, hi = cfg.arena.height_band_m
        self.target_z_m = hi - BAND_INSET_M if self.TOP else lo + BAND_INSET_M
        self.clear_m = cfg.rules.keepout_strike_m + StrikeFlank.MARGIN_M
        self.three_d = cfg.starling.enabled is True       # a Python bool from the config, read once

    def act(self, obs: Tensor) -> Tensor:
        own_p = obs[..., _V.own_pos][..., :2]
        xy = steer(-own_p)
        if not self.three_d:
            return _pack(xy, obs)
        rp, _, pres = _slots(obs, 0, self.cfg.pad_guards)                            # [N, S, G, 2] rel own
        guard_near = (pres & (rp.norm(dim=-1) < self.clear_m)).any(-1)               # [N, S]
        zone_near = own_p.norm(dim=-1) < obs[..., _V.zone_radius] + LATE_SWITCH_M
        vz = ((self.target_z_m - obs[..., 2]) / STEER_RAMP_M).clamp(-1.0, 1.0) * (guard_near | zone_near)
        return _vertical_first(xy, vz, obs)


class StrikeLateLow(_StrikeLate):
    """Level, then to the bottom of the height band when a Guard drone is close or the zone is near (see _StrikeLate)."""
    TOP = False


class StrikeLateHigh(_StrikeLate):
    """Level, then to the top of the height band when a Guard drone is close or the zone is near (see _StrikeLate)."""
    TOP = True


HEIGHT_SCRIPTS: dict[str, type] = {
    "guard_mirror_z": GuardMirrorZ,
    "guard_mark_edge_z": GuardMarkEdgeZ,
    "guard_field_z": GuardFieldZ,
    "strike_late_low": StrikeLateLow,
    "strike_late_high": StrikeLateHigh,
}
REGISTRY.update(HEIGHT_SCRIPTS)
