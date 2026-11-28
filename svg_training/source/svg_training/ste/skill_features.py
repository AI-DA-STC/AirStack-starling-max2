"""Route 3, LS1-R (build merge M5): the inputs of the per-skill skill network, computed from one drone's observation
row and its slot (design ste_learning/drafts/LS1_REDESIGN.md 3.2, 3.3; the pilots' library
records/evidence/2026-11-27_ste_ls1_redesign_pilots/lsr.py, whose features these are:
tests/test_ste_ls1_skill_features.py checks them against the pilots' own outputs).

Rungs (each adds to the one below):

* ``R1`` own frame: the raw observation (obs 6, 7, 10, 11 and any other zeroed input set to exactly 0), then in the
  zone-line frame ``e1 = h = -p / max(rho, eps)``, ``e2 = s = perp(h)``: rho, own z, own velocity ``(v.h, v.s)``, own
  vz; every other slot in slot order as ``(a, o, d, present, u.h, u.s)`` (an absent drone as
  ``(-ABSENT_FAR, 0, ABSENT_FAR, 0, 0, 0)``); every team-mate as ``(rho_j, cos beta_j, sin beta_j, live)`` (an absent
  one ``(ABSENT_FAR, 0, 0, 0)``); the slot one-hot over the team's pad.
* ``R2`` order: the Guard and the Strike slot blocks again, nearest first (ranks by pairwise counts on distances
  rounded to ``ORDER_RES_M``, ties by slot, absent last).
* ``R3`` switch margins, built for ``strike_sacrifice`` and ``strike_converge`` only (owner R53): the scripts'
  continuous distances to each switch (thresholds stay learnable). No other R3 block and no R4 is built (M5); asking for one is a
  ``ValueError``.

Rules: pure batched tensor operations, row by row (no row reads another); no sort, argsort, topk or eye (they stop the
ONNX export); "nearest" by masked minimum and a one-hot gather; obs 6, 7, 10 and 11 are never read (a ``where`` drops
them, so not even a nan there reaches a feature); every script number is the script's own object (imported from
``opponents/scripted.py``) or read from the game config the scripts read (``cfg.pad_guards``, ``cfg.pad_strikes``,
``cfg.arena.wall_margin_m``); new numbers are the UPPER_CASE constants below (tests/test_ste_literals.py)."""
from __future__ import annotations

import math

import torch
from torch import Tensor
from torch.nn import functional as F

from ..core.game_config import GameCfg
from ..core.observations import OBS_DIM, ObsView
from ..opponents.scripted import (ENTRY_HALF_ANGLE_RAD, GATHER_ANGLE_RAD, RADIAL_RAMP_M, RUN_IN_COMMIT_M,
                                  SACRIFICE_NO_BEARING_M, STAND_OFF_M, STEER_RAMP_M)
from ..opponents.scripted import _slots as slots
from ..opponents.scripted import _stand_off_m as stand_off_m
from ..opponents.scripted import _unit as unit
from ..opponents.scripted import _wrap as wrap

__all__ = ["SkillFeatures", "RUNGS", "R3_SKILLS", "NEVER_READ", "ABSENT_FAR", "STAND_OFF_M", "STEER_RAMP_M"]

_V = ObsView()
TEAMS = ("guard", "strike")
RUNGS = ("R1", "R2", "R3")                          # built rungs; R4 is not built (M5)
# the columns of each built R3 block (see _sacrifice, _converge) and its 0/1 columns (left raw by a normaliser)
R3_WIDTH = {"strike_sacrifice": 11, "strike_converge": 11}
R3_FLAG_COLS = {"strike_sacrifice": (0, 3), "strike_converge": ()}
R3_SKILLS = tuple(R3_WIDTH)
NEVER_READ = (_V.sin_cos_yaw.start, _V.sin_cos_yaw.start + 1, _V.time_left, _V.team)   # 6, 7, 10, 11
ABSENT_FAR = 10.0                                   # m: where an absent drone is placed (design 3.3)
ZONE_FRAME_EPS_M = 1e-6                             # rho floor of the zone-line frame
BIG = 1e9                                           # masked-minimum sentinel
NORM_EPS = 1e-12                                    # float64 norm floor (sacrifice's bearing cosine and sine)
ORDER_RES_M = 1e-3                                  # R2 ranks distances at 1 mm, ties by slot (the pilots' rule)
FLAG_ON = 0.5                                       # a 0/1 observation flag (alive, present) reads as on above this
OWN_WIDTH = 5                                       # rho, z, v.h, v.s, vz
ENTITY_WIDTH = 6                                    # a, o, d, present, u.h, u.s
MATE_WIDTH = 4                                      # rho_j, cos beta_j, sin beta_j, live
PRESENT_COL = 3                                     # the present / live column of an entity and a mate entry


