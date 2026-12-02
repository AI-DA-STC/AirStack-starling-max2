"""STE learning track, task L0.1: the track's settings file (configs/ste_learning.toml) and its loader (ste/config.py).

L0.1 holds process settings only: which plan and phase, and the GPU-hour caps. Game settings live in
configs/ste_game.toml (L0.8 onwards). Since gate G0 (owner, 22 Nov 2026) the phase in work is L1: [budget] keeps the
caps of phase L0, closed, and [budget_l1_l2] holds the one cap of phases L1 and L2 together and the L1 task caps.
"""
import dataclasses
import hashlib
import math
import re
import subprocess
import sys
import tomllib
from fractions import Fraction
from pathlib import Path

import pytest

from svg_training.ste.config import (
    BUDGET_PHASES, SETTINGS_FILE, TASK_IDS, BudgetCfg, Provenance, SteLearningCfg, TrackCfg, load_ste_learning, phase_of)

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "ste_learning" / "PLAN.md"

# The numbers of ste_learning/PLAN.md section 4 (version 2), typed here once more: a change to the file is then seen.
L0_PHASE_CAP_GPU_H = 19.0          # the owner's approval of 20 Nov 2026
L0_TASK_CAP_GPU_H = {"L0.1": 0.0, "L0.7": 0.0, "L0.8": 0.0, "L0.9": 0.0, "L0.10": 0.0, "L0.11": 0.5, "L0.12": 13.0,
                     "L0.2": 0.4, "L0.13": 1.6, "L0.3": 1.3, "L0.4": 0.2, "L0.5": 0.3, "L0.14": 0.0, "L0.6": 0.0}
# Gate G0 (owner, 22 Nov 2026): phases L1 and L2 together at most 13 GPU-h (PLAN.md section 9). The L1 task caps are the
# lead's split of the costed draft (ste_learning/drafts/L1_L9_COSTED_PLAN_DRAFT.md section 3), in this order. PLAN.md
# has no L1 task table yet, so no test compares these with it; L2's task IDs arrive when L2 starts.
L1_L2_CAP_GPU_H = 13.0
# 23 Nov 2026 (announced to the owner): L1.10 0.9 -> 1.7 with 0.6 from L1.8 (used 0.598), 0.1 from L1.6, 0.1 from
# L1.15 (used 0.154): L1.10's runs need 1.7 at the time rule (ste_learning/drafts/L1_9_10_SPEC.md). The sum stays 9.1.
L1_TASK_CAP_GPU_H = {"L1.0": 0.5, "L1.1": 0.4, "L1.2": 0.0, "L1.3": 0.0, "L1.4": 0.0, "L1.5": 0.3, "L1.6": 0.0,
                     "L1.7": 0.1, "L1.8": 0.6, "L1.9": 1.6, "L1.10": 1.7, "L1.11": 0.1, "L1.12": 0.1, "L1.13": 0.1,
                     "L1.14": 0.3, "L1.15": 0.2}
# 24 Nov 2026 (L2.5 builder, for the lead to keep or drop): L2's first ID, L2.5, with the task row's 0.5 GPU-h
# (WORK_BREAKDOWN L2.5), so that its CPU screen can be launched through scripts/ste_job.py; the other L2 IDs arrive with
# their caps from the lead. 24 Nov 2026 (L2.6 builder, for the lead to keep or drop): L2.6 with the task row's 1.5 GPU-h
# (WORK_BREAKDOWN L2.6; spec ste_learning/drafts/L2_6_SPEC.md), so that its run can be launched through scripts/ste_job.py.
# 1 Dec 2026 (the R65 option B screen builder, for the lead to keep or drop): L2.1 (filter option B) with 0.0 GPU-h, so
# its CPU screen at the 1.15 m tag (spec ste_learning/drafts/OPTB_1P15_SPEC.md) launches through scripts/ste_job.py.
# 1 Dec 2026 (the R68 ratio test builder, for the lead to keep or drop): L2.7 (blocking game team-size ratio test) with
# 1.2 GPU-h, its GPU test's worst case 1.02 h from a measured probe (spec ste_learning/drafts/RATIO_TEST_SPEC.md).
# 2 Dec 2026 (the L2.10 builder, for the lead to keep or drop): L2.8 (R70 points 1-2, CPU) with 0.0 and L2.10 (R70 point
# 4, spec ste_learning/drafts/L2_10_SPEC.md) with the owner-approved 1.6; L2.6 lowered to 0.2 (done, 0.145 used, T71) so
# that the task caps stay within the 13.0.
# 2 Dec 2026 (the lead, announced to the owner; R71): L2.9 (R70 point 3, the ratio test with noise, spec
# ste_learning/drafts/L2_9_SPEC.md) with 3.1 (its main test ceiling 2.7 + K1 job 0.2 + pilot 0.2), from L1.11 1.2 -> 0.1
# and L1.13 2.1 -> 0.1 (both finished on the laptop, 0 GPU-h on the RTX 5090's ledger). The sum stays 12.6.
L2_TASK_CAP_GPU_H = {"L2.5": 0.5, "L2.6": 0.2, "L2.1": 0.0, "L2.7": 1.2, "L2.8": 0.0, "L2.10": 1.6, "L2.9": 3.1}
# The L3-L6 pipeline check (owner, 24 Nov 2026, R23: cap 20 GPU-h, FIXED); the task split is the builder's for the lead
# (spec ste_learning/drafts/L3_L6_PIPELINE_SPEC.md section 1), each PROPOSED; the caps add up to 11.4, the rest unallocated.
L3_L6_CAP_GPU_H = 20.0
L3_L6_TASK_CAP_GPU_H = {"L3.1": 0.3, "L3.2": 0.4, "L3.3": 0.6, "L3.4": 1.0, "L3.5": 1.5, "L4.1": 0.0, "L4.2": 0.0,
                        "L5.1": 1.8, "L5.2": 2.6, "L5.3": 1.0, "L5.4": 2.1, "L6.1": 0.0, "L6.2": 0.1}
# Route 3, learned skills (owner, R39 as read by the lead, confirmed R43, 25 Nov 2026): one phase key "LS" and one section
# [budget_ls] for every stage of the route, 200 GPU-h because the launcher needs a number. LS1.4's 5.5 is the owner's
# (R43, raised by R57 on 28 Nov 2026); LS1.0's 1.0 (measured smoke) and LS1.2's 2.0 (the smoke and the read on the GPU, R62 and R63; the
# LS1-R build's GPU smokes, 30 Nov), LS1.1's 3.0 (the timing smoke, two teams side by side) and LS1.6's 0.3 are the lead's (PROPOSED, under R39); the CPU tasks
# ask nothing. A cap the owner moves changes this dict and the 12.8 of test_the_route_3_budget in the same commit
# (LS1_TASK_PLAN.md section 6).
LS1_CAP_GPU_H = 200.0
LS1_TASK_CAP_GPU_H = {"LS1.0": 1.0, "LS1.1": 3.0, "LS1.2": 2.0, "LS1.3": 0.0, "LS1.4": 6.5, "LS1.5": 0.0, "LS1.6": 0.3}
# R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md section 15; R71: "as in no need
# for the cap limit , just train whatever"): one phase key "HG" and one section [budget_hg]; the task caps are the lead's
# (PROPOSED placeholders until the pilot, "lead's cap, no owner limit (R71)"), the phase cap their sum (a number the
# launcher needs, not a limit). A cap the lead moves changes this dict in the same commit.
HG_TASK_CAP_GPU_H = {"HG.0": 1.0, "HG.1": 16.0, "HG.2": 6.0, "HG.3": 1.0, "HG.4": 1.0, "HG.5": 3.0}
# HG-I (R73 option 1, imitation then fine-tune; spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 5, 7; build item
# B-G1): the imitation track's task IDs in the same phase and section, HG-I.0 to HG-I.7 and the two pilots HG-I.P-I and
# HG-I.P-F (GPU jobs of the spec's section 7 table, so each can be launched through scripts/ste_job.py); each cap the
# spec's estimate rounded up (PROPOSED, "lead's cap, no owner limit (R71)"); the phase cap the new sum.
HG_I_TASK_CAP_GPU_H = {"HG-I.0": 0.5, "HG-I.P-I": 5.5, "HG-I.P-F": 1.5, "HG-I.1": 24.0, "HG-I.2": 6.5, "HG-I.3": 8.0,
                       "HG-I.4": 0.5, "HG-I.5": 0.5, "HG-I.6": 1.0, "HG-I.7": 0.2}
