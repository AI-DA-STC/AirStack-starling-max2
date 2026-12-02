"""STE task L2.11 (strike dwell, owner ruling R75): with ``partner_rules.win_steps_in_zone = 1`` the game plays exactly
as before the dwell existed, on every motion path.

The record (``tests/data/ste_l211_dwell_n1_golden.json``) was made from 286e808a (``development`` before L2.11, the
commit the branch ``l211-dwell`` was cut from), whose ``SvgGame`` refused any value but 1. It holds fingerprints (sha256
of each tensor's dtype, shape and bytes, stacked over the steps) of every output of six short runs, each crossing many
auto-resets and one ``reset(seed)``, and of every per-game array of one sweep batch:

- ``pure_partner`` / ``contact_pure``: ``configs/s2_game.toml``, pure partner rules and the contact preset, drop-outs on;
- ``blocking_noise``: the L2.9 ratio test's blocking game (``configs/ste_l2/blocking_1p15_noise_true.toml``: tier 1,
  fitted drone, tag off, position noise on), the game L2.11 sweeps;
- ``blocking_restart``: the same through ``ste/exploit_train.TrainGame.restart(mask)`` (half the games restarted mid-game);
- ``drawn_landing_tag``: ``configs/ste_l2/drone_loss_drawn.toml`` (drawn team sizes 5v3 slots, landing on, study tag on);
- ``physics_tag_landing``: ``configs/ste_l2/l26_landing_tag_1p15.toml`` on tier 2 (physics backend, the PyTorch
  reference world ``TorchRigidBodyWorld``, CPU);
- ``sweep_batch``: one ``ste/sweep.play_batch`` batch of the blocking game at 4v3 (``SweepGame``, the scripted Guard and
  Strike players, the first-game records and the pass record ``reached`` that L2.11 part 1 changed; L2.9's main game
  file, position noise on), 6 cells x 8 games, 20 filter sweeps, 300-tick games: the sweep path the L2.11 runs and N1-REPRO play, in small (the
  full L2.9 batch, 72 cells x 1,000 games, is N1-REPRO's job on the GPU).

Every output is fingerprinted: positions, velocity, yaw, alive, step counts, the critic state, outcome, done, end step,
both rewards, every observation tensor and every info key (so a new info key at N = 1 fails too). Each run asserts that
it saw a reach (Strike win), a time-out or a Guard win, and auto-resets, so the outcome line is exercised.

Whole-number fingerprints are one record for every CPU; decimal ones one record per PyTorch CPU capability (as
``tests/test_game_tag_off_golden.py``); the sweep batch's every fingerprint is per capability (under NO AVX its outcomes
and end ticks differ as well: the scripts and the filter turn last-bit differences into another game). On a CPU whose capability has no record the check re-runs itself in a subprocess
under ``ATEN_CPU_CAPABILITY=avx2`` (never a skip).

Record (from 286e808a only; the archive goes to a scratch folder outside the repository), one capability per call:

    git -C ~/AirStack-starling-max2 archive 286e808a svg_training/source svg_training/configs svg_training/params \\
        | tar -x -C <scratch>
    cd svg_training && PYTHONPATH=<scratch>/svg_training/source python tests/test_ste_l211_dwell_n1_golden.py --write-golden
    ATEN_CPU_CAPABILITY=avx2 PYTHONPATH=... python tests/test_ste_l211_dwell_n1_golden.py --write-golden
    ATEN_CPU_CAPABILITY=default PYTHONPATH=... python tests/test_ste_l211_dwell_n1_golden.py --write-golden

Recorded 2 Dec 2026 on the home RTX 5090 workstation (AMD Ryzen 9 9950X3D: AVX512 native, AVX2 and NO AVX forced).
This file imports only names that exist at 286e808a. CPU, float32, scripted commands from a fixed generator.
"""
import hashlib
import json
import os
import pathlib
import subprocess
import sys

import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
if "--write-golden" not in sys.argv:          # the writer takes the source tree from PYTHONPATH (the old commit)
    sys.path.insert(0, str(ROOT / "source"))
