"""Route 3, stage LS1: the skill network (task LS1-M1-T3; plan ste_learning/drafts/LS1_TASK_PLAN.md, contracts C2, C3),
version 2 since the LS1-R build (merge M5; design ste_learning/drafts/LS1_REDESIGN.md 3.1, 3.4 to 3.6, 3.8).

The skill network of a team stands in for that team's K scripted skills: it reads one drone's observation [OBS_DIM],
the drone's slot in its team and a skill code z and returns that drone's command [COMMAND_DIM], clamped to [-1, 1]
when ``clip``, times the drone's own alive flag (the rule of ``opponents/scripted._pack``, inside ``forward`` so every
path and the exported graph get it once). The contract (C2: ``forward``, the attributes, ``one_code``, ``all_codes``)
is the one of version 1.

Version 2 inside: **one MLP per skill** (Linear + ELU), held as stacked weights [K, in, out] so each layer is one
``torch.bmm``. Sizes per skill (LS1-R build merge M6a): ``hidden`` is one list for every skill or a {skill: widths}
dict; the skills are split into **size groups** (``groups``: by default the skills of one size, in code order of their
first skill; a caller may split one size further, as the distillation does by final epochs), one stack of
``StackedLinear`` layers per group, and the groups' outputs go back to code order through a fixed index buffer (an ONNX
Gather). With one group (every skill the same size) the layout and the ``state_dict`` keys are M5's (``mlp.*``); with
more, ``stacks.<group>.*``. Each skill reads its own features (``skill_features.SkillFeatures``: the rungs R1, R2, R3
of design 3.3, zero-padded to the common width ``d_max`` by a fixed [K, d_max] input mask); the raw observation block
of the features is normalised with ``in_mean``, ``in_std`` (``set_normaliser``), the other feature columns with
``feat_mean``, ``feat_std`` (``set_feature_normaliser``). **The normaliser rule is the pilots'** (M6a, the 1.15 m
check's ``lsr.fit_skill``): every column, the raw block included, is ``(x - mean) / std``, except the columns the
caller found all 0 or 1 in the training data (``raw``), which are stored as mean 0 and std 1 so they reach the network
as they are; the caller passes the unbiased std and the floor clamps it (``distil.fit``). M5's fixed flag list
(``features.raw_cols``, the whole raw block normalised with the population std) is no longer used here. Each skill's
network returns ``(c1, c2, vz)`` in the zone-line frame (world
``xy = c1 e1 + c2 e2``; yaw is 0). **Run all, then pick**: every row runs all K networks and ``forward`` gathers the
row's code (no ``nonzero``: one dispatch path for training, the copy check and the exported graph). An output mask
``out_mask`` [K, 4] (all ones unless set, so an unfitted network keeps control C4's meaning) zeroes channels exactly:
after the clamp, and on the raw output when ``clip`` is False, before the alive flag.

Three batched paths fly it: ``one_code`` (each drone its own code, [N, M, 4]), ``all_codes`` (every code for every
drone, [N, M, K, 4], as ``SkillDispatch.commands`` stacks the scripts; through ``all_codes_flat`` when the network has
it, the generic path for stand-ins such as ``cells.ScriptOracle``) and ``SkillNet.all_codes_flat`` (flat rows with their
slots -> [B, K, 4]). ``one_code`` and ``all_codes`` build no autograd graph.

The file (C3) is a ``torch.save`` payload of plain types and tensors (loads with ``weights_only=True``), written
atomically; ``load_skill_net`` refuses a file that does not match what the caller plays (file sha256, format, team,
skills, team size, the scripts' sha256, the game file's sha256, the game constants, the observation width and
interface, the architecture, features, rungs, output mask, sizes and groups), and ``net_problems`` lists the same faults
as strings, for a driver's preflight. Format-1 files (version 1) are refused. The payload stores ``hidden`` as the
per-skill dict and ``groups`` (M6a); a payload whose ``hidden`` is one list and which has no ``groups`` still loads
(every skill that size, one group).

No import from ``skills``, ``exploit`` or ``export`` (they import this module, or will). No tuned number: sizes,
the floor and the tolerance are arguments (tests/test_ste_literals.py)."""
from __future__ import annotations

import hashlib
import io
from pathlib import Path

import torch
from torch import Tensor, nn