HG_CAP_GPU_H = 76.2      # HG 28.0 + HG-I 48.2 (2 Dec: HG-I.P-I 1.5 -> 5.5, HG-I.1 5.0 -> 24.0); crosses the HG-I spec's 25 GPU-h notice line (owner told 2 Dec)
# L2.11 strike-dwell sweep (R75; spec ste_learning/drafts/L2_11_SPEC.md builder item 5, the lead's decision): one phase key
# "L211" and one section [budget_l211] after [budget_hg]; task lines PROPOSED, section cap 7.1 GPU-h (lead's cap, no
# owner limit, R71). The lines are ceilings set once; later they are only lowered (this dict follows in the same commit).
L211_TASK_CAP_GPU_H = {"L2.11.0": 0.5, "L2.11.1": 0.2, "L2.11.2": 1.8, "L2.11.3": 1.8, "L2.11.4": 1.8, "L2.11.5": 1.0}
L211_CAP_GPU_H = 7.1

GOOD = SETTINGS_FILE.read_text()


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "ste_learning.toml"
    path.write_text(text)
    return path


def changed(tmp_path: Path, old: str, new: str) -> Path:
    """A copy of the committed file with one piece of text replaced (the piece must be there exactly once)."""
    assert GOOD.count(old) == 1, old
    return write(tmp_path, GOOD.replace(old, new))


def settings_text(phase_cap: str, caps: dict[str, str]) -> str:
    """A settings file for phase L0 with the given phase cap; a task not in ``caps`` gets 0.0 GPU-hours."""
    lines = ["[track]", "plan_version = 2", 'phase = "L0"', "[budget]", "closed = false", f"phase_cap_gpu_h = {phase_cap}",
             "[budget.task_cap_gpu_h]"]
    return "\n".join(lines + [f'"{task}" = {caps.get(task, "0.0")}' for task in TASK_IDS["L0"]]) + "\n"


# ------------------------------------------------------------------------------------------------ the committed file
def test_committed_file_loads_with_the_plans_numbers():
    cfg, provenance = load_ste_learning()
    assert isinstance(cfg, SteLearningCfg) and isinstance(provenance, Provenance)
    assert cfg.track == TrackCfg(plan_version=2, phase="L1")                         # G0, 22 Nov 2026
    assert cfg.budget.section == "budget" and cfg.budget.phases == BUDGET_PHASES == ("L0",)
    assert cfg.budget.closed is True                                             # phase L0 closed (owner, G0, 22 Nov 2026)
    assert cfg.budget.phase_cap_gpu_h == L0_PHASE_CAP_GPU_H and type(cfg.budget.phase_cap_gpu_h) is float
    assert cfg.budget.task_cap_gpu_h == tuple(L0_TASK_CAP_GPU_H.items())          # same tasks, same order, same caps
    assert all(type(cap) is float for _, cap in cfg.budget.task_cap_gpu_h)
    assert cfg.budget.cap_gpu_h("L0.11") == 0.5 and cfg.budget.cap_gpu_h("L0.4") == 0.2
    with pytest.raises(KeyError, match="L0.99"):
        cfg.budget.cap_gpu_h("L0.99")
    assert load_ste_learning(SETTINGS_FILE) == (cfg, provenance)
    assert SETTINGS_FILE == ROOT / "configs" / "ste_learning.toml"


def test_l01_holds_process_settings_only():
    """No game section here (L0.8 created configs/ste_game.toml; L0.9 added [tag] there)."""
    assert set(tomllib.loads(GOOD)) == {"track", "budget", "budget_l1_l2", "budget_l3_l4_l5_l6", "budget_ls",
                                        "budget_hg", "budget_l211"}   # L2.11 (2 Dec 2026): [budget_l211] added
    assert [f.name for f in dataclasses.fields(SteLearningCfg)] == ["track", "budget", "later_budgets"]


def test_the_l1_and_l2_budget_of_gate_g0():
    """[budget_l1_l2]: one cap for phases L1 and L2 together (13 GPU-h, owner, G0, 22 Nov 2026) and the L1 task caps in
    the lead's order; the phase in work, L1, takes its caps from it. L0's caps stay loadable and launchable."""
    cfg, _ = load_ste_learning()
    later = cfg.later_budgets[0]
    assert later == BudgetCfg(section="budget_l1_l2", phases=("L1", "L2"), closed=False, phase_cap_gpu_h=L1_L2_CAP_GPU_H,
                              task_cap_gpu_h=tuple({**L1_TASK_CAP_GPU_H, **L2_TASK_CAP_GPU_H}.items()))
    assert type(later.phase_cap_gpu_h) is float and all(type(cap) is float for _, cap in later.task_cap_gpu_h)
    assert TASK_IDS["L1"] == tuple(L1_TASK_CAP_GPU_H) and TASK_IDS["L2"] == tuple(L2_TASK_CAP_GPU_H)   # L2.5 first
    assert list(tomllib.loads(GOOD)["budget_l1_l2"]["task_cap_gpu_h"]) == list(TASK_IDS["L1"] + TASK_IDS["L2"])   # order
    assert later.task_caps_total_gpu_h() == 12.6 <= later.phase_cap_gpu_h   # decimal: L1 6.0 + L2.5 0.5 + L2.6 0.2 + L2.7 1.2
    # + L2.8 0.0 + L2.10 1.6 + L2.9 3.1
    assert cfg.budget_of("L2.6") is later and cfg.cap_gpu_h("L2.6") == 0.2 and phase_of("L2.6") == "L2"
    assert cfg.budget_of("L2.10") is later and cfg.cap_gpu_h("L2.10") == 1.6 and phase_of("L2.10") == "L2"
    assert cfg.budget_of("L2.9") is later and cfg.cap_gpu_h("L2.9") == 3.1 and phase_of("L2.9") == "L2"
    assert cfg.budget_of("L2.8") is later and cfg.cap_gpu_h("L2.8") == 0.0 and phase_of("L2.8") == "L2"
    assert cfg.budget_of("L2.5") is later and cfg.cap_gpu_h("L2.5") == 0.5 and phase_of("L2.5") == "L2"
    assert cfg.budget_of("L2.1") is later and cfg.cap_gpu_h("L2.1") == 0.0 and phase_of("L2.1") == "L2"   # CPU screen
    assert cfg.budget_of("L2.7") is later and cfg.cap_gpu_h("L2.7") == 1.2 and phase_of("L2.7") == "L2"   # R68 ratio test
    assert cfg.budget_in_work() is later and cfg.budgets() == (cfg.budget, later, cfg.later_budgets[1],
                                                               cfg.later_budgets[2], cfg.later_budgets[3],
                                                               cfg.later_budgets[4])   # L2.11: [budget_l211] last
    assert cfg.budget_of("L1.9") is later and cfg.budget_of("L0.12") is cfg.budget
    assert cfg.cap_gpu_h("L1.9") == 1.6 and cfg.cap_gpu_h("L1.3") == 0.0 and cfg.cap_gpu_h("L0.12") == 13.0
    assert cfg.budget.cap_gpu_h("L0.11") == 0.5                                 # L0's caps stay readable
    assert [phase_of(task) for task in ("L0.11", "L1.1", "L1.10", "L1.13")] == ["L0", "L1", "L1", "L1"]
    with pytest.raises(KeyError, match=r"L10"):
        phase_of("L10")
    for unknown in ("L1.99", "L2.99", "L0.99"):
        with pytest.raises(KeyError, match=re.escape(unknown)):
            cfg.budget_of(unknown)
        with pytest.raises(KeyError, match=re.escape(unknown)):
            cfg.cap_gpu_h(unknown)


