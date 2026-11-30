"""Route 3, stage LS1, task LS1-M1-T3: the skill network (``ste/skill_net.py``; plan
ste_learning/drafts/LS1_TASK_PLAN.md, contracts C2 and C3).

1. The output is clipped and linear inside [-1, 1].      6. The slot and the code change the command.
2. The zeroed inputs cannot change a command.            7. Flying builds no autograd graph.
3. The normaliser clamps a constant input's std.         8. Save, load and every refusal; the preflight's list.
4. A drone that is out gets zero on every path.          9. The game constants are read from the config.
5. One code = the gathered all codes (batch numerics).

LS1-R build merge M5 (SkillNet v2; design ste_learning/drafts/LS1_REDESIGN.md 3.4 to 3.6, 3.8, 5.1): tests 1, 3, 4, 6
and 8 changed with it (the stacked layers, the feature normaliser, the slot test on a non-zero Guard skill, FORMAT 2 and
its payload keys), and

10. Masked output channels are exactly +0 on every path (forward, one code, all codes, all_codes_flat, ONNX).
11. ``all_codes_flat`` is every code of each row; ``all_codes`` goes through it.
12. Each skill is its own network (another skill's weights, and inputs past its own width, change nothing).
13. The outputs are in the zone-line frame.
14. The ONNX graph at opset 17 (features and network) equals torch within 1e-5.
15. The contract of 3.1 (forward, one_code, all_codes, the attributes) is unchanged; the output mask starts all ones.

LS1-R build merge M6a: per-skill sizes and the pilot's normaliser rule (tests 3 and 8 changed with them), and
16. Mixed sizes: one stack per size group, outputs back in code order (equal sizes keep M5's layout); the payload
    stores the per-skill dict and the groups; a list ``hidden`` still loads; ONNX within 1e-5 with mixed sizes.
17. The normaliser leaves the columns found all 0 or 1 in the training data as they are (no fixed flag list).

No training: the networks are fixed (``tests/_ste_ls1.tiny_net``). CPU only."""
import ast
import dataclasses
import hashlib
import inspect
import io
import warnings
from pathlib import Path

import numpy as np
import pytest
import torch

from _ste_ls1 import ROOT, SKILLS_GATES, save_tiny_net, team_obs, tiny_net
from _torch_threads import default_torch_threads  # noqa: F401  (autouse: CPU numerics at the default thread count)
from svg_training.core.observations import INTERFACE_VERSION, OBS_DIM, ObsView
from svg_training.ste import exploit, skill_features, skill_net, skills

V = ObsView()
TOL = 1e-6                    # one code against all codes: rows run in batches of different size (plan constraint 8)
ZEROED = (6, 7, 10, 11)       # tiny_net's default zeroed inputs
FLOOR = 0.0029                # a made-up std floor
SIDES = ("strike", "guard")
MODULE = ROOT / "source" / "svg_training" / "ste" / "skill_net.py"
ONNX_ATOL = 1e-5              # the ONNX graph against torch (design 3.4, 5.1)
HEIGHT = ("strike_high", "strike_low")


@pytest.fixture(scope="module")
def gates():
    return exploit.load_gates(SKILLS_GATES)


@pytest.fixture(scope="module")
def cfg(gates):
    return exploit.variant_cfg(gates, "base")


@pytest.fixture(scope="module")
def obs_of(gates):
    """side -> obs [64, 3, OBS_DIM] float32 after 40 ticks of scripted play."""
    return {side: team_obs(gates, side)[1] for side in SIDES}


def live_rows(obs, count=64):
    rows = obs.reshape(-1, OBS_DIM)
    rows = rows[rows[:, V.alive] > 0.5]
    assert rows.shape[0] >= count, f"only {rows.shape[0]} live rows"
    return rows[:count]


def inputs(rows, slot=0, z=0):
    b = rows.shape[0]
    return rows, torch.full((b,), slot, dtype=torch.long), torch.full((b,), z, dtype=torch.long)


def test_the_observations_are_float32(obs_of):
    for side in SIDES:
        assert obs_of[side].dtype == torch.float32 and obs_of[side].shape == (64, 3, OBS_DIM)


# ------------------------------------------------------------------------------------------------ 1
@pytest.mark.parametrize("side", SIDES)
def test_output_is_clipped_linear(side, gates, obs_of):
    net = tiny_net(side, gates)
    with torch.no_grad():
        net.mlp[-1].weight.mul_(100)
        net.mlp[-1].bias.mul_(100)
        rows, slot, z = inputs(live_rows(obs_of[side]))
        out = net(rows, slot, z)
        raw = net(rows, slot, z, clip=False)
    assert out.abs().max() <= 1 and (out.abs() == 1).any()
    assert raw.abs().max() > 1
    assert torch.equal(out, raw.clamp(-1, 1))             # inside [-1, 1] the command is the linear output


