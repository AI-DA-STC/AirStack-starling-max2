"""Route 3, stage LS1, task LS1-M2-T5: the equivalence read's players and its verdict functions (the importable part of
``scripts/ste_ls1_equivalence.py``; plan ste_learning/drafts/LS1_TASK_PLAN.md, section 3, and the design check of M2).

* The players (CPU, T44's starts, 24 games, hold 1, one game batch per team): the recorder keeps each slot's first game
  only, its positions at tick 0 are the side's columns of ``play_cells``' ``start_pos_m`` (the observation is
  zone-relative in xy, which is the world frame only because the base game's zone is centred); the oracle-flown net
  arm (``ScriptOracle`` through ``NetTwoLevelDispatch``) flies the scripts' games exactly, every fixed cell and two
  mixed combinations per side, with a command error of exactly 0 against the scripts' labels; a near-miss bias arm's
  error table comes from its own cells' recorders; the net arms carry no autograd graph; one player object per cell.
* The permuted scripts read from T44 alone (no play): cell (k, opp) is T44's cell (perm[k], opp).
* The verdict arithmetic, always on a synthetic gate file written under ``tmp_path`` from ``STAND_IN`` (constraint 5):
  each limit just crossed fails naming its key, just met passes; a ``FILL_`` value never reaches a comparison; the
  controls are read first; a cell inside the margin at plain alpha but outside at the adjusted z is NOT DISTILLED.
* ``test_the_committed_limits_run_through_the_rule`` runs the owner's own limits (R48) through the rule; it no longer
  skips. A test that needs an unfilled gate file writes its own copy under ``tmp_path``
  (``tests/_ste_ls1.write_unfilled_distil_gates``), never the committed file.
* A smoke checks plumbing, never a verdict (lead, 26 Nov 2026): under ``--smoke`` C3 to C7, the failures and the verdict
  are NOT_RUN, the filled committed file or an unfilled copy alike, and the read ends exit 0 with NOT_RUN.
* The one end-to-end read with real control judgments (nothing stubbed), outside --smoke on a STAND_IN gate file:
  ``test_a_read_outside_smoke_judges_every_control_and_ends_with_its_word`` (C1 to C7 judged, the verdict word, the
  exit code and the last stdout line agree).
* LS1-R build merge M6b (owner R63, 30 Nov 2026): the smoke plays on ``[smoke] device``, the read on ``[read] device``
  (``--cpu-fallback``: the CPU with the same gate file, a new folder); the job must match the device; C1 on cuda reads
  the distil file's own ``[read]`` CUDA tolerances; every reference is this read's own scripted arm; main runs
  deterministic. GPU-only tests (skipped without CUDA, run by hand on the RTX 5090): a scripts batch played twice gives
  identical games, the oracle equals the same-device scripts arm (the record's mixed cell included), a smoke read on
  cuda passes its plumbing.
"""
import contextlib
import dataclasses
import inspect
import io
import json
import math
import os
import sys

import numpy as np
import pytest
import torch

from svg_training.core.game_config import TICK_S
from svg_training.core.observations import OBS_DIM
from svg_training.core.rewards import GUARD_WIN, STRIKE_WIN
from svg_training.opponents import perturbed
from svg_training.opponents.scripted import REGISTRY
from svg_training.ste import cells, distil, exploit, scoring, skill_net, skills
from svg_training.ste.run_contract import EXIT_CONTROL_FAILED, EXIT_DONE, EXIT_INTERRUPTED, EXIT_REFUSED
from svg_training.viz import replay3d

import _ste_ls1 as h
from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_ls1_equivalence as eq  # noqa: E402

ROOT = exploit.ROOT
SIDES = ("guard", "strike")
GAMES = 24
MIXED_PER_SIDE = 2
TIMES_S = (0.0, 1.0, 10.0, 30.0, 90.0)         # the recorder test's marks (tick 0 included; the gate file's start at 1 s)
EPS = 1e-3                                     # "just crossed": a limit times (1 + EPS)


@pytest.fixture(scope="module")
def g():
    return distil.load_distil_gates(h.DISTIL_GATES)


@pytest.fixture(scope="module")
def stand_in(tmp_path_factory):
    """The distillation gate file with the owner's keys filled from STAND_IN (synthetic, constraint 5)."""
    return distil.load_distil_gates(h.write_distil_gates(tmp_path_factory.mktemp("stand_in")))


@pytest.fixture(scope="module")
def unfilled(tmp_path_factory):
    """A copy of the committed distillation gate file with every owner key FILL_ (tests/_ste_ls1.unfilled_distil)."""
    return distil.load_distil_gates(h.write_unfilled_distil_gates(tmp_path_factory.mktemp("unfilled")))


@pytest.fixture(scope="module")
def ref(g):
    return exploit.load_reference(ROOT / g.skills_gates.reference["file"])


def _cfg(g):
    return exploit.variant_cfg(g.skills_gates, distil.VARIANT)


def _side_cells(g, side):
    return cells.side_cells(g.specs[side], g.cells, g.skills_gates)


def _play_plan(g, side):
    """The side's fixed cells (each against one opponent, the other team's list taken in turn) and its first two
    cells.toml combinations."""
    every = [c for c in _side_cells(g, side) if c.kind != cells.INFO]
    opps = cells.gated_opponents(g.skills_gates, side)
    fixed = [next(c for c in every if c.kind == cells.FIXED and c.choice["script"] == code
                  and c.opponent == opps[i % len(opps)]) for i, code in enumerate(g.specs[side].players)]
    combos = [list(x) for x in g.cells["mixed"][side][:MIXED_PER_SIDE]]
    mixed = [next(c for c in every if c.kind == cells.MIXED and c.choice["flies"] == combo and c.opponent == opps[0])
             for combo in combos]
    return fixed + mixed


@pytest.fixture(scope="module")
def played(g, stand_in, ref):
    """Per side one game batch of GAMES games per cell: the scripts arm and the oracle arm on the play plan, and the
    STAND_IN bias arm on the first fixed cell. Returns {side: {"cells", "arms" {kind: players}, "pairs", "pg"}}."""
    out = {}
    cfg, seed = _cfg(g), int(ref.meta["seed"])
    for side in SIDES:
        among = _play_plan(g, side)
        spec = g.specs[side]
        oracle = cells.ScriptOracle(cfg, side, list(spec.players), spec.drones)
        arms = {kind: eq.arms(side, kind, g=g, among=among, cfg=cfg, n=GAMES, device="cpu", seed=seed,
                              net=oracle if kind == eq.ORACLE else None, path_times_s=TIMES_S)
                for kind in (eq.SCRIPTS, eq.ORACLE)}
        arms[eq.BIAS] = eq.arms(side, eq.BIAS, g=stand_in, among=among[:1], cfg=cfg, n=GAMES, device="cpu", seed=seed,
                                path_times_s=TIMES_S)
        players, pairs, order = {}, [], []
        for kind, group in arms.items():
            cell_list = eq.arm_cells(kind, among if kind != eq.BIAS else among[:1], side)
            for cell, (name, player) in zip(cell_list, group.items()):
                assert name not in players
                players[name] = player
                pairs.append(cells.cell_of(side, name, cell.opponent))
                order.append((kind, cell, name))
        pg = exploit.play_cells(cfg, g.skills_gates.run["size"], ref, pairs, GAMES, "cpu", seed,
                                int(g.skills_gates.run["ticks_cap"]), hold_ticks=eq.HOLD_TICKS, players=players)
        out[side] = {"cells": among, "arms": arms, "order": order, "pg": pg, "players": players}
    return out


def _slice(played_side, kind, cell):
    k = next(i for i, (a, c, _) in enumerate(played_side["order"]) if a == kind and c.index == cell.index)
    return exploit.slice_cell(played_side["pg"], k, GAMES), played_side["order"][k][2]


# ================================================================================================ the players
@pytest.mark.parametrize("side", SIDES)
def test_the_recorder_keeps_first_games_only(g, played, side):
    """Positions at tick 0 are the side's columns of ``start_pos_m`` (Guard drones first, then Strike drones; the
    observation is zone-relative in xy, the world frame here because the base game's zone is centred); at a mark at or
    after a game's end no drone of that game is recorded (the slot's later games are not counted)."""
    p = played[side]
    guards = g.specs["guard"].drones
    cols = slice(0, guards) if side == "guard" else slice(guards, None)
    ticks = [round(t / TICK_S) for t in TIMES_S]
    bit = 0
    for kind in (eq.SCRIPTS, eq.ORACLE):
        for cell in p["cells"]:
            mine, name = _slice(p, kind, cell)
            pos, alive = p["players"][name].paths()
            assert pos.shape == (GAMES, g.specs[side].drones, len(TIMES_S), 3) and pos.dtype == np.float32
            assert alive.shape == (GAMES, g.specs[side].drones, len(TIMES_S)) and alive.dtype == bool
            assert alive[:, :, 0].all()
            assert np.array_equal(pos[:, :, 0], mine["start_pos_m"][:, cols])
            for j, tick in enumerate(ticks):
                ended = np.asarray(mine["end_step"]) <= tick
                assert not alive[ended, :, j].any(), (kind, cell.index, tick)
                assert (pos[~alive[:, :, j], j] == 0).all()
                bit += int(ended.sum())
    assert bit > 0                      # some games end before the last mark: the check bites


@pytest.mark.parametrize("side", SIDES)
def test_the_oracle_net_flies_the_scripts_through_the_new_path(g, played, side):
    """Positive control 2 in miniature: fixed cells and two mixed combinations, differ 0 game for game against the
    scripts' arm, and the recorded command error against the scripts' labels is exactly 0 on every code flown."""
    p = played[side]
    assert sum(c.kind == cells.MIXED for c in p["cells"]) == MIXED_PER_SIDE
    for cell in p["cells"]:
        scr, _ = _slice(p, eq.SCRIPTS, cell)
        orc, name = _slice(p, eq.ORACLE, cell)
        assert exploit.agreement(orc, scr)["differ"] == 0, (side, cell.choice["name"], cell.opponent)
        acc = p["players"][name].errors()
        flown = set(cell.choice["flies"])
        assert {s for s, a in acc.items() if a["count"]} == flown
        for s in flown:
            assert acc[s]["sum_sq"] == [0.0] * 4 and acc[s]["max_abs"] == [0.0] * 4, (cell.choice["name"], s)
    table = eq.error_table(eq.sum_accumulators(g.specs[side].players,
                                               [p["players"][n].errors() for k, _, n in p["order"] if k == eq.ORACLE]))
    assert set(table["skills"]) == set(g.specs[side].players)
    for s, e in table["skills"].items():
        assert e["rows"] > 0 and e["rmse"] == [0.0] * 4 and e["max_abs"] == [0.0] * 4
        assert set(e["rmse_by_n_live"]) == {"1", "2", "3"}
        assert all(v in (None, 0.0) for v in e["rmse_by_n_live"].values())
    assert table["zero_skill"] == ("guard_parked_centre" if side == "guard" else None)
    active = eq.active_of(table)
    if side == "strike":
        assert all(active[s][2] for s in ("strike_high", "strike_low"))