def test_a_file_in_the_shape_of_phase_l0_still_loads(tmp_path):
    """A settings file written for phase L0 ([budget] only, as the tests' made-up files are) loads as it did."""
    cfg, _ = load_ste_learning(write(tmp_path, settings_text("19.0", {"L0.11": "3.0"})))
    assert cfg.track.phase == "L0" and cfg.later_budgets == () and cfg.budget_in_work() is cfg.budget
    assert cfg.budget.closed is False
    assert cfg.cap_gpu_h("L0.11") == 3.0
    with pytest.raises(KeyError, match=r"L1\.9"):
        cfg.cap_gpu_h("L1.9")


def test_task_caps_fit_the_phase_cap_and_none_is_negative():
    budget = load_ste_learning()[0].budget
    caps = [cap for _, cap in budget.task_cap_gpu_h]
    assert all(cap >= 0.0 for cap in caps)
    assert budget.task_caps_total_gpu_h() <= budget.phase_cap_gpu_h              # the loader compares in decimal
    assert budget.task_caps_total_gpu_h() == math.fsum(L0_TASK_CAP_GPU_H.values()) < L0_PHASE_CAP_GPU_H
    for later in load_ste_learning()[0].later_budgets:
        assert all(cap >= 0.0 for _, cap in later.task_cap_gpu_h)
        assert later.task_caps_total_gpu_h() <= later.phase_cap_gpu_h


# ------------------------------------------------------------------------------------------------ against PLAN.md
# Each helper takes PLAN.md's text, so the checks can be tried on a made-up plan too. Every assertion says what was
# expected and where in PLAN.md it looked: the parsing is strict on purpose, and a failure must be readable.
SETTINGS = "configs/ste_learning.toml"


def plan_section(text: str, number: int) -> str:
    """Section ``number`` of PLAN.md: from its heading line "## <number>. " up to the next section's heading line."""
    start, end = text.find(f"\n## {number}. "), text.find(f"\n## {number + 1}. ")
    assert start != -1 and end > start, (
        f"PLAN.md: expected a heading line starting '## {number}. ' and, after it, one starting '## {number + 1}. ' "
        f"(section {number} holds the phase's task table and its budget sentence); found '## {number}. ': "
        f"{'yes' if start != -1 else 'no'}, '## {number + 1}. ' after it: {'yes' if end > start else 'no'}")
    return text[start:end]


def plan_task_rows(text: str) -> list[tuple[str, float]]:
    """(task ID, GPU-h cap) of every row of the task table in PLAN.md section 4, in the table's order."""
    rows = []
    for line in plan_section(text, 4).splitlines():
        if re.match(r"\| L\d+\.\d+ \|", line):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            assert len(cells) == 5, (
                f"PLAN.md section 4, task table, row {cells[0]}: expected 5 cells (ID | Plain name | What it "
                f"delivers | GPU-h cap | Gate), found {len(cells)}; the row starts {line[:80]!r}")
            assert re.fullmatch(r"\d+(\.\d+)?", cells[3]), (
                f"PLAN.md section 4, task table, row {cells[0]}: expected a plain number of GPU-hours in the 4th cell "
                f"(GPU-h cap), found {cells[3]!r}")
            rows.append((cells[0], float(cells[3])))
    return rows


def check_plan_tasks(text: str, task_cap_gpu_h: tuple[tuple[str, float], ...]) -> None:
    """The task table of PLAN.md section 4 lists the same task IDs, in the same order, with the same caps."""
    rows = plan_task_rows(text)
    plan_ids, file_ids = [task for task, _ in rows], [task for task, _ in task_cap_gpu_h]
    assert plan_ids == file_ids, (
        f"PLAN.md section 4, task table (lines starting '| L<phase>.<n> |'): expected the {len(file_ids)} task IDs of "
        f"{SETTINGS} [budget.task_cap_gpu_h] in the same order, {file_ids}; found {len(plan_ids)}: {plan_ids}")
    differ = {task: {"file": cap, "PLAN.md": plan_cap} for (task, cap), (_, plan_cap) in zip(task_cap_gpu_h, rows)
              if cap != plan_cap}
    assert not differ, (f"PLAN.md section 4, task table, 4th cell (GPU-h cap): expected the caps of {SETTINGS} "
                        f"[budget.task_cap_gpu_h]; these differ: {differ}")


def plan_header_version(text: str) -> str:
    """The version written in PLAN.md's first line, as text ("2", or "2.1" if someone writes that)."""
    header = text.splitlines()[0] if text else ""
    found = re.search(r"\bversion (\d+(?:\.\d+)*)", header)
    assert found, f"PLAN.md line 1: expected the words 'version <number>' (the plan's version), found {header[:120]!r}"
    return found.group(1)


def check_plan_version(text: str, plan_version: int) -> None:
    version = plan_header_version(text)
    assert version == str(plan_version), (
        f"PLAN.md line 1 says 'version {version}'; expected 'version {plan_version}', the whole number of "
        f"{SETTINGS} [track] plan_version = {plan_version}")


def plan_budget_sentence(text: str, phase: str) -> tuple[str, str | None]:
    """(phase cap, sum of the task caps or None) as written in the budget sentence of PLAN.md section 4:
    "**L0 budget: at most 19 GPU-h** (the task caps above sum to <number>), ..."; the sum is looked for in the same
    paragraph, after the words "sum to"."""
    found = re.search(rf"\*\*{re.escape(phase)} budget: at most (\d+(?:\.\d+)?) GPU-h\*\*((?:[^\n]|\n(?!\n))*)",
                      plan_section(text, 4))
    assert found, (f"PLAN.md section 4: expected the budget sentence '**{phase} budget: at most <number> GPU-h**' "
                   f"(the phase cap, with the two asterisks on each side); found no such sentence")
    total = re.search(r"\bsum to (\d+(?:\.\d+)?)", found.group(2))
    return found.group(1), total.group(1) if total else None


def check_plan_budget(text: str, phase: str, phase_cap_gpu_h: float, task_caps_total_gpu_h: float) -> None:
    cap, total = plan_budget_sentence(text, phase)
    assert float(cap) == phase_cap_gpu_h, (
        f"PLAN.md section 4, budget sentence, says '{phase} budget: at most {cap} GPU-h'; expected "
        f"{phase_cap_gpu_h!r}, the value of {SETTINGS} [budget] phase_cap_gpu_h")
    assert total is None or float(total) == task_caps_total_gpu_h, (
        f"PLAN.md section 4, budget sentence, says the task caps 'sum to {total}'; expected {task_caps_total_gpu_h!r}, "
        f"the sum of {SETTINGS} [budget.task_cap_gpu_h]")