# ------------------------------------------------------------------------------------------------ 2
@pytest.mark.parametrize("side", SIDES)
def test_zeroed_inputs_do_not_change_the_command(side, gates, obs_of):
    net = tiny_net(side, gates)
    rows, slot, z = inputs(live_rows(obs_of[side]))
    other = rows.clone()
    gen = torch.Generator().manual_seed(11)
    other[:, list(ZEROED)] = torch.randn(rows.shape[0], len(ZEROED), generator=gen) * 50
    with torch.no_grad():
        assert torch.equal(net(rows, slot, z), net(other, slot, z))
        moved = rows.clone()
        moved[:, 0] += 1.0                                # a kept input (own x) does move it
        assert not torch.equal(net(rows, slot, z), net(moved, slot, z))
    with torch.no_grad():                                 # a stale normaliser cannot leak a zeroed input either
        net.set_normaliser(torch.randn(OBS_DIM, generator=gen), torch.rand(OBS_DIM, generator=gen), FLOOR)
        shape = (net.k, net.features.d_max)
        net.set_feature_normaliser(torch.randn(shape, generator=gen), torch.rand(shape, generator=gen), FLOOR)
        assert torch.equal(net(rows, slot, z), net(other, slot, z))
        other[:, list(ZEROED)] = float("nan")             # not even a nan there reaches the command
        assert torch.equal(net(rows, slot, z), net(other, slot, z))


# ------------------------------------------------------------------------------------------------ 3
def test_normaliser_clamps_a_constant_input(gates, obs_of):
    net = tiny_net("strike", gates)
    rows, slot, z = inputs(live_rows(obs_of["strike"]))
    std = rows.std(dim=0)
    std[[V.zone_radius, V.arena_half, 0]] = 0.0
    net.set_normaliser(rows.mean(dim=0), std, FLOOR)
    assert net.in_std.min() == torch.tensor(FLOOR)
    assert net.in_std.dtype == torch.float32
    with torch.no_grad():
        assert torch.isfinite(net(rows, slot, z)).all()
    with pytest.raises(ValueError, match="mean and std"):
        net.set_normaliser(torch.zeros(OBS_DIM - 1), std, FLOOR)
    # the feature normaliser [K, d_max]: floored, and it leaves the columns the caller marks raw alone (M6a: the
    # pilot's data rule, test 17; here the padding)
    shape = (net.k, net.features.d_max)
    fstd = torch.full(shape, 2.0)
    fstd[:, -1] = 0.0
    raw = ~net.features.input_mask
    net.set_feature_normaliser(torch.full(shape, 0.5), fstd, FLOOR, raw)
    assert net.feat_std.min() == torch.tensor(FLOOR) and net.feat_std.shape == shape
    assert torch.equal(net.feat_mean[raw], torch.zeros(int(raw.sum()))) and bool((net.feat_std[raw] == 1).all())
    with torch.no_grad():
        assert torch.isfinite(net(rows, slot, z)).all()
    with pytest.raises(ValueError, match="mean and std"):
        net.set_feature_normaliser(torch.zeros(net.k, net.features.d_max - 1), fstd, FLOOR)


# ------------------------------------------------------------------------------------------------ 4
@pytest.mark.parametrize("side", SIDES)
def test_a_drone_that_is_out_gets_zero_on_every_path(side, gates, obs_of):
    net = tiny_net(side, gates)
    layers = [layer for layer in net.mlp if isinstance(layer, skill_net.StackedLinear)]
    assert len(layers) == 2 and all((layer.bias != 0).any() for layer in layers)
    obs = obs_of[side].clone()
    out = torch.zeros(obs.shape[:2], dtype=torch.bool)
    out[::2, 1] = True                                    # drone 1 of every other game is out
    out[1::4, 0] = True
    team = obs[..., V.team].clone()
    obs[out] = 0.0                                        # an out drone's row is zero but its team flag (observations.py)
    obs[..., V.team] = team
    live = obs[..., V.alive] > 0.5
    assert out.any() and live.any()
    gen = torch.Generator().manual_seed(3)
    z = torch.randint(0, net.k, obs.shape[:2], generator=gen)
    with torch.no_grad():
        slot = torch.arange(obs.shape[1]).repeat(obs.shape[0])
        fwd = net(obs.reshape(-1, OBS_DIM), slot, z.reshape(-1)).reshape(*obs.shape[:2], skill_net.COMMAND_DIM)
    one = skill_net.one_code(net, obs, z)
    every = skill_net.all_codes(net, obs)
    flat = net.all_codes_flat(obs.reshape(-1, OBS_DIM), slot).reshape(*obs.shape[:2], net.k, skill_net.COMMAND_DIM)
    raw = net.all_codes_flat(obs.reshape(-1, OBS_DIM), slot, clip=False).reshape(flat.shape)
    dead = ~live
    for result in (fwd, one, every, flat, raw):
        assert torch.all(result[dead] == 0)
        assert (result[live] != 0).any()