from ..core.game_config import GameCfg
from ..core.observations import INTERFACE_VERSION, OBS_DIM, ObsView
from . import atomic, shared
from .skill_features import NEVER_READ, RUNGS, SkillFeatures

COMMAND_DIM = 4                                   # vx, vy, vz, yaw rate: the policy interface's action (STANDARDS §3)
FRAME_OUT = 3                                     # each skill's network: c1, c2 (zone-line frame), vz
FORMAT = "ste-ls1-skill-net-2"
ARCH = "per_skill_v1"                             # the gate file's [net] arch (design 3.8)
FEATURES = "frame_v1"                             # the gate file's [net] features (design 3.8)
FILL_MARK = "FILL_"                               # the gate files' placeholder (= ste/exploit.FILL_MARK, pinned by a test)
TEAMS = ("guard", "strike")
ROOT = shared.PACKAGE_DIR.parents[2]              # svg_training/ (PACKAGE_DIR is source/svg_training/ste)
SCRIPTED_FILE = shared.PACKAGE_DIR.parent / "opponents" / "scripted.py"
# The caller's part of a saved file's meta (C3); the rest (format, team, skills, team_size, slot_width, obs_dim,
# interface_version, hidden, zeroed_inputs, arch, features, rung, out_mask, groups, state_dict) comes from the network
# and this module.
META_KEYS = ("guards", "strikes", "std_floor", "scripted_sha256", "game_file", "game_sha256", "game_constants",
             "provenance")
GAME_CONSTANT_KEYS = ("pad_guards", "pad_strikes", "keepout_strike_m", "keepout_guard_m", "wall_margin_m",
                      "height_band_m", "starling_enabled", "guard_speed_mps", "strike_speed_mps")
_V = ObsView()


class StackedLinear(nn.Module):
    """K independent linear layers in one: x [K, B, n_in] -> [K, B, n_out] = ``bmm(x, weight) + bias``; weight
    [K, n_in, n_out], bias [K, 1, n_out]; each skill drawn as ``nn.Linear`` draws its own (uniform +-1/sqrt(n_in))."""

    def __init__(self, k: int, n_in: int, n_out: int):
        super().__init__()
        self.weight = nn.Parameter(torch.empty(k, n_in, n_out))
        self.bias = nn.Parameter(torch.empty(k, 1, n_out))
        with torch.no_grad():
            for i in range(k):                           # K skills, at construction only
                layer = nn.Linear(n_in, n_out)
                self.weight[i].copy_(layer.weight.t())
                self.bias[i, 0].copy_(layer.bias)

    def forward(self, x: Tensor) -> Tensor:
        return torch.bmm(x, self.weight) + self.bias


def _sizes(hidden, skills: tuple) -> dict:
    """{skill: [widths]} from one list (every skill) or a dict (exactly the skills); ValueError otherwise."""
    if isinstance(hidden, dict):
        if set(hidden) != set(skills):
            raise ValueError(f"hidden: one entry per skill {list(skills)}, got {sorted(hidden)}")
        out = {sk: hidden[sk] for sk in skills}
    else:
        out = {sk: hidden for sk in skills}
    for sk, h in out.items():
        if (not isinstance(h, (list, tuple)) or not h
                or any(isinstance(w, bool) or not isinstance(w, int) or w < 1 for w in h)):
            raise ValueError(f"hidden of {sk}: a non-empty list of widths >= 1, got {h!r}")
    return {sk: [int(w) for w in h] for sk, h in out.items()}


def _groups(groups, skills: tuple, sizes: dict) -> list[tuple]:
    """The size groups: a partition of ``skills`` into groups of one size each, every group in code order; None = one
    group per size, ordered by its first skill."""
    if groups is None:
        by_size: dict = {}
        for sk in skills:
            by_size.setdefault(tuple(sizes[sk]), []).append(sk)
        return [tuple(g) for g in by_size.values()]
    flat = [sk for g in groups for sk in g]
    if sorted(flat) != sorted(skills) or len(set(flat)) != len(flat) or any(not g for g in groups):
        raise ValueError(f"groups must split the skills {list(skills)} into non-empty groups, got {groups!r}")
    out = [tuple(sorted(g, key=skills.index)) for g in groups]
    for g in out:
        if len({tuple(sizes[sk]) for sk in g}) != 1:
            raise ValueError(f"groups: the skills of one group share one size, got {[(sk, sizes[sk]) for sk in g]}")
    return out