def test_task_ids_and_caps_are_those_of_plan_section_4():
    """PLAN.md section 4 is phase L0's table; [budget] holds L0's caps (closed at G0, kept as history)."""
    cfg, _ = load_ste_learning()
    check_plan_tasks(PLAN.read_text(), cfg.budget.task_cap_gpu_h)
    file_order = list(tomllib.loads(GOOD)["budget"]["task_cap_gpu_h"])
    assert file_order == list(TASK_IDS["L0"]) == [task for task, _ in cfg.budget.task_cap_gpu_h], (
        f"the task IDs are written in three places that must agree in order: the lines of {SETTINGS} {file_order}, "
        f"TASK_IDS in ste/config.py {list(TASK_IDS['L0'])}, and PLAN.md section 4 (checked just above)")


def test_plan_version_is_the_one_in_the_plans_header():
    check_plan_version(PLAN.read_text(), load_ste_learning()[0].track.plan_version)


def test_phase_cap_and_task_cap_sum_are_those_of_the_plans_budget_sentence():
    cfg, _ = load_ste_learning()
    text = PLAN.read_text()
    check_plan_budget(text, "L0", cfg.budget.phase_cap_gpu_h, cfg.budget.task_caps_total_gpu_h())
    cap, total = plan_budget_sentence(text, "L0")
    assert float(cap) == L0_PHASE_CAP_GPU_H, (
        f"PLAN.md section 4, budget sentence, says 'at most {cap} GPU-h'; expected {L0_PHASE_CAP_GPU_H!r}, the owner's "
        f"cap typed as L0_PHASE_CAP_GPU_H at the top of this test file")


def test_the_l1_and_l2_cap_is_the_one_in_plan_section_9():
    """PLAN.md section 9, the budgets table: the row "**L1 + L2**" states the owner's cap ruled at G0."""
    section = plan_section(PLAN.read_text(), 9)
    found = re.search(r"^\| \*\*L1 \+ L2\*\* \| \*\*(\d+(?:\.\d+)?) GPU-h\*\*", section, re.MULTILINE)
    assert found, "PLAN.md section 9: expected a row starting '| **L1 + L2** | **<number> GPU-h**'"
    later = load_ste_learning()[0].budget_in_work()
    assert later.phases == ("L1", "L2") and float(found.group(1)) == later.phase_cap_gpu_h == L1_L2_CAP_GPU_H


def made_up_plan(task_cap_gpu_h: tuple[tuple[str, float], ...], version: str = "2", cap: str = "19",
                 total: str | None = "") -> str:
    """A small text with the parts of PLAN.md the checks read: line 1, the section 4 table and budget sentence.
    ``total``: the sum the sentence states; "" = the sum of the given caps, None = the sentence states no sum."""
    rows = [f"| {task} | a name | what it delivers | {task_cap:g} | none |" for task, task_cap in task_cap_gpu_h]
    total = f"{float(sum(Fraction(repr(task_cap)) for _, task_cap in task_cap_gpu_h)):g}" if total == "" else total
    budget = f"**L0 budget: at most {cap} GPU-h**" + (f" (the task caps above sum to {total})," if total else ",")
    return "\n".join([f"INTERNAL · the master plan, version {version} (20 Nov 2026).", "", "# PLAN", "",
                      "## 4. Phase L0 in detail", "", "| ID | Plain name | What it delivers | GPU-h cap | Gate |",
                      "|---|---|---|---|---|", *rows, "", budget, "alone on the GPU.", "", "## 5. Gate G0", ""])


def test_the_plan_checks_refuse_a_plan_that_differs_and_say_where():
    cfg, _ = load_ste_learning()
    caps, phase = cfg.budget.task_cap_gpu_h, "L0"
    cap, total = cfg.budget.phase_cap_gpu_h, cfg.budget.task_caps_total_gpu_h()
    good = made_up_plan(caps)
    check_plan_tasks(good, caps), check_plan_version(good, 2), check_plan_budget(good, phase, cap, total)
    check_plan_budget(made_up_plan(caps, total=None), phase, cap, total)        # the sum is compared only if written

    def refused(match, check, text, *args):
        with pytest.raises(AssertionError, match=match):
            check(text, *args)

    # line 1: the version
    refused(r"line 1 says 'version 2\.1'; expected 'version 2'", check_plan_version, made_up_plan(caps, "2.1"), 2)
    refused(r"line 1 says 'version 3'; expected 'version 2'", check_plan_version, made_up_plan(caps, "3"), 2)
    refused(r"line 1 says 'version 12'; expected 'version 1'", check_plan_version, made_up_plan(caps, "12"), 1)
    refused(r"line 1: expected the words 'version <number>'", check_plan_version, good.replace("version 2", "v2"), 2)
    # section 4: the budget sentence
    refused(r"at most 20 GPU-h'; expected 19\.0", check_plan_budget, made_up_plan(caps, cap="20"), phase, cap, total)
    refused(rf"'sum to 77'; expected {re.escape(repr(total))}", check_plan_budget, made_up_plan(caps, total="77"),
            phase, cap, total)
    refused(r"section 4: expected the budget sentence '\*\*L0 budget: at most <number> GPU-h\*\*'", check_plan_budget,
            good.replace("**L0 budget: at most", "L0 budget: about"), phase, cap, total)
    # section 4: the task table
    without_a_row = "\n".join(line for line in good.splitlines() if not line.startswith("| L0.13 |"))
    refused(r"section 4, task table.*expected the 14 task IDs.*found 13", check_plan_tasks, without_a_row, caps)
    swapped = good.replace("| L0.1 |", "| L0.x |").replace("| L0.7 |", "| L0.1 |").replace("| L0.x |", "| L0.7 |")
    refused(r"in the same order", check_plan_tasks, swapped, caps)
    refused(r"4th cell \(GPU-h cap\).*these differ: \{'L0\.4': \{'file': 0\.2, 'PLAN\.md': 0\.25\}\}", check_plan_tasks,
            good.replace("| 0.2 | none |", "| 0.25 | none |"), caps)
    refused(r"row L0\.4: expected 5 cells .*found 4", check_plan_tasks,
            good.replace("| L0.4 | a name | what it delivers |", "| L0.4 | a name and what it delivers |"), caps)
    refused(r"row L0\.4: expected a plain number of GPU-hours in the 4th cell \(GPU-h cap\), found 'none'",
            check_plan_tasks, good.replace("| 0.2 | none |", "| none | none |"), caps)
    refused(r"expected a heading line starting '## 4\. '.*found '## 4\. ': no", check_plan_tasks,
            good.replace("## 4. Phase", "## Phase"), caps)
    refused(r"'## 5\. ' after it: no", check_plan_budget, good.replace("## 5. Gate", "## Gate"), phase, cap, total)


# ------------------------------------------------------------------------------------------------ unknown keys raise
def test_unknown_top_level_section_raises(tmp_path):
    with pytest.raises(ValueError, match=r"unknown section.*tag"):
        load_ste_learning(write(tmp_path, GOOD + "\n[tag]\nradius_m = 1.6\n"))
    with pytest.raises(ValueError, match=r"unknown section.*stray"):
        load_ste_learning(write(tmp_path, "stray = 1\n" + GOOD))           # a bare key above the first table