# ------------------------------------------------------------------------------------------------ 5
@pytest.mark.parametrize("side", SIDES)
def test_one_code_is_the_gathered_all_codes(side, gates, obs_of):
    net = tiny_net(side, gates)
    obs = obs_of[side]
    n, m = obs.shape[:2]
    z = torch.randint(0, net.k, (n, m), generator=torch.Generator().manual_seed(9))
    one = skill_net.one_code(net, obs, z)
    every = skill_net.all_codes(net, obs)
    assert one.shape == (n, m, skill_net.COMMAND_DIM)
    assert every.shape == (n, m, net.k, skill_net.COMMAND_DIM)
    gathered = every.gather(2, z[:, :, None, None].expand(n, m, 1, skill_net.COMMAND_DIM)).squeeze(2)
    torch.testing.assert_close(one, gathered, rtol=0, atol=TOL)
    for k in range(net.k):                                # every code, every drone
        torch.testing.assert_close(skill_net.one_code(net, obs, torch.full((n, m), k)), every[:, :, k], rtol=0, atol=TOL)
    with pytest.raises(ValueError, match="team size"):
        skill_net.one_code(net, obs[:, :2], z[:, :2])
    with pytest.raises(ValueError, match="team size"):
        skill_net.all_codes(net, obs[:, :2])


# ------------------------------------------------------------------------------------------------ 6
@pytest.mark.parametrize("side", SIDES)
def test_slot_and_code_change_the_command(side, gates, obs_of):
    net = tiny_net(side, gates)
    rows = live_rows(obs_of[side])
    with torch.no_grad():                                 # code 1: guard_parked_centre (code 0) is masked to 0 (3.6)
        base = net(*inputs(rows, slot=0, z=1))
        assert not torch.equal(base, net(*inputs(rows, slot=1, z=1)))
        assert not torch.equal(base, net(*inputs(rows, slot=0, z=2)))
        assert torch.equal(base, net(*inputs(rows, slot=0, z=1)))
    assert torch.equal(base, tiny_net(side, gates)(*inputs(rows, z=1)).detach())   # the seed fixes the weights


# ------------------------------------------------------------------------------------------------ 7
def test_flying_builds_no_graph(gates, obs_of):
    net = tiny_net("guard", gates)
    obs = obs_of["guard"]
    assert all(p.requires_grad for p in net.parameters())
    assert net(*inputs(live_rows(obs))).requires_grad       # the fit's path does build one
    z = torch.zeros(obs.shape[:2], dtype=torch.long)
    assert not skill_net.one_code(net, obs, z).requires_grad
    assert not skill_net.all_codes(net, obs).requires_grad


# ------------------------------------------------------------------------------------------------ 8
def _rewrite(path: Path, out: Path, **changes) -> tuple[Path, str]:
    """A copy of the saved file ``path`` with payload keys changed; (path, sha256 of the new bytes)."""
    payload = torch.load(path, weights_only=True)
    payload.update(changes)
    torch.save(payload, out)
    return out, hashlib.sha256(out.read_bytes()).hexdigest()