from svg_training.core.game import STRIKE_WIN, GUARD_WIN, SvgGame  # noqa: E402
from svg_training.core.game_config import CONFIGS, load_game_cfg  # noqa: E402
from svg_training.core.physics_layer import load_game_physics_params  # noqa: E402
from svg_training.models.rigid_body import TorchRigidBodyWorld  # noqa: E402
from svg_training.ste import sweep  # noqa: E402
from svg_training.ste.exploit_train import TrainGame  # noqa: E402

GOLDEN = ROOT / "tests" / "data" / "ste_l211_dwell_n1_golden.json"
FALLBACK_CAPABILITY = "avx2"
SEED = 3
# name: (game file under configs/, Guard drones, Strike drones, games, steps, game ticks, changes)
RUNS = {
    "pure_partner": ("s2_game.toml", 3, 3, 8, 300, 120, {"dropout_fraction": 0.5}),
    "contact_pure": ("s2_game.toml", 3, 3, 8, 300, 120, {"preset": "contact", "dropout_fraction": 0.5,
                                                         "contact.guard_survives_tag_prob": 0.5}),
    "blocking_noise": ("ste_l2/blocking_1p15_noise_true.toml", 3, 3, 6, 300, 100, {}),
    "blocking_restart": ("ste_l2/blocking_1p15_noise_true.toml", 3, 3, 6, 300, 100, {}),
    "drawn_landing_tag": ("ste_l2/drone_loss_drawn.toml", 5, 3, 6, 300, 100, {"dropout_fraction": 0.5}),
    "physics_tag_landing": ("ste_l2/l26_landing_tag_1p15.toml", 3, 3, 4, 240, 100, {"starling.backend": "physics"}),
}
FILTER_SWEEPS = 20                             # the Starling-layer runs: few filter sweeps keep the test fast


def _cfg(name: str):
    path, _, _, _, _, ticks, changes = RUNS[name]
    cfg, _ = load_game_cfg(CONFIGS / path, use_local=False)
    kw = {"rules.game_steps": ticks, **changes}
    if cfg.starling.enabled:
        kw["starling.filter_iterations"] = FILTER_SWEEPS
    return cfg.replace(**kw)


def _actions(game: SvgGame, gen: torch.Generator) -> dict[str, torch.Tensor]:
    """Strike drones head for the zone centre, Guard drones for the nearest live Strike drone; noise from ``gen``."""
    g = game.guards
    pos = game.pos_m
    to_zone = torch.cat((game.arenas.zone_centre_m[:, None, :] - pos[:, g:, :2],
                         torch.zeros_like(pos[:, g:, :1])), dim=-1)                         # [N, S, 3]
    rel = pos[:, None, g:, :] - pos[:, :g, None, :]                                        # [N, G, S, 3]
    dist = rel.norm(dim=-1).masked_fill(~game.alive[:, None, g:], float("inf"))
    nearest = dist.argmin(dim=2)                                                           # [N, G]
    to_strike = torch.gather(rel, 2, nearest[:, :, None, None].expand(-1, -1, 1, 3))[:, :, 0]
    heading = torch.cat((to_strike, to_zone), dim=1)
    heading = heading / heading.norm(dim=-1, keepdim=True).clamp(min=1e-6)
    noise = torch.rand(*heading.shape, generator=gen) * 2.0 - 1.0
    a = torch.cat((heading + 0.6 * noise, torch.rand(*heading.shape[:2], 1, generator=gen) * 2.0 - 1.0), dim=-1)
    a = a.clamp(-1.0, 1.0)
    return {"guard": a[:, :g], "strike": a[:, g:]}


def _outputs(game: SvgGame, out) -> dict[str, torch.Tensor]:
    """Every output of one step: the game's state after it, the step's result, every observation and info tensor."""
    values = {"pos_m": game.pos_m, "vel_mps": game.vel_mps, "yaw": game.yaw, "alive": game.alive,
              "steps": game.steps, "state": game.state(), "outcome": out.outcome, "done": out.done,
              "end_step": out.end_step}
    values.update({f"reward_{k}": v for k, v in out.reward.items()})
    values.update({f"obs_{k}": v for k, v in out.obs.items()})
    values.update({f"info_{k}": v for k, v in out.info.items()})
    return values


