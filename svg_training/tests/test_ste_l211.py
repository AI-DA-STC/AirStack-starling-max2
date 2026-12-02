"""STE task L2.11 strike-dwell sweep (INFO; owner ruling R75): the budget section, the game and gate files written before
any run (spec ste_learning/drafts/L2_11_SPEC.md, frozen 2 Dec 2026, its freeze notes first).

Checked here (CPU only): [budget_l211] takes the L2.11 launches and books their GPU-hours to itself (builder item 5);
the dwell game files equal their parents but for ``win_steps_in_zone``; the gate files load, pin their game files, pass
the R70 scan, keep L2.9's batches and cell lists per size, run the groups in the spec's order with every group protected,
refuse the run until the pilot fills the projection, draw L2.9's starts per size; and one dwell file runs end to end on the
CPU at test sizes with every control passing (builder item 2). Observed in the training simulator."""
from __future__ import annotations

import time

import pytest

from svg_training.ste import budget, pauses, shared
from svg_training.ste.config import load_ste_learning, phase_of


# ================================================================================================ the budget (item 5)
@pytest.fixture()
def empty_ledger(tmp_path, monkeypatch):
    monkeypatch.setenv(shared.SHARED_ENV, str(tmp_path / "shared"))
    monkeypatch.setenv(shared.LEGACY_LOGS_ENV, "")
    monkeypatch.setattr(pauses, "boot_time_s", lambda: 0.0)


def test_an_l211_launch_is_accepted_and_its_hours_are_booked_to_budget_l211(empty_ledger):
    """``scripts/ste_job.py launch --task L2.11.0`` checks ``budget.check_launch`` (``ste/jobs.py``): accepted within the
    task line, refused above it; a CUDA interval logged for L2.11.0 counts toward [budget_l211], not [budget_l1_l2]."""
    cfg, _ = load_ste_learning()
    dwell = cfg.budget_of("L2.11.0")
    assert dwell.section == "budget_l211" and phase_of("L2.11.0") == "L211"
    usage = budget.check_launch("L2.11.0", 0.5)
    assert usage == budget.Usage(task_cap_gpu_h=0.5, task_used_gpu_h=0.0, phase_cap_gpu_h=7.1, phase_used_gpu_h=0.0)
    with pytest.raises(budget.BudgetError, match=r"task L2\.11\.0.*budget_l211\.task_cap_gpu_h.*asked 0\.6"):
        budget.check_launch("L2.11.0", 0.6)
    now = time.time()
    budget.log_interval("L2.11.0", "l211_repro", budget.CUDA, now - 0.25 * 3600.0, now)
    assert budget.task_gpu_h("L2.11.0") == pytest.approx(0.25, abs=1e-3)
    assert budget.budget_gpu_h(dwell) == pytest.approx(0.25, abs=1e-3)
    assert budget.budget_gpu_h(cfg.budget_of("L2.9")) == 0.0                    # not the L1 + L2 section's hours
    with pytest.raises(budget.BudgetError, match=r"task L2\.11\.0.*used 0\.25"):
        budget.check_launch("L2.11.0", 0.5)                                    # 0.25 used + 0.5 > the 0.5 line
    for task, line in (("L2.11.1", 0.2), ("L2.11.2", 1.8), ("L2.11.3", 1.8), ("L2.11.4", 1.8), ("L2.11.5", 1.0)):
        assert budget.check_launch(task, line).task_cap_gpu_h == line