def test_round_trip_and_refusals(tmp_path, gates, cfg, obs_of):
    side = "strike"
    names = skills.team_skills(gates.players, side)
    path, sha = save_tiny_net(tmp_path, side, cfg, gates)
    assert path.is_absolute() and sha == hashlib.sha256(path.read_bytes()).hexdigest()
    payload = torch.load(path, weights_only=True)
    assert set(payload) == {"format", "team", "skills", "team_size", "guards", "strikes", "slot_width", "obs_dim",
                            "interface_version", "hidden", "zeroed_inputs", "std_floor", "scripted_sha256",
                            "game_file", "game_sha256", "game_constants", "provenance", "state_dict",
                            "arch", "features", "rung", "out_mask", "groups"}
    assert payload["format"] == skill_net.FORMAT == "ste-ls1-skill-net-2" and payload["obs_dim"] == OBS_DIM
    assert (payload["arch"], payload["features"]) == (skill_net.ARCH, skill_net.FEATURES)
    assert (skill_net.ARCH, skill_net.FEATURES) == ("per_skill_v1", "frame_v1")
    assert payload["rung"] == {s: ("R3" if s in skill_features.R3_SKILLS else "R2") for s in names}
    assert payload["out_mask"] == [[1, 1, 1, 1]] * len(names)
    assert payload["interface_version"] == INTERFACE_VERSION and payload["skills"] == names
    assert not Path(payload["game_file"]).is_absolute()
    game_sha = payload["game_sha256"]
    assert game_sha == gates.games["base"].sha256

    net, meta = skill_net.load_skill_net(path, team=side, skills=names, cfg=cfg, device="cpu", team_size=3,
                                         file_sha256=sha, game_sha256=game_sha)
    assert meta == skill_net.read_skill_net_meta(path) == {k: v for k, v in payload.items() if k != "state_dict"}
    assert not net.training and not any(p.requires_grad for p in net.parameters())
    rows = live_rows(obs_of[side])
    b = rows.shape[0]
    args = (rows, torch.arange(b) % 3, torch.arange(b) % net.k)
    assert torch.equal(net(*args), tiny_net(side, gates)(*args).detach())
    obs = obs_of[side]
    assert torch.equal(skill_net.all_codes(net, obs), skill_net.all_codes(tiny_net(side, gates), obs))

    def load(p=path, **over):
        kw = dict(team=side, skills=names, cfg=cfg, device="cpu", team_size=3, file_sha256=None, game_sha256=None)
        kw.update(over)
        return skill_net.load_skill_net(p, **kw)

    moved = dataclasses.replace(cfg, rules=dataclasses.replace(cfg.rules, keepout_strike_m=1.5))
    assert moved.rules.keepout_strike_m != cfg.rules.keepout_strike_m
    other_format, other_format_sha = _rewrite(path, tmp_path / "format.pt", format="ste-ls1-skill-net-0")
    format_one, _ = _rewrite(path, tmp_path / "format1.pt", format="ste-ls1-skill-net-1")
    bad_rung, _ = _rewrite(path, tmp_path / "rung.pt", rung=dict(payload["rung"], strike_flank="R4"))
    bad_arch, _ = _rewrite(path, tmp_path / "arch.pt", arch="shared_v1")
    bad_mask, _ = _rewrite(path, tmp_path / "mask.pt", out_mask=[[1, 1, 1]] * len(names))
    masked = [[0, 1, 0, 0]] + [[1, 1, 0, 0]] * (len(names) - 1)
    new_mask, _ = _rewrite(path, tmp_path / "newmask.pt", out_mask=masked)
    other_scripts, other_scripts_sha = _rewrite(path, tmp_path / "scripts.pt", scripted_sha256="f" * len(sha))
    other_width, other_width_sha = _rewrite(path, tmp_path / "width.pt", obs_dim=OBS_DIM + 2)
    with pytest.raises(ValueError, match="file sha256"):
        load(file_sha256="0" * len(sha))
    with pytest.raises(ValueError, match="format"):
        load(other_format)
    with pytest.raises(ValueError, match="format: the file is 'ste-ls1-skill-net-1'"):
        load(format_one)                                  # format-1 files are refused (3.8)
    with pytest.raises(ValueError, match="rung"):
        load(bad_rung)
    with pytest.raises(ValueError, match="arch"):
        load(bad_arch)
    with pytest.raises(ValueError, match="out_mask"):
        load(bad_mask)
    with_mask, _ = load(new_mask)                         # the saved mask is the loaded net's
    assert with_mask.out_mask.tolist() == [[float(v) for v in row] for row in masked]
    with pytest.raises(ValueError, match="team: the file is 'strike', expected 'guard'"):
        load(team="guard")
    with pytest.raises(ValueError, match="skills"):
        load(skills=names[::-1])
    with pytest.raises(ValueError, match="team size: the file is 3, expected 2"):
        load(team_size=2)
    with pytest.raises(ValueError, match="scripted_sha256"):
        load(other_scripts)
    with pytest.raises(ValueError, match="game_sha256"):
        load(game_sha256="0" * len(sha))
    with pytest.raises(ValueError, match="game constants.*keepout_strike_m"):
        load(cfg=moved)
    with pytest.raises(ValueError, match="obs width/interface"):
        load(other_width)
    load(team_size=None)                                  # the dispatch checks the team size at the first call

    good_meta = {k: payload[k] for k in skill_net.META_KEYS}
    with pytest.raises(ValueError, match="missing keys \\['provenance'\\]"):
        skill_net.save_skill_net(tmp_path / "bad.pt", net, {k: v for k, v in good_meta.items() if k != "provenance"})
    with pytest.raises(ValueError, match="extra keys \\['note'\\]"):
        skill_net.save_skill_net(tmp_path / "bad.pt", net, dict(good_meta, note="x"))
    assert not (tmp_path / "bad.pt").exists()
    assert list(tmp_path.glob("*.tmp.*")) == []

    def problems(p=path, **over):
        kw = dict(sha256=sha, team=side, skills=names, team_size=3, cfg=cfg, game_file=payload["game_file"],
                  game_sha256=game_sha)
        kw.update(over)
        return skill_net.net_problems(p, **kw)

    assert problems() == []
    faults = {"missing file": problems(tmp_path / "nope.pt"),
              "not filled": problems(sha256="FILL_after the distillation"),
              "file sha256": problems(sha256="0" * len(sha)),
              "format": problems(other_format, sha256=other_format_sha),
              "team": problems(team="guard"),
              "skills": problems(skills=names[::-1]),
              "team size": problems(team_size=2),
              "scripted_sha256": problems(other_scripts, sha256=other_scripts_sha),
              "game_file": problems(game_file="configs/ste_l011/other.toml"),
              "game_sha256": problems(game_sha256="0" * len(sha)),
              "game constants": problems(cfg=moved),
              "obs width/interface": problems(other_width, sha256=other_width_sha)}
    for word, found in faults.items():
        assert len(found) == 1 and word in found[0], (word, found)


def test_the_fill_mark_is_the_gate_files_one():
    assert skill_net.FILL_MARK == exploit.FILL_MARK