@pytest.mark.parametrize("side", SIDES)
def test_a_near_miss_arm_reads_its_own_cells_errors(g, stand_in, played, side):
    """C6's errors argument: ``cells.command_errors`` over the bias arm's own recorders (perturbed's per-slot
    accumulators, each slot to the skill it flies): the xy error is the bias (or less, where the clamp at 1 bites), the
    other channels 0."""
    p = played[side]
    cell = p["cells"][0]
    _, name = _slice(p, eq.BIAS, cell)
    acc = eq.player_accumulators(p["players"][name], g.specs[side].players)
    table = eq.error_table(acc)
    code = cell.choice["script"]
    e = table["skills"][code]
    bias = stand_in.controls["near_miss"]["bias"]
    assert e["rows"] > 0 and "rmse_by_n_live" not in e
    assert 0 < e["rmse"][0] <= bias * (1 + 1e-6) and 0 < e["rmse"][1] <= bias * (1 + 1e-6)
    assert e["max_abs"][2] == 0.0 and e["max_abs"][3] == 0.0
    assert all(table["skills"][s]["rows"] == 0 for s in g.specs[side].players if s != code)


@pytest.mark.parametrize("side", SIDES)
def test_the_net_arm_command_carries_no_graph(g, side):
    """The unfitted, permuted and oracle networks fly under ``no_grad`` (``skill_net.one_code``)."""
    cfg, obs = h.team_obs(g.skills_gates, side, n=8, ticks=20)
    spec = g.specs[side]
    among = _side_cells(g, side)[:2]
    nets = {eq.UNFITTED: None, eq.PERMUTED: eq.unfitted_net(spec, g),
            eq.ORACLE: cells.ScriptOracle(cfg, side, list(spec.players), spec.drones)}
    for kind, net in nets.items():
        for player in eq.arms(side, kind, g=g, among=among, cfg=cfg, n=8, device="cpu", seed=0, net=net).values():
            player.reset(torch.ones(8, dtype=torch.bool))
            out = player.command(obs, player.choose(obs))
            assert out.shape == (8, spec.drones, 4) and not out.requires_grad and out.grad_fn is None, kind