def test_unknown_key_in_a_section_raises(tmp_path):
    with pytest.raises(ValueError, match=r"unknown key.*\[track\].*owner"):
        load_ste_learning(changed(tmp_path, "[budget]\n", 'owner = "x"\n\n[budget]\n'))
    with pytest.raises(ValueError, match=r"unknown key.*\[budget\].*phase_cap_gpu_hours"):
        load_ste_learning(changed(tmp_path, "phase_cap_gpu_h = 19.0",
                                  "phase_cap_gpu_h = 19.0\nphase_cap_gpu_hours = 19.0"))


def test_unknown_task_id_raises(tmp_path):
    with pytest.raises(ValueError, match=r"unknown task ID.*L0\.99"):
        load_ste_learning(write(tmp_path, GOOD + '"L0.99" = 0.0\n'))
    with pytest.raises(ValueError, match=r"unknown task ID.*L1\.1"):
        load_ste_learning(changed(tmp_path, '"L0.6" =', '"L1.1" = 0.0\n"L0.6" ='))
    # without the quotes TOML reads L0.6 as a table "L0" holding a key "6": the message says to quote task IDs
    with pytest.raises(ValueError, match=r"unknown task ID.*\['L0'\].*in quotes") as unquoted:
        load_ste_learning(changed(tmp_path, '"L0.6" =', "L0.6 ="))
    assert '"L0.1" = 0.0' in str(unquoted.value)                                 # with an example line
    with pytest.raises(ValueError, match=r"unknown task ID.*\['L0'\].*in quotes"):
        load_ste_learning(write(tmp_path, re.sub(r'"(L0\.\d+)" = ', r"\1 = ", GOOD)))   # every L0 ID unquoted
    with pytest.raises(ValueError, match=r"unknown task ID.*\[budget_l1_l2.task_cap_gpu_h\].*L0\.6"):
        load_ste_learning(changed(tmp_path, '"L1.13" =', '"L0.6" = 0.0\n"L1.13" ='))   # an L0 task under the L1 cap
    with pytest.raises(ValueError, match=r"unknown task ID.*\[budget_l1_l2.task_cap_gpu_h\].*\['L1'\].*in quotes"):
        load_ste_learning(changed(tmp_path, '"L1.13" =', "L1.16 = 0.0\n\"L1.13\" ="))
    with pytest.raises(ValueError, match=r"unknown task ID.*L0\.99") as quoted:
        load_ste_learning(write(tmp_path, GOOD + '"L0.99" = 0.0\n'))
    assert "quotes" not in str(quoted.value)                                     # no hint where it does not apply


def test_a_file_that_cannot_be_read_as_toml_raises_naming_the_file(tmp_path):
    path = write(tmp_path, GOOD.replace("[budget]\n", "[budget\n"))             # a TOML syntax error
    with pytest.raises(ValueError, match=r"not valid TOML") as syntax:
        load_ste_learning(path)
    assert str(path) in str(syntax.value)
    path.write_bytes(GOOD.encode() + "# café\n".encode("latin-1"))               # not UTF-8
    with pytest.raises(ValueError, match=r"not UTF-8") as encoding:
        load_ste_learning(path)
    assert str(path) in str(encoding.value)


def test_missing_section_key_or_task_raises(tmp_path):
    track_only = GOOD[:GOOD.index("[budget]")]
    with pytest.raises(ValueError, match=r"missing section.*budget"):
        load_ste_learning(write(tmp_path, track_only))
    with pytest.raises(ValueError, match=r"missing key.*\[track\].*phase"):
        load_ste_learning(changed(tmp_path, 'phase = "L1"', "# phase removed"))
    with pytest.raises(ValueError, match=r"missing key.*\[budget\].*phase_cap_gpu_h"):
        load_ste_learning(changed(tmp_path, "phase_cap_gpu_h = 19.0", "# cap removed"))
    with pytest.raises(ValueError, match=r"missing task ID.*L0\.13"):
        load_ste_learning(changed(tmp_path, '"L0.13" =', '# "L0.13" ='))
    with pytest.raises(ValueError, match=r"missing task ID.*\[budget_l1_l2.task_cap_gpu_h\].*L1\.13"):
        load_ste_learning(changed(tmp_path, '"L1.13" =', '# "L1.13" ='))
    without_l1 = GOOD[:GOOD.index("[budget_l1_l2]")]
    with pytest.raises(ValueError, match=r"phase in work.*L1.*no budget section"):
        load_ste_learning(write(tmp_path, without_l1))
    open_l0 = without_l1.replace('phase = "L1"', 'phase = "L0"').replace("closed = true", "closed = false")
    load_ste_learning(write(tmp_path, open_l0))                                  # phase L0 in work (open) needs none
    with pytest.raises(ValueError, match=r"missing key.*\[budget_l1_l2\].*phases"):
        load_ste_learning(changed(tmp_path, 'phases = ["L1", "L2"]', "# phases removed"))
    with pytest.raises(FileNotFoundError):
        load_ste_learning(tmp_path / "absent.toml")


def test_unknown_phase_raises(tmp_path):
    with pytest.raises(ValueError, match=r"track\.phase.*L9"):            # L3-L6 are known since the pipeline check
        load_ste_learning(changed(tmp_path, 'phase = "L1"', 'phase = "L9"'))
    with pytest.raises(ValueError, match=r"phase in work.*L0.*\[budget\].*closed"):
        load_ste_learning(changed(tmp_path, 'phase = "L1"', 'phase = "L0"'))     # a closed phase cannot be in work


@pytest.mark.parametrize("old, new, match", [
    ("closed = true", "closed = 1", r"budget\.closed.*yes/no"),
    ("closed = true", 'closed = "true"', r"budget\.closed.*yes/no"),
    ("closed = true", "# closed removed", r"missing key.*\[budget\].*closed"),
    ("closed = false           # FIXED (owner, G0, 22 Nov 2026): L1 and L2 approved", "closed = 0 # L1 and L2 approved", r"budget_l1_l2\.closed.*yes/no"),
    ("closed = false           # FIXED (owner, G0, 22 Nov 2026): L1 and L2 approved", "# closed removed", r"missing key.*\[budget_l1_l2\].*closed"),
])
def test_every_budget_section_says_whether_it_is_closed(tmp_path, old, new, match):
    with pytest.raises(ValueError, match=match):
        load_ste_learning(changed(tmp_path, old, new))


def test_a_later_budget_section_is_checked(tmp_path):
    """[budget_<phases>]: its name spells its phases, each a known phase in one budget only; same caps rules as [budget]."""
    cases = [
        ('phases = ["L1", "L2"]', 'phases = ["L1"]', r"\[budget_l1_l2\].*name.*budget_l1"),
        ('phases = ["L1", "L2"]', 'phases = ["L1", "L3"]', r"\[budget_l1_l2\].*phase.*L3"),
        ('phases = ["L1", "L2"]', 'phases = ["L0", "L1", "L2"]', r"phase L0.*two budget sections"),
        ('phases = ["L1", "L2"]', 'phases = "L1"', r"budget_l1_l2\.phases.*list"),
        ('phases = ["L1", "L2"]', 'phases = ["L1", 2]', r"budget_l1_l2\.phases.*text"),
        ('phases = ["L1", "L2"]', "phases = []", r"budget_l1_l2\.phases.*at least one"),
        ("phase_cap_gpu_h = 13.0", "phase_cap_gpu_h = 13", r"budget_l1_l2\.phase_cap_gpu_h"),
        ("phase_cap_gpu_h = 13.0", "phase_cap_gpu_h = -13.0", r"budget_l1_l2\.phase_cap_gpu_h"),
        ('"L1.9" = 1.6', '"L1.9" = 2', r"budget_l1_l2\.task_cap_gpu_h.*L1\.9"),
        ('"L1.9" = 1.6', '"L1.9" = 2.1', r"task caps add up to 13\.1 .*budget_l1_l2\.phase_cap_gpu_h = 13\.0"),
    ]
    for old, new, match in cases:
        with pytest.raises(ValueError, match=match):
            load_ste_learning(changed(tmp_path, old, new))
    exactly = load_ste_learning(changed(tmp_path, '"L1.9" = 1.6', '"L1.9" = 2.0'))[0]      # exactly 13.0 (with L2.5's 0.5, L2.6's 0.2, L2.7's 1.2, L2.8's 0.0, L2.10's 1.6): allowed
    assert exactly.budget_in_work().task_caps_total_gpu_h() == 13.0