def test_no_import_from_skills_exploit_or_export():
    """Import direction (plan LS1-M1-T3): exploit imports skills, export imports exploit; skill_net imports none."""
    tree = ast.parse(MODULE.read_text())
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names |= {node.module or ""} | {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
    assert not {n for n in names if n.split(".")[-1] in ("skills", "exploit", "export")}, names


# ------------------------------------------------------------------------------------------------ 9
def test_game_constants_are_read_from_the_config(cfg):
    want = {"pad_guards": cfg.pad_guards, "pad_strikes": cfg.pad_strikes,
            "keepout_strike_m": cfg.rules.keepout_strike_m, "keepout_guard_m": cfg.rules.keepout_guard_m,
            "wall_margin_m": cfg.arena.wall_margin_m, "height_band_m": list(cfg.arena.height_band_m),
            "starling_enabled": cfg.starling.enabled, "guard_speed_mps": cfg.team_speed_mps("guard"),
            "strike_speed_mps": cfg.team_speed_mps("strike")}
    got = skill_net.game_constants(cfg)
    assert got == want and set(got) == set(want) and len(got) == 9
    moved = dataclasses.replace(cfg, rules=dataclasses.replace(cfg.rules, keepout_strike_m=1.5))
    after = skill_net.game_constants(moved)
    assert {k for k in got if after[k] != got[k]} == {"keepout_strike_m"} and after["keepout_strike_m"] == 1.5


# ------------------------------------------------------------------------------------------------ 10
def game_mask(net) -> torch.Tensor:
    """A mask as round 0's labels give on this game (3.6): yaw off everywhere, vz on for high and low only, code 0 of
    the Guard team (guard_parked_centre) all off."""
    mask = torch.zeros(net.k, skill_net.COMMAND_DIM, dtype=torch.bool)
    for k, name in enumerate(net.skills):
        mask[k, :2] = name != "guard_parked_centre"
        mask[k, 2] = name in HEIGHT
    return mask


def onnx_session(model):
    ort = pytest.importorskip("onnxruntime")
    return ort.InferenceSession(model.SerializeToString(), providers=["CPUExecutionProvider"])


@pytest.mark.parametrize("side", SIDES)
def test_masked_channels_are_exactly_zero_on_every_path(side, gates, obs_of):
    net = tiny_net(side, gates)
    with torch.no_grad():
        net.mlp[-1].weight.mul_(100)                      # overshoot, so the clamp path is exercised too
        net.mlp[-1].bias.add_(0.3)
    mask = game_mask(net)
    net.set_out_mask(mask)
    obs = obs_of[side]
    n, m = obs.shape[:2]
    rows, slot = obs.reshape(-1, OBS_DIM), torch.arange(m).repeat(n)
    z = torch.randint(0, net.k, (n, m), generator=torch.Generator().manual_seed(1))
    with torch.no_grad():
        paths = {"forward": (net(rows, slot, z.reshape(-1)), z.reshape(-1)),
                 "forward raw": (net(rows, slot, z.reshape(-1), clip=False), z.reshape(-1))}
        for clip in (True, False):
            every = net.all_codes_flat(rows, slot, clip=clip)
            for k in range(net.k):
                paths[f"flat {clip} {k}"] = (every[:, k], torch.full((n * m,), k))
    paths["one_code"] = (skill_net.one_code(net, obs, z).reshape(-1, 4), z.reshape(-1))
    every = skill_net.all_codes(net, obs).reshape(n * m, net.k, 4)
    for k in range(net.k):
        paths[f"all_codes {k}"] = (every[:, k], torch.full((n * m,), k))
    if side == "guard":
        from svg_training.ste import export
        sess = onnx_session(export.skill_net_onnx(net, side, list(net.skills)))
        for k in range(net.k):
            zk = torch.full((n * m,), k)
            got = sess.run(None, {"obs": rows.numpy(), "slot": slot.numpy(), "z": zk.numpy()})[0]
            paths[f"onnx {k}"] = (torch.from_numpy(got), zk)
    live = rows[:, V.alive] > 0.5
    for name, (out, codes) in paths.items():
        off = ~mask[codes]
        assert torch.equal(out[off].view(torch.int32), torch.zeros(int(off.sum()), dtype=torch.int32)), name
        on = mask[codes] & live[:, None]
        if on.any():
            assert (out[on] != 0).any(), name
    with pytest.raises(ValueError, match="out_mask"):
        net.set_out_mask(torch.ones(net.k, 3, dtype=torch.bool))


# ------------------------------------------------------------------------------------------------ 11
@pytest.mark.parametrize("side", SIDES)
def test_all_codes_flat_is_every_code(side, gates, obs_of):
    net = tiny_net(side, gates)
    obs = obs_of[side]
    n, m = obs.shape[:2]
    rows, slot = obs.reshape(-1, OBS_DIM), torch.arange(m).repeat(n)
    with torch.no_grad():
        every = net.all_codes_flat(rows, slot)
        assert every.shape == (n * m, net.k, skill_net.COMMAND_DIM)
        for k in range(net.k):
            torch.testing.assert_close(every[:, k], net(rows, slot, torch.full((n * m,), k)), rtol=0, atol=TOL)
    assert torch.equal(skill_net.all_codes(net, obs), every.reshape(n, m, net.k, skill_net.COMMAND_DIM))
    assert net.all_codes_flat(rows, slot, clip=False).requires_grad    # the fit's path keeps its graph
    assert not skill_net.all_codes(net, obs).requires_grad


# ------------------------------------------------------------------------------------------------ 12
@pytest.mark.parametrize("side", SIDES)
def test_each_skill_is_its_own_network(side, gates, obs_of):
    net = tiny_net(side, gates)
    rows = live_rows(obs_of[side])
    slot = torch.arange(rows.shape[0]) % 3
    with torch.no_grad():
        before = net.all_codes_flat(rows, slot)
        j = 1
        net.mlp[0].weight[j].add_(0.5)                    # skill j's own first layer
        after = net.all_codes_flat(rows, slot)
        others = [k for k in range(net.k) if k != j]
        assert torch.equal(after[:, others], before[:, others])
        assert not torch.equal(after[:, j], before[:, j])
        widths = net.features.widths
        short = min(range(net.k), key=lambda k: widths[k])
        if widths[short] < net.features.d_max:            # inputs past a skill's own width are exactly 0
            net.mlp[0].weight[short, widths[short]:].add_(7.0)
            assert torch.equal(net.all_codes_flat(rows, slot)[:, short], after[:, short])
    assert net.in_mask.shape == (net.k, net.features.d_max)
    assert torch.equal(net.in_mask, net.features.input_mask)


# ------------------------------------------------------------------------------------------------ 13
def test_the_outputs_are_in_the_zone_line_frame(gates, obs_of):
    net = tiny_net("strike", gates)
    rows = live_rows(obs_of["strike"])
    slot = torch.arange(rows.shape[0]) % 3
    c = torch.tensor([0.5, 0.25, 0.1])
    with torch.no_grad():
        net.mlp[-1].weight.zero_()
        net.mlp[-1].bias.copy_(c.expand_as(net.mlp[-1].bias))
        every = net.all_codes_flat(rows, slot)
    e1, e2 = net.features.frame(rows)
    want_xy = c[0] * e1 + c[1] * e2
    for k in range(net.k):
        torch.testing.assert_close(every[:, k, :2], want_xy, rtol=0, atol=1e-6)
        assert bool((every[:, k, 2] == c[2]).all()) and bool((every[:, k, 3] == 0).all())


# ------------------------------------------------------------------------------------------------ 14
class _Features(torch.nn.Module):
    def __init__(self, net):
        super().__init__()
        self.f = net.features

    def forward(self, obs, slot):
        return self.f(obs, slot)


@pytest.mark.parametrize("side", SIDES)
def test_onnx_equals_torch(side, gates, obs_of):
    pytest.importorskip("onnx")
    from svg_training.ste import export
    net = tiny_net(side, gates)
    net.set_out_mask(game_mask(net))
    obs = obs_of[side]
    n, m = obs.shape[:2]
    rows, slot = obs.reshape(-1, OBS_DIM), torch.arange(m).repeat(n)
    sess = onnx_session(export.skill_net_onnx(net, side, list(net.skills)))
    with torch.no_grad():
        for k in range(net.k):
            zk = torch.full((n * m,), k)
            got = sess.run(None, {"obs": rows.numpy(), "slot": slot.numpy(), "z": zk.numpy()})[0]
            np.testing.assert_allclose(got, net(rows, slot, zk).numpy(), rtol=0, atol=ONNX_ATOL)
    buf = io.BytesIO()                                    # the features alone
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        torch.onnx.export(_Features(net).eval(), (rows[:8], slot[:8]), buf, input_names=["obs", "slot"],
                          output_names=["x"], dynamic_axes={"obs": {0: "B"}, "slot": {0: "B"}, "x": {0: "B"}},
                          opset_version=17)
    ort = pytest.importorskip("onnxruntime")
    fs = ort.InferenceSession(buf.getvalue(), providers=["CPUExecutionProvider"])
    got = fs.run(None, {"obs": rows.numpy(), "slot": slot.numpy()})[0]
    want = net.features(rows, slot).numpy()
    np.testing.assert_allclose(got, want, rtol=0, atol=ONNX_ATOL)
    pad = ~net.features.input_mask.numpy()
    assert np.all(got[:, pad] == 0)


# ------------------------------------------------------------------------------------------------ 15
def test_the_contract_is_unchanged(gates, cfg):
    params = inspect.signature(skill_net.SkillNet.forward).parameters
    assert list(params) == ["self", "obs", "slot", "z", "clip"] and params["clip"].default is True
    assert list(inspect.signature(skill_net.one_code).parameters) == ["net", "obs", "z"]
    assert list(inspect.signature(skill_net.all_codes).parameters) == ["net", "obs"]
    assert list(inspect.signature(skill_net.SkillNet.all_codes_flat).parameters)[:3] == ["self", "obs", "slot"]
    for side in SIDES:
        net = tiny_net(side, gates)
        names = skills.team_skills(gates.players, side)
        assert (net.team, net.skills, net.k, net.team_size) == (side, tuple(names), len(names), 3)
        assert net.slot_width == (cfg.pad_guards if side == "guard" else cfg.pad_strikes)
        assert net.zeroed_inputs == list(ZEROED) and net.hidden == [16]
        assert torch.equal(net.out_mask, torch.ones(net.k, skill_net.COMMAND_DIM))   # initial_net-style: all ones
        assert net.rungs == {s: ("R3" if s in skill_features.R3_SKILLS else "R2") for s in names}
    with pytest.raises(ValueError, match="R4"):
        tiny_net("strike", gates, rungs={s: "R4" for s in skills.team_skills(gates.players, "strike")})


# ------------------------------------------------------------------------------------------------ 16 (M6a)
SMALL, BIG = [8, 8], [12, 12]                             # two size groups (the B result's 3x128 and 3x256 shape)


def mixed_hidden(side, gates) -> dict:
    """Per-skill sizes of two groups: the second and the last skill of the team big, the others small."""
    names = skills.team_skills(gates.players, side)
    return {s: (BIG if i in (1, len(names) - 1) else SMALL) for i, s in enumerate(names)}


@pytest.mark.parametrize("side", SIDES)
def test_mixed_sizes_are_one_stack_per_group_in_code_order(side, gates, obs_of):
    hidden = mixed_hidden(side, gates)
    net = tiny_net(side, gates, hidden=hidden)
    names = list(net.skills)
    assert net.hidden == hidden
    assert net.groups == [tuple(s for s in names if hidden[s] == SMALL), tuple(s for s in names if hidden[s] == BIG)]
    keys = set(net.state_dict())
    assert "stacks.0.0.weight" in keys and "stacks.1.0.weight" in keys and not any(k.startswith("mlp.") for k in keys)
    assert tuple(net.stacks[1][0].weight.shape) == (2, net.features.d_max, BIG[0])
    rows = live_rows(obs_of[side])
    slot = torch.arange(rows.shape[0]) % 3
    with torch.no_grad():
        every = net.all_codes_flat(rows, slot, clip=False)
        for gi, group in enumerate(net.groups):          # each group's skills = a uniform net of that size, same weights
            alone = tiny_net(side, gates, hidden=list(hidden[group[0]]))
            for i, s in enumerate(group):
                k = names.index(s)
                for layer_alone, layer in zip(alone.mlp, net.stacks[gi]):
                    if isinstance(layer, skill_net.StackedLinear):
                        layer_alone.weight[k].copy_(layer.weight[i])
                        layer_alone.bias[k].copy_(layer.bias[i])
            want = alone.all_codes_flat(rows, slot, clip=False)
            for s in group:
                k = names.index(s)
                torch.testing.assert_close(every[:, k], want[:, k], rtol=0, atol=1e-6)
        net.stacks[1][0].weight[0].add_(0.5)              # the first big skill's own first layer: only it moves
        after = net.all_codes_flat(rows, slot, clip=False)
        j = names.index(net.groups[1][0])
        others = [k for k in range(net.k) if k != j]
        assert torch.equal(after[:, others], every[:, others]) and not torch.equal(after[:, j], every[:, j])
        for k in range(net.k):                           # forward still gathers the row's code
            assert torch.equal(net(rows, slot, torch.full((rows.shape[0],), k)), net.all_codes_flat(rows, slot)[:, k])


def test_equal_sizes_keep_the_m5_layout(gates, obs_of):
    names = skills.team_skills(gates.players, "strike")
    as_list, as_dict = tiny_net("strike", gates), tiny_net("strike", gates, hidden={s: [16] for s in names})
    assert as_dict.groups == [tuple(names)] and set(as_dict.state_dict()) == set(as_list.state_dict())
    assert any(k.startswith("mlp.") for k in as_dict.state_dict())
    rows = live_rows(obs_of["strike"])
    slot = torch.arange(rows.shape[0]) % 3
    with torch.no_grad():
        assert torch.equal(as_list.all_codes_flat(rows, slot), as_dict.all_codes_flat(rows, slot))
    split = tiny_net("strike", gates, groups=[names[:2], names[2:]])   # equal sizes, two groups (other final epochs)
    assert split.groups == [tuple(names[:2]), tuple(names[2:])] and "stacks.1.0.weight" in split.state_dict()
    for bad in ([names[:2]], [names, names[:1]], [names[:2], names[2:] + ["strike_nope"]]):
        with pytest.raises(ValueError, match="groups"):
            tiny_net("strike", gates, groups=bad)
    with pytest.raises(ValueError, match="hidden"):
        tiny_net("strike", gates, hidden={s: [16] for s in names[1:]})
    with pytest.raises(ValueError, match="groups"):                    # a group must share one size
        tiny_net("strike", gates, hidden={s: ([8] if i else [16]) for i, s in enumerate(names)}, groups=[names])


def test_mixed_sizes_round_trip_and_a_list_hidden_still_loads(tmp_path, gates, cfg, obs_of):
    side = "strike"
    names = skills.team_skills(gates.players, side)
    hidden = mixed_hidden(side, gates)
    path, sha = save_tiny_net(tmp_path, side, cfg, gates, hidden=hidden)
    payload = torch.load(path, weights_only=True)
    assert payload["hidden"] == hidden and payload["groups"] == [list(g) for g in tiny_net(side, gates,
                                                                                           hidden=hidden).groups]
    net, meta = skill_net.load_skill_net(path, team=side, skills=names, cfg=cfg, device="cpu", file_sha256=sha)
    assert net.hidden == hidden and meta["hidden"] == hidden
    obs = obs_of[side]
    assert torch.equal(skill_net.all_codes(net, obs), skill_net.all_codes(tiny_net(side, gates, hidden=hidden), obs))
    uniform, _ = save_tiny_net(tmp_path / "u", side, cfg, gates)
    up = torch.load(uniform, weights_only=True)
    assert up["hidden"] == {s: [16] for s in names}                 # the payload stores the dict
    as_list, _ = _rewrite(uniform, tmp_path / "list.pt", hidden=[16])
    del_groups = torch.load(as_list, weights_only=True)
    del del_groups["groups"]
    torch.save(del_groups, as_list)                                 # an older payload: a list, no groups
    old, _ = skill_net.load_skill_net(as_list, team=side, skills=names, cfg=cfg, device="cpu")
    assert old.groups == [tuple(names)] and torch.equal(skill_net.all_codes(old, obs),
                                                         skill_net.all_codes(tiny_net(side, gates), obs))
    bad, _ = _rewrite(path, tmp_path / "badgroups.pt", groups=[names[:1]])
    with pytest.raises(ValueError, match="groups"):
        skill_net.load_skill_net(bad, team=side, skills=names, cfg=cfg, device="cpu")
    bad_hidden, _ = _rewrite(path, tmp_path / "badhidden.pt", hidden={names[0]: [8]})
    with pytest.raises(ValueError, match="hidden"):
        skill_net.load_skill_net(bad_hidden, team=side, skills=names, cfg=cfg, device="cpu")


@pytest.mark.parametrize("side", SIDES)
def test_onnx_equals_torch_with_mixed_sizes(side, gates, obs_of):
    pytest.importorskip("onnx")
    from svg_training.ste import export
    net = tiny_net(side, gates, hidden=mixed_hidden(side, gates))
    net.set_out_mask(game_mask(net))
    obs = obs_of[side]
    n, m = obs.shape[:2]
    rows, slot = obs.reshape(-1, OBS_DIM), torch.arange(m).repeat(n)
    sess = onnx_session(export.skill_net_onnx(net, side, list(net.skills)))
    with torch.no_grad():
        for k in range(net.k):
            zk = torch.full((n * m,), k)
            got = sess.run(None, {"obs": rows.numpy(), "slot": slot.numpy(), "z": zk.numpy()})[0]
            np.testing.assert_allclose(got, net(rows, slot, zk).numpy(), rtol=0, atol=ONNX_ATOL)


# ------------------------------------------------------------------------------------------------ 17 (M6a)
def test_the_normaliser_leaves_the_data_raw_columns_alone(gates, obs_of):
    """The pilot's rule (M6a): every column normalised, floored, except the columns the caller found all 0 or 1 in the
    training data (``raw``), which keep mean 0 and std 1; no fixed flag list."""
    net = tiny_net("strike", gates)
    shape = (net.k, net.features.d_max)
    gen = torch.Generator().manual_seed(3)
    mean, std = torch.randn(shape, generator=gen), torch.rand(shape, generator=gen) * 0.001
    raw = torch.zeros(shape, dtype=torch.bool)
    raw[:, OBS_DIM + 1] = True
    net.set_feature_normaliser(mean, std, FLOOR, raw)
    assert bool((net.feat_mean[raw] == 0).all()) and bool((net.feat_std[raw] == 1).all())
    assert torch.equal(net.feat_mean[~raw], mean[~raw]) and bool((net.feat_std[~raw] == FLOOR).all())
    net.set_feature_normaliser(mean, std, FLOOR)                    # no raw mask: every column normalised
    assert torch.equal(net.feat_mean, mean) and bool((net.feat_std == FLOOR).all())
    omean, ostd = torch.randn(OBS_DIM, generator=gen), torch.rand(OBS_DIM, generator=gen) + 1
    oraw = torch.zeros(OBS_DIM, dtype=torch.bool)
    oraw[V.alive] = True
    net.set_normaliser(omean, ostd, FLOOR, oraw)
    assert net.in_mean[V.alive] == 0 and net.in_std[V.alive] == 1 and net.in_mean[0] == omean[0]
    rows = live_rows(obs_of["strike"])
    slot = torch.arange(rows.shape[0]) % 3
    with torch.no_grad():                                           # a raw column reaches the network as it is
        x = net.features(rows, slot)
        raw_in = torch.where(net.keep > 0, (rows - net.in_mean) / net.in_std, torch.zeros_like(rows))
        assert torch.equal(raw_in[:, V.alive], rows[:, V.alive])
        assert x.shape == (rows.shape[0], net.k, net.features.d_max)
    with pytest.raises(ValueError, match="raw"):
        net.set_feature_normaliser(mean, std, FLOOR, raw[:, :-1])