@pytest.mark.parametrize("side", SIDES)
def test_the_error_accumulators_match_a_direct_recomputation(g, side):
    """R1's command-error accumulators (the numbers cmd_rmse_max reads), no play: an unfitted net with the scripts as
    labeller on real observations with out drones, a random code per drone; per code the sums of squares, max |error|,
    rows and label max equal a direct recomputation on the live rows of first games, and the live-drone bins add up to
    the totals. A game marked ended by ``reset`` is not counted afterwards."""
    cfg, obs = h.team_obs(g.skills_gates, side, n=64, ticks=40)
    spec = g.specs[side]
    n, m = obs.shape[:2]
    live = obs[..., skills._V.alive] > skills.ALIVE_FLAG_MIN
    assert live.any() and (~live).any()
    lists = (list(spec.players), list(spec.team_strategies), list(spec.drone_skills))
    net = eq.unfitted_net(spec, g)
    team = eq.recording_team(spec, cells.fixed_choices(spec)[0],
                             skills.NetTwoLevelDispatch(side, *lists, cfg, n, "cpu", 0, net, None), "net:x",
                             path_times_s=(0.0,), labeller=skills.TwoLevelDispatch(side, *lists, cfg, n, "cpu", 0))
    scripts = skills.TwoLevelDispatch(side, *lists, cfg, n, "cpu", 0)
    gen = torch.Generator().manual_seed(9)
    team.reset(torch.ones(n, dtype=torch.bool))
    ended = torch.zeros(n, dtype=torch.bool)
    ended[: n // 4] = True
    want = {s: {"sum_sq": torch.zeros(4, dtype=torch.float64), "max_abs": torch.zeros(4), "label": torch.zeros(4),
                "count": 0, "nl_sq": torch.zeros(m, 4, dtype=torch.float64), "nl_n": torch.zeros(m, dtype=torch.long)}
            for s in spec.players}
    for step in range(2):
        choice = torch.randint(len(spec.players), (n, m), generator=gen)
        out = team.command(obs, choice)
        flown = skill_net.one_code(net, obs, choice)
        assert torch.equal(out, flown)
        label = scripts.act(obs, choice)
        rows = live & (~ended[:, None] if step else torch.ones_like(live))
        n_live = live.sum(1).clamp(min=1)
        for k, s in enumerate(spec.players):
            mask = rows & (choice == k)
            d = (flown - label)[mask]
            w = want[s]
            w["sum_sq"] += (d.double() ** 2).sum(0)
            if mask.any():
                w["max_abs"] = torch.maximum(w["max_abs"], d.abs().amax(0))
                w["label"] = torch.maximum(w["label"], label[mask].abs().amax(0))
            w["count"] += int(mask.sum())
            for j in range(m):
                sel = mask & (n_live == j + 1)[:, None]
                w["nl_sq"][j] += ((flown - label)[sel].double() ** 2).sum(0)
                w["nl_n"][j] += int(sel.sum())
        team.reset(ended)                         # those games end now: their later rows are not counted
    got = team.errors()
    assert list(got) == list(spec.players)
    for s in spec.players:
        e, w = got[s], want[s]
        assert e["count"] == w["count"] > 0 and sum(e["count_by_n_live"]) == e["count"]
        assert torch.allclose(torch.tensor(e["sum_sq"], dtype=torch.float64), w["sum_sq"], rtol=1e-12, atol=0)
        assert torch.equal(torch.tensor(e["max_abs"], dtype=torch.float32), w["max_abs"])
        assert torch.equal(torch.tensor(e["label_max_abs"], dtype=torch.float32), w["label"])
        assert e["count_by_n_live"] == w["nl_n"].tolist()
        assert torch.allclose(torch.tensor(e["sum_sq_by_n_live"], dtype=torch.float64), w["nl_sq"], rtol=1e-12,
                              atol=0)
        assert torch.allclose(torch.tensor(e["sum_sq_by_n_live"], dtype=torch.float64).sum(0),
                              torch.tensor(e["sum_sq"], dtype=torch.float64), rtol=1e-12, atol=0)
    table = eq.error_table(got)
    for s in spec.players:
        t = table["skills"][s]
        on = t["active"]
        if any(on) and t["rows"]:
            num = sum(v for row in got[s]["sum_sq_by_n_live"] for v, a in zip(row, on) if a)
            pooled = math.sqrt(num / (t["rows"] * sum(on)))
            parts = [(v, c) for v, c in zip(t["rmse_by_n_live"].values(), got[s]["count_by_n_live"]) if c]
            assert math.isclose(math.sqrt(sum(v * v * c for v, c in parts) / t["rows"]), pooled, rel_tol=1e-9)


def test_the_unfitted_net_is_the_floor_controls_network(g):
    """C4 is a floor control: its network is ``distil.initial_net`` from ``[fit] seed`` under fork_rng with no output
    mask (every channel on, the global RNG kept), not the fit's exact start: since M6a's pilot init the fit's start
    differs in the last layer of the skills whose vz channel round 0's mask turns off (QC M6a)."""
    spec = g.specs["strike"]
    before = torch.random.get_rng_state()
    a, b = eq.unfitted_net(spec, g), distil.initial_net(spec, _cfg(g), g.net, g.fit["seed"])
    assert torch.equal(torch.random.get_rng_state(), before)
    for (ka, va), (kb, vb) in zip(a.state_dict().items(), b.state_dict().items()):
        assert ka == kb and torch.equal(va, vb)
    assert a.hidden_of == {s: g.net["hidden"][s] for s in spec.players}     # M6a: per-skill sizes
    assert a.zeroed_inputs == list(g.net["zeroed_inputs"])
    assert torch.equal(a.out_mask, torch.ones(a.k, 4))                       # C4: no mask, every channel on


def test_the_permuted_net_flies_code_perm_k_and_keeps_the_codes(g):
    side = "guard"
    spec = g.specs[side]
    cfg, obs = h.team_obs(g.skills_gates, side, n=6, ticks=20)
    net = eq.unfitted_net(spec, g)
    perm = list(g.cells["permutation"][side])
    pnet = eq.PermutedNet(net, perm)
    assert pnet.skills == net.skills and pnet.k == net.k and pnet.team == side and pnet.team_size == net.team_size
    rows = obs.reshape(-1, OBS_DIM)
    slot = torch.arange(spec.drones).repeat(6)
    for k in range(net.k):
        z = torch.full((rows.shape[0],), k)
        with torch.no_grad():
            assert torch.equal(pnet(rows, slot, z), net(rows, slot, torch.full_like(z, perm[k])))
    with pytest.raises(ValueError):
        eq.PermutedNet(net, [0] + perm[1:])                    # not a permutation of the codes


@pytest.mark.parametrize("side", SIDES)
def test_one_player_object_per_cell(g, stand_in, side):
    """C6: every arm gives each cell its own object under its own prefixed name; no name shadows a script."""
    cfg, spec = _cfg(g), g.specs[side]
    among = eq.near_miss_cells(stand_in, side) + [c for c in _side_cells(g, side) if c.kind == cells.MIXED][:3]
    net = eq.unfitted_net(spec, g)
    active = {s: [True, True, False, False] for s in spec.players}
    seen_names, seen_ids, kept = set(), set(), []          # kept: no object freed, so no id is reused
    for kind in eq.read_kinds(side):
        group = eq.arms(side, kind, g=stand_in, among=among, cfg=cfg, n=4, device="cpu", seed=0,
                        net=net if kind in (eq.PERMUTED, eq.NET) else None, active=active)
        assert len(group) == len(eq.arm_cells(kind, among, side)) > 0, kind
        for name, player in group.items():
            assert name.startswith(cells.PREFIXES) and player.name == name and player.team == side
            assert name not in seen_names and id(player) not in seen_ids
            seen_names.add(name)
            seen_ids.add(id(player))
            kept.append(player)
    assert not seen_names & set(REGISTRY)


# ================================================================================================ the near-miss arms
def _members(player, drones):
    """The changed player of each drone slot of a RecordingPlayer (one object for a uniform cell)."""
    inner = player.inner
    return [inner.members[m] for m in range(drones)] if isinstance(inner, cells.Composite) else [inner] * drones


@pytest.mark.parametrize("side", SIDES)
def test_each_near_miss_kind_maps_to_its_player(stand_in, side):
    """bias -> CommandPerturbation(kind="bias") on xy, rotate_deg -> kind="turn", noise -> kind="noise" on each skill's
    active channels (none for the zero-command skill: the identity, still recorded), seeded noise_seed + the cell's
    index x team size + the slot; each switch key -> its own moved player at its own value, on only the near-miss cells
    where its code flies (Strike three, Guard one)."""
    g = stand_in
    cfg, spec = _cfg(g), g.specs[side]
    nm = h.STAND_IN["controls"]["near_miss"]
    among = eq.near_miss_cells(g, side)
    assert [(c.choice["flies"] if c.kind == cells.MIXED else [c.choice["script"]], c.opponent) for c in among] == \
        [(e["codes"], e["opponent"]) for e in g.read["near_miss_cells"][side]]
    zero = "guard_parked_centre" if side == "guard" else None
    active = {s: ([False] * 4 if s == zero else [True, True, s in ("strike_high", "strike_low"), False])
              for s in spec.players}
    switches = {k: v for k, v in perturbed.SWITCHES.items() if v[0] == side}
    assert len(switches) == (1 if side == "guard" else 3)
    assert eq.systematic_kinds(side) == [eq.BIAS, eq.ROTATE] + list(switches) and eq.RANDOM_KINDS == [eq.NOISE]
    for kind in eq.systematic_kinds(side) + eq.RANDOM_KINDS:
        group = eq.arms(side, kind, g=g, among=among, cfg=cfg, n=4, device="cpu", seed=0, active=active)
        mine = eq.arm_cells(kind, among, side)
        assert len(group) == len(mine)
        for cell, player in zip(mine, group.values()):
            assert isinstance(player, eq.RecordingPlayer)
            for slot, (skill, member) in enumerate(zip(cell.choice["flies"], _members(player, spec.drones))):
                if kind in switches:
                    _, code, moved, keyword = switches[kind]
                    if skill != code:
                        assert type(member) is REGISTRY[skill]      # an unmoved slot flies its script
                        continue
                    assert isinstance(member, perturbed.SwitchRecorder) and type(member.moved) is moved
                    assert getattr(member.moved, keyword if keyword != "margin_m" else "MARGIN_M") == \
                        nm["switch"][kind]
                    continue
                assert isinstance(member, perturbed.CommandPerturbation) and type(member.inner) is REGISTRY[skill]
                if kind == eq.BIAS:
                    assert (member.kind, member.size, member.channels) == ("bias", nm["bias"], perturbed.XY)
                elif kind == eq.ROTATE:
                    assert (member.kind, member.size, member.channels) == ("turn", nm["rotate_deg"], perturbed.XY)
                else:
                    ch = tuple(i for i, a in enumerate(active[skill]) if a)
                    want = ("noise", nm["noise"], ch) if ch else ("scale", 1.0, eq.ALL_CHANNELS)
                    assert (member.kind, member.size, member.channels) == want
                    first = 0 if len(set(cell.choice["flies"])) == 1 else slot
                    assert member.seed == g.read["noise_seed"] + cell.index * spec.drones + first
        if kind in switches:
            assert mine and all(switches[kind][1] in c.choice["flies"] for c in mine)
            assert len(mine) == sum(switches[kind][1] in c.choice["flies"] for c in among)
        else:
            assert mine == among


# ================================================================================================ the permuted scripts
@pytest.mark.parametrize("side", SIDES)
def test_the_permuted_scripts_miss_from_t44_alone(g, stand_in, ref, side):
    """C3 from T44 alone: cell (k, opp) of the permuted scripts is T44's cell (perm[k], opp), its reference T44's cell
    (k, opp); on the STAND_IN limits at least the STAND_IN count of cells miss."""
    spec, perm = g.specs[side], list(g.cells["permutation"][side])
    opps = cells.gated_opponents(g.skills_gates, side)
    rows = eq.permuted_from_t44(ref, distil.VARIANT, spec, perm, ref.games, opps)
    assert [(r["code"], r["opponent"]) for r in rows] == [(c, o) for o in opps for c in spec.players]
    for r in rows:
        k = spec.players.index(r["code"])
        assert r["flies"] == spec.players[perm[k]]
        want = ref.cell(distil.VARIANT, *cells.cell_of(side, spec.players[perm[k]], r["opponent"]))
        base = ref.cell(distil.VARIANT, *cells.cell_of(side, r["code"], r["opponent"]))
        for key in ("outcome", "end_step"):
            assert np.array_equal(r["arm"][key], np.asarray(want[key])[:ref.games])
            assert np.array_equal(r["ref"][key], np.asarray(base[key])[:ref.games])
    m = cells.gated_m(spec, g.cells, g.skills_gates)
    read = eq.interval_step({i: r["arm"] for i, r in enumerate(rows)}, {i: r["ref"] for i, r in enumerate(rows)},
                            {i: cells.FIXED for i in range(len(rows))}, side, stand_in.read["alpha"], m)
    ctl = eq.gross_control(list(read["cells"].values()), stand_in.limits, stand_in.controls, "permuted_min_miss_cells")
    assert ctl["status"] == eq.PASS, ctl


# ================================================================================================ path distance
def test_path_distance_excludes_ended_games_and_absent_drones():
    times = (1, 3, 10)
    n, m = 4, 3
    pos_a = np.zeros((n, m, len(times), 3), dtype=np.float32)
    pos_b = np.zeros_like(pos_a)
    alive = np.ones((n, m, len(times)), dtype=bool)
    pos_b[0, 0, 0, 0] = 3.0                         # game 0: one drone 3 m apart at 1 s
    pos_b[1, 1, 0, 1] = 4.0                         # game 1: 4 m apart at 1 s
    pos_b[2, 2, 0, 2] = 100.0                       # game 2: 100 m apart, but that drone is out in arm b
    alive_b = alive.copy()
    alive_b[2, 2, 0] = False
    alive_a = alive.copy()
    alive_a[:, :, 2] = False                        # every game ended before 10 s in arm a
    alive_a[3, :, 1] = False                        # game 3 ended before 3 s
    pos_b[3, 0, 1, 0] = 50.0                        # ignored: game 3 has ended
    out = eq.path_distance(pos_a, pos_b, alive_a, alive_b, path_times_s=times)
    assert set(out) == {"1", "3", "10"}
    assert out["10"] is None
    assert out["3"] == {"games": 3, "median_m": 0.0, "p90_m": 0.0, "max_m": 0.0}
    one = out["1"]
    assert one["games"] == 4 and one["max_m"] == 4.0 and one["median_m"] == 1.5
    assert math.isclose(one["p90_m"], float(np.percentile([3.0, 4.0, 0.0, 0.0], eq.PATH_PCT)))


# ================================================================================================ the verdict
def test_verdict_reads_controls_first():
    good = {"ctl_a": {"status": eq.PASS, "detail": ""}, "ctl_b": {"status": eq.PASS, "detail": ""}}
    assert eq.verdict(good, [], []) == eq.DISTILLED
    assert eq.verdict(good, ["cell_margin: x"], []) == eq.NOT_DISTILLED
    for status in (eq.FAIL, eq.NOT_RUN, eq.NONFINITE):
        bad = {**good, "ctl_b": {"status": status, "detail": "", "phase": "controls"}}
        assert eq.verdict(bad, [], []) == eq.INCONCLUSIVE
        assert eq.verdict(bad, ["cell_margin: x"], []) == eq.INCONCLUSIVE        # controls first
    with pytest.raises(ValueError):
        eq.verdict({"ctl_a": {"status": "MAYBE", "detail": ""}}, [], [])
    with pytest.raises(ValueError):
        eq.verdict({}, [], [])
    with pytest.raises(ValueError):
        eq.verdict(good, eq.NOT_RUN, [])          # a run of record never has failures NOT_RUN


def _pass_case(limits: dict) -> dict:
    """A synthetic result that meets every limit of ``limits`` with room (each value a limit times 1 - EPS)."""
    lo = 1 - EPS
    cell = {"codes": ["a", "a", "a"], "opponent": "o", "flips": 0, "ci": [-limits["cell_margin"] * lo,
                                                                         limits["cell_margin"] * lo],
            "end_time": {"mean_abs_ticks": limits["end_time_max_ticks"] * lo}}
    pooled = {"ci": [-limits["pooled_margin"] * lo, limits["pooled_margin"] * lo]}
    errors = {"skills": {"a": {"rmse": [limits["cmd_rmse_max"] * lo] * 2 + [0.0, 0.0], "active": [True, True, False,
                                                                                                    False],
                               "max_abs": [limits["cmd_rmse_max"], limits["cmd_rmse_max"],
                                           limits["cmd_unused_max_abs"] * lo, 0.0], "rows": 10},
                         "z": {"rmse": [0.0] * 4, "active": [False] * 4,
                               "max_abs": [limits["cmd_zero_skill_max_abs"] * lo, 0.0, 0.0, 0.0], "rows": 10}},
              "zero_skill": "z"}
    return {"cells": [cell], "pooled": pooled, "errors": errors}


def _edits(limits: dict, factor: float) -> dict:
    """Per limit key, an edit of the pass case that puts its value at limit x ``factor`` (counts: + 1 or exactly)."""
    def set_rmse(c, v):
        c["errors"]["skills"]["a"]["rmse"][0] = v

    def set_unused(c, v):
        c["errors"]["skills"]["a"]["max_abs"][2] = v

    def set_zero(c, v):
        c["errors"]["skills"]["z"]["max_abs"][0] = v

    def set_flips(c, v):
        c["cells"][0]["flips"] = v

    def set_cell(c, v):
        c["cells"][0]["ci"] = [-v, 0.0]

    def set_pooled(c, v):
        c["pooled"]["ci"] = [0.0, v]

    def set_end(c, v):
        c["cells"][0]["end_time"]["mean_abs_ticks"] = v

    flips = limits["flips_max_games"] + (1 if factor > 1 else 0)
    return {"cmd_rmse_max": (set_rmse, limits["cmd_rmse_max"] * factor),
            "cmd_unused_max_abs": (set_unused, limits["cmd_unused_max_abs"] * factor),
            "cmd_zero_skill_max_abs": (set_zero, limits["cmd_zero_skill_max_abs"] * factor),
            "flips_max_games": (set_flips, flips),
            "cell_margin": (set_cell, limits["cell_margin"] * factor),
            "pooled_margin": (set_pooled, limits["pooled_margin"] * factor),
            "end_time_max_ticks": (set_end, limits["end_time_max_ticks"] * factor)}


def _run(case: dict, limits: dict) -> list[str]:
    return eq.limit_failures(case["cells"], case["pooled"], case["errors"], limits)


def _the_rule_reaches_every_key(gates) -> None:
    """Every limit and control-size key of ``gates`` (loaded, filled), read from it, just crossed in a synthetic result
    gives a failure naming it, just met gives none; no number typed (constraint 5)."""
    import copy
    limits = gates.limits
    assert _run(_pass_case(limits), limits) == []
    keys = [k for k in distil.LIMIT_KEYS if k != distil.LIMIT_BOOL]
    for factor, fails in ((1 + EPS, True), (1.0, False)):
        edits = _edits(limits, factor)
        assert set(edits) == set(keys)
        for key, (edit, value) in edits.items():
            case = copy.deepcopy(_pass_case(limits))
            edit(case, value)
            got = _run(case, limits)
            named = [f for f in got if key in f]
            if key == "end_time_max_ticks" and not limits["end_time_gated"]:
                assert got == [], (key, got)
                continue
            assert (named != [] and len(got) == len(named)) if fails else got == [], (key, factor, got)
            if fails:
                assert eq.verdict({"c": {"status": eq.PASS, "detail": ""}}, got, []) == eq.NOT_DISTILLED
    # end_time_gated off: the end time is reported, never gated
    off = {**limits, "end_time_gated": False}
    case = _pass_case(off)
    case["cells"][0]["end_time"]["mean_abs_ticks"] = off["end_time_max_ticks"] * (1 + EPS)
    assert _run(case, off) == []
    # the control sizes: C3 to C5 need at least the count of missing cells
    miss = _pass_case(limits)["cells"][0] | {"flips": limits["flips_max_games"] + 1}
    for key in distil.COUNT_KEYS:
        need = int(gates.controls[key])
        assert eq.gross_control([miss] * need, limits, gates.controls, key)["status"] == eq.PASS
        assert eq.gross_control([miss] * (need - 1) + [_pass_case(limits)["cells"][0]], limits, gates.controls,
                                key)["status"] == eq.FAIL
    # the near-miss sizes are the arms' own values
    for kind in eq.NEAR_MISS_KEYS:
        assert eq.near_miss_value(gates, kind) == distil._owner_value(gates.controls, eq.NEAR_MISS_KEYS[kind])


def test_each_limit_just_crossed_gives_not_distilled(stand_in):
    """Constraint 5: the STAND_IN values, through a synthetic gate file under tmp_path, never the committed file."""
    assert stand_in.limits == h.STAND_IN["limits"] and distil.unfilled_limits(stand_in) == []
    _the_rule_reaches_every_key(stand_in)


def test_a_missing_value_is_a_failure_not_a_pass(stand_in):
    limits = stand_in.limits
    case = _pass_case(limits)
    case["cells"][0]["ci"] = None
    assert [f for f in _run(case, limits) if "cell_margin" in f]
    case = _pass_case(limits)
    case["pooled"] = None
    assert [f for f in _run(case, limits) if "pooled_margin" in f]
    case = _pass_case(limits)
    case["errors"]["skills"]["a"]["rmse"] = None
    assert [f for f in _run(case, limits) if "cmd_rmse_max" in f]
    case = _pass_case(limits)
    case["cells"][0]["end_time"] = None
    assert [f for f in _run(case, limits) if "end_time_max_ticks" in f]


def test_a_fill_limit_never_reaches_a_comparison(unfilled, stand_in):
    """A FILL_ limit or control size raises before any comparison; the verdict of a smoke with FILL_ values is NOT_RUN,
    never DISTILLED or NOT DISTILLED (an unfilled copy under tmp_path, never the committed file)."""
    g = unfilled
    assert g.limits["end_time_gated"] == h.UNFILLED
    case = _pass_case(stand_in.limits)
    for key in distil.LIMIT_KEYS:
        limits = {**stand_in.limits, key: "FILL_OWNER_R38"}
        with pytest.raises(ValueError, match=key):
            _run(case, limits)
        with pytest.raises(ValueError, match=key):
            eq.gross_control(case["cells"], limits, stand_in.controls, "permuted_min_miss_cells")
        for kind in eq.systematic_kinds("strike") + eq.RANDOM_KINDS:
            with pytest.raises(ValueError, match=key):
                eq.near_miss_control(kind, case["cells"], case["pooled"], case["errors"], limits)
    for key in distil.COUNT_KEYS:
        controls = {**stand_in.controls, key: "FILL_OWNER_R38"}
        with pytest.raises(ValueError, match=key):
            eq.gross_control(case["cells"], stand_in.limits, controls, key)
    with pytest.raises(ValueError, match="near_miss"):
        eq.near_miss_value(g, eq.BIAS)
    with pytest.raises(ValueError, match="near_miss"):
        eq.arms("strike", "flank_margin_m", g=g, among=eq.near_miss_cells(g, "strike"), cfg=_cfg(g), n=4,
                device="cpu", seed=0)
    good = {"c": {"status": eq.PASS, "detail": ""}}
    todo = distil.unfilled_limits(g)
    assert todo
    for failures in ([], ["cell_margin: x"], eq.NOT_RUN):
        assert eq.verdict(good, failures, todo) == eq.NOT_RUN


def test_the_near_miss_judgments(stand_in):
    """C6 PASSES when the systematic arm fails the limits; C7 PASSES when the random arm meets them."""
    limits = stand_in.limits
    ok = _pass_case(limits)
    bad = _pass_case(limits)
    bad["cells"][0]["flips"] = limits["flips_max_games"] + 1
    for kind in eq.systematic_kinds("strike"):
        assert eq.near_miss_control(kind, bad["cells"], bad["pooled"], bad["errors"], limits)["status"] == eq.PASS
        assert eq.near_miss_control(kind, ok["cells"], ok["pooled"], ok["errors"], limits)["status"] == eq.FAIL
    assert eq.near_miss_control(eq.NOISE, ok["cells"], ok["pooled"], ok["errors"], limits)["status"] == eq.PASS
    assert eq.near_miss_control(eq.NOISE, bad["cells"], bad["pooled"], bad["errors"], limits)["status"] == eq.FAIL


def test_stand_in_mirrors_no_limit(g):
    """Constraint 5, R2 B8: no typed PROPOSED value; every float of STAND_IN is off the 0.001 grid, they differ from each
    other and from every filled number of the committed [limits] and [controls]."""
    def floats(node):
        if isinstance(node, dict):
            return [x for v in node.values() for x in floats(v)]
        return [node] if isinstance(node, float) else []

    def numbers(node):
        if isinstance(node, dict):
            return [x for v in node.values() for x in numbers(v)]
        return [node] if isinstance(node, (int, float)) and not isinstance(node, bool) else []

    mine = floats(h.STAND_IN)
    assert mine and len(set(mine)) == len(mine)
    for v in mine:
        assert not math.isclose(v * 1000, round(v * 1000), abs_tol=1e-9), v
    committed = numbers(g.limits) + numbers(g.controls)
    assert not set(mine) & set(committed)


def test_the_committed_limits_run_through_the_rule(g):
    """Constraint 5, R2 RC-2, OA-4: the owner's own numbers (R48), read from the committed file, each reach the rule (the
    same body runs on the STAND_IN file in test_each_limit_just_crossed_gives_not_distilled). It never skips: the file
    is filled."""
    assert distil.unfilled_limits(g) == [], "the committed distil_gates.toml holds a FILL_ owner key (R38, R48)"
    _the_rule_reaches_every_key(g)


# ================================================================================================ the interval step
def _games(side, both, b, c, neither):
    w, lo = (GUARD_WIN, STRIKE_WIN) if side == "guard" else (STRIKE_WIN, GUARD_WIN)
    arm = np.array([w] * both + [lo] * b + [w] * c + [lo] * neither, dtype=np.int8)
    ref = np.array([w] * both + [w] * b + [lo] * c + [lo] * neither, dtype=np.int8)
    end = np.arange(arm.size, dtype=np.int16) + 1
    return {"outcome": arm, "end_step": end}, {"outcome": ref, "end_step": end}


@pytest.mark.parametrize("side", SIDES)
def test_a_cell_inside_the_margin_at_plain_alpha_but_outside_at_the_adjusted_z_is_not_distilled(g, stand_in, side):
    """R2 RC-1: per-cell intervals at adjusted_z(alpha, m), m the side's gated cells of the committed layout; the pooled
    row at plain alpha. b = c, n chosen (searched, not typed) so the plain-alpha interval lies inside +-cell_margin
    and the adjusted one does not."""
    limits, alpha = stand_in.limits, stand_in.read["alpha"]
    margin = limits["cell_margin"]
    m = cells.gated_m(g.specs[side], g.cells, g.skills_gates)
    z_plain, z_cell = cells.adjusted_z(alpha, 1), cells.adjusted_z(alpha, m)
    n = 4000
    found = []
    for k in range(1, n // 4):
        both = n // 2 - k
        plain, _ = cells.newcombe_interval(both, k, k, n - both - 2 * k, z_plain)
        adj, _ = cells.newcombe_interval(both, k, k, n - both - 2 * k, z_cell)
        if -margin <= plain[0] and plain[1] <= margin and (adj[0] < -margin or adj[1] > margin):
            found.append(k)
    assert found
    k = found[len(found) // 2]
    arm, ref = _games(side, n // 2 - k, k, k, n // 2 - k)
    read = eq.interval_step({"x": arm}, {"x": ref}, {"x": cells.FIXED}, side, alpha, m)
    entry = read["cells"]["x"]
    assert read["intervals"]["z_cell"] == z_cell and read["intervals"]["z_pooled"] == z_plain
    assert read["intervals"]["m"] == {side: m} and read["intervals"]["alpha"] == alpha
    assert entry["ci"] == cells.paired_cell(arm, ref, side, z_cell)["ci"]
    assert entry["b"] == entry["c"] == k and entry["n"] == n and entry["end_time"]["differ_games"] == 0
    assert -margin <= cells.paired_cell(arm, ref, side, z_plain)["ci"][0]          # inside at plain alpha
    assert read["pooled"]["all"]["ci"] == cells.pooled_difference(
        {"x": arm["outcome"] == (GUARD_WIN if side == "guard" else STRIKE_WIN)},
        {"x": ref["outcome"] == (GUARD_WIN if side == "guard" else STRIKE_WIN)}, z_plain)["ci"]
    assert read["pooled"]["mixed"] is None
    clean = _pass_case(limits)
    lenient = {**limits, "flips_max_games": 2 * k}                 # isolate the margin (flips just met)
    failures = eq.limit_failures([entry], {"ci": [0.0, 0.0]}, clean["errors"], lenient)
    assert failures and all("cell_margin" in f for f in failures)
    assert eq.verdict({"c": {"status": eq.PASS, "detail": ""}}, failures, []) == eq.NOT_DISTILLED
    plain_read = eq.interval_step({"x": arm}, {"x": ref}, {"x": cells.FIXED}, side, alpha, 1)
    assert eq.limit_failures([plain_read["cells"]["x"]], {"ci": [0.0, 0.0]}, clean["errors"], lenient) == []


# ================================================================================================ the read (task LS1-M2-T6)
# Tiny reads on the CPU: the Guard team, one or two opponents (the first is the side's near-miss opponent, so the
# near-miss cells are played), no mixed combination of the gated cells (the near-miss mixed cell is still played: the
# scripted arms always hold the near-miss cells), [smoke] read_games starts (24) unless --games says fewer. The network
# is a tiny one whose meta and fit_report.json name the gate file read (tests/_ste_ls1.read_net): the read's checks,
# controls and files are under test, not a fit.
READ_SIDE = "guard"
READ_OPPONENT = "strike_straight"          # the Guard team's near-miss opponent (distil_gates.toml [read])
READ_MIXED = 1                             # the smoke read plays one gated mixed combination (R1 on a mixed cell)
STRIKE_GATED_OPPONENT = "guard_field"      # the Strike team's read test: an opponent whose games end soon (T44: <= 81 ticks)


def _read_argv(gates_file, net, run_dir, side=READ_SIDE, opponents=(READ_OPPONENT,), mixed=0, games=None, smoke=True,
               extra=()):
    argv = ["--gates", str(gates_file), "--side", side, "--skill-net", str(net), "--run-dir", str(run_dir),
            "--cap-h", "1", "--opponents", *opponents, "--mixed", str(mixed)]
    if games is not None:
        argv += ["--games", str(games)]
    if smoke:
        argv.append("--smoke")
    return argv + list(extra)


def _launch(argv) -> tuple[int, list[str]]:
    """eq.main in this process (the hidden stop flag signals this process; RunGuard's handler takes it); stdout lines."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = eq.main(argv)
    return code, buf.getvalue().splitlines()


def _files(run_dir):
    return {p.name: p.stat().st_mtime_ns for p in sorted((run_dir / eq.GAMES_DIR).glob("*.npz"))}


def _json(path):
    return json.loads(path.read_text())


@pytest.fixture(scope="module")
def smoke_read(tmp_path_factory):
    """The committed gate file (the owner's keys filled, R48) under --smoke: a first launch stopped (hidden flag) after
    the last control batch, then the same command to the end. Returns the snapshot between the two and the end state."""
    tmp = tmp_path_factory.mktemp("smoke_read")
    net, net_sha = h.read_net(tmp / "net", READ_SIDE, h.DISTIL_GATES)
    run_dir = tmp / "run"
    last_control = eq.batch_name(eq.STAGE_C5, f"{READ_OPPONENT}_00")
    first, first_lines = _launch(_read_argv(h.DISTIL_GATES, net, run_dir, mixed=READ_MIXED,
                                            extra=("--stop-after-batch", last_control)))
    snap = {"code": first, "lines": first_lines, "files": _files(run_dir),
            "controls": _json(run_dir / eq.CONTROLS_FILE), "results": (run_dir / eq.RESULTS).exists()}
    code, lines = _launch(_read_argv(h.DISTIL_GATES, net, run_dir, mixed=READ_MIXED))
    return {"snap": snap, "code": code, "lines": lines, "run_dir": run_dir, "net": net, "net_sha": net_sha,
            "last_control": last_control}


def test_controls_are_written_before_any_result_batch(g, smoke_read):
    """Every control (C1 to C7) is in controls.json before the first R1 batch is played (C3 to C7 NOT_RUN in a smoke); a stop after the last control
    batch is the contract's own stop (exit 4) and writes no results.json."""
    snap = smoke_read["snap"]
    assert snap["code"] == EXIT_INTERRUPTED and not snap["results"]
    assert set(eq.control_names(READ_SIDE)) <= set(snap["controls"])
    assert f"{smoke_read['last_control']}.npz" in snap["files"]
    assert not [f for f in snap["files"] if f.startswith(eq.STAGE_R1)]
    for name in eq.control_names(READ_SIDE):
        assert snap["controls"][name]["status"] in eq.STATUSES


def test_resume_skips_done_batches(smoke_read):
    """The same command resumes at the first batch not done: every batch file of the first launch is untouched (mtime),
    and the result batches are played."""
    assert smoke_read["code"] == EXIT_DONE
    now = _files(smoke_read["run_dir"])
    for name, mtime in smoke_read["snap"]["files"].items():
        assert now[name] == mtime, name
    assert [f for f in now if f.startswith(eq.STAGE_R1)]


def test_a_resumed_read_writes_the_uninterrupted_reads_results(tmp_path, smoke_read):
    """results.json is built from the batch files only: the stopped and resumed read gives the very file of a read run
    through in one launch (same network, same command)."""
    net, _ = h.read_net(tmp_path / "net", READ_SIDE, h.DISTIL_GATES)
    whole = tmp_path / "whole"
    assert _launch(_read_argv(h.DISTIL_GATES, net, whole, mixed=READ_MIXED))[0] == EXIT_DONE
    assert (whole / eq.RESULTS).read_bytes() == (smoke_read["run_dir"] / eq.RESULTS).read_bytes()


def test_the_strike_read_plays_the_info_cells_beside_the_scripts(g, tmp_path):
    """R2 (INFO): the Strike team's cells against cells.toml [info_opponents] (guard_mark_inside, no T44 cell) are
    played by the scripted arm and then the network, paired with each other; they are in results' cells as kind info,
    not in the pooled rows or m, and no limit reads them."""
    net, _ = h.read_net(tmp_path / "net", "strike", h.DISTIL_GATES)
    info = g.cells["info_opponents"]["strike"]
    run_dir = tmp_path / "run"
    code, lines = _launch(_read_argv(h.DISTIL_GATES, net, run_dir, side="strike", games=2,
                                     opponents=(STRIKE_GATED_OPPONENT, *info)))
    assert code == EXIT_DONE and lines[-1] == eq.NOT_RUN
    res = _json(run_dir / eq.RESULTS)
    stages = {eq.stage_of(b["name"]) for b in _json(run_dir / eq.LAYOUT_FILE)["batches"]}
    assert {eq.STAGE_R2S, eq.STAGE_R2N} <= stages
    rows = [c for c in res["cells"] if c["kind"] == cells.INFO]
    assert rows and {c["arm"] for c in rows} == {eq.NET} and {c["opponent"] for c in rows} == set(info)
    gated = [c for c in res["cells"] if c["arm"] == eq.NET and c["kind"] != cells.INFO]
    assert res["pooled"]["all"]["cells"] == len(gated)
    assert res["intervals"]["m"] == {"strike": cells.gated_m(g.specs["strike"], g.cells, g.skills_gates)}


def test_a_filled_read_past_its_controls_reads_the_network_through_the_rule(tmp_path, monkeypatch):
    """The R1 path with the owner's keys filled (STAND_IN, synthetic): with C3 to C7 forced to PASS (24 starts cannot
    meet the STAND_IN margins; the controls' own arithmetic is tested above), the network's gated cells, the pooled row
    and R1's command-error table go through limit_failures; each failure names a [limits] key and the verdict is the
    rule's (verdict(controls, failures, [])), exit 0. Outside --smoke (a smoke never reads a verdict): a network of
    record, --games 8 (test-only, so not of record); C6 and C7 are played."""
    gates = h.write_distil_gates(tmp_path)
    net, _ = h.read_net(tmp_path / "net", READ_SIDE, gates, of_record=True)
    forced = {"status": eq.PASS, "detail": "forced by the test"}
    monkeypatch.setattr(eq, "gross_control", lambda *a, **k: dict(forced))
    monkeypatch.setattr(eq, "near_miss_control", lambda *a, **k: dict(forced))
    run_dir = tmp_path / "run"
    code, lines = _launch(_read_argv(gates, net, run_dir, games=8, smoke=False))
    res = _json(run_dir / eq.RESULTS)
    assert code == EXIT_DONE and lines[-1] == res["verdict"] in (eq.DISTILLED, eq.NOT_DISTILLED)
    assert isinstance(res["failures"], list) and res["of_record"] is False
    assert eq.NOT_RUN not in {v["status"] for v in res["controls"].values()}
    stages = {eq.stage_of(b["name"]) for b in _json(run_dir / eq.LAYOUT_FILE)["batches"]}
    assert {s for s in eq.STAGES if s.startswith(("c6_", "c7_"))} & stages
    assert all(f.split(":")[0] in distil.LIMIT_KEYS for f in res["failures"])
    gated = [c for c in res["cells"] if c["arm"] == eq.NET and c["kind"] != cells.INFO]
    limits = distil.load_distil_gates(gates).limits
    assert res["failures"] == eq.limit_failures(gated, res["pooled"]["all"], res["errors"], limits)
    assert res["verdict"] == eq.verdict(res["controls"], res["failures"], [])
    skills_seen = {s for s, e in res["errors"]["skills"].items() if e["rows"]}
    assert skills_seen == set(distil.load_distil_gates(gates).specs[READ_SIDE].players)
    assert all(set(e["rmse_by_n_live"]) == {"1", "2", "3"} for e in res["errors"]["skills"].values())


READ_SECOND_OPPONENT = "strike_flank"      # the real-controls read's second opponent (10 gated fixed cells, not 5)
WORD_EXIT = {eq.DISTILLED: EXIT_DONE, eq.NOT_DISTILLED: EXIT_DONE, eq.INCONCLUSIVE: EXIT_CONTROL_FAILED}


def test_a_read_outside_smoke_judges_every_control_and_ends_with_its_word(tmp_path):
    """The end-to-end read with real control judgments (nothing stubbed): outside --smoke, on a gate file written from
    STAND_IN (constraint 5), a network of record, --games 4 (test-only, so not of record), the Guard team against two
    opponents (one gives 5 gated fixed cells, fewer than STAND_IN's permuted_min_miss_cells of 7, and C3 would end the
    read). Every named control C1 to C7 is in results.json and controls.json, judged PASS or FAIL (none NOT_RUN, none
    missing: a control not PASS ends the read, so a missing one would mean the read stopped before it); C6 and C7 are
    played; the verdict word is DISTILLED, NOT DISTILLED or INCONCLUSIVE and is the rule's; the exit code and the last
    stdout line agree with it as the script's docstring maps them (0 DISTILLED or NOT DISTILLED, 6 INCONCLUSIVE). On
    STAND_IN's tiny margins C7 (the noise arm must meet every limit) fails, so the word is INCONCLUSIVE today; the test
    does not pin the word."""
    assert eq.gross_control.__module__ == eq.near_miss_control.__module__ == eq.__name__   # the real judgments
    gates = h.write_distil_gates(tmp_path)
    net, net_sha = h.read_net(tmp_path / "net", READ_SIDE, gates, of_record=True)
    run_dir = tmp_path / "run"
    code, lines = _launch(_read_argv(gates, net, run_dir, opponents=(READ_OPPONENT, READ_SECOND_OPPONENT), games=4,
                                     smoke=False))
    res = _json(run_dir / eq.RESULTS)
    assert list(res) == list(eq.RESULT_KEYS) and res["complete"] is True and res["of_record"] is False
    assert res["net_sha256"] == net_sha
    named = eq.control_names(READ_SIDE)
    assert any(n.startswith(eq.CTL_C6) for n in named) and any(n.startswith(eq.CTL_C7) for n in named)
    for name in named:
        assert name in res["controls"], (name, sorted(res["controls"]))
        assert res["controls"][name]["status"] in (eq.PASS, eq.FAIL), (name, res["controls"][name])
    assert res["controls"] == _json(run_dir / eq.CONTROLS_FILE)
    stages = {eq.stage_of(b["name"]) for b in _json(run_dir / eq.LAYOUT_FILE)["batches"]}
    assert {eq.STAGE_C4, eq.STAGE_C5} <= stages
    assert [s for s in stages if s.startswith("c6_")] and [s for s in stages if s.startswith("c7_")]
    word = res["verdict"]
    assert word in WORD_EXIT, word
    assert isinstance(res["failures"], list) and word == eq.verdict(res["controls"], res["failures"], [])
    assert code == WORD_EXIT[word] and lines[-1] == word
    if word == eq.INCONCLUSIVE:
        assert [n for n in named if res["controls"][n]["status"] != eq.PASS]
        assert not [s for s in stages if s == eq.STAGE_R1]
    else:
        assert all(res["controls"][n]["status"] == eq.PASS for n in named) and eq.STAGE_R1 in stages


def test_a_smoke_on_24_starts_ends_with_not_run_and_per_game_arrays(g, smoke_read):
    """F1, a smoke checks plumbing, never a verdict (lead, 26 Nov 2026): on the committed gate file, its owner's keys
    filled (R48), a smoke still writes C3 to C7, the failures and the verdict NOT_RUN, plays no near-miss arm (C6, C7)
    and ends exit 0 with NOT_RUN last; C1, C1m and C2 PASS; no DISTILLED or NOT DISTILLED anywhere; results.json has
    exactly the file table's keys (complete last); each batch file holds the per-game arrays (save_batch's, pos_at,
    alive_at, and pair_class on an arm batch)."""
    run_dir = smoke_read["run_dir"]
    assert distil.unfilled_limits(g) == []                         # a filled file
    assert smoke_read["code"] == EXIT_DONE and smoke_read["lines"][-1] == eq.NOT_RUN
    res = _json(run_dir / eq.RESULTS)
    assert list(res) == list(eq.RESULT_KEYS) and res["complete"] is True
    assert res["verdict"] == eq.NOT_RUN and res["failures"] == eq.NOT_RUN and res["of_record"] is False
    assert res["net_sha256"] == smoke_read["net_sha"] and res["gates_sha256"] == g.sha256
    named = eq.control_names(READ_SIDE)
    for name in named:
        want = eq.PASS if name in (eq.CTL_C1, eq.CTL_C1M, eq.CTL_C2) else eq.NOT_RUN
        assert res["controls"][name]["status"] == want, (name, res["controls"][name])
    assert res["controls"] == _json(run_dir / eq.CONTROLS_FILE)
    stages = {eq.stage_of(b["name"]) for b in _json(run_dir / eq.LAYOUT_FILE)["batches"]}
    assert not [s for s in stages if s.startswith(("c6_", "c7_"))]
    text = "\n".join([(run_dir / eq.RESULTS).read_text(), (run_dir / eq.RESULTS_MD).read_text(),
                      (run_dir / eq.CONTROLS_FILE).read_text()] + smoke_read["lines"] + smoke_read["snap"]["lines"])
    assert eq.DISTILLED not in text                              # NOT DISTILLED contains it too
    drones, marks = g.specs[READ_SIDE].drones, len(g.read["path_times_s"])
    assert res["cells"] and all(set(c) == set(eq.CELL_KEYS) for c in res["cells"])
    assert {c["n"] for c in res["cells"]} == {g.smoke["read_games"]}
    for batch in _json(run_dir / eq.LAYOUT_FILE)["batches"]:
        pg = scoring.load_batch(run_dir / eq.GAMES_DIR / f"{batch['name']}.npz")
        games = len(batch["cells"]) * batch["n"]
        assert pg["pos_at"].shape == (games, drones, marks, 3) and pg["pos_at"].dtype == np.float32
        assert pg["alive_at"].shape == (games, drones, marks) and pg["alive_at"].dtype == bool
        assert set(exploit.PER_GAME) <= set(pg) and pg["outcome"].shape == (games,)
        if batch["arm"] == eq.SCRIPTS:
            assert "pair_class" not in pg
        else:
            assert pg["pair_class"].shape == (games,) and pg["pair_class"].dtype == np.int8
            assert set(np.unique(pg["pair_class"])) <= {eq.PAIR_SAME, eq.PAIR_B, eq.PAIR_C}


def test_layout_names_every_batch_and_cell(g, ref, smoke_read):
    """layout.json lists every batch in play order with its cells (index, arm, codes, opponent, player) and how it was
    played (device: a smoke's ``[smoke] device``; seed, tick cap, hold, n, the gate file's and, for the network's own
    arms, the network's sha256)."""
    run_dir = smoke_read["run_dir"]
    layout = _json(run_dir / eq.LAYOUT_FILE)
    assert list(layout) == ["batches"]
    names = [b["name"] for b in layout["batches"]]
    assert sorted(f"{n}.npz" for n in names) == sorted(_files(run_dir)) and len(set(names)) == len(names)
    stages = [eq.stage_of(n) for n in names]
    assert stages == sorted(stages, key=eq.STAGES.index)          # play order
    sg = g.skills_gates
    for b in layout["batches"]:
        assert set(b) == set(eq.LAYOUT_BATCH_KEYS), b
        assert (b["side"], b["device"], b["seed"], b["ticks_cap"], b["hold_ticks"], b["n"], b["gates_sha256"]) == (
            READ_SIDE, g.smoke["device"], int(ref.meta["seed"]), int(sg.run["ticks_cap"]), eq.HOLD_TICKS,
            g.smoke["read_games"], g.sha256)
        assert b["net_sha256"] == (smoke_read["net_sha"] if b["arm"] in (eq.NET, eq.PERMUTED) else None)
        assert isinstance(b["seconds"], float) and b["seconds"] > 0
        assert b["cells"] and all(set(c) == set(eq.LAYOUT_CELL_KEYS) for c in b["cells"])
        assert {c["arm"] for c in b["cells"]} == {b["arm"]}
        assert {c["opponent"] for c in b["cells"]} == {READ_OPPONENT}
        assert all(c["player"].startswith(cells.PREFIXES) for c in b["cells"])


def test_the_batch_file_serves_the_replay_check(g, smoke_read):
    """R2 CA-4: a batch file holds start_pos_m [G, M, 3] (both teams) and every replay3d.EXACT_KEYS key, and the replay
    check of the batch against itself passes."""
    run_dir = smoke_read["run_dir"]
    guards, strikes = g.specs["guard"].drones, g.specs["strike"].drones
    for path in sorted((run_dir / eq.GAMES_DIR).glob("*.npz")):
        pg = scoring.load_batch(path)
        assert pg["start_pos_m"].shape == (len(pg["outcome"]), guards + strikes, 3)
        assert set(replay3d.EXACT_KEYS) <= set(pg)
        assert replay3d.check_against_record(pg, pg)["equal"]


def _reference_slices(run_dir):
    """{(codes, opponent): the scripted arm's per-game record of that cell} from layout.json and the batch files."""
    out = {}
    for b in _json(run_dir / eq.LAYOUT_FILE)["batches"]:
        if b["arm"] != eq.SCRIPTS:
            continue
        pg = scoring.load_batch(run_dir / eq.GAMES_DIR / f"{b['name']}.npz")
        for i, c in enumerate(b["cells"]):
            out[(tuple(c["codes"]), c["opponent"])] = exploit.slice_cell(pg, i, b["n"])
    return out


def test_the_intervals_use_the_adjusted_z(g, smoke_read):
    """R2 RC-1: every stored cell ci is paired_cell at results' z_cell, z_cell = adjusted_z(alpha, m) with m the side's
    gated cells of the committed layout; the pooled ci at z_pooled = adjusted_z(alpha, 1)."""
    run_dir = smoke_read["run_dir"]
    res = _json(run_dir / eq.RESULTS)
    iv = res["intervals"]
    m = cells.gated_m(g.specs[READ_SIDE], g.cells, g.skills_gates)
    alpha = g.read["alpha"]
    assert iv["m"] == {READ_SIDE: m} and iv["alpha"] == alpha
    assert iv["z_cell"] == cells.adjusted_z(alpha, m) and iv["z_pooled"] == cells.adjusted_z(alpha, 1)
    assert (iv["interval"], iv["correction"]) == (g.read["interval"], g.read["correction"])
    refs = _reference_slices(run_dir)
    arm_wins, ref_wins = {}, {}
    for c in res["cells"]:
        with np.load(run_dir / c["games"]["file"]) as z:
            mine = {k: z[k][c["games"]["start"]:c["games"]["stop"]] for k in ("outcome", "end_step")}
        base = refs[(tuple(c["codes"]), c["opponent"])]
        want = cells.paired_cell(mine, base, READ_SIDE, iv["z_cell"])
        assert (c["b"], c["c"], c["n"], c["ci"]) == (want["b"], want["c"], want["n"], want["ci"]), c
        if c["arm"] == eq.NET and c["kind"] in (cells.FIXED, cells.MIXED):
            key = (tuple(c["codes"]), c["opponent"])
            arm_wins[key], ref_wins[key] = eq._wins(mine, READ_SIDE), eq._wins(base, READ_SIDE)
    assert arm_wins
    assert res["pooled"]["all"] == cells.pooled_difference(arm_wins, ref_wins, iv["z_pooled"])
    assert res["pooled"]["mixed"] is not None and res["pooled"]["mixed"]["cells"] == READ_MIXED


def test_a_smoke_on_an_unfilled_copy_ends_with_not_run_as_before(tmp_path, smoke_read):
    """F1 on an unfilled gate file (a copy under tmp_path, the owner's keys FILL_): as on the filled file, C3 to C7, the
    failures and the verdict are NOT_RUN, the read ends exit 0 with NOT_RUN last, and it plays the same stages; the
    NOT_RUN details name the unfilled keys."""
    gates = h.write_unfilled_distil_gates(tmp_path)
    todo = distil.unfilled_limits(distil.load_distil_gates(gates))
    assert todo
    net, _ = h.read_net(tmp_path / "net", READ_SIDE, gates)
    run_dir = tmp_path / "run"
    code, lines = _launch(_read_argv(gates, net, run_dir, mixed=READ_MIXED, games=4))
    res = _json(run_dir / eq.RESULTS)
    assert code == EXIT_DONE and lines[-1] == eq.NOT_RUN == res["verdict"] == res["failures"]
    for name in eq.control_names(READ_SIDE):
        want = eq.PASS if name in (eq.CTL_C1, eq.CTL_C1M, eq.CTL_C2) else eq.NOT_RUN
        assert res["controls"][name]["status"] == want, (name, res["controls"][name])
        if want == eq.NOT_RUN:
            assert todo[0] in res["controls"][name]["detail"]
    stages = [eq.stage_of(b["name"]) for b in _json(run_dir / eq.LAYOUT_FILE)["batches"]]
    filled = [eq.stage_of(b["name"]) for b in _json(smoke_read["run_dir"] / eq.LAYOUT_FILE)["batches"]]
    assert stages == filled
    assert eq.DISTILLED not in "\n".join([(run_dir / eq.RESULTS).read_text(), (run_dir / eq.RESULTS_MD).read_text()] + lines)


class _ChangedOracle(cells.ScriptOracle):
    """The oracle with one command changed: vx moved on every live drone (C2 must catch it)."""

    def forward(self, obs, slot, z, clip=True):
        out = super().forward(obs, slot, z, clip=clip).clone()
        alive = obs[:, skills._V.alive]
        out[:, 0] = (out[:, 0] + 0.5 * alive).clamp(-1, 1)
        return out


def test_a_failed_control_exits_6_and_again_6_on_the_same_folder(tmp_path, monkeypatch):
    """OP-19: a control not PASS writes INCONCLUSIVE (exit 6) and plays no result batch; the same command on the folder
    exits 6 again (terminal)."""
    net, _ = h.read_net(tmp_path / "net", READ_SIDE, h.DISTIL_GATES)
    run_dir = tmp_path / "run"
    argv = _read_argv(h.DISTIL_GATES, net, run_dir, games=4)
    monkeypatch.setattr(cells, "ScriptOracle", _ChangedOracle)
    code, lines = _launch(argv)
    assert code == EXIT_CONTROL_FAILED and lines[-1] == eq.INCONCLUSIVE
    controls = _json(run_dir / eq.CONTROLS_FILE)
    assert controls[eq.CTL_C2]["status"] == eq.FAIL
    res = _json(run_dir / eq.RESULTS)
    assert res["verdict"] == eq.INCONCLUSIVE and res["complete"] is True and eq.CTL_C2 in " ".join(res["reasons"])
    assert not [f for f in _files(run_dir) if f.startswith(eq.STAGE_R1)]
    monkeypatch.undo()
    assert _launch(argv)[0] == EXIT_CONTROL_FAILED


def test_a_net_from_another_gate_file_or_side_is_refused(tmp_path):
    """Exit 2 before anything is written: a network distilled from another gate file, the other side's network, no
    complete fit_report.json beside it or one naming another network or gate file, a smoke network outside --smoke, the
    owner's keys FILL_ outside --smoke, a GPU job on a CPU device (the test file's smoke device)."""
    filled = h.write_distil_gates(tmp_path)

    def refused(argv, run_dir):
        assert _launch(argv)[0] == EXIT_REFUSED
        assert not run_dir.exists()

    other, _ = h.read_net(tmp_path / "other", READ_SIDE, filled)
    refused(_read_argv(h.DISTIL_GATES, other, tmp_path / "r1"), tmp_path / "r1")
    strike, _ = h.read_net(tmp_path / "strike", "strike", h.DISTIL_GATES)
    refused(_read_argv(h.DISTIL_GATES, strike, tmp_path / "r2"), tmp_path / "r2")
    good, sha = h.read_net(tmp_path / "good", READ_SIDE, h.DISTIL_GATES)
    h.write_fit_report(good, sha, g_sha := exploit.sha256_file(h.DISTIL_GATES), complete=False)
    refused(_read_argv(h.DISTIL_GATES, good, tmp_path / "r3"), tmp_path / "r3")
    h.write_fit_report(good, "0" * 64, g_sha)
    refused(_read_argv(h.DISTIL_GATES, good, tmp_path / "r4"), tmp_path / "r4")
    h.write_fit_report(good, sha, exploit.sha256_file(filled))
    refused(_read_argv(h.DISTIL_GATES, good, tmp_path / "r5"), tmp_path / "r5")
    (good.parent / "fit_report.json").unlink()
    refused(_read_argv(h.DISTIL_GATES, good, tmp_path / "r6"), tmp_path / "r6")
    mixed_up, mixed_sha = h.read_net(tmp_path / "mixed_up", READ_SIDE, filled)
    h.write_fit_report(mixed_up, mixed_sha, g_sha)                   # the report names this file, the network does not
    refused(_read_argv(h.DISTIL_GATES, mixed_up, tmp_path / "r6b"), tmp_path / "r6b")
    smoke_net, _ = h.read_net(tmp_path / "smoke_net", READ_SIDE, filled, of_record=False)
    refused(_read_argv(filled, smoke_net, tmp_path / "r7", smoke=False), tmp_path / "r7")
    unfilled = h.write_unfilled_distil_gates(tmp_path)                 # the owner's keys FILL_: a copy, not the committed file
    fill_net, _ = h.read_net(tmp_path / "fill_net", READ_SIDE, unfilled, of_record=True)
    refused(_read_argv(unfilled, fill_net, tmp_path / "r8", smoke=False), tmp_path / "r8")
    record_net, _ = h.read_net(tmp_path / "record_net", READ_SIDE, filled, of_record=True)
    full = ["--gates", str(filled), "--side", READ_SIDE, "--skill-net", str(record_net), "--run-dir",
            str(tmp_path / "r10"), "--cap-h", "1"]
    ctx, why = eq.prepare(eq.parse(full))                            # the positive case: a read of record would start
    assert why is None and ctx.of_record and ctx.n == ctx.g.cells["read"]["games_per_cell"]
    assert ctx.m == len(ctx.gated) and not (tmp_path / "r10").exists()
    job_dir = tmp_path / "r9"
    job_dir.mkdir()
    (job_dir / "job.json").write_text(json.dumps({"gpu_h": 0.5}))
    job_net, _ = h.read_net(tmp_path / "job_net", READ_SIDE, h.DISTIL_GATES)
    assert _launch(_read_argv(h.DISTIL_GATES, job_net, job_dir))[0] == EXIT_REFUSED
    assert sorted(p.name for p in job_dir.iterdir()) == ["job.json"]


# ================================================================================================ LS1-R build merge M6b
# The read on the GPU (owner R63, 30 Nov 2026; plan LS1R_BUILD_1P15_PLAN.md section 3): the smoke plays on [smoke]
# device, the full read on [read] device; a cuda device needs a GPU job (--gpu-h above 0, equal to --cap-h), a CPU
# device a CPU job; C1 on the GPU reads the distil file's own CUDA tolerances; main runs deterministic. The CPU tests
# below never touch a GPU (a cuda case is refused or checked without play); the GPU-only tests at the end are run by
# hand on the RTX 5090.
C1_CUDA = {"replay_count_tol_cuda_games": "c1_count_tol_cuda_games",
           "replay_differ_tol_cuda_games": "c1_differ_tol_cuda_games"}


def _devices_file(tmp_path, smoke: str, read: str, data: dict | None = None):
    data = copy_of(data if data is not None else h.committed_distil())
    data["smoke"]["device"], data["read"]["device"] = smoke, read
    return h.write_distil_gates(tmp_path, data, name=f"distil_gates_{smoke}_{read}.toml")


def copy_of(data: dict) -> dict:
    return json.loads(json.dumps(data))


def test_the_smoke_plays_on_the_smoke_device_and_the_read_on_the_read_device(tmp_path, monkeypatch):
    """R63: ``--smoke`` plays on ``[smoke] device``, the read of record on ``[read] device`` (the network is loaded
    there too); a cuda read where PyTorch sees no GPU, or launched as a CPU job (job.json gpu_h 0), is refused before
    anything is written."""
    gates = _devices_file(tmp_path, "cpu", "cuda")
    net, _ = h.read_net(tmp_path / "net", READ_SIDE, gates, of_record=True)
    ctx, why = eq.prepare(eq.parse(_read_argv(gates, net, tmp_path / "smoke")))
    assert why is None and ctx.device == "cpu"
    assert {p.device.type for p in ctx.net.parameters()} == {"cpu"}
    monkeypatch.setattr(eq.torch.cuda, "is_available", lambda: False)
    ctx, why = eq.prepare(eq.parse(_read_argv(gates, net, tmp_path / "read", smoke=False)))
    assert ctx is None and "sees no GPU" in why
    job_dir = tmp_path / "cpu_job"
    job_dir.mkdir()
    (job_dir / eq.JOB_FILE).write_text(json.dumps({"gpu_h": 0}))
    assert _launch(_read_argv(gates, net, job_dir, smoke=False))[0] == EXIT_REFUSED
    assert sorted(p.name for p in job_dir.iterdir()) == [eq.JOB_FILE]


def test_the_cpu_fallback_is_a_new_folder_with_the_same_gate_file(tmp_path, monkeypatch):
    """Plan section 3's fallback (R63): ``--cpu-fallback`` plays the same gate file (same sha256, of record) on the CPU,
    recorded in run.json; a folder started on the GPU refuses it (run.json's device), so the fallback is a new folder."""
    gates = _devices_file(tmp_path, "cpu", "cuda", h.filled_distil())
    net, _ = h.read_net(tmp_path / "net", READ_SIDE, gates, of_record=True)
    monkeypatch.setattr(eq.torch.cuda, "is_available", lambda: False)
    gpu_dir = tmp_path / "gpu_read"
    ctx, why = eq.prepare(eq.parse(_read_argv(gates, net, gpu_dir, smoke=False, extra=("--cpu-fallback",))))
    assert why is None and ctx.device == "cpu" and ctx.g.read["device"] == "cuda"
    assert {p.device.type for p in ctx.net.parameters()} == {"cpu"}
    record = eq.run_record(ctx)
    assert record["device"] == "cpu" and record["cpu_fallback"] is True
    gpu_dir.mkdir()
    (gpu_dir / eq.RUN_FILE).write_text(json.dumps({**record, "device": "cuda", "cpu_fallback": False}))
    code = _launch(_read_argv(gates, net, gpu_dir, smoke=False, extra=("--cpu-fallback",)))[0]
    assert code == EXIT_REFUSED and sorted(p.name for p in gpu_dir.iterdir()) == [eq.RUN_FILE]


def test_the_job_must_match_the_device(tmp_path, monkeypatch):
    """``_job_problem`` (as the M6a driver's): a cuda device needs a GPU job with --gpu-h equal to --cap-h and a GPU
    PyTorch sees; a CPU device a CPU job (gpu_h 0); no job.json (a direct launch) checks the GPU only."""
    monkeypatch.setattr(eq.torch.cuda, "is_available", lambda: True)

    def problem(gpu_h, device, cap_h=0.5):
        run_dir = tmp_path / f"{gpu_h}_{device}_{cap_h}"
        run_dir.mkdir(exist_ok=True)
        if gpu_h is not None:
            (run_dir / eq.JOB_FILE).write_text(json.dumps({"gpu_h": gpu_h}))
        return eq._job_problem(argparse_ns(run_dir, cap_h), device)

    assert problem(0.5, "cuda") is None and problem(0.5, "cuda:0") is None
    assert problem(0, "cpu") is None and problem(None, "cpu") is None and problem(None, "cuda") is None
    assert "0 GPU-h" in problem(0, "cuda")
    assert "keep the two equal" in problem(0.5, "cuda", cap_h=1.0)
    for device in ("cpu", "cuda"):                                   # QC M6b: a negative gpu_h is refused
        assert "0 or above" in problem(-0.5, device)
    assert "a GPU job" in problem(0.5, "cpu")
    monkeypatch.setattr(eq.torch.cuda, "is_available", lambda: False)
    assert "sees no GPU" in problem(0.5, "cuda") and "sees no GPU" in problem(None, "cuda")
    assert problem(0, "cpu") is None


def argparse_ns(run_dir, cap_h):
    return eq.argparse.Namespace(run_dir=run_dir, cap_h=cap_h)


def test_c1_on_cuda_reads_the_distil_files_own_tolerances(g, smoke_read, monkeypatch):
    """R63: on a cuda device C1 calls ``exploit.replay_ok`` with the distil file's ``[read]`` c1_count_tol_cuda_games
    and c1_differ_tol_cuda_games under replay_ok's key names (not the skills gate file's [controls]); on the CPU C1
    stays exact. On the smoke's own C1 batch (CPU games equal to T44): PASS on both devices; one outcome changed fails
    at tolerance 0 on cuda and passes at tolerance 1."""
    ctx, why = eq.prepare(eq.parse(_read_argv(h.DISTIL_GATES, smoke_read["net"], smoke_read["run_dir"],
                                              mixed=READ_MIXED)))
    assert why is None
    assert eq.c1_controls(ctx.g) == {k: ctx.g.read[v] for k, v in C1_CUDA.items()} == {k: 0 for k in C1_CUDA}
    batches = eq.plan_batches(ctx)
    reader = eq.Reader(ctx, batches)
    c1 = next(b for b in batches if b.stage == eq.STAGE_C1)
    pg = reader.load(c1)
    on_gpu = dataclasses.replace(ctx, device="cuda")
    seen = []
    real = exploit.replay_ok

    def spy(mine, t44, device, controls, ticks_cap=None):
        seen.append((device, dict(controls)))
        return real(mine, t44, device, controls, ticks_cap=ticks_cap)

    monkeypatch.setattr(eq.exploit, "replay_ok", spy)
    assert eq.batch_control(on_gpu, c1, pg, reader)["parts"]["replay_t44"]["status"] == eq.PASS
    assert seen and all(d == "cuda" and c == eq.c1_controls(ctx.g) for d, c in seen)
    assert eq.batch_control(ctx, c1, pg, reader)["parts"]["replay_t44"]["status"] == eq.PASS     # CPU: exact
    changed = {k: v.copy() if isinstance(v, np.ndarray) else v for k, v in pg.items()}
    first = int(np.flatnonzero(np.isin(changed["outcome"][:ctx.n], (GUARD_WIN, STRIKE_WIN)))[0])
    changed["outcome"][first] = STRIKE_WIN if changed["outcome"][first] == GUARD_WIN else GUARD_WIN
    part = eq.batch_control(on_gpu, c1, changed, reader)["parts"]["replay_t44"]
    assert part["status"] == eq.FAIL and "c1_differ_tol_cuda_games 0" in part["detail"]
    loose = dataclasses.replace(ctx.g, read={**ctx.g.read, "c1_count_tol_cuda_games": 1, "c1_differ_tol_cuda_games": 1})
    part = eq.batch_control(dataclasses.replace(on_gpu, g=loose), c1, changed, reader)["parts"]["replay_t44"]
    assert part["status"] == eq.PASS and "within" in part["detail"]
    assert eq.batch_control(ctx, c1, changed, reader)["parts"]["replay_t44"]["status"] == eq.FAIL   # CPU: exact


def test_every_reference_is_this_reads_own_scripted_arm(smoke_read):
    """R63 (plan section 3): every network arm is paired with the scripted arms played in this read, on its device and
    batch shape (C1, C1m, R2S), never with T44's games: ``Reader.where`` holds only this run's reference batches."""
    ctx, why = eq.prepare(eq.parse(_read_argv(h.DISTIL_GATES, smoke_read["net"], smoke_read["run_dir"],
                                              mixed=READ_MIXED)))
    assert why is None
    batches = eq.plan_batches(ctx)
    reader = eq.Reader(ctx, batches)
    assert reader.where and {b.stage for b, _ in reader.where.values()} <= set(eq.REFERENCE_STAGES)
    for batch in batches:
        if batch.stage in eq.REFERENCE_STAGES:
            continue
        for c in batch.cells:
            ref_batch, i = reader.where[("info" if c.kind == cells.INFO else "gated", c.index)]
            assert reader.path(ref_batch).parent == smoke_read["run_dir"] / eq.GAMES_DIR
            assert ref_batch.cells[i].index == c.index
            assert reader.reference(c)["outcome"].shape == (ctx.n,)


def test_the_deterministic_context_restores_the_setting():
    """``eq.deterministic()`` (shared with scripts/ste_ls1_clips.py's replays): True inside, the previous setting
    restored after, also after an error."""
    before = torch.are_deterministic_algorithms_enabled()
    with eq.deterministic():
        assert torch.are_deterministic_algorithms_enabled()
    assert torch.are_deterministic_algorithms_enabled() == before
    with pytest.raises(RuntimeError, match="inside"), eq.deterministic():
        raise RuntimeError("inside")
    assert torch.are_deterministic_algorithms_enabled() == before


def test_the_docstring_states_the_fallback_chunk_c1_on_cuda_and_old_folders():
    """QC M6b: the docstring says chunk_cells 26 was measured on the GPU only and a CPU fallback passes --chunk 6;
    that C1 on cuda checks holds, reaches and outcome differences only (not the tick-cap late games or the games
    count); and that an unfinished read folder started before M6b is refused on resume (run.json gained device,
    cpu_fallback)."""
    doc = " ".join(eq.__doc__.split())
    assert "measured on the GPU only" in doc and "--chunk 6" in doc
    assert "not the tick-cap late games or the games count" in doc
    assert "started before M6b" in doc and "refused on resume" in doc


def test_main_runs_deterministic_and_restores_the_setting(tmp_path, monkeypatch):
    """Plan section 3: ``CUBLAS_WORKSPACE_CONFIG`` is set before torch is imported (a resumed process too) and main runs
    with ``torch.use_deterministic_algorithms(True)``, restored afterwards (tests call main in-process)."""
    seen = []

    def spy(args):
        seen.append(torch.are_deterministic_algorithms_enabled())
        return EXIT_DONE

    monkeypatch.setattr(eq, "_main", spy)
    before = torch.are_deterministic_algorithms_enabled()
    assert eq.main(["--gates", "x", "--side", "guard", "--skill-net", "y", "--run-dir", str(tmp_path), "--cap-h",
                    "1"]) == EXIT_DONE
    assert seen == [True] and torch.are_deterministic_algorithms_enabled() == before
    assert os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8"
    text = (SCRIPTS / "ste_ls1_equivalence.py").read_text()
    assert text.index('os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG"') < text.index("import torch")


def test_the_docstring_states_the_gpu_read_and_its_fallback():
    """R63's wording: no 'CPU job' refusal left; the docstring says the reference plays on the read's device and that a
    CPU fallback after a GPU start is a new run folder with the same gate file."""
    doc = eq.__doc__
    assert "a CPU job: job.json" not in doc and "is a CPU job (exact replay" not in inspect.getsource(eq.prepare)
    assert "new run folder" in doc and "same gate file" in doc and "same device" in doc


# ------------------------------------------------------------------------------------------------ GPU only (RTX 5090)
GPU = pytest.mark.skipif(not torch.cuda.is_available(), reason="GPU-only (M6b, R63): run by hand on the RTX 5090")
GPU_GAMES = 48
GPU_OPPONENT = "strike_converge"           # the record's GPU-against-CPU detail difference was a Guard cell against it
RECORD_MIXED = ["guard_mirror", "guard_parked_centre", "guard_mark_edge"]


@pytest.fixture(scope="module")
def g_1p15():
    return distil.load_distil_gates(h.DISTIL_GATES_1P15)


def _gpu_cells(g1):
    every = [c for c in cells.side_cells(g1.specs["guard"], g1.cells, g1.skills_gates) if c.kind != cells.INFO]
    fixed = [c for c in every if c.opponent == GPU_OPPONENT and c.kind == cells.FIXED][:3]
    mixed = [c for c in every if c.opponent == GPU_OPPONENT and c.choice["flies"] == RECORD_MIXED]
    assert len(fixed) == 3 and len(mixed) == 1
    return fixed, mixed


def _play_arm(g1, kind, among, ref_):
    """One batch of arm ``kind`` on ``among`` on the GPU, hold 1, T44's starts, as the read plays it."""
    sg = g1.skills_gates
    cfg = exploit.variant_cfg(sg, distil.VARIANT)
    players = eq.arms("guard", kind, g=g1, among=among, cfg=cfg, n=GPU_GAMES, device="cuda", seed=int(ref_.meta["seed"]))
    pairs = [cells.cell_of("guard", name, c.opponent) for name, c in zip(players, among)]
    pg = exploit.play_cells(cfg, sg.run["size"], ref_, pairs, GPU_GAMES, "cuda", int(ref_.meta["seed"]),
                            int(sg.run["ticks_cap"]), hold_ticks=eq.HOLD_TICKS, players=players)
    pg["pos_at"] = np.concatenate([p.paths()[0] for p in players.values()])
    return pg


@contextlib.contextmanager
def _deterministic():
    was = torch.are_deterministic_algorithms_enabled()
    torch.use_deterministic_algorithms(True)
    try:
        yield
    finally:
        torch.use_deterministic_algorithms(was)


def _same(x, y) -> bool:
    """Equal values of a batch record: arrays bit for bit (NaN where both are NaN), lists and dicts element by element."""
    if isinstance(x, np.ndarray) or isinstance(y, np.ndarray):
        x, y = np.asarray(x), np.asarray(y)
        nan = x.dtype.kind == "f" and y.dtype.kind == "f"
        return x.shape == y.shape and x.dtype == y.dtype and bool(np.array_equal(x, y, equal_nan=nan))
    if isinstance(x, dict):
        return isinstance(y, dict) and set(x) == set(y) and all(_same(x[k], y[k]) for k in x)
    if isinstance(x, (list, tuple)):
        return isinstance(y, (list, tuple)) and len(x) == len(y) and all(_same(a, b) for a, b in zip(x, y))
    return x == y


@GPU
def test_gpu_a_scripts_batch_played_twice_gives_identical_games(g_1p15):
    """Plan section 3: one batch of the scripts arm (three fixed cells and the record's mixed cell, 1.15 m, T50's
    starts) played twice on the GPU under the read's determinism gives identical games: every per-game array and the
    recorded positions equal."""
    ref_ = exploit.load_reference(ROOT / g_1p15.skills_gates.reference["file"])
    fixed, mixed = _gpu_cells(g_1p15)
    with _deterministic():
        for among in (fixed, mixed):
            a, b = (_play_arm(g_1p15, eq.SCRIPTS, among, ref_) for _ in range(2))
            assert set(a) == set(b)
            for key in a:
                assert _same(a[key], b[key]), key


@GPU
def test_gpu_the_oracle_equals_the_scripts_arm_on_the_same_device(g_1p15):
    """C2 on the GPU (plan section 3): the scripts as a network (``ScriptOracle`` through ``NetTwoLevelDispatch``)
    equal the GPU scripts arm game for game, on three fixed cells and the record's mixed cell (the one that differed in
    a detail between GPU and CPU games), with the oracle's command error within ``[data] label_check_atol``."""
    ref_ = exploit.load_reference(ROOT / g_1p15.skills_gates.reference["file"])
    fixed, mixed = _gpu_cells(g_1p15)
    with _deterministic():
        for among in (fixed, mixed):
            scr, orc = _play_arm(g_1p15, eq.SCRIPTS, among, ref_), _play_arm(g_1p15, eq.ORACLE, among, ref_)
            for i, c in enumerate(among):
                ag = exploit.agreement(exploit.slice_cell(orc, i, GPU_GAMES), exploit.slice_cell(scr, i, GPU_GAMES))
                assert ag["differ"] == 0, (c.choice["name"], ag)
            assert np.array_equal(orc["pos_at"], scr["pos_at"])


@GPU
def test_gpu_a_smoke_read_on_cuda_passes_its_plumbing(tmp_path):
    """The read end to end on the GPU (a copy of the test file with ``[smoke] device`` cuda, launched as a GPU job):
    every batch is played on cuda (layout.json), C1, C1m and C2 PASS, the smoke ends exit 0 with NOT_RUN. The copy's
    C1 tolerances are set to the games per cell, so this checks the plumbing, not C1's tolerance at 1.6 m (the
    measurement before hand-back reads C1 at 1.15 m)."""
    data = h.committed_distil()
    data["smoke"]["device"] = "cuda"
    data["read"]["c1_count_tol_cuda_games"] = data["read"]["c1_differ_tol_cuda_games"] = 4
    gates = h.write_distil_gates(tmp_path, data, name="distil_gates_cuda_smoke.toml")
    net, _ = h.read_net(tmp_path / "net", READ_SIDE, gates)
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / eq.JOB_FILE).write_text(json.dumps({"gpu_h": 1}))
    code, lines = _launch(_read_argv(gates, net, run_dir, mixed=READ_MIXED, games=4))
    assert code == EXIT_DONE and lines[-1] == eq.NOT_RUN
    layout = _json(run_dir / eq.LAYOUT_FILE)["batches"]
    assert layout and {b["device"] for b in layout} == {"cuda"}
    assert {eq.STAGE_C4, eq.STAGE_C5} <= {eq.stage_of(b["name"]) for b in layout}
    res = _json(run_dir / eq.RESULTS)
    for name in (eq.CTL_C1, eq.CTL_C1M, eq.CTL_C2):
        assert res["controls"][name]["status"] == eq.PASS, (name, res["controls"][name])