# ------------------------------------------------------------------------------------------------ wrong types raise
@pytest.mark.parametrize("old, new, names", [
    ("plan_version = 2", 'plan_version = "2"', "track.plan_version"),
    ("plan_version = 2", "plan_version = 2.0", "track.plan_version"),
    ("plan_version = 2", "plan_version = true", "track.plan_version"),            # a TOML boolean is not a whole number
    ("plan_version = 2", "plan_version = 0", "track.plan_version"),
    ('phase = "L1"', "phase = 0", "track.phase"),
    ("phase_cap_gpu_h = 19.0", "phase_cap_gpu_h = 19", "budget.phase_cap_gpu_h"),  # caps are written as decimals
    ("phase_cap_gpu_h = 19.0", 'phase_cap_gpu_h = "19.0"', "budget.phase_cap_gpu_h"),
    ("phase_cap_gpu_h = 19.0", "phase_cap_gpu_h = true", "budget.phase_cap_gpu_h"),
    ("phase_cap_gpu_h = 19.0", "phase_cap_gpu_h = inf", "budget.phase_cap_gpu_h"),
    ("phase_cap_gpu_h = 19.0", "phase_cap_gpu_h = -19.0", "budget.phase_cap_gpu_h"),
    ('"L0.11" = 0.5', '"L0.11" = 3', r"budget.task_cap_gpu_h.*L0\.11"),
    ('"L0.11" = 0.5', '"L0.11" = "3.0"', r"budget.task_cap_gpu_h.*L0\.11"),
    ('"L0.11" = 0.5', '"L0.11" = false', r"budget.task_cap_gpu_h.*L0\.11"),
    ('"L0.11" = 0.5', '"L0.11" = [3.0]', r"budget.task_cap_gpu_h.*L0\.11"),
    ('"L0.11" = 0.5', '"L0.11" = nan', r"budget.task_cap_gpu_h.*L0\.11"),
    ('"L0.11" = 0.5', '"L0.11" = inf', r"budget.task_cap_gpu_h.*L0\.11"),
    ('"L0.11" = 0.5', '"L0.11" = -0.5', r"budget.task_cap_gpu_h.*L0\.11"),
])
def test_wrong_type_or_impossible_value_raises(tmp_path, old, new, names):
    with pytest.raises(ValueError, match=names):
        load_ste_learning(changed(tmp_path, old, new))


def test_a_section_that_is_not_a_table_raises(tmp_path):
    with pytest.raises(ValueError, match=r"\[track\].*table"):
        load_ste_learning(write(tmp_path, "track = 2\n" + GOOD[GOOD.index("[budget]"):]))
    head = GOOD[:GOOD.index("[budget.task_cap_gpu_h]")]
    with pytest.raises(ValueError, match=r"\[budget.task_cap_gpu_h\].*table"):
        load_ste_learning(write(tmp_path, head.replace("phase_cap_gpu_h = 19.0",
                                                       "phase_cap_gpu_h = 19.0\ntask_cap_gpu_h = 1.5")))


def test_task_caps_above_the_phase_cap_raise(tmp_path):
    with pytest.raises(ValueError, match=r"task caps.*phase cap"):
        load_ste_learning(changed(tmp_path, '"L0.11" = 0.5', '"L0.11" = 2.3'))    # one tenth of a GPU-hour over
    load_ste_learning(changed(tmp_path, '"L0.11" = 0.5', '"L0.11" = 2.2'))        # exactly the phase cap is allowed


def test_task_caps_are_added_and_compared_exactly_in_decimal(tmp_path):
    """0.1 + 0.2 is 0.3 in a settings file, though not in binary floating point (0.30000000000000004)."""
    def load(phase_cap, caps):
        return load_ste_learning(write(tmp_path, settings_text(phase_cap, caps)))[0].budget

    budget = load("0.3", {"L0.11": "0.1", "L0.12": "0.2"})                       # equal to the phase cap: allowed
    assert budget.phase_cap_gpu_h == 0.3 and budget.task_caps_total_gpu_h() == 0.3
    assert load("0.3", {"L0.11": "0.1", "L0.12": "0.1", "L0.13": "0.1"}).task_caps_total_gpu_h() == 0.3
    assert load("3.3", {"L0.11": "1.1", "L0.12": "2.2"}).task_caps_total_gpu_h() == 3.3
    with pytest.raises(ValueError, match=r"task caps add up to 0\.31 GPU-hours.*phase cap.*0\.3\b"):
        load("0.3", {"L0.11": "0.11", "L0.12": "0.2"})
    # the other direction: in decimal 0.1 + 0.7 = 0.8 is more than this cap; the binary sum equals the cap exactly
    assert math.fsum([0.1, 0.7]) == 0.7999999999999999
    with pytest.raises(ValueError, match=r"task caps add up to 0\.8 GPU-hours"):
        load("0.7999999999999999", {"L0.11": "0.1", "L0.12": "0.7"})
    assert load("1e-07", {"L0.11": "3e-08", "L0.12": "7e-08"}).task_caps_total_gpu_h() == 1e-07   # small values too


# ------------------------------------------------------------------------------------------------ status labels
LABELS = ("FIXED", "MEASURED", "PROPOSED", "OPEN")       # ../STANDARDS.md (the table under the title)


def split_comment(line: str) -> tuple[str, str]:
    """(code, comment) of one TOML line: the comment starts at the first # outside a "basic string"."""
    in_string = False
    for i, char in enumerate(line):
        if char == '"' and (i == 0 or line[i - 1] != "\\"):
            in_string = not in_string
        elif char == "#" and not in_string:
            return line[:i].strip(), line[i + 1:].strip()
    return line.strip(), ""


def value_lines(text: str) -> list[tuple[int, str, str]]:
    """(line number, code, comment) of every line that sets a value: not blank, not a comment, not a [table] header."""
    out = []
    for number, line in enumerate(text.splitlines(), start=1):
        code, comment = split_comment(line)
        if code and not code.startswith("["):
            assert re.match(r'("[^"]+"|[A-Za-z0-9_-]+)\s*=\s*\S', code), f"line {number} is not 'key = value': {line!r}"
            out.append((number, code, comment))
    return out


def unlabelled(text: str) -> list[int]:
    """Line numbers of value lines whose comment does not start with a status label followed by its source."""
    labelled = re.compile(rf"({'|'.join(LABELS)})\b\s*[(:]\s*\S")
    return [number for number, _, comment in value_lines(text) if not labelled.match(comment)]


