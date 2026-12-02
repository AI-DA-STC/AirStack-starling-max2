"""HG-I B-I1: the imitation stage of the route 1 height guard (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections
2, 3, 5 and 7 row 3; R73 option 1): the teacher, the DAgger collection, the per-slot fit, the copy file and the two FILL
rules, plus the I gate file's loader and the read helpers the driver (``scripts/ste_hg_imit.py``, B-I2) plays.

* The teacher (section 2): one Guard script per gated Strike script, chosen by code from the held-12 matrix (B12x;
  the rules are ``ste/hg_matrix``'s, read by :func:`teachers_from_matrix`). :class:`TeacherTeam` gives each game the
  teacher of its pool draw (S and C: one script for every draw; M: the cell's own), so M's labels follow
  ``info["opponent_draw"]``.
* The collection (:func:`collect_round`): ``games`` training games (``exploit_train.TrainGame``) against the gated
  pool (``ste/pool.OpponentPool``, the held-out scripts never drawn), one decision every ``hold`` ticks through
  ``exploit_train.DecisionEnv`` (ended games restart at the decision boundary, so every game starts on a decision and
  the rows are exactly the ticks with tick % hold == 0 from each game's start, ``HeldPlayer``'s rule). Each game slot
  is flown for the whole round by the teacher held ``hold`` ticks (share beta) or by the previous round's copy held
  ``hold`` ticks, half of those at the mean action and half sampled N(mean, sigma^2) clamped to [-1, 1]
  (:func:`assign_games`: exact counts from the round's seed); a share of the slots (by game index) is kept for
  validation. Labels are always the teacher's command on the stored decision observation. Rows are kept per decision
  state with the team's structure ([R, G, OBS_DIM]); absent drones are dropped at the fit (``live``).
* The fit (:func:`fit_slot`, :func:`fit_copy`): per Guard slot the learner's own ``StandinPolicy`` (one network per
  slot, IPPO) on the slot's live training rows; the observation scaler (skrl ``RunningStandardScaler``) set from those
  rows (mean, variance, count) and frozen; squared error between ``net(scaled obs)`` (the Tanh mean) and the label, the
  four axes equally weighted; Adam with ``distil.lr_at``'s warm-up and cosine (the slow finish of LS1-R); a fresh
  network from the fit seed each round. The log std is not fitted (the fine-tune sets it).
* The copy file (:func:`save_copy`): ``modules`` in the learner's layout ({"guard_k": {"policy", "observation_
  preprocessor"}}, what ``Learner.modules()`` and ``exploit_train.team_from_modules`` read), the hidden sizes, the
  epochs, provenance (teacher, matrix sha256, data sha256, gate sha256) and stored check states with the fit's mean
  actions (I-load, :func:`i_load_check`).
* The FILL rules (section 3): :func:`epoch_rule`, :func:`hidden_rule`.

Shapes: N games, G Guard drones, D = OBS_DIM; rows R = decisions x N, decision-major. Training simulator, tier 1."""
from __future__ import annotations

import hashlib
import math
import re
import tomllib
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable

import numpy as np
import torch
from skrl.resources.preprocessors.torch import RunningStandardScaler
from torch import Tensor

from ..core.observations import OBS_DIM
from ..core.play import play_match
from ..core.rewards import GUARD_WIN, STRIKE_WIN
from ..core.strategy import SplitStrategy
from ..opponents.learned import OBS_SPACE, StandinPolicy
from ..opponents.scripted import _V, make_strategy
from . import atomic, distil, exploit, exploit_train, hg_matrix, noise_rule, pool, sweep

PASS, FAIL = "PASS", "FAIL"
MODE_TEACHER, MODE_MEAN, MODE_SAMPLED = 0, 1, 2          # who flies a game slot for the round
MODES = ("teacher", "copy mean", "copy sampled")
ALIVE = _V.alive                                          # the observation's alive flag (own drone)
ALIVE_MIN = 0.5
HOST_EVERY = 16                                           # decisions kept on the device before a copy to the host
PREDICT_CHUNK = 65536                                     # rows per forward pass (memory only, not a result)
STATS_CHUNK = 1_048_576                                   # rows per chunk of the scaler's statistics (2^20)
I_LOAD_TOL = 1e-6                                         # spec section 6, I-load
ACT_DIM = 4                                               # vx, vy, vz, yaw rate
ERROR_SCALE = 0.05                                        # LS1's command error that changes games (INFO share)
CHECK_STATES = 256                                        # default stored states of I-load
EPOCH_TOL = 0.05                                          # spec section 3, the epoch rule: within 5 %
EPOCH_STOP = 40                                           # ... of the 40-epoch fit (the stop)
SEED_STRIDE = 10                                          # spec section 5: seed 17xxas = block + 10 a + s
GUARD = "guard"


# ================================================================================================ the teacher
def teachers_from_matrix(doc: dict, arm: str, gated: list[str]) -> dict:
    """{gated Strike script: teacher Guard script} of the I arm ``arm`` ("C", "S", "M") from a checked held-12 matrix
    document (``hg_matrix.load_matrix``), by ``hg_matrix.teacher`` (S / C: the maximin, one script for every cell; M:
    the cell's own). ValueError when the matrix is of another size or another gated set, or M is S (M does not run)."""
    size = ARMS[arm][0]
    if doc.get("size") != size:
        raise ValueError(f"arm {arm} plays {size}: the matrix is of size {doc.get('size')!r}")
    if list(doc.get("gated_set") or []) != list(gated):
        raise ValueError(f"the matrix's gated set {doc.get('gated_set')} is not the base gate file's {list(gated)}")
    return {s: str(hg_matrix.teacher(doc, ARM_FILE_NAMES[arm], s)) for s in gated}