def _stack(k: int, n_in: int, hidden: list[int]) -> nn.Sequential:
    layers: list[nn.Module] = []
    width = n_in
    for h in hidden:
        layers += [StackedLinear(k, width, h), nn.ELU()]
        width = h
    layers.append(StackedLinear(k, width, FRAME_OUT))
    return nn.Sequential(*layers)


def _store(mean_buf: Tensor, std_buf: Tensor, mean: Tensor, std: Tensor, floor: float, raw: Tensor | None) -> None:
    """mean, std into the buffers: std clamped at ``floor``; the ``raw`` columns mean 0 and std 1."""
    if raw is None:
        raw = torch.zeros(mean.shape, dtype=torch.bool)
    if tuple(raw.shape) != tuple(mean.shape):
        raise ValueError(f"raw must be {list(mean.shape)} bool, got {tuple(raw.shape)}")
    raw = raw.to(device=mean.device, dtype=torch.bool)
    with torch.no_grad():
        mean_buf.copy_(torch.where(raw, torch.zeros_like(mean), mean))
        std_buf.copy_(torch.where(raw, torch.ones_like(std), std.clamp(min=floor)))


class SkillNet(nn.Module):
    """The skill network of one team (C2), version 2.

    team: "guard" or "strike"; skills: the K skill names in code order (the gate file's ``[players]`` list of the team);
    team_size: drones per team in the games it flies (M); slot_width: the one-hot width of the slot input (the team's
    pad, ``cfg.pad_guards`` or ``cfg.pad_strikes``; OP-6); hidden: the hidden widths of every skill's network (Linear +
    ELU each), one list for all or a {skill: widths} dict with every skill; zeroed_inputs: observation indices set to exactly 0 in the raw block (``keep``; obs 6, 7, 10, 11 are
    never read whatever the list says, ``skill_features.NEVER_READ``); cfg (keyword): the game config the features
    read (the scripts' pads and wall margin; ``game_constants`` pins it in the file); rungs (keyword): {skill: "R1" |
    "R2" | "R3"}, None = "R1" for every skill (until the gate file names the rungs); groups (keyword): the size groups,
    a partition of the skills into lists whose skills share one size (None: one group per size, in code order).
    Attributes ``hidden`` (as given), ``hidden_of`` {skill: widths}, ``groups`` [tuple of skills].
    Buffers ``in_mean``, ``in_std``, ``keep`` [OBS_DIM] and ``feat_mean``, ``feat_std`` [K, d_max] float32 (mean 0,
    std 1 until set); ``in_mask``, ``out_mask`` and, with more than one group, the index buffers ``group_idx_<g>`` and
    ``code_order`` (not in ``state_dict``: the masks come from the rungs and the file's ``out_mask``, the index
    buffers from the groups)."""

    def __init__(self, team: str, skills: list[str], team_size: int, slot_width: int, hidden,
                 zeroed_inputs: list[int], *, cfg: GameCfg, rungs: dict[str, str] | None = None,
                 groups: list | None = None):
        super().__init__()
        if team not in TEAMS:
            raise ValueError(f"team must be one of {TEAMS}, got {team!r}")
        if not skills:
            raise ValueError("skills: at least one skill")
        if not 1 <= team_size <= slot_width:
            raise ValueError(f"team size {team_size} must be between 1 and the slot width {slot_width}")
        bad = [i for i in zeroed_inputs if not 0 <= i < OBS_DIM]
        if bad:
            raise ValueError(f"zeroed_inputs {bad} are not observation indices 0..{OBS_DIM - 1}")
        self.team = team
        self.skills = tuple(skills)
        self.k = len(self.skills)
        self.team_size = int(team_size)
        self.slot_width = int(slot_width)
        self.hidden_of = _sizes(hidden, self.skills)
        self.hidden = ({sk: list(h) for sk, h in self.hidden_of.items()} if isinstance(hidden, dict)
                       else [int(h) for h in hidden])
        self.groups = _groups(groups, self.skills, self.hidden_of)
        self.zeroed_inputs = [int(i) for i in zeroed_inputs]
        self.rungs = dict(rungs) if rungs is not None else {s: RUNGS[0] for s in self.skills}
        self.features = SkillFeatures(cfg, team, list(self.skills), self.team_size, self.slot_width, self.rungs)
        self.rungs = dict(self.features.rungs)
        keep = torch.ones(OBS_DIM)
        keep[self.zeroed_inputs + list(NEVER_READ)] = 0.0
        d = self.features.d_max
        self.register_buffer("in_mean", torch.zeros(OBS_DIM))
        self.register_buffer("in_std", torch.ones(OBS_DIM))
        self.register_buffer("keep", keep)
        self.register_buffer("feat_mean", torch.zeros(self.k, d))
        self.register_buffer("feat_std", torch.ones(self.k, d))
        self.register_buffer("in_mask", self.features.input_mask.clone(), persistent=False)
        self.register_buffer("out_mask", torch.ones(self.k, COMMAND_DIM), persistent=False)
        stacks = [_stack(len(group), d, self.hidden_of[group[0]]) for group in self.groups]
        if len(stacks) == 1:
            self.mlp = stacks[0]                       # M5's layout and keys
        else:
            self.stacks = nn.ModuleList(stacks)
            for g, group in enumerate(self.groups):
                idx = torch.tensor([self.skills.index(sk) for sk in group], dtype=torch.long)
                self.register_buffer(f"group_idx_{g}", idx, persistent=False)
            flat = [sk for group in self.groups for sk in group]
            order = torch.tensor([flat.index(sk) for sk in self.skills], dtype=torch.long)
            self.register_buffer("code_order", order, persistent=False)

    def group_stack(self, g: int) -> nn.Sequential:
        """The layers of size group ``g`` (``mlp`` when there is one group)."""
        return self.mlp if len(self.groups) == 1 else self.stacks[g]

    def group_codes(self, g: int) -> list[int]:
        """The code indices of size group ``g``, in the stack's order."""
        return [self.skills.index(sk) for sk in self.groups[g]]

    def set_normaliser(self, mean: Tensor, std: Tensor, floor: float, raw: Tensor | None = None) -> None:
        """Store the normaliser of the raw observation block: mean, std [OBS_DIM]; the std is clamped below at
        ``floor`` (a constant input would otherwise divide by zero); the columns of ``raw`` [OBS_DIM] bool (found all
        0 or 1 in the training data; None: none) keep mean 0 and std 1 (the pilots' rule, module docstring)."""
        if mean.shape != (OBS_DIM,) or std.shape != (OBS_DIM,):
            raise ValueError(f"mean and std must be [{OBS_DIM}], got {tuple(mean.shape)} and {tuple(std.shape)}")
        _store(self.in_mean, self.in_std, mean, std, floor, raw)

    def set_feature_normaliser(self, mean: Tensor, std: Tensor, floor: float, raw: Tensor | None = None) -> None:
        """Store the feature normaliser: mean, std [K, d_max] (std clamped below at ``floor``); the columns of ``raw``
        [K, d_max] bool (found all 0 or 1 in the training data, the padding among them; None: none) keep mean 0 and
        std 1 (the pilots' rule, module docstring)."""
        shape = (self.k, self.features.d_max)
        if mean.shape != shape or std.shape != shape:
            raise ValueError(f"mean and std must be {list(shape)}, got {tuple(mean.shape)} and {tuple(std.shape)}")
        _store(self.feat_mean, self.feat_std, mean, std, floor, raw)

    def set_out_mask(self, mask: Tensor) -> None:
        """Store the output mask [K, COMMAND_DIM] (bool or 0/1): a channel that is off is exactly 0 on every path."""
        if tuple(mask.shape) != (self.k, COMMAND_DIM) or not bool(((mask == 0) | (mask == 1)).all()):
            raise ValueError(f"out_mask must be [{self.k}, {COMMAND_DIM}] of 0/1, got {tuple(mask.shape)}")
        with torch.no_grad():
            self.out_mask.copy_(mask.to(self.out_mask.dtype))

    def all_codes_flat(self, obs: Tensor, slot: Tensor, clip: bool = True) -> Tensor:
        """obs [B, OBS_DIM] float32, slot [B] int64 -> every code's command [B, K, COMMAND_DIM]: all K networks run
        on every row (one ``bmm`` per layer); ``clamp(-1, 1)`` when ``clip``; the output mask; times the alive flag."""
        feats = self.features(obs, slot)                                          # [B, K, d_max]
        raw = torch.where(self.keep > 0, (obs - self.in_mean) / self.in_std, torch.zeros_like(obs))
        rest = (feats[..., OBS_DIM:] - self.feat_mean[:, OBS_DIM:]) / self.feat_std[:, OBS_DIM:]
        x = torch.cat((raw[:, None].expand(-1, self.k, -1), rest), -1)
        x = torch.where(self.in_mask, x, torch.zeros_like(x)).transpose(0, 1)    # [K, B, d_max]
        if len(self.groups) == 1:
            y = self.mlp(x)                                                       # [K, B, FRAME_OUT]
        else:
            parts = [self.stacks[g](x.index_select(0, getattr(self, f"group_idx_{g}")))
                     for g in range(len(self.groups))]                            # size groups (fixed count)
            y = torch.cat(parts, 0).index_select(0, self.code_order)              # back to code order
        e1, e2 = self.features.frame(obs)
        xy = y[..., 0:1] * e1 + y[..., 1:2] * e2
        vz = y[..., FRAME_OUT - 1:FRAME_OUT]
        out = torch.cat((xy, vz, torch.zeros_like(vz)), -1).transpose(0, 1)      # [B, K, COMMAND_DIM]
        if clip:
            out = out.clamp(-1, 1)
        out = torch.where(self.out_mask > 0, out, torch.zeros_like(out))
        return out * obs[:, _V.alive:_V.alive + 1, None]

    def forward(self, obs: Tensor, slot: Tensor, z: Tensor, clip: bool = True) -> Tensor:
        """obs [B, OBS_DIM] float32, slot [B] int64 (0..slot_width-1), z [B] int64 (0..K-1) -> command [B, COMMAND_DIM]:
        ``all_codes_flat`` (clamped when ``clip``, masked, times the alive flag), then row b's code ``z[b]``."""
        every = self.all_codes_flat(obs, slot, clip)
        return every.gather(1, z[:, None, None].expand(-1, 1, COMMAND_DIM))[:, 0]


