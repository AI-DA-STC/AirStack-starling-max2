"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md sections 4 and 18, FROZEN for
the build), build item B4, test T4: the held-out list ``[pool] held_out`` (decision 3A: strike_late_low and
strike_late_high never trained against, scored only).

- ``ste/pool.pool_members(players, team, held_out)``: the pool without the held-out scripts; an empty or absent list is
  today's pool;
- the pool built from it never draws a held-out script, and its draws equal ``pool_draw`` over the remaining K;
- the gate file's ``[pool] held_out`` loads (optional; absent: the loaded table is today's), names scripts of
  ``[players]`` once each, and cannot empty a team's pool;
- the route 1 driver trains against the pool without them (``build_learner``) and still scores them: the INFO batch
  (``info_cells``) holds every script of ``[players]``, the held-out ones included; the pool block names them.
CPU only, no training update."""
from pathlib import Path

import pytest
import torch

from svg_training.ste import exploit, pool

from _ste_tools import SCRIPTS
import sys

sys.path.insert(0, str(SCRIPTS))
import ste_exploit_l012 as driver  # noqa: E402

TEMPLATE = exploit.ROOT / "configs" / "ste_l3" / "velocity_gates.toml"
STRIKES_LINE = ('strikes = ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice", '
                '"strike_converge"]\n')
LATE = ["strike_late_low", "strike_late_high"]
POOL_SEED_LINE = "seed = 140001\n"


def gate_file(folder: Path, held_out: str | None = None, late_players: bool = True) -> Path:
    """L5.1's gate file on the CPU; the two late scripts added to [players] strikes (as the HG gate files carry them:
    B4 keeps them in the scoring batch); ``held_out`` written into [pool] as given (None: no key)."""
    folder.mkdir(parents=True, exist_ok=True)
    text = TEMPLATE.read_text().replace('device = "cuda"', 'device = "cpu"', 1)
    assert STRIKES_LINE in text and POOL_SEED_LINE in text
    if late_players:
        text = text.replace(STRIKES_LINE, STRIKES_LINE[:-2] + ', "strike_late_low", "strike_late_high"]\n', 1)
    if held_out is not None:
        text = text.replace(POOL_SEED_LINE, POOL_SEED_LINE + f"held_out = {held_out}\n", 1)
    p = folder / "gates.toml"
    p.write_text(text)
    return p


def late() -> str:
    return '["strike_late_low", "strike_late_high"]'


# ================================================================================================ ste/pool.py
def test_t4_pool_members_drop_the_held_out_scripts_and_an_empty_list_is_todays():
    players = {"guards": ["guard_field_z"], "strikes": ["strike_straight", "strike_late_low", "random",
                                                         "strike_sacrifice", "strike_late_high"]}
    assert pool.pool_members(players, "strike", LATE) == ["strike_straight", "strike_sacrifice"]
    assert pool.pool_members(players, "strike", []) == pool.pool_members(players, "strike") == \
        ["strike_straight", "strike_late_low", "strike_sacrifice", "strike_late_high"]
    assert pool.pool_members(players, "guard", LATE) == ["guard_field_z"]        # the other team is untouched


def test_t4_no_draw_ever_picks_a_held_out_script_and_the_draws_are_pool_draw_over_the_rest(tmp_path):
    gates = exploit.load_gates(gate_file(tmp_path, late()))
    cfg = exploit.variant_cfg(gates, "base")
    names = pool.pool_members(gates.players, "strike", exploit.pool_held_out(gates))
    assert names == ["strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice",
                     "strike_converge"]
    n, seed = 64, int(gates.pool["seed"])
    p = pool.OpponentPool("strike", names, cfg, n, "cpu", seed)
    slot = torch.arange(n)
    seen = set()
    for _ in range(50):                                     # 50 games per slot, every slot restarted each time
        assert torch.equal(p.draw, pool.pool_draw(seed, slot, p.k, len(names)))
        seen |= {names[i] for i in p.draw.tolist()}
        p.redraw(torch.ones(n, dtype=torch.bool))
    assert seen == set(names) and not seen & set(LATE)
    assert all(s not in p.name for s in LATE)


# ================================================================================================ the gate file
def test_t4_the_key_loads_and_absent_or_empty_is_todays_pool(tmp_path):
    gates = exploit.load_gates(gate_file(tmp_path / "a", late()))
    assert exploit.pool_held_out(gates) == LATE
    today = exploit.load_gates(TEMPLATE)
    assert today.pool == {"enabled": True, "seed": 140001} and exploit.pool_held_out(today) == []
    empty = exploit.load_gates(gate_file(tmp_path / "b", "[]"))
    assert exploit.pool_held_out(empty) == []
    assert pool.pool_members(empty.players, "strike", exploit.pool_held_out(empty)) == \
        pool.pool_members(empty.players, "strike")


@pytest.mark.parametrize("value, why", [('["strike_nowhere"]', "strike_nowhere"),
                                        ('["strike_late_low", "strike_late_low"]', "once"),
                                        ('"strike_late_low"', "list"),
                                        ('["strike_straight", "strike_flank", "strike_high", "strike_low", '
                                         '"strike_sacrifice", "strike_converge", "strike_late_low", '
                                         '"strike_late_high"]', "empty")])
def test_t4_bad_held_out_lists_are_refused(tmp_path, value, why):
    with pytest.raises(ValueError, match=why):
        exploit.load_gates(gate_file(tmp_path, value))


# ================================================================================================ the driver
def test_t4_the_driver_trains_without_them_and_still_scores_them(tmp_path):
    gates = exploit.load_gates(gate_file(tmp_path, late()))
    learner = driver.build_learner(gates, "base", "guard", 4, 170231, 1)
    opp = next(iter(learner.env.opponents.values()))
    assert isinstance(opp, pool.OpponentPool)
    assert opp.names == pool.pool_members(gates.players, "strike", LATE) and not set(opp.names) & set(LATE)
    info = [c[1] for c in driver.info_cells(gates, "guard")]
    assert info == list(gates.players["strikes"]) and set(LATE) <= set(info)       # scored in the INFO batch
    assert driver.trained_against(learner).startswith("OpponentPool(") and "late" not in driver.trained_against(learner)


def test_t4_without_the_key_the_driver_pool_is_todays(tmp_path):
    gates = exploit.load_gates(gate_file(tmp_path, None))
    opp = next(iter(driver.build_learner(gates, "base", "guard", 4, 170231, 1).env.opponents.values()))
    assert opp.names == pool.pool_members(gates.players, "strike") and set(LATE) <= set(opp.names)