def leaves(table: dict) -> int:
    return sum(leaves(v) if isinstance(v, dict) else 1 for v in table.values())


def test_every_value_line_carries_a_status_label_and_source():
    lines = value_lines(GOOD)
    assert len(lines) == leaves(tomllib.loads(GOOD)) == (4 + len(L0_TASK_CAP_GPU_H) + 3 + len(L1_TASK_CAP_GPU_H)
                                                        + len(L2_TASK_CAP_GPU_H) + 3 + len(L3_L6_TASK_CAP_GPU_H)
                                                        + 3 + len(LS1_TASK_CAP_GPU_H) + 3 + len(HG_TASK_CAP_GPU_H)
                                                        + len(HG_I_TASK_CAP_GPU_H) + 3 + len(L211_TASK_CAP_GPU_H))
    assert unlabelled(GOOD) == []                                                   # L2.11: + [budget_l211]'s 3 + 6


def test_the_label_check_fails_a_line_without_a_label():
    sample = "\n".join([
        "# a comment line and a header are not value lines",
        "[budget]",
        "a = 1.0   # FIXED (owner, 20 Nov 2026): labelled",
        "b = 1.0",                                             # line 4: no comment
        "c = 1.0   # the cap of the phase",                    # line 5: a comment without a label
        'd = "FIXED (owner)"',                                 # line 6: the label is in the value, not in a comment
        'e = "#"   # PROPOSED: a hash inside the value does not start the comment',
        "f = 1.0   # see PROPOSED (lead) below",               # line 8: the label does not lead the comment
        "g = 1.0   # OPEN",                                    # line 9: a label without a source
        "h = 1.0   # FIXEDISH (owner)",                        # line 10: not one of the four labels
        "i = 1.0   # MEASURED: records/x.md",
        "j = 1.0   # OPEN (owner + NUS): no value yet",
    ])
    assert unlabelled(sample) == [4, 5, 6, 8, 9, 10]
    for number, code, _ in value_lines(GOOD):                  # the committed file with one line's comment taken away
        lines = GOOD.splitlines()
        lines[number - 1] = code
        assert unlabelled("\n".join(lines)) == [number]


# ------------------------------------------------------------------------------------------------ frozen
def test_dataclasses_are_frozen():
    cfg, provenance = load_ste_learning()
    for obj, name, value in ((cfg, "track", cfg.track), (cfg, "later_budgets", ()), (cfg.track, "phase", "L0"),
                             (cfg.track, "plan_version", 3), (cfg.budget, "phases", ("L1",)),
                             (cfg.budget, "phase_cap_gpu_h", 100.0), (cfg.budget, "task_cap_gpu_h", ()),
                             (provenance, "settings_sha256", "0")):
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(obj, name, value)
    with pytest.raises(TypeError):                              # the caps are a tuple of pairs: no item can be set
        cfg.budget.task_cap_gpu_h[0] = ("L0.1", 100.0)
    with pytest.raises(TypeError):
        cfg.budget.task_cap_gpu_h[0][1] = 100.0
    assert hash(cfg) == hash(load_ste_learning()[0])            # nothing mutable inside
    for cls in (TrackCfg, BudgetCfg, SteLearningCfg, Provenance):
        assert cls.__dataclass_params__.frozen
        assert all(f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING
                   for f in dataclasses.fields(cls)), cls      # no number lives in the code: the file is the one source


# ------------------------------------------------------------------------------------------------ content hash
def test_hash_is_the_files_sha256_stable_and_changes_with_the_content(tmp_path):
    cfg, provenance = load_ste_learning()
    assert provenance.settings_sha256 == hashlib.sha256(SETTINGS_FILE.read_bytes()).hexdigest()
    assert provenance.settings_file == str(SETTINGS_FILE)
    assert load_ste_learning()[1] == provenance                                 # stable from load to load
    copy_cfg, copy_provenance = load_ste_learning(write(tmp_path, GOOD))
    assert copy_provenance.settings_sha256 == provenance.settings_sha256        # same bytes elsewhere, same hash
    assert copy_provenance.settings_file == str(tmp_path / "ste_learning.toml")
    note_cfg, note_provenance = load_ste_learning(write(tmp_path, GOOD + "# a note\n"))
    assert note_provenance.settings_sha256 != provenance.settings_sha256        # any change of the bytes changes it
    assert note_cfg == cfg == copy_cfg                                          # though the values are the same
    value_cfg, value_provenance = load_ste_learning(changed(tmp_path, '"L0.4" = 0.2', '"L0.4" = 0.1'))
    assert value_provenance.settings_sha256 != provenance.settings_sha256 and value_cfg != cfg


# ------------------------------------------------------------------------------------------------ the package
def test_package_imports_on_the_cpu_without_torch_or_isaac():
    code = ("import sys; before = set(sys.modules); import svg_training.ste, svg_training.ste.config as c; "
            "c.load_ste_learning(); new = {m.split('.')[0] for m in set(sys.modules) - before}; "
            "print(sorted(new & {'torch', 'numpy', 'isaaclab', 'isaacsim', 'omni', 'pxr'}))")
    run = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True,   # -B: no __pycache__
                         env={"PYTHONPATH": str(ROOT / "source"), "CUDA_VISIBLE_DEVICES": ""})
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() == "[]"


def test_the_l3_to_l6_pipeline_check_budget():
    """[budget_l3_l4_l5_l6]: one cap of 20 GPU-h for the L3-L6 pipeline check (owner, R23, 24 Nov 2026), the task caps in
    the spec's order (ste_learning/drafts/L3_L6_PIPELINE_SPEC.md section 1), adding up to at most the cap; L1 stays the
    phase in work, and an L3-L6 task takes its cap from this section."""
    cfg, _ = load_ste_learning()
    pipe = cfg.later_budgets[1]
    assert pipe == BudgetCfg(section="budget_l3_l4_l5_l6", phases=("L3", "L4", "L5", "L6"), closed=False,
                             phase_cap_gpu_h=L3_L6_CAP_GPU_H, task_cap_gpu_h=tuple(L3_L6_TASK_CAP_GPU_H.items()))
    assert tuple(L3_L6_TASK_CAP_GPU_H) == TASK_IDS["L3"] + TASK_IDS["L4"] + TASK_IDS["L5"] + TASK_IDS["L6"]
    assert pipe.task_caps_total_gpu_h() == 11.4 <= pipe.phase_cap_gpu_h
    assert cfg.budget_of("L5.2") is pipe and cfg.cap_gpu_h("L5.2") == 2.6 and phase_of("L5.2") == "L5"
    assert cfg.budget_of("L3.1") is pipe and phase_of("L6.2") == "L6"
    assert cfg.track.phase == "L1" and cfg.budget_in_work().section == "budget_l1_l2"