def _onehot(i: Tensor, n: int) -> Tensor:
    return (i[:, None] == torch.arange(n, device=i.device)[None]).to(torch.float32)


def _gather(x: Tensor, idx: Tensor) -> Tensor:
    """x [B, G, F], idx [B] -> [B, F]: a one-hot weighted sum (exact for finite x; no gather op)."""
    return (_onehot(idx, x.shape[1])[..., None] * x).sum(1)


def _atan2(y: Tensor, x: Tensor) -> Tensor:
    """``torch.atan2`` with (0, 0) read as (0, 1): torch gives 0 there, the exported graph (ONNX has no Atan2 op;
    torch writes it as atan(y / x) plus quadrant terms) would give nan, and nan times a 0 alive flag is still nan."""
    both = (y == 0) & (x == 0)
    return torch.atan2(y, torch.where(both, torch.ones_like(x), x))


def _masked_argmin(d: Tensor, pres: Tensor) -> Tensor:
    """argmin of d over the present entries (first index on ties; 0 when none is present)."""
    big = torch.where(pres, d, torch.full_like(d, BIG))
    hit = big <= big.amin(-1, keepdim=True)
    idx = torch.arange(d.shape[1], device=d.device)[None].expand_as(d)
    return torch.where(hit, idx, torch.full_like(idx, d.shape[1])).amin(-1).clamp(max=d.shape[1] - 1)


def _ranks(d: Tensor, pres: Tensor, res: float | None = None) -> Tensor:
    """Rank of each entry by d ascending, absent last, ties by index (pairwise counts); ``res``: round d first."""
    if res is not None:
        d = torch.round(d / res) * res
    big = torch.where(pres, d, torch.full_like(d, BIG))
    idx = torch.arange(big.shape[1], device=d.device)
    before = (big[:, None, :] < big[:, :, None]) | ((big[:, None, :] == big[:, :, None])
                                                    & (idx[None, None, :] < idx[None, :, None]))
    return before.sum(-1)


def _reorder(feat: Tensor, rank: Tensor) -> Tensor:
    """feat [B, G, F], rank [B, G] -> [B, G, F]: entry r is the entity of rank r."""
    w = (rank[:, None, :] == torch.arange(feat.shape[1], device=feat.device)[None, :, None]).to(feat.dtype)
    return torch.einsum("brk,bkf->brf", w, feat)


def _to_frame(x: Tensor, e1: Tensor, e2: Tensor) -> Tensor:
    """x [B, G, 2] (or [B, 2]) in the world -> its (e1, e2) components."""
    if x.dim() == e1.dim() + 1:
        return torch.stack(((x * e1[:, None]).sum(-1), (x * e2[:, None]).sum(-1)), -1)
    return torch.stack(((x * e1).sum(-1), (x * e2).sum(-1)), -1)


def _own_xy(obs: Tensor) -> Tensor:
    return obs[:, _V.own_pos][:, :2]