def teacher_names_by_draw(members: list[str], teachers: dict) -> list[str]:
    """The teacher of each pool index: ``teachers`` {gated Strike script: Guard script} must name exactly the pool's
    scripts (``members``, the gated set; never a held-out script). ValueError otherwise."""
    if set(teachers) != set(members):
        raise ValueError(f"the teacher map names {sorted(teachers)}, the gated pool is {members}: one teacher per gated "
                         f"cell, no held-out script")
    return [str(teachers[s]) for s in members]


class TeacherTeam:
    """The arm's teacher as a batched Guard command: each game's teacher is ``names_by_draw[draw]`` (C, S: one script
    for every draw; M: the cell's own). Scripts are built once per distinct name; every one runs on the batch and the
    game's is gathered (no per-game loop). ``draw`` [N] long (the pool's current draw)."""

    team = GUARD

    def __init__(self, names_by_draw: list[str], cfg, num_games: int, device, seed: int = 0):
        self.names = list(dict.fromkeys(names_by_draw))
        self.scripts = [make_strategy(n, GUARD, cfg, num_games, device, seed) for n in self.names]
        self.index = torch.tensor([self.names.index(n) for n in names_by_draw], dtype=torch.long,
                                  device=torch.device(device))
        self.name = "teacher(" + ",".join(names_by_draw) + ")"

    def labels(self, obs: Tensor, draw: Tensor) -> Tensor:
        """obs [N, G, D], draw [N] -> the teacher's command [N, G, 4]."""
        if len(self.scripts) == 1:
            return self.scripts[0].act(obs)
        every = torch.stack([s.act(obs) for s in self.scripts], dim=0)              # [U, N, G, 4]
        pick = self.index.to(draw.device)[draw]                                     # [N]
        idx = pick[None, :, None, None].expand(1, *every.shape[1:])
        return torch.gather(every, 0, idx)[0]


def assign_games(n: int, beta: float, sampled_share: float, validation_share: float, seed: int) -> tuple[Tensor, Tensor]:
    """Who flies each of ``n`` game slots for a round, and which slots are validation games: exact counts from a CPU
    generator seeded ``seed``: round(beta n) teacher slots, the rest split copy-mean / copy-sampled with
    round(sampled_share x rest) sampled; ceil(validation_share n) validation slots from a second permutation (its own
    seed, ``distil.round_seed(seed, 0, "keep")``). Returns (mode [n] long, validation [n] bool), on the CPU."""
    if not 0.0 <= float(beta) <= 1.0 or not 0.0 <= float(sampled_share) <= 1.0 or not 0.0 <= validation_share < 1.0:
        raise ValueError(f"shares in [0, 1]: beta {beta}, sampled {sampled_share}, validation {validation_share}")
    gen = torch.Generator().manual_seed(int(seed))
    perm = torch.randperm(int(n), generator=gen)
    teach = int(round(Fraction(str(beta)) * n))
    rest = int(n) - teach
    sampled = int(round(Fraction(str(sampled_share)) * rest))
    mode = torch.empty(int(n), dtype=torch.long)
    mode[perm[:teach]] = MODE_TEACHER
    mode[perm[teach:teach + rest - sampled]] = MODE_MEAN
    mode[perm[teach + rest - sampled:]] = MODE_SAMPLED
    vgen = torch.Generator().manual_seed(distil.round_seed(int(seed), 0, "keep"))
    val = torch.zeros(int(n), dtype=torch.bool)
    val[torch.randperm(int(n), generator=vgen)[:math.ceil(Fraction(str(validation_share)) * n)]] = True
    return mode, val


# ================================================================================================ the collection
DATA_KEYS = ("obs", "label", "flown", "live", "draw", "game", "tick", "mode", "validation")