def golden_run(name: str) -> dict[str, torch.Tensor]:
    """The run's steps; every output stacked over steps [T, ...]. ``reset(SEED + 100)`` half-way; the restart run
    restarts the even games every 25 steps (``TrainGame.restart``)."""
    cfg = _cfg(name)
    _, guards, strikes, games, steps, _, _ = RUNS[name]
    world = None
    if cfg.starling.enabled and cfg.starling.backend == "physics":
        p = load_game_physics_params(cfg)
        world = TorchRigidBodyWorld(games, guards + strikes, p.airframe, p.physics_dt_s, "cpu")
    cls = TrainGame if name == "blocking_restart" else SvgGame
    game = cls(cfg, games, guards, strikes, device="cpu", seed=SEED, world=world)
    gen = torch.Generator().manual_seed(1000 + SEED)
    even = torch.arange(games) % 2 == 0
    log: dict[str, list[torch.Tensor]] = {}
    for t in range(steps):
        for k, v in _outputs(game, game.step(_actions(game, gen))).items():
            log.setdefault(k, []).append(v.clone())
        if t == steps // 2:
            game.reset(seed=SEED + 100)
        if name == "blocking_restart" and t % 25 == 12:
            game.restart(even)
    return {k: torch.stack(v) for k, v in log.items()}


SWEEP_TICKS = 300                              # short games: time-outs (Guard wins) and reaches in one small batch
SWEEP_CELLS = (("guard_field", "strike_straight"), ("guard_parked_centre", "strike_straight"),
               ("guard_mark_edge_z", "strike_sacrifice"), ("guard_mirror", "strike_converge"),
               ("guard_parked_ring", "strike_flank"), ("guard_field_z", "strike_high"))


def sweep_run() -> dict[str, torch.Tensor]:
    """Every per-game array of one sweep batch (``sweep.play_batch``, CPU): the blocking game at 4v3, SWEEP_CELLS x 8
    games, to the time-out."""
    cfg, _ = load_game_cfg(CONFIGS / "ste_l2" / "blocking_1p15_noise.toml", use_local=False)
    cfg = cfg.replace(**{"starling.filter_iterations": FILTER_SWEEPS, "rules.game_steps": SWEEP_TICKS})
    run = {"games_per_cell": 8, "device": "cpu", "seed": 110000, "ticks_cap": SWEEP_TICKS}
    res = sweep.play_batch(cfg, "4v3", SWEEP_CELLS, run)
    return {k: torch.as_tensor(v) for k, v in res.per_game.items()}


def fingerprint(t: torch.Tensor) -> str:
    """sha256 of a CPU tensor's dtype, shape and bytes."""
    h = hashlib.sha256(f"{t.dtype}{tuple(t.shape)}".encode())
    h.update(t.contiguous().numpy().tobytes())
    return h.hexdigest()


def fingerprints() -> tuple[dict, dict]:
    """(whole, decimal): {run: {output: fingerprint}}; decimal = floating-point outputs, whole = the rest."""
    whole: dict[str, dict[str, str]] = {}
    decimal: dict[str, dict[str, str]] = {}
    for name in RUNS:
        now = golden_run(name)
        ended = now["end_step"] > 0
        # the run must exercise the outcome line: reaches, Guard wins, auto-resets
        assert (now["outcome"] == STRIKE_WIN).any(), f"{name}: no reach, the zone test is not checked"
        assert (now["outcome"] == GUARD_WIN).any(), f"{name}: no Guard win"
        assert ended.sum() >= ended.shape[1], f"{name}: too few games ended"
        whole[name] = {k: fingerprint(v) for k, v in now.items() if not v.is_floating_point()}
        decimal[name] = {k: fingerprint(v) for k, v in now.items() if v.is_floating_point()}
    now = sweep_run()
    assert (now["outcome"] == STRIKE_WIN).any() and (now["outcome"] == GUARD_WIN).any(), "sweep_batch: one outcome only"
    assert now["reached"].any(), "sweep_batch: no drone reached, the pass record is not checked"
    # every output of the sweep batch is per capability: under NO AVX its outcomes and end ticks differ too (the
    # scripted players and the safety filter turn last-bit differences into another game), measured 2 Dec 2026
    whole["sweep_batch"] = {}
    decimal["sweep_batch"] = {k: fingerprint(v) for k, v in now.items()}
    return whole, decimal