def _check_team_size(net: SkillNet, obs: Tensor) -> None:
    if obs.shape[1] != net.team_size:
        raise ValueError(f"team size: the {net.team} skill network was built for {net.team_size} drones per team, "
                         f"the observation has {obs.shape[1]}")


def one_code(net: SkillNet, obs: Tensor, z: Tensor) -> Tensor:
    """obs [N, M, OBS_DIM], z [N, M] int64 (each drone's code) -> commands [N, M, COMMAND_DIM]; no graph. Row
    n * M + m is game n, drone m (slot m)."""
    _check_team_size(net, obs)
    n, m = obs.shape[:2]
    slot = torch.arange(m, device=obs.device).repeat(n)
    with torch.no_grad():
        out = net(obs.reshape(n * m, OBS_DIM), slot, z.reshape(n * m))
    return out.reshape(n, m, COMMAND_DIM)


def all_codes(net: SkillNet, obs: Tensor) -> Tensor:
    """obs [N, M, OBS_DIM] -> commands [N, M, K, COMMAND_DIM] (every code for every drone); no graph. Row
    (n * M + m) * K + k is game n, drone m, code k. A network with ``all_codes_flat`` runs each row once; any other
    (``cells.ScriptOracle``, ``PermutedNet``) the generic path, every row K times."""
    _check_team_size(net, obs)
    n, m = obs.shape[:2]
    if hasattr(net, "all_codes_flat"):
        slot = torch.arange(m, device=obs.device).repeat(n)
        with torch.no_grad():
            out = net.all_codes_flat(obs.reshape(n * m, OBS_DIM), slot)
        return out.reshape(n, m, net.k, COMMAND_DIM)
    rows = obs.reshape(n * m, OBS_DIM).repeat_interleave(net.k, dim=0)
    slot = torch.arange(m, device=obs.device).repeat(n).repeat_interleave(net.k)
    z = torch.arange(net.k, device=obs.device).repeat(n * m)
    with torch.no_grad():
        out = net(rows, slot, z)
    return out.reshape(n, m, net.k, COMMAND_DIM)