class SkillFeatures:
    """The inputs of one team's K skill networks.

    cfg: the game config the scripts read (pads, wall margin); team: "guard" or "strike"; skills: the K skill names in
    code order; team_size: drones per team (M); slot_width: the slot one-hot width (the team's pad); rungs: {skill:
    "R1" | "R2" | "R3"} for exactly the K skills (R3 only for :data:`R3_SKILLS`). Call ``(obs [B, OBS_DIM], slot [B])``
    -> x [B, K, d_max] float32: skill k's features in columns ``[0, widths[k])``, exactly 0 after (``input_mask``).
    ``raw_cols`` [K, d_max] marks the columns a feature normaliser leaves as they are: the raw observation block (the
    network normalises it with its own observation normaliser), 0/1 flags, one-hots and the padding."""

    def __init__(self, cfg: GameCfg, team: str, skills: list[str], team_size: int, slot_width: int,
                 rungs: dict[str, str]):
        if team not in TEAMS:
            raise ValueError(f"team must be one of {TEAMS}, got {team!r}")
        if set(rungs) != set(skills):
            raise ValueError(f"rungs: one entry per skill {list(skills)}, got {sorted(rungs)}")
        for skill in skills:
            rung = rungs[skill]
            if rung not in RUNGS:
                raise ValueError(f"rung {rung!r} of {skill}: built rungs are {RUNGS} (R4 is not built)")
            if rung == "R3" and (skill not in R3_SKILLS or team != TEAMS[1]):
                raise ValueError(f"R3 has no block for {skill} (built for {list(R3_SKILLS)} only)")
        self.team, self.skills, self.team_size, self.slot_width = team, tuple(skills), int(team_size), int(slot_width)
        self.rungs = {s: rungs[s] for s in skills}
        self.pad_guards, self.pad_strikes = cfg.pad_guards, cfg.pad_strikes
        self.wall_margin_m = cfg.arena.wall_margin_m
        self.read = torch.ones(OBS_DIM, dtype=torch.bool)
        self.read[list(NEVER_READ)] = False
        self.first = 0 if team == TEAMS[0] else self.pad_guards
        self.slot_count = self.pad_guards + self.pad_strikes
        entities = OBS_DIM + OWN_WIDTH
        mates = entities + self.slot_count * ENTITY_WIDTH
        onehot = mates + self.team_size * MATE_WIDTH
        self.entity_cols = slice(entities, mates)
        self.r1_width = onehot + self.slot_width
        self.r2_width = self.r1_width + self.slot_count * ENTITY_WIDTH
        widths, flags = [], []
        for skill in self.skills:
            rung = self.rungs[skill]
            flag = list(range(OBS_DIM)) + [entities + ENTITY_WIDTH * j + PRESENT_COL for j in range(self.slot_count)]
            flag += [mates + MATE_WIDTH * j + PRESENT_COL for j in range(self.team_size)]
            flag += list(range(onehot, self.r1_width))
            width = self.r1_width
            if rung in ("R2", "R3"):
                flag += [self.r1_width + ENTITY_WIDTH * j + PRESENT_COL for j in range(self.slot_count)]
                width = self.r2_width
            if rung == "R3":
                flag += [width + c for c in R3_FLAG_COLS[skill]]
                width += R3_WIDTH[skill]
            widths.append(width)
            flags.append(flag)
        self.widths = tuple(widths)
        self.d_max = max(widths)
        k = len(self.skills)
        self.input_mask = torch.arange(self.d_max)[None].expand(k, -1) < torch.tensor(widths)[:, None]
        raw = ~self.input_mask.clone()
        for i, flag in enumerate(flags):
            raw[i, flag] = True
        self.raw_cols = raw

    # ------------------------------------------------------------------------------------------ frames
    @staticmethod
    def frame(obs: Tensor) -> tuple[Tensor, Tensor]:
        """The zone-line frame of each row: e1 = -p / max(rho, eps), e2 = perp(e1), both [B, 2]."""
        p = _own_xy(obs)
        h = -p / p.norm(dim=-1).clamp(min=ZONE_FRAME_EPS_M)[:, None]
        return h, torch.stack((-h[:, 1], h[:, 0]), -1)

    # ------------------------------------------------------------------------------------------ R1, R2
    def _slots(self, obs: Tensor, first: int, count: int) -> tuple[Tensor, Tensor, Tensor]:
        q, u, pres = slots(obs[:, None], first, count)
        return q[:, 0], u[:, 0], pres[:, 0]

    def _team(self, obs: Tensor, slot: Tensor) -> tuple[Tensor, Tensor]:
        """[B, M, 2] team positions from the zone centre (the own slot from the own row), [B, M] live."""
        rp, _, pres = self._slots(obs, self.first, self.team_size)
        me = _onehot(slot, self.team_size) > FLAG_ON
        pos = _own_xy(obs)[:, None] + torch.where(me[..., None], torch.zeros_like(rp), rp)
        live = (me & (obs[:, _V.alive] > FLAG_ON)[:, None]) | (~me & pres)
        return pos, live

    def _entities(self, obs: Tensor, e1: Tensor, e2: Tensor) -> tuple[Tensor, Tensor, Tensor]:
        q, u, pres = self._slots(obs, 0, self.slot_count)
        fq, fu = _to_frame(q, e1, e2), _to_frame(u, e1, e2)
        d = q.norm(dim=-1)
        zero = torch.zeros_like(d)
        ent = torch.stack((torch.where(pres, fq[..., 0], torch.full_like(d, -ABSENT_FAR)),
                           torch.where(pres, fq[..., 1], zero), torch.where(pres, d, torch.full_like(d, ABSENT_FAR)),
                           pres.to(obs.dtype), torch.where(pres, fu[..., 0], zero),
                           torch.where(pres, fu[..., 1], zero)), -1)
        return ent, d, pres

    def common(self, obs: Tensor, slot: Tensor, order: bool) -> Tensor:
        """R1 [B, r1_width], plus R2's ordered blocks when ``order`` ([B, r2_width])."""
        p = _own_xy(obs)
        rho = p.norm(dim=-1)
        h, s = self.frame(obs)
        v = obs[:, _V.own_vel][:, :2]
        raw = torch.where(self.read[None].to(obs.device), obs, torch.zeros_like(obs))
        ent, d, pres = self._entities(obs, h, s)
        mates, live = self._team(obs, slot)
        rj = mates.norm(dim=-1)
        um, up = unit(mates), unit(p)[:, None]
        cb = (um * up).sum(-1)
        sb = um[..., 1] * up[..., 0] - um[..., 0] * up[..., 1]          # cross(p, mate) / norms
        zero = torch.zeros_like(rj)
        mate = torch.stack((torch.where(live, rj, torch.full_like(rj, ABSENT_FAR)), torch.where(live, cb, zero),
                            torch.where(live, sb, zero), live.to(obs.dtype)), -1)
        own = torch.stack((rho, obs[:, _V.own_pos.start + 2], (v * h).sum(-1), (v * s).sum(-1),
                           obs[:, _V.own_vel.start + 2]), -1)
        parts = [raw, own, ent.flatten(1), mate.flatten(1), F.one_hot(slot, self.slot_width).to(obs.dtype)]
        if order:
            g = self.pad_guards
            rg = _ranks(d[:, :g], pres[:, :g], ORDER_RES_M)
            rs = _ranks(d[:, g:], pres[:, g:], ORDER_RES_M)
            parts += [_reorder(ent[:, :g], rg).flatten(1), _reorder(ent[:, g:], rs).flatten(1)]
        return torch.cat(parts, -1)

    # ------------------------------------------------------------------------------------------ R3
    def _sacrifice(self, obs: Tensor, slot: Tensor) -> Tensor:
        """strike_sacrifice's margins: decoy flag (slot 0), the nearest Guard in the frame, any Guard present, the
        cosine and sine of the bearing from the own drone to the entry side, ``|ds| - ENTRY_HALF_ANGLE_RAD``,
        ``pi - |ds|``, the radial ramp to the stand-off circle, Strike 0 in the frame."""
        p = _own_xy(obs)
        rho = p.norm(dim=-1)
        h, s = self.frame(obs)
        mates, _ = self._team(obs, slot)
        dp = mates[:, 0]
        gq, _, gpres = self._slots(obs, 0, self.pad_guards)
        anyg = gpres.any(-1)
        nq = _to_frame(_gather(gq, _masked_argmin(gq.norm(dim=-1), gpres)), h, s)
        guard_p = p[:, None] + gq
        drawn = _gather(guard_p, _masked_argmin((guard_p - dp[:, None]).norm(dim=-1), gpres))
        bearing = anyg & (drawn.norm(dim=-1) > SACRIFICE_NO_BEARING_M)
        away = torch.where(bearing[:, None], drawn, dp)
        pd, ad = p.double(), (-away).double()          # float64 cross and dot: the switches at 0, +-pi and +-pi/6
        cr = pd[:, 0] * ad[:, 1] - pd[:, 1] * ad[:, 0]  # then break alike in onnxruntime (the pilots' rule)
        dt = (pd * ad).sum(-1)
        nrm = ((pd * pd).sum(-1) * (ad * ad).sum(-1)).sqrt()
        ads = _atan2(cr.abs().to(obs.dtype), dt.to(obs.dtype)).abs()
        cs = (dt / nrm.clamp(min=NORM_EPS)).to(obs.dtype)
        sn = (cr / nrm.clamp(min=NORM_EPS)).to(obs.dtype)
        rad = ((stand_off_m(obs, self.wall_margin_m)[:, 0] - rho) / RADIAL_RAMP_M).clamp(-1, 1)
        decoy = (slot == 0).to(obs.dtype)
        r3 = torch.stack((decoy, nq[:, 0], nq[:, 1], anyg.to(obs.dtype), cs, sn, ads - ENTRY_HALF_ANGLE_RAD,
                          math.pi - ads, rad), -1)
        return torch.cat((r3, _to_frame(dp - p, h, s)), -1)

    def _converge(self, obs: Tensor, slot: Tensor) -> Tensor:
        """strike_converge's margins: the own signed bearing error D, wrap(D), the worst live error less
        ``GATHER_ANGLE_RAD``, the nearest live rho less (stand-off - ``RUN_IN_COMMIT_M``), the pace numerator and
        denominator, the live count, the radial ramp, the stand-off radius, the bearing wanted (cos, sin)."""
        m = self.team_size
        rho = _own_xy(obs).norm(dim=-1)
        mates, live = self._team(obs, slot)
        idx = torch.arange(m, device=obs.device)
        n_live = live.sum(-1)
        ref = torch.where(live, idx[None].expand_as(live), torch.full_like(idx[None].expand_as(live), m))
        ref = ref.amin(-1).clamp(max=m - 1)
        refp = _gather(mates, ref)
        rp = refp[:, None]
        off = _atan2(rp[..., 0] * mates[..., 1] - rp[..., 1] * mates[..., 0], (rp * mates).sum(-1))
        off = torch.where(off < 0, off + 2 * math.pi, off)
        rank = _ranks(torch.where(live, off, torch.full_like(off, BIG)), live).to(obs.dtype)
        target = rank * 2 * math.pi / n_live.clamp(min=1)[:, None].to(obs.dtype)
        offz = torch.where(live, off, torch.zeros_like(off))
        err = wrap(target - offz)
        radius = stand_off_m(obs, self.wall_margin_m)[:, 0]
        rj = mates.norm(dim=-1)
        te = (rj - obs[:, _V.zone_radius:_V.zone_radius + 1]).clamp(min=0) * live.to(obs.dtype)
        num = _gather(te[..., None], slot)[:, 0]
        den = te.amax(-1)
        own_t = _gather(target[..., None], slot)[:, 0]
        d = own_t - _gather(offz[..., None], slot)[:, 0]
        want = _atan2(refp[:, 1], refp[:, 0]) + own_t
        maxerr = torch.where(live, err.abs(), torch.zeros_like(err)).amax(-1)
        minr = torch.where(live, rj, torch.full_like(rj, BIG)).amin(-1)
        return torch.stack((d, wrap(d), maxerr - GATHER_ANGLE_RAD, minr - (radius - RUN_IN_COMMIT_M), num, den,
                            n_live.to(obs.dtype), ((radius - rho) / RADIAL_RAMP_M).clamp(-1, 1), radius, want.cos(),
                            want.sin()), -1)

    def r3(self, obs: Tensor, slot: Tensor, skill: str) -> Tensor:
        """The R3 block of ``skill`` [B, R3_WIDTH[skill]]."""
        if skill == R3_SKILLS[0]:
            return self._sacrifice(obs, slot)
        if skill == R3_SKILLS[1]:
            return self._converge(obs, slot)
        raise ValueError(f"R3 has no block for {skill} (built for {list(R3_SKILLS)} only)")

    # ------------------------------------------------------------------------------------------ all skills
    def __call__(self, obs: Tensor, slot: Tensor) -> Tensor:
        obs = obs.to(torch.float32)
        slot = slot.long()
        order = any(r != "R1" for r in self.rungs.values())
        base = self.common(obs, slot, order)
        out = []
        for skill in self.skills:                       # K skills (fixed by the gate file), not games
            rung = self.rungs[skill]
            x = base[:, :self.r1_width] if rung == "R1" else base
            if rung == "R3":
                x = torch.cat((x, self.r3(obs, slot, skill)), -1)
            out.append(F.pad(x, (0, self.d_max - x.shape[1])))
        return torch.stack(out, 1)