def differences() -> tuple[str, list[str]]:
    """(capability checked, every difference from the record). Raises KeyError if this capability has no record."""
    record = json.loads(GOLDEN.read_text())
    cap = torch.backends.cpu.get_cpu_capability()
    expected_decimal = record["decimal"][cap]
    whole, decimal = fingerprints()
    found = []
    for kind, now, old in (("whole-number", whole, record["whole"]), (f"decimal ({cap})", decimal, expected_decimal)):
        if set(now) != set(old):
            found.append(f"{kind}: runs {sorted(now)} against the record's {sorted(old)}")
            continue
        for run in now:
            if set(now[run]) != set(old[run]):
                found.append(f"{run}: outputs {sorted(set(now[run]) ^ set(old[run]))} are not in both")
            found += [f"{run}: {k} ({kind}) differs from the 286e808a record" for k in now[run]
                      if k in old[run] and now[run][k] != old[run][k]]
    return cap, found


def run_check_subprocess(capability: str) -> None:
    """``--check`` in a fresh Python with ATEN_CPU_CAPABILITY=capability; asserts it passed."""
    env = {**os.environ, "ATEN_CPU_CAPABILITY": capability, "PYTHONPATH": str(ROOT / "source"),
           "CUDA_VISIBLE_DEVICES": ""}
    run = subprocess.run([sys.executable, "-B", str(pathlib.Path(__file__)), "--check"], env=env,
                         capture_output=True, text=True, cwd=ROOT)
    assert run.returncode == 0, f"--check under ATEN_CPU_CAPABILITY={capability} failed:\n{run.stdout}\n{run.stderr}"


def test_dwell_n1_plays_the_pre_l211_game_bit_for_bit():
    """win_steps_in_zone = 1 (every committed game file): every output of every run equals the 286e808a record."""
    record = json.loads(GOLDEN.read_text())
    cap = torch.backends.cpu.get_cpu_capability()
    if cap in record["decimal"]:
        cap, found = differences()
        assert not found, "\n".join(found)
        return
    assert os.environ.get("ATEN_CPU_CAPABILITY") != FALLBACK_CAPABILITY, (
        f"capability {cap} under ATEN_CPU_CAPABILITY={FALLBACK_CAPABILITY} has no record")
    run_check_subprocess(FALLBACK_CAPABILITY)


def test_the_check_runs_under_another_capability():
    """The subprocess path (used on a CPU without its own record), run here under NO AVX against that record."""
    run_check_subprocess("default")


def test_every_run_plays_with_one_tick_to_win():
    """The record guards the N = 1 game: every run's game file says win_steps_in_zone = 1."""
    for name in RUNS:
        assert _cfg(name).rules.win_steps_in_zone == 1, name


if __name__ == "__main__" and "--check" in sys.argv:
    capability, problems = differences()
    if problems:
        sys.exit(f"capability {capability}:\n" + "\n".join(problems))
    print(f"checked capability {capability}: equal to the 286e808a record")

if __name__ == "__main__" and "--write-golden" in sys.argv:
    whole_now, decimal_now = fingerprints()
    saved = json.loads(GOLDEN.read_text()) if GOLDEN.exists() else {"whole": whole_now, "decimal": {}}
    if saved["whole"] != whole_now:
        sys.exit("refused: the whole-number outputs differ from the record; record only from a known-good commit")
    saved["decimal"][torch.backends.cpu.get_cpu_capability()] = decimal_now
    saved["_how"] = ("tests/test_ste_l211_dwell_n1_golden.py --write-golden from 286e808a (pre-L2.11), CPU, one "
                     "capability per call; see the module docstring")
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(json.dumps(saved, indent=1, sort_keys=True) + "\n")
    print(f"wrote {GOLDEN} for capability {torch.backends.cpu.get_cpu_capability()}")