def game_constants(cfg: GameCfg) -> dict:
    """What the scripts read from the game config (``opponents/scripted.py``), as plain types: a network distilled
    from them is only valid where these are the same."""
    return {"pad_guards": int(cfg.pad_guards), "pad_strikes": int(cfg.pad_strikes),
            "keepout_strike_m": float(cfg.rules.keepout_strike_m), "keepout_guard_m": float(cfg.rules.keepout_guard_m),
            "wall_margin_m": float(cfg.arena.wall_margin_m),
            "height_band_m": [float(v) for v in cfg.arena.height_band_m],
            "starling_enabled": bool(cfg.starling.enabled),
            "guard_speed_mps": float(cfg.team_speed_mps("guard")),
            "strike_speed_mps": float(cfg.team_speed_mps("strike"))}


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def scripted_sha256() -> str:
    """sha256 of ``opponents/scripted.py`` today (the skills a network stands in for)."""
    return _sha256(SCRIPTED_FILE.read_bytes())


def save_skill_net(path: Path | str, net: SkillNet, meta: dict) -> str:
    """Write ``net`` and ``meta`` (exactly the keys ``META_KEYS``) to ``path`` atomically (C3); returns the sha256
    of the bytes written."""
    missing = [k for k in META_KEYS if k not in meta]
    extra = sorted(k for k in meta if k not in META_KEYS)
    if missing or extra:
        raise ValueError(f"skill network meta: missing keys {missing}, extra keys {extra}")
    payload = {"format": FORMAT, "team": net.team, "skills": list(net.skills), "team_size": net.team_size,
               "slot_width": net.slot_width, "obs_dim": OBS_DIM, "interface_version": INTERFACE_VERSION,
               "hidden": {s: list(net.hidden_of[s]) for s in net.skills}, "groups": [list(g) for g in net.groups],
               "zeroed_inputs": list(net.zeroed_inputs), "arch": ARCH, "features": FEATURES,
               "rung": {s: net.rungs[s] for s in net.skills},
               "out_mask": [[int(v) for v in row] for row in net.out_mask.detach().cpu().tolist()], **meta,
               "state_dict": {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}}
    buffer = io.BytesIO()
    torch.save(payload, buffer)
    raw = buffer.getvalue()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = atomic.temporary_path(path)
    try:
        temporary.write_bytes(raw)
        atomic.commit(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    return _sha256(raw)


def _payload(raw: bytes, device="cpu") -> dict:
    return torch.load(io.BytesIO(raw), map_location=device, weights_only=True)


def read_skill_net_meta(path: Path | str) -> dict:
    """The saved payload without ``state_dict``; no checks (for the export, M3)."""
    payload = _payload(Path(path).read_bytes())
    return {k: v for k, v in payload.items() if k != "state_dict"}


def _problems(payload, raw_sha: str, *, file_sha256: str | None, team: str, skills: list[str], team_size: int | None,
              cfg: GameCfg, game_sha256: str | None, game_file: str | None) -> list[str]:
    """Every fault of a loaded payload, in the order of the plan: file sha, format, team, skills, team size, scripts
    sha, game file and sha, game constants, observation width and interface. A wrong format stops the list."""
    out = []
    if file_sha256 is not None and raw_sha != file_sha256:
        out.append(f"file sha256: the file is {raw_sha}, expected {file_sha256}")
    fmt = payload.get("format") if isinstance(payload, dict) else None
    if fmt != FORMAT:
        return out + [f"format: the file is {fmt!r}, expected {FORMAT!r}"]
    if payload["team"] != team:
        out.append(f"team: the file is {payload['team']!r}, expected {team!r}")
    if list(payload["skills"]) != list(skills):
        out.append(f"skills: the file is {list(payload['skills'])}, expected {list(skills)}")
    if team_size is not None and payload["team_size"] != team_size:
        out.append(f"team size: the file is {payload['team_size']}, expected {team_size}")
    now = scripted_sha256()
    if payload["scripted_sha256"] != now:
        out.append(f"scripted_sha256: the file is {payload['scripted_sha256']}, opponents/scripted.py is {now}")
    if game_file is not None and payload["game_file"] != str(game_file):
        out.append(f"game_file: the file is {payload['game_file']!r}, expected {str(game_file)!r}")
    if game_sha256 is not None and payload["game_sha256"] != game_sha256:
        out.append(f"game_sha256: the file is {payload['game_sha256']}, expected {game_sha256}")
    want = game_constants(cfg)
    have = payload["game_constants"]
    differ = [f"{k} {have.get(k)!r} != {want[k]!r}" for k in GAME_CONSTANT_KEYS if have.get(k) != want[k]]
    differ += [f"{k} (not a game constant)" for k in sorted(have) if k not in want]
    if differ:
        out.append(f"game constants (file != config): {', '.join(differ)}")
    if payload["obs_dim"] != OBS_DIM or payload["interface_version"] != INTERFACE_VERSION:
        out.append(f"obs width/interface: the file is {payload['obs_dim']} / {payload['interface_version']!r}, "
                   f"expected {OBS_DIM} / {INTERFACE_VERSION!r}")
    if payload.get("arch") != ARCH or payload.get("features") != FEATURES:
        out.append(f"arch/features: the file is {payload.get('arch')!r} / {payload.get('features')!r}, expected "
                   f"{ARCH!r} / {FEATURES!r}")
    rung = payload.get("rung")
    if not isinstance(rung, dict) or set(rung) != set(payload["skills"]) or any(r not in RUNGS for r in rung.values()):
        out.append(f"rung: the file is {rung!r}, expected one of {RUNGS} for each of {list(payload['skills'])}")
    mask = payload.get("out_mask")
    k = len(payload["skills"])
    if (not isinstance(mask, list) or len(mask) != k
            or any(not isinstance(row, list) or len(row) != COMMAND_DIM or any(v not in (0, 1) for v in row)
                   for row in mask)):
        out.append(f"out_mask: the file is {mask!r}, expected [{k}, {COMMAND_DIM}] of 0/1")
    skills = tuple(payload["skills"])
    try:
        sizes = _sizes(payload.get("hidden"), skills)
    except ValueError as err:
        return out + [str(err)]
    try:
        _groups(payload.get("groups"), skills, sizes)
    except ValueError as err:
        out.append(str(err))
    return out


def load_skill_net(path: Path | str, *, team: str, skills: list[str], cfg: GameCfg, device, team_size: int | None = None,
                   file_sha256: str | None = None, game_sha256: str | None = None) -> tuple[SkillNet, dict]:
    """Load a skill network for flying (``eval()``, no gradients) and its meta (the payload without ``state_dict``).
    Refuses (``ValueError`` naming the field and both values) the first fault in the order of ``_problems``;
    ``team_size=None`` skips that check (the dispatch makes it at the first call)."""
    raw = Path(path).read_bytes()
    payload = _payload(raw, device)
    problems = _problems(payload, _sha256(raw), file_sha256=file_sha256, team=team, skills=skills, team_size=team_size,
                         cfg=cfg, game_sha256=game_sha256, game_file=None)
    if problems:
        raise ValueError(f"skill network {path}: {problems[0]}")
    hidden = payload["hidden"]
    net = SkillNet(payload["team"], list(payload["skills"]), payload["team_size"], payload["slot_width"],
                   dict(hidden) if isinstance(hidden, dict) else list(hidden), list(payload["zeroed_inputs"]), cfg=cfg,
                   rungs=dict(payload["rung"]), groups=payload.get("groups"))
    net.load_state_dict(payload["state_dict"])
    net.set_out_mask(torch.tensor(payload["out_mask"]))
    net.to(device).eval().requires_grad_(False)
    return net, {k: v for k, v in payload.items() if k != "state_dict"}


def net_problems(path: Path | str, *, sha256: str, team: str, skills: list[str], team_size: int, cfg: GameCfg,
                 game_file: str | None = None, game_sha256: str | None = None) -> list[str]:
    """The faults ``load_skill_net`` refuses, as strings (``[]`` = good), plus a missing file and a ``FILL_`` sha256;
    for a driver's preflight. ``game_file`` (repository-relative) and ``game_sha256`` are checked against the file's
    meta when given."""
    path = Path(path)
    if not path.is_file():
        return [f"skill network {path}: missing file"]
    raw = path.read_bytes()
    out = []
    if str(sha256).startswith(FILL_MARK):
        out.append(f"skill network {path}: sha256 not filled yet ({sha256!r})")
        sha256 = None
    try:
        payload = _payload(raw)
    except Exception as err:            # noqa: BLE001 (any unreadable file is one fault for the preflight to list)
        return out + [f"skill network {path}: cannot be read ({type(err).__name__}: {err})"]
    return out + [f"skill network {path}: {p}" for p in
                  _problems(payload, _sha256(raw), file_sha256=sha256, team=team, skills=skills, team_size=team_size,
                            cfg=cfg, game_sha256=game_sha256, game_file=game_file)]