def collect_round(cfg, size: str, members: list[str], names_by_draw: list[str], copy, *, games: int, decisions: int,
                  hold: int, beta: float, sigma: float, sampled_share: float, validation_share: float, seed: int,
                  strike_seed: int, round_index: int, device, should_stop: Callable[[], bool] | None = None) -> dict:
    """One DAgger round (module docstring). ``copy``: the previous round's copy as a team (``copy_team``), None at
    beta = 1. Seeds (``distil.round_seed`` of the round): the game's starts and noise ("game"), the fliers
    ("schedule"; the validation split inside :func:`assign_games`), the sampled-action noise ("shuffle") from ``seed``;
    the Strike pool's draw from ``strike_seed`` ("pool"). Returns {DATA_KEYS: CPU tensors, "meta": {...}}:
    obs [R, G, D] f32, label / flown [R, G, 4] f32, live [R, G] bool, draw / game / tick [R] long, mode [R] int8,
    validation [R] bool. ``should_stop`` before each decision (yes raises ``sweep.SweepStopped``)."""
    if float(beta) < 1.0 and copy is None:
        raise ValueError(f"round {round_index}: teacher share {beta} < 1 needs the previous round's copy")
    r = int(round_index)
    dev = torch.device(device)
    guards, strikes = sweep.parse_size(size)
    n = int(games)
    seeds = {"game": distil.round_seed(seed, r, "game"), "schedule": distil.round_seed(seed, r, "schedule"),
             "noise": distil.round_seed(seed, r, "shuffle"), "pool": distil.round_seed(strike_seed, r, "pool")}
    mode, val = assign_games(n, beta, sampled_share, validation_share, seeds["schedule"])
    game = exploit_train.TrainGame(cfg, n, guards, strikes, device=str(device), seed=seeds["game"])
    opp = pool.OpponentPool("strike", list(members), cfg, n, str(device), seeds["pool"])
    env = exploit_train.DecisionEnv(game, int(hold), GUARD, opp)
    env.reset()
    teacher = TeacherTeam(names_by_draw, cfg, n, str(device))
    gen = torch.Generator(device=dev).manual_seed(seeds["noise"])
    mode_d, sigma_t = mode.to(dev), float(sigma)
    names = env.possible_agents
    kept: dict[str, list] = {k: [] for k in ("obs", "label", "flown", "live", "draw", "tick")}
    host: dict[str, list] = {k: [] for k in kept}

    def to_host() -> None:
        for k, parts in kept.items():
            if parts:
                host[k].append(torch.cat(parts).cpu())
                parts.clear()

    for d in range(int(decisions)):
        if should_stop is not None and should_stop():
            raise sweep.SweepStopped("stop requested before a decision")
        obs = env._game_obs[GUARD]                                                   # [N, G, D], the decision state
        draw = opp.draw.clone()
        label = teacher.labels(obs, draw)
        flown = label
        if copy is not None:
            mean = copy.act(obs)
            eps = torch.randn(mean.shape, generator=gen, device=dev)
            sampled = (mean + sigma_t * eps).clamp(-1.0, 1.0)
            m = mode_d[:, None, None]
            flown = torch.where(m == MODE_TEACHER, label, torch.where(m == MODE_MEAN, mean, sampled))
        kept["obs"].append(obs.float().clone())
        kept["label"].append(label.float())
        kept["flown"].append(flown.float())
        kept["live"].append(obs[..., ALIVE] > ALIVE_MIN)
        kept["draw"].append(draw)
        kept["tick"].append(game.steps.clone())
        env.step({a: flown[:, i] for i, a in enumerate(names)})
        if (d + 1) % HOST_EVERY == 0:
            to_host()
    to_host()
    out = {k: torch.cat(v) for k, v in host.items()}
    rows = out["obs"].shape[0]
    slot = torch.arange(n).repeat(rows // n)
    out.update(game=slot, mode=mode[slot].to(torch.int8), validation=val[slot])
    out["meta"] = {"round": r, "games": n, "decisions": int(decisions), "hold": int(hold), "beta": float(beta),
                   "sigma": sigma_t, "sampled_share": float(sampled_share), "validation_share": float(validation_share),
                   "seed": int(seed), "strike_seed": int(strike_seed), "seeds": seeds, "members": list(members),
                   "teachers": list(names_by_draw),
                   "mode_counts": {MODES[i]: int((mode == i).sum()) for i in range(len(MODES))},
                   "validation_games": int(val.sum())}
    return out


def recompute_labels(data: dict, names_by_draw: list[str], cfg, device, chunk: int = PREDICT_CHUNK) -> int:
    """The I-labels control (spec section 6; LS1's ``ctl_labels_are_the_scripts``): the teacher's command recomputed
    from the stored observations and draws, in chunks; returns the number of decision rows whose stored labels differ
    (0 is the known answer)."""
    rows = data["obs"].shape[0]
    teacher = TeacherTeam(names_by_draw, cfg, int(chunk), device)
    bad = 0
    for s in range(0, rows, int(chunk)):
        obs = data["obs"][s:s + chunk].to(device)
        lab = teacher.labels(obs, data["draw"][s:s + chunk].to(device)).float().cpu()
        bad += int((lab != data["label"][s:s + chunk]).flatten(1).any(dim=1).sum())
    return bad


def save_data(path: Path, data: dict) -> str:
    """Write one round's data atomically (``torch.save``); returns the file's sha256."""
    return _save(path, data)


def load_data(path: Path) -> dict:
    return torch.load(path, weights_only=False)


def _save(path: Path, obj) -> str:
    path = Path(path)
    tmp = atomic.temporary_path(path)
    torch.save(obj, tmp)
    atomic.commit(tmp, path)
    return exploit.sha256_file(path)


def slot_rows(datas: list[dict], slot: int, validation: bool = False) -> tuple[Tensor, Tensor]:
    """The rows of Guard slot ``slot`` over the rounds ``datas``: live rows of training games (validation False) or of
    validation games (True). Returns (obs [r, D], label [r, 4]) on the CPU."""
    obs, lab = [], []
    for d in datas:
        keep = d["live"][:, slot] & (d["validation"] == bool(validation))
        obs.append(d["obs"][keep, slot])
        lab.append(d["label"][keep, slot])
    return torch.cat(obs), torch.cat(lab)


# ================================================================================================ the fit
def scaler_from_rows(obs: Tensor, device) -> RunningStandardScaler:
    """skrl's RunningStandardScaler with mean, variance (unbiased, as its own update) and count set from the rows
    (chunked float64 sums: a slot's rows do not fit twice in float64 at full size)."""
    rows = int(obs.shape[0])
    if rows < 2:
        raise ValueError(f"the scaler needs at least 2 rows, got {rows}")
    total = torch.zeros(obs.shape[1], dtype=torch.float64)
    for s in range(0, rows, STATS_CHUNK):
        total += obs[s:s + STATS_CHUNK].double().sum(0).cpu()
    mean = total / rows
    sq = torch.zeros_like(mean)
    for s in range(0, rows, STATS_CHUNK):
        sq += ((obs[s:s + STATS_CHUNK].double().cpu() - mean) ** 2).sum(0)
    sc = RunningStandardScaler(OBS_SPACE, device=device)
    dev = sc.running_mean.device
    sc.running_mean = mean.to(dev)
    sc.running_variance = (sq / (rows - 1)).to(dev)
    sc.current_count = torch.tensor(float(rows), dtype=torch.float64, device=dev)
    sc.eval()
    return sc


def scaler_from_state(state: dict, device) -> RunningStandardScaler:
    sc = RunningStandardScaler(OBS_SPACE, device=device)
    sc.load_state_dict(state)
    sc.eval()
    return sc


def _policy(hidden: list[int], device, seed: int) -> StandinPolicy:
    """A fresh StandinPolicy initialised from ``seed`` on the CPU (device-independent), then moved."""
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(int(seed))
        pol = StandinPolicy(list(hidden), "cpu")
    return pol.to(device)


def fit_slot(obs: Tensor, label: Tensor, hidden: list[int], epochs: int, *, lr: float, lr_final: float,
             warmup_share: float, batch: int, seed: int, device, should_stop: Callable[[], bool] | None = None,
             check: Callable[[float], None] | None = None) -> tuple[StandinPolicy, RunningStandardScaler, dict]:
    """One slot's copy (module docstring). steps = ceil(epochs x R / batch), each a batch drawn with replacement from a
    CPU generator (``distil.round_seed(seed, 0, "shuffle")``); the rate ``distil.lr_at``. Returns (policy, scaler,
    {"loss": [mean loss of each epoch], "steps": steps}); the policy in eval mode, no gradients. ``should_stop`` before
    each epoch (raises ``sweep.SweepStopped``); ``check(loss)`` after each (the run contract's finite check)."""
    rows = int(obs.shape[0])
    if rows == 0 or label.shape != (rows, ACT_DIM):
        raise ValueError(f"fit_slot needs rows and [R, 4] labels, got {tuple(obs.shape)} and {tuple(label.shape)}")
    dev = torch.device(device)
    sc = scaler_from_rows(obs, dev)
    x = torch.cat([sc(obs[s:s + PREDICT_CHUNK].to(dev), train=False) for s in range(0, rows, PREDICT_CHUNK)])
    y = label.to(dev)
    pol = _policy(hidden, dev, seed)
    params = list(pol.net.parameters())
    pol.log_std.requires_grad_(False)
    opt = torch.optim.Adam(params, lr=float(lr))
    gen = torch.Generator().manual_seed(distil.round_seed(int(seed), 0, "shuffle"))
    total = math.ceil(int(epochs) * rows / int(batch))
    unit = math.ceil(rows / int(batch))
    losses, acc, counted = [], torch.zeros((), dtype=torch.float64, device=dev), 0
    pol.train()
    for st in range(total):
        if st % unit == 0 and should_stop is not None and should_stop():
            raise sweep.SweepStopped("stop requested before an epoch")
        for g in opt.param_groups:
            g["lr"] = distil.lr_at(st, total, float(lr), float(lr_final), float(warmup_share))
        idx = torch.randint(0, rows, (int(batch),), generator=gen).to(dev)
        loss = (pol.net(x[idx]) - y[idx]).pow(2).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        acc += loss.detach().double()
        counted += 1
        if counted == unit or st == total - 1:
            losses.append(float(acc / counted))
            if check is not None:
                check(losses[-1])
            acc.zero_()
            counted = 0
    pol.eval()
    pol.requires_grad_(False)
    return pol, sc, {"loss": losses, "steps": total, "rows": rows}


def agent_names(guards: int) -> list[str]:
    return [f"{GUARD}_{i}" for i in range(int(guards))]


def _mean_actions(modules: dict, hidden: list[int], obs: Tensor, device) -> Tensor:
    team = exploit_train.team_from_modules(GUARD, modules, list(hidden), device)
    out = [team.act(obs[s:s + PREDICT_CHUNK].to(device)) for s in range(0, obs.shape[0], PREDICT_CHUNK)]
    return torch.cat(out).cpu()


def fit_copy(datas: list[dict], hidden: list[int], epochs: int, seed: int, device, provenance: dict,
             check_states: int = CHECK_STATES, should_stop: Callable[[], bool] | None = None,
             check: Callable[[float], None] | None = None, **fitkw) -> dict:
    """The copy: :func:`fit_slot` per Guard slot on the rounds' training rows (slot k's seed ``distil.round_seed(seed,
    k, "game")``); ``check_states`` stored decision states (the last round's first live rows) with the fit's mean
    actions on them (I-load). Returns the copy dict (``save_copy``'s content)."""
    guards = int(datas[0]["obs"].shape[1])
    modules, fits = {}, {}
    for k, a in enumerate(agent_names(guards)):
        obs, lab = slot_rows(datas, k, validation=False)
        pol, sc, info = fit_slot(obs, lab, hidden, epochs, seed=distil.round_seed(int(seed), k, "game"), device=device,
                                 should_stop=should_stop, check=check, **fitkw)
        modules[a] = {"policy": {n: t.detach().cpu() for n, t in pol.state_dict().items()},
                      "observation_preprocessor": {n: t.detach().cpu() for n, t in sc.state_dict().items()}}
        fits[a] = info
    last = datas[-1]
    pick = torch.nonzero(last["live"].any(dim=1)).flatten()[:int(check_states)]
    check_obs = last["obs"][pick].clone()
    return {"modules": modules, "hidden": [int(h) for h in hidden], "epochs": int(epochs), "fit": fits,
            "provenance": dict(provenance), "check_obs": check_obs,
            "check_mean": _mean_actions(modules, hidden, check_obs, device)}


def random_copy(guards: int, hidden: list[int], device, seed: int) -> dict:
    """A copy with freshly initialised networks and default scalers (tests; never a copy of record)."""
    modules = {}
    for k, a in enumerate(agent_names(guards)):
        pol = _policy(hidden, "cpu", int(seed) + k)
        sc = RunningStandardScaler(OBS_SPACE, device="cpu")
        modules[a] = {"policy": pol.state_dict(), "observation_preprocessor": sc.state_dict()}
    return {"modules": modules, "hidden": [int(h) for h in hidden], "epochs": 0, "fit": {}, "provenance": {},
            "check_obs": torch.zeros(0, guards, OBS_DIM), "check_mean": torch.zeros(0, guards, ACT_DIM)}


def copy_team(copy: dict, device, name: str = "copy") -> exploit.LearnerTeam:
    """The copy as a Guard strategy (mean actions, scalers not updated): ``exploit_train.team_from_modules``."""
    team = exploit_train.team_from_modules(GUARD, copy["modules"], copy["hidden"], device)
    team.name = name
    return team


def zero_team(guards: int, hidden: list[int], device) -> exploit.LearnerTeam:
    """The untrained zero-mean copy (I-zero, K6): exact zeros for every observation."""
    team = exploit.LearnerTeam.untrained(GUARD, int(guards), list(hidden), device)
    team.name = "zero-mean copy (untrained)"
    return team


def validation_rmse(team, datas: list[dict], device) -> dict:
    """The command error of ``team`` against the labels on the live rows of validation games: RMSE per axis, their
    mean, the row count, and the share of rows whose largest axis error exceeds 0.05 (INFO, LS1's error scale)."""
    sq = torch.zeros(ACT_DIM, dtype=torch.float64)
    big, count = 0, 0
    for d in datas:
        keep = d["validation"]
        obs, lab, live = d["obs"][keep], d["label"][keep], d["live"][keep]
        for s in range(0, obs.shape[0], PREDICT_CHUNK):
            pred = team.act(obs[s:s + PREDICT_CHUNK].to(device)).float().cpu()
            err = (pred - lab[s:s + PREDICT_CHUNK])[live[s:s + PREDICT_CHUNK]]               # [r, 4]
            sq += err.double().pow(2).sum(0)
            big += int((err.abs().amax(dim=1) > ERROR_SCALE).sum())
            count += int(err.shape[0])
    per = (sq / max(count, 1)).sqrt()
    return {"per_axis": [float(x) for x in per], "mean": float(per.mean()), "rows": count,
            "share_above_0p05": big / max(count, 1)}


def save_copy(path: Path, copy: dict) -> str:
    """Write the copy file atomically; returns its sha256."""
    return _save(path, copy)


def load_copy(path: Path) -> dict:
    return torch.load(path, weights_only=False)


def load_copy_into(checkpoint_modules: dict, copy: dict) -> None:
    """The copy's policy and observation scaler into a learner's modules (``Learner.agent.checkpoint_modules``: {agent:
    {"policy", "observation_preprocessor", ...}}); the agent names must be the copy's. The fine-tune's start (B-F1)."""
    if sorted(checkpoint_modules) != sorted(copy["modules"]):
        raise ValueError(f"the learner's agents {sorted(checkpoint_modules)} are not the copy's "
                         f"{sorted(copy['modules'])}")
    for a, mods in copy["modules"].items():
        checkpoint_modules[a]["policy"].load_state_dict(mods["policy"])
        checkpoint_modules[a]["observation_preprocessor"].load_state_dict(mods["observation_preprocessor"])


def i_load_check(copy: dict, base_gates, device, seed: int) -> dict:
    """I-load (spec section 6): the copy through the scoring loader (``team_from_modules``) and through the fine-tune's
    learner (``exploit_train.Learner`` of the base gate file's recipe, the copy's hidden sizes, a two-game training
    game) gives the fit's mean actions on the stored check states within ``I_LOAD_TOL``."""
    obs, want = copy["check_obs"], copy["check_mean"]
    if obs.shape[0] == 0:
        return {"status": FAIL, "max_abs": None, "detail": "the copy holds no check states"}
    scored = _mean_actions(copy["modules"], copy["hidden"], obs, device)
    variant = base_gates.run0["variant"]
    settings = {**exploit.side_settings(base_gates, GUARD), "hidden": list(copy["hidden"])}
    cfg = exploit.train_cfg(base_gates, variant)
    guards, strikes = sweep.parse_size(base_gates.run["size"])
    game = exploit_train.TrainGame(cfg, 2, guards, strikes, device=str(device), seed=int(seed))
    opp = pool.OpponentPool("strike", pool.pool_members(base_gates.players, "strike",
                                                        exploit.pool_held_out(base_gates)),
                            cfg, 2, str(device), int(seed))
    env = exploit_train.decision_env(game, int(settings["decision_ticks"]), GUARD, opp, base_gates.learner,
                                     base_gates.players, int(seed))
    with torch.random.fork_rng(devices=[]):
        learner = exploit_train.Learner(settings, env, str(device), int(seed))
    load_copy_into(learner.agent.checkpoint_modules, copy)
    team = learner.team()
    learned = torch.cat([team.act(obs[s:s + PREDICT_CHUNK].to(device)).cpu()
                         for s in range(0, obs.shape[0], PREDICT_CHUNK)])
    worst = max(float((scored - want).abs().max()), float((learned - want).abs().max()))
    ok = worst <= I_LOAD_TOL
    return {"status": PASS if ok else FAIL, "max_abs": worst, "states": int(obs.shape[0]),
            "detail": f"copy file through team_from_modules and the Learner v the fit's mean actions on "
                      f"{obs.shape[0]} stored states: max |difference| {worst:.3g} (<= {I_LOAD_TOL})"}


# ================================================================================================ the two FILL rules
def epoch_rule(rmse: dict, tol: float = EPOCH_TOL, stop: int = EPOCH_STOP) -> int:
    """Section 3: E = the smallest epoch count whose validation RMSE (mean of the four axes) is within ``tol`` of the
    ``stop``-epoch fit's (<= (1 + tol) x RMSE_stop, exact in decimal); ``stop`` itself always qualifies."""
    if stop not in rmse:
        raise ValueError(f"the epoch rule needs the {stop}-epoch fit (the stop), got {sorted(rmse)}")
    bound = (1 + Fraction(str(tol))) * Fraction(float(rmse[stop]))
    return min(int(e) for e, v in rmse.items() if Fraction(float(v)) <= bound)


def hidden_rule(results: dict) -> list[int]:
    """Section 3: [128, 128] if it passes gate I's cell rule in every cell; else [256, 256] if it does; else the size
    with the larger worst-cell margin (copy - teacher + TOL), ties to [128, 128] (the recipe's). ``results`` {(h, h):
    {"pass": bool, "worst_margin": int}} with the two sizes."""
    order = sorted(results, key=lambda h: sum(h))
    for h in order:
        if results[h]["pass"]:
            return list(h)
    best = max(order, key=lambda h: (results[h]["worst_margin"], -order.index(h)))
    return list(best)


# ================================================================================================ the reads
class DecisionProbe:
    """A held copy (``exploit.HeldPlayer``) that also measures, at its decision ticks in each slot's first game, the
    command error against the cell's teacher on the same decision state (INFO beside gate I: RMSE per axis, the share of
    decisions with an axis error above 0.05, and the error by decision index). Plays exactly as the held copy."""

    def __init__(self, held: exploit.HeldPlayer, teacher, decisions: int = exploit.CHOICE_LOG_DECISIONS):
        self.held, self.teacher, self.team, self.name = held, teacher, held.team, held.name
        self.decisions = int(decisions)
        self.sq = self.big = self.count = self.by_index = None
        self._first: Tensor | None = None

    def reset(self, games: Tensor) -> None:
        self.held.reset(games)
        self.teacher.reset(games)
        self._first = torch.ones_like(games) if self._first is None else self._first & ~games

    def act(self, obs: Tensor) -> Tensor:
        decide = self.held.tick % self.held.hold == 0
        index = (self.held.tick // self.held.hold).clamp(max=self.decisions - 1)
        out = self.held.act(obs)
        t = self.teacher.act(obs)
        keep = ((obs[..., ALIVE] > ALIVE_MIN) & (decide & self._first)[:, None]).to(obs.dtype)       # [N, G]
        err = (out - t) * keep[..., None]
        if self.sq is None:
            dev = obs.device
            self.sq = torch.zeros(ACT_DIM, dtype=torch.float64, device=dev)
            self.big = torch.zeros((), dtype=torch.long, device=dev)
            self.count = torch.zeros((), dtype=torch.long, device=dev)
            self.by_index = torch.zeros(self.decisions, 2, dtype=torch.float64, device=dev)
        self.sq += err.double().pow(2).sum(dim=(0, 1))
        self.big += ((err.abs().amax(dim=-1) > ERROR_SCALE) & (keep > 0)).sum()
        self.count += keep.sum().long()
        per_game = err.double().pow(2).sum(dim=(1, 2))
        self.by_index[:, 0].index_add_(0, index, per_game)
        self.by_index[:, 1].index_add_(0, index, keep.double().sum(dim=1))
        return out

    def summary(self) -> dict:
        if self.sq is None:
            return {"rows": 0}
        n = max(int(self.count), 1)
        per = (self.sq / n).sqrt().cpu()
        idx = self.by_index.cpu()
        rmse_by_index = [math.sqrt(s / (ACT_DIM * c)) if c > 0 else None for s, c in idx.tolist()]
        return {"rows": int(self.count), "per_axis": [float(x) for x in per], "mean": float(per.mean()),
                "share_above_0p05": int(self.big) / n, "rmse_by_decision_index": rmse_by_index}


def _split(cells: list, team: str, cfg, n: int, device, seed: int, players: dict) -> SplitStrategy:
    """One team over the batch: per cell its player (``players[name]`` as given: already held where it should be; a
    script by name otherwise, seeded as ``exploit._team_split``)."""
    column = 0 if team == GUARD else 1
    offset = exploit.GUARD_SEED_OFFSET if team == GUARD else exploit.STRIKE_SEED_OFFSET
    parts = []
    for i, cell in enumerate(cells):
        name = cell[column]
        player = players[name] if name in players else make_strategy(name, team, cfg, n, device, seed + offset)
        parts.append((player, slice(i * n, (i + 1) * n)))
    return SplitStrategy(team, parts)


def play_seed_cells(cfg, size: str, cells: list, n: int, device, seed: int, ticks_cap: int, players: dict,
                    should_stop: Callable[[], bool] | None = None) -> dict:
    """``cells`` (Guard name, Strike name) side by side, n games each, on ONE start draw from ``seed`` tiled over the
    cells (``sweep.SweepGame``; the gate I, pilot and F reads' own starts, never L2.9's); the game seed is ``seed`` (the
    noise stream's). Guard names in ``players`` play that object (one object per cell); others are scripts. Returns
    host arrays over cells x n: outcome, end_step, nonfinite_actions, tags, guards_tagged, guards_removed, and
    start_sha256 per cell."""
    guards, strikes = sweep.parse_size(size)
    game = sweep.SweepGame(cfg, len(cells), int(n), guards, strikes, str(device), int(seed))
    game.should_stop = should_stop
    g = _split(cells, GUARD, cfg, n, device, seed, players)
    s = _split(cells, "strike", cfg, n, device, seed, players)
    res = play_match(game, g, s, max_steps=int(ticks_cap))
    host = {"outcome": res.outcome, "end_step": res.end_step, "nonfinite_actions": res.nonfinite_actions,
            "tags": game.tags, "guards_tagged": game.guards_tagged, "guards_removed": game.guards_removed,
            "start_pos_m": res.start_pos_m}
    out = {k: v.detach().cpu().numpy() for k, v in host.items()}
    out["start_sha256"] = [exploit.starts_sha(out["start_pos_m"][i * n:(i + 1) * n]) for i in range(len(cells))]
    return out


def holds(pg: dict, k: int, n: int) -> int:
    """Holds in cell ``k`` over all its n games (an unfinished game is no hold)."""
    return int(np.sum(pg["outcome"][k * n:(k + 1) * n] == GUARD_WIN))


def read_plumbing(pg: dict, n: int, phase: str) -> dict:
    """Paired starts (one start set over every cell), one for one, no non-finite action, for an own-seed batch."""
    shas = set(pg["start_sha256"])
    bad = int(np.sum((pg["guards_removed"] != pg["tags"]) | (pg["guards_tagged"] != pg["tags"])))
    nf = int(np.sum(pg["nonfinite_actions"]))
    return {f"ctl_paired_starts_{phase}": {"status": PASS if len(shas) == 1 else FAIL, "phase": phase,
                                           "detail": f"{len(shas)} start set(s) over {len(pg['start_sha256'])} cells"},
            f"tags_one_for_one_{phase}": {"status": PASS if bad == 0 else FAIL, "phase": phase,
                                          "detail": f"{bad} games not one for one of {len(pg['tags'])}"},
            f"no_nonfinite_actions_{phase}": {"status": PASS if nf == 0 else "NONFINITE", "phase": phase,
                                              "detail": f"{nf} non-finite actions"}}


def clip_picks(copy_outcome, teacher_outcome) -> list[int]:
    """The 2-D clip games of one cell (spec section 6): the first game the copy holds, the first it is reached, the
    first the teacher holds and the first the teacher is reached (game indices of the clip seed's starts, each once,
    in that order); both players are drawn on every picked index, so copy and teacher pair on the same game."""
    picks = []
    for out in (np.asarray(copy_outcome), np.asarray(teacher_outcome)):
        for want in (GUARD_WIN, STRIKE_WIN):
            hit = np.nonzero(out == want)[0]
            if hit.size and int(hit[0]) not in picks:
                picks.append(int(hit[0]))
    return picks


def starts_sha_of_seed(cfg, size: str, n: int, seed: int, kind: str = "read") -> str:
    """The sha256 of the first ``n`` starts a seed draws on the CPU: ``kind`` "read" (``sweep.SweepGame``, the reads'
    own starts) or "train" (``exploit_train.TrainGame``, the I data's first games). The seed test's starts."""
    guards, strikes = sweep.parse_size(size)
    if kind == "read":
        game = sweep.SweepGame(cfg, 1, int(n), guards, strikes, "cpu", int(seed))
    elif kind == "train":
        game = exploit_train.TrainGame(cfg, int(n), guards, strikes, device="cpu", seed=int(seed))
    else:
        raise ValueError(f"kind 'read' or 'train', got {kind!r}")
    game.reset()
    return exploit.starts_sha(game.pos_m[:int(n)].cpu().numpy())


# ================================================================================================ the I gate file
ARMS = {"C": ("2v1", "S"), "S": ("4v3", "S"), "M": ("4v3", "M")}      # arm -> (size, teacher rule)
ARM_FILE_NAMES = {"C": "c2v1", "S": "s4v3", "M": "m4v3"}
ARM_DIGITS = {"C": 1, "S": 2, "M": 3}                                 # spec section 5: the arm digit a
SEED_DIGITS = {"C": (0, 1, 2, 3), "S": (0, 9, 1, 2, 3), "M": (0, 9, 1, 2, 3)}
SEED_BLOCKS = {"data": 171100, "fit": 171200, "strike": 171700}      # 1711as, 1712as, 1717as
FILL_MARK = exploit.FILL_MARK
HEX64 = re.compile(r"[0-9a-f]{64}")
_KEYS = {
    "run": {"task", "kind", "arm", "size", "device", "position_noise", "base_gates", "base_gates_sha256",
            "cap_check_every_ticks"},
    "teacher": {"rule", "matrix", "matrix_sha256"},
    "data": {"games", "ticks", "hold_ticks", "validation_share", "copy_sigma", "copy_sampled_share"},
    "dagger": {"script_share"},
    "fit": {"epochs", "hidden", "learning_rate", "learning_rate_final", "warmup_share", "batch", "check_states"},
    "pilot": {"dagger_epochs", "epochs_tried", "epoch_rmse_tol", "hidden_tried", "data_seed", "fit_seed", "read_seed"},
    "gate_i": {"read_seed", "second_read_seed", "read_games", "ticks_cap", "tol_sd", "tol_floor_share"},
    "controls": {"games", "ticks_cap", "k6_strike"},
    "seeds": None,
    "videos": {"clip_seed", "games", "max_ticks", "hard_cells", "speed", "fps", "dpi"},
    "caps": {"job_gpu_h", "pilot_gpu_h"},
}
_OPTIONAL = {"controls": {"zero_hold_max_games"}}
HG_KEYS = {"held_line"}


@dataclass(frozen=True)
class ImitGates:
    """An I gate file as loaded (spec section 5): ``sha256`` of its bytes, its tables, and the base route 1 gate file
    (``base``, ``exploit.load_gates``) it names and pins."""
    path: str
    sha256: str
    data: dict
    base: exploit.ExploitGates

    def __getitem__(self, key: str) -> dict:
        return self.data[key]

    @property
    def arm(self) -> str:
        return self.data["run"]["arm"]

    @property
    def size(self) -> str:
        return self.data["run"]["size"]


def is_fill(value) -> bool:
    return isinstance(value, str) and value.startswith(FILL_MARK)


def _int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def load_imit_gates(path: str | Path, root: Path = exploit.ROOT) -> ImitGates:
    """Load and check an I gate file; ValueError names the first problem: an unknown or missing table or key, an arm
    whose size or rule is not its own, a base gate file that does not load or is off its sha256 pin, a hold that is not
    the base recipe's decision_ticks, a DAgger schedule not starting at the teacher alone, a seed table not the arm's
    digits or a seed outside its block, a FILL value of the wrong kind."""
    path = Path(path)
    raw = path.read_bytes()
    data = tomllib.loads(raw.decode())
    tables = set(_KEYS) | ({"hg"} if "hg" in data else set())
    if set(data) != tables:
        raise ValueError(f"{path.name}: tables {sorted(data)}, expected {sorted(tables)}")
    for name, keys in _KEYS.items():
        if keys is None:
            continue
        exploit._exact(data[name], keys, name, frozenset(_OPTIONAL.get(name, set())))
    run = data["run"]
    if run["arm"] not in ARMS:
        raise ValueError(f"run.arm one of {sorted(ARMS)}, got {run['arm']!r}")
    size, rule = ARMS[run["arm"]]
    if run["size"] != size or data["teacher"]["rule"] != rule:
        raise ValueError(f"arm {run['arm']}: size {size} and teacher rule {rule!r}, got {run['size']!r}, "
                         f"{data['teacher']['rule']!r}")
    if run["position_noise"] not in noise_rule.POSITION_NOISE_VALUES:
        raise ValueError(f"run.position_noise one of {noise_rule.POSITION_NOISE_VALUES}")
    if ("hg" in data) != (run["arm"] == "C"):
        raise ValueError("[hg] (the pinned held-12 line of the no-drop gate) belongs to the C file only")
    base_path = Path(root) / run["base_gates"]
    if not base_path.is_file():
        raise ValueError(f"run.base_gates {run['base_gates']} does not exist")
    if exploit.sha256_file(base_path) != run["base_gates_sha256"]:
        raise ValueError(f"run.base_gates {run['base_gates']} has sha256 {exploit.sha256_file(base_path)}, the file "
                         f"pins {run['base_gates_sha256']}")
    base = exploit.load_gates(base_path)
    if base.run["size"] != size or base.hg is None:
        raise ValueError(f"run.base_gates must be the {size} route 1 HG gate file")
    t = data["teacher"]
    if not str(t["matrix"]).endswith(".json") or not (is_fill(t["matrix_sha256"]) or HEX64.fullmatch(
            str(t["matrix_sha256"]))):
        raise ValueError("teacher.matrix: a .json path; teacher.matrix_sha256: 64 hex digits or a FILL_ mark")
    d = data["data"]
    if d["hold_ticks"] != int(base.trainer["decision_ticks"]):
        raise ValueError(f"data.hold_ticks {d['hold_ticks']} is not the recipe's decision_ticks "
                         f"{base.trainer['decision_ticks']}")
    if not all(_int(d[k]) and d[k] > 0 for k in ("games", "ticks")) or d["ticks"] % d["hold_ticks"]:
        raise ValueError("data.games, data.ticks: whole numbers > 0, ticks a multiple of hold_ticks")
    shares = data["dagger"]["script_share"]
    if not shares or shares[0] != 1.0 or not all(_num(b) and 0 <= b <= 1 for b in shares):
        raise ValueError(f"dagger.script_share: shares in [0, 1] starting at 1.0 (round 0 is the teacher's), got "
                         f"{shares!r}")
    f, p = data["fit"], data["pilot"]
    if not (is_fill(f["epochs"]) or f["epochs"] in p["epochs_tried"]):
        raise ValueError(f"fit.epochs: one of pilot.epochs_tried {p['epochs_tried']} or a FILL_ mark")
    if not (is_fill(f["hidden"]) or f["hidden"] in p["hidden_tried"]):
        raise ValueError(f"fit.hidden: one of pilot.hidden_tried {p['hidden_tried']} or a FILL_ mark")
    if max(p["epochs_tried"]) != p["epochs_tried"][-1]:
        raise ValueError("pilot.epochs_tried: ascending, the stop last")
    for k in ("job_gpu_h", "pilot_gpu_h"):
        v = data["caps"][k]
        if not (is_fill(v) or (_num(v) and v > 0)):
            raise ValueError(f"caps.{k}: hours above 0 or a FILL_ mark")
    gi = data["gate_i"]
    if gi["second_read_seed"] == gi["read_seed"]:
        raise ValueError(f"gate_i.second_read_seed must differ from read_seed {gi['read_seed']}: the second read after "
                         f"the fix round plays fresh starts (spec section 3)")
    gated = exploit.hg_gated_set(base)
    if data["controls"]["k6_strike"] not in gated:
        raise ValueError(f"controls.k6_strike: a gated script {gated}")
    if any(c not in gated for c in data["videos"]["hard_cells"]):
        raise ValueError(f"videos.hard_cells: gated scripts {gated}")
    want = {f"s{s}" for s in SEED_DIGITS[run["arm"]]}
    seeds = data["seeds"]
    if set(seeds) != want:
        raise ValueError(f"seeds: the arm's seed digits {sorted(want)}, got {sorted(seeds)}")
    a = ARM_DIGITS[run["arm"]]
    for key, table in seeds.items():
        s = int(key[1:])
        exploit._exact(table, set(SEED_BLOCKS), f"seeds.{key}")
        for purpose, block in SEED_BLOCKS.items():
            if table[purpose] != block + SEED_STRIDE * a + s:
                raise ValueError(f"seeds.{key}.{purpose}: {block + SEED_STRIDE * a + s} (block {block}, arm digit {a}, seed "
                                 f"digit {s}; spec section 5), got {table[purpose]!r}")
    if "hg" in data:
        exploit._exact(data["hg"], HG_KEYS, "hg")
        line = data["hg"]["held_line"]
        if line != base.hg["held_line"]:
            raise ValueError(f"hg.held_line {line} must pin the base gate file's held line {base.hg['held_line']}")
    return ImitGates(path=str(path), sha256=hashlib.sha256(raw).hexdigest(), data=data, base=base)


def unfilled(g: ImitGates) -> list[str]:
    """The FILL_ keys left (a run of record refuses any; the pilot needs only the matrix pin filled)."""
    out = []
    for table, key in (("teacher", "matrix_sha256"), ("fit", "epochs"), ("fit", "hidden"), ("caps", "job_gpu_h"),
                       ("caps", "pilot_gpu_h")):
        if is_fill(g[table][key]):
            out.append(f"[{table}] {key}")
    return out


def seeds_of(g: ImitGates, seed_digit: int, pilot: bool = False) -> dict:
    """{data, fit, strike} of a seed digit; the pilot's own (data_seed, fit_seed; its Strike pool from data_seed)."""
    if pilot:
        p = g["pilot"]
        return {"data": int(p["data_seed"]), "fit": int(p["fit_seed"]), "strike": int(p["data_seed"])}
    key = f"s{int(seed_digit)}"
    if key not in g["seeds"]:
        raise ValueError(f"arm {g.arm} has no seed digit {seed_digit} (its digits {SEED_DIGITS[g.arm]})")
    return {k: int(v) for k, v in g["seeds"][key].items()}