def test_the_route_3_budget():
    """[budget_ls]: route 3 (learned skills), one phase key "LS" for all its stages, 200 GPU-h (owner, R39 as read by the
    lead, confirmed R43, 25 Nov 2026), the task caps in TASK_IDS order; appended after [budget_l3_l4_l5_l6], so the two
    earlier later sections keep their indices. L1 stays the phase in work; an LS1 task takes its cap from this section."""
    cfg, _ = load_ste_learning()
    route = cfg.later_budgets[2]
    assert route == BudgetCfg(section="budget_ls", phases=("LS",), closed=False, phase_cap_gpu_h=LS1_CAP_GPU_H,
                              task_cap_gpu_h=tuple(LS1_TASK_CAP_GPU_H.items()))
    assert type(route.phase_cap_gpu_h) is float and all(type(cap) is float for _, cap in route.task_cap_gpu_h)
    assert TASK_IDS["LS"] == tuple(LS1_TASK_CAP_GPU_H)
    assert list(tomllib.loads(GOOD)["budget_ls"]["task_cap_gpu_h"]) == list(TASK_IDS["LS"])      # the file's order
    assert route.task_caps_total_gpu_h() == 12.8 <= route.phase_cap_gpu_h      # moves with LS1_TASK_CAP_GPU_H (section 6)
    assert cfg.budget_of("LS1.4") is route and cfg.cap_gpu_h("LS1.4") == 6.5 and phase_of("LS1.4") == "LS"
    assert cfg.budget_of("LS1.0") is route and phase_of("LS1.6") == "LS"
    assert cfg.later_budgets[0].section == "budget_l1_l2" and cfg.later_budgets[1].section == "budget_l3_l4_l5_l6"
    assert cfg.track.phase == "L1" and cfg.budget_in_work().section == "budget_l1_l2"
    for unknown in ("LS1.7", "LS1", "LS2.0"):
        with pytest.raises(KeyError, match=re.escape(unknown)):
            cfg.budget_of(unknown)


def test_the_hg_budget():
    """[budget_hg] (spec TRAIN_HG_SPEC.md section 15, the lead's call under R71): phase key "HG" with tasks HG.0 pilot,
    HG.1 run 0, HG.2 main and control runs, HG.3 noise brackets and held-script line, HG.4 tier 2 cross-check, HG.5 3-D
    clips; open; the phase cap is the sum of the task caps (the loader's sum check holds exactly); appended last, so the
    earlier later sections keep their indices. L1 stays the phase in work; an HG task takes its cap from this section,
    and every cap line says it is the lead's cap with no owner limit (R71)."""
    cfg, _ = load_ste_learning()
    hg = cfg.later_budgets[3]
    caps = {**HG_TASK_CAP_GPU_H, **HG_I_TASK_CAP_GPU_H}
    assert hg == BudgetCfg(section="budget_hg", phases=("HG",), closed=False, phase_cap_gpu_h=HG_CAP_GPU_H,
                           task_cap_gpu_h=tuple(caps.items()))
    assert TASK_IDS["HG"][:6] == tuple(HG_TASK_CAP_GPU_H) == ("HG.0", "HG.1", "HG.2", "HG.3", "HG.4", "HG.5")
    assert TASK_IDS["HG"][6:] == tuple(HG_I_TASK_CAP_GPU_H)                                     # HG-I (B-G1)
    assert [t for t in TASK_IDS["HG"] if t.startswith("HG-I.") and t[5:].isdigit()] == [f"HG-I.{i}" for i in range(8)]
    assert list(tomllib.loads(GOOD)["budget_hg"]["task_cap_gpu_h"]) == list(TASK_IDS["HG"])      # the file's order
    assert hg.task_caps_total_gpu_h() == hg.phase_cap_gpu_h == 76.2
    assert cfg.budget_of("HG.2") is hg and cfg.cap_gpu_h("HG.2") == 6.0 and phase_of("HG.1") == "HG"
    assert cfg.budget_of("HG-I.1") is hg and cfg.cap_gpu_h("HG-I.P-I") == 5.5 and phase_of("HG-I.7") == "HG"
    assert [b.section for b in cfg.later_budgets[:3]] == ["budget_l1_l2", "budget_l3_l4_l5_l6", "budget_ls"]
    assert cfg.track.phase == "L1" and cfg.budget_in_work().section == "budget_l1_l2"
    lines = GOOD.split("[budget_hg]", 1)[1].split("[budget_l211]", 1)[0].splitlines()   # L2.11: [budget_hg] alone
    caps = [x for x in lines if x.startswith(('"HG.', '"HG-I.', "phase_cap_gpu_h"))]
    assert len(caps) == 17 and all("lead's cap, no owner limit (R71)" in x for x in caps), caps
    for unknown in ("HG.6", "HG", "HG1.0", "HG-I.8", "HG-I"):
        with pytest.raises(KeyError, match=re.escape(unknown)):
            cfg.budget_of(unknown)


def test_the_l211_budget():
    """[budget_l211] (spec ste_learning/drafts/L2_11_SPEC.md builder item 5, the lead's decision under R71): phase key
    "L211" with L2.11.0 N1-REPRO, L2.11.1 pilot, L2.11.2-4 the N = 40, 20, 10 runs and L2.11.5 the 3-D clips; open; the
    section cap 7.1 = the task lines' sum; appended after [budget_hg], so the earlier later sections keep their indices;
    L1 stays the phase in work. Task IDs are whole IDs: "L2.11.2" is in phase L211, not L2 (phase_of never takes a prefix)."""
    cfg, _ = load_ste_learning()
    dwell = cfg.later_budgets[4]
    assert dwell == BudgetCfg(section="budget_l211", phases=("L211",), closed=False, phase_cap_gpu_h=L211_CAP_GPU_H,
                              task_cap_gpu_h=tuple(L211_TASK_CAP_GPU_H.items()))
    assert TASK_IDS["L211"] == tuple(L211_TASK_CAP_GPU_H) == tuple(f"L2.11.{i}" for i in range(6))
    assert list(tomllib.loads(GOOD)["budget_l211"]["task_cap_gpu_h"]) == list(TASK_IDS["L211"])  # the file's order
    assert dwell.task_caps_total_gpu_h() == dwell.phase_cap_gpu_h == 7.1                         # added in decimal
    assert phase_of("L2.11.2") == "L211" and cfg.budget_of("L2.11.2") is dwell and cfg.cap_gpu_h("L2.11.2") == 1.8
    assert cfg.cap_gpu_h("L2.11.0") == 0.5 and cfg.cap_gpu_h("L2.11.1") == 0.2 and cfg.cap_gpu_h("L2.11.5") == 1.0
    assert [b.section for b in cfg.later_budgets[:4]] == ["budget_l1_l2", "budget_l3_l4_l5_l6", "budget_ls", "budget_hg"]
    assert cfg.track.phase == "L1" and cfg.budget_in_work().section == "budget_l1_l2"
    assert list(tomllib.loads(GOOD))[-1] == "budget_l211"                                         # after [budget_hg]
    lines = GOOD.split("[budget_l211]", 1)[1].splitlines()
    caps = [x for x in lines if x.startswith(('"L2.11.', "phase_cap_gpu_h"))]
    assert len(caps) == 7 and all("lead's cap, no owner limit (R71)" in x for x in caps), caps
    for unknown in ("L2.11", "L2.11.6", "L211", "L2.11.0.1"):
        with pytest.raises(KeyError, match=re.escape(unknown)):
            cfg.budget_of(unknown)


def test_plan_names_the_route_3_cap():
    """PLAN.md section 9, the budgets table: the row "**Route 3 …**" states the route's 200 GPU-h (owner, R43)."""
    section = plan_section(PLAN.read_text(), 9)
    found = re.search(r"^\| \*\*Route 3[^|]*\*\* \| \*\*(\d+(?:\.\d+)?) GPU-h\*\*", section, re.MULTILINE)
    assert found, "PLAN.md section 9: expected a row starting '| **Route 3 <name>** | **<number> GPU-h**'"
    route = load_ste_learning()[0].later_budgets[2]
    assert route.phases == ("LS",) and float(found.group(1)) == route.phase_cap_gpu_h == LS1_CAP_GPU_H
