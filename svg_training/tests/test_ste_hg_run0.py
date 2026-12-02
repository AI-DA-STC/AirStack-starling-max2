"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md, FROZEN for the build), build
item B3: the Guard-side run 0 with named arms (2v1: R0a v strike_high; 4v3: R0b v strike_straight, R0c v
strike_sacrifice), each with its seed and follow-up seed; the mark = the reference's best Guard script against the arm's
script - [run0] margin; explicit reads ([run0] reads, half_read); the half-budget "learned" stop; the reads on run 0's
own starts ([run0] read_seed), the controls on L2.9's; the seed's driver status (learner_control.json) and the arm verdict
(run0_arm.json) in separate files; the seed guard over every seed of the file. CPU only.

T3 (spec section 18): a CPU micro run 0 on 2v1 writes learner_control.json; two arms in one gate file each launch by
name with their own seed; a failed first seed gives arm INCONCLUSIVE and names the follow-up seed, while a seed stopped
at the cap stays the driver's INCONCLUSIVE and is not a seed FAIL; the reads happen exactly at [run0] reads and on
read_seed's starts; the half read stops a seed with 0 holds; a gate file whose arm seed, follow-up seed or read_seed
equals 110000 (or another seed of the file) is refused. The Strike run 0 (every gate file before HG) is unchanged:
tests/test_ste_l3_run0.py, tests/test_ste_l3_run0_ceiling.py and tests/test_ste_l012_driver.py stay green.
"""
import json
import sys

import pytest

from svg_training.ste import exploit

from _ste_hg_tools import GATES, MICRO_EVAL, micro_text, pilot_json, scratch_shared, set_line, unfilled_text, write
from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_exploit_l012 as driver  # noqa: E402

SMOKE = exploit.ROOT / "configs" / "ste_l012" / "smoke_gates.toml"
SECOND_ARM = ('\n[run0.arms.R0x]\nscript = "strike_low"\nseed = 170391\nfollow_up_seed = 170392\n'
              'mark_script = "guard_mirror_z"\n')


# ================================================================================================ the rules (no game)
def test_t3_a_read_passes_at_the_mark_when_learned():
    rd = exploit.guard_read((880, 1000), (926, 1000), (0, 1000), 0.05)
    assert rd["pass"] and rd["at_mark"] and rd["learned"] and round(rd["threshold"], 3) == 0.876
    rd = exploit.guard_read((875, 1000), (926, 1000), (0, 1000), 0.05)
    assert not rd["pass"] and not rd["at_mark"] and rd["learned"]
    rd = exploit.guard_read((7, 1000), (926, 1000), (0, 1000), 0.05)            # 0 of 1,000: upper bound 0.38 %
    assert not rd["learned"]
    assert exploit.guard_read((8, 1000), (926, 1000), (0, 1000), 0.05)["learned"]   # spec section 8: 8 holds
    assert not exploit.guard_read((0, 0), (926, 1000), (0, 1000), 0.05)["pass"]


@pytest.mark.parametrize("mark, at, below", [(926, 876, 875), (394, 344, 343), (510, 460, 459)])
def test_t3_the_mark_boundary_is_exact_in_games(mark, at, below):
    """Spec sections 8, 20: R0a PASS at >= 876, R0b at >= 344, R0c at >= 460 of 1,000 (0.394 - 0.05 in floats is
    0.34400000000000003, so a float compare would fail 344)."""
    rd = exploit.guard_read((at, 1000), (mark, 1000), (0, 1000), 0.05)
    assert rd["at_mark"] and rd["pass"] and rd["min_holds"] == at
    rd = exploit.guard_read((below, 1000), (mark, 1000), (0, 1000), 0.05)
    assert not rd["at_mark"] and not rd["pass"] and rd["min_holds"] == at


def test_t3_the_seed_status_and_the_seed_result():
    passed = [{"update": 1, "pass": False}, {"update": 2, "pass": True}]
    assert exploit.guard_run0_status(passed, budget_reached=False, half_stop=False) == "PASS"
    assert exploit.guard_run0_status(passed[:1], budget_reached=False, half_stop=True) == "FAIL"
    assert exploit.guard_run0_status(passed[:1], budget_reached=True, half_stop=False) == "FAIL"
    assert exploit.guard_run0_status([], budget_reached=False, half_stop=False) == "INCONCLUSIVE"    # the cap
    assert exploit.seed_result("PASS") == "PASS" and exploit.seed_result("FAIL") == "FAIL"
    assert exploit.seed_result("INCONCLUSIVE") is None          # stopped at the cap: no seed result (spec section 8)


def _lc(status: str, seed: int, role: str = exploit.SEED_FIRST, arm: str = "R0a") -> dict:
    return {"status": status, "train_seed": seed, "seed_role": role, "arm": arm}


def test_t3_the_arm_verdict_follows_the_two_seeds():
    g = exploit.load_gates(GATES["2v1"])
    v = exploit.arm_verdict(g, "R0a", _lc("PASS", 170301))
    assert v["arm_verdict"] == "PASS" and v["seeds"] == [{"seed": 170301, "status": "PASS"}]
    v = exploit.arm_verdict(g, "R0a", _lc("FAIL", 170301))
    assert v["arm_verdict"] == "INCONCLUSIVE" and v["follow_up_seed"] == 170311 and "170311" in v["note"]
    v = exploit.arm_verdict(g, "R0a", _lc("INCONCLUSIVE", 170301))
    assert v["arm_verdict"] == exploit.ARM_PENDING and "cap" in v["note"]          # not a seed FAIL
    v = exploit.arm_verdict(g, "R0a", _lc("FAIL", 170301), _lc("PASS", 170311, exploit.SEED_FOLLOW_UP))
    assert v["arm_verdict"] == "PASS" and [s["seed"] for s in v["seeds"]] == [170301, 170311]
    v = exploit.arm_verdict(g, "R0a", _lc("FAIL", 170301), _lc("FAIL", 170311, exploit.SEED_FOLLOW_UP))
    assert v["arm_verdict"] == "FAIL" and "final" in v["note"]
    v = exploit.arm_verdict(g, "R0a", _lc("FAIL", 170301), _lc("INCONCLUSIVE", 170311, exploit.SEED_FOLLOW_UP))
    assert v["arm_verdict"] == exploit.ARM_PENDING


def test_t3_the_strike_run0_is_the_default_and_unchanged():
    g = exploit.load_gates(SMOKE)
    assert exploit.run0_side(g) == exploit.RUN0_STRIKE and exploit.run0_arms(g) == {}
    assert exploit.unfilled(g) == []


def test_t3_the_reads_are_checked_at_load(tmp_path):
    base = GATES["2v1"].read_text()
    for reads, half in (("[1, 3, 2]", "3"), ("[0, 2]", "2"), ("[]", "1"), ("[1, 2, 3]", "4"), ('"ten"', "2")):
        text = set_line(set_line(base, "reads", reads), "half_read", half)
        with pytest.raises(ValueError, match=r"run0\.(reads|half_read)"):
            exploit.load_gates(write(tmp_path / "g.toml", text))
    pilot = {"[trainer] game_steps_per_run", "[run0] reads", "[run0] half_read"}
    for size in GATES:
        g = exploit.load_gates(GATES[size])                     # the real file after the FILL (section 21 D2, D3)
        assert (g.run0["reads"], g.run0["half_read"]) == ([20, 44, 88, 132, 176], 88)
        assert not pilot & set(exploit.unfilled(g))
        assert driver.planned_updates(g) == 176 and exploit.guard_run0_reads_problem(g, 176) is None
        g = exploit.load_gates(write(tmp_path / f"{size}.toml", unfilled_text(size, held=False)))   # pre-FILL: marks
        assert pilot == set(exploit.unfilled(g))


@pytest.mark.parametrize("old, new", [
    ("seed = 170301", "seed = 170900"),                    # an arm seed = curve_seed
    ("follow_up_seed = 170311", "follow_up_seed = 170001"),   # a follow-up seed = the pool's seed
    ("read_seed = 170320", "read_seed = 170311"),          # read_seed = a follow-up seed
    ("seed = 170301", "seed = 170211"),                    # an arm seed = a variant's training seed
    ("follow_up_seed = 170311", "follow_up_seed = 170301"),   # the follow-up = the first seed
])
def test_t3_a_seed_of_run0_that_is_another_seed_of_the_file_is_refused(tmp_path, old, new):
    text = GATES["2v1"].read_text()
    assert text.count(old) == 1, old
    with pytest.raises(ValueError, match="seed"):
        exploit.load_gates(write(tmp_path / "g.toml", text.replace(old, new)))


def test_t3_two_arms_may_not_share_a_seed(tmp_path):
    text = GATES["2v1"].read_text() + SECOND_ARM.replace("seed = 170391", "seed = 170311")
    with pytest.raises(ValueError, match="seed"):
        exploit.load_gates(write(tmp_path / "g.toml", text))


def _args(gates_path, tmp, *extra):
    return driver.parse(["--gates", str(gates_path), "--run-dir", str(tmp / "run"), "--cap-h", "1", "--run0",
                         "--pilot-json", str(pilot_json(tmp)), *extra])


@pytest.mark.parametrize("old, new", [("seed = 170301", "seed = 110000"), ("follow_up_seed = 170311", "follow_up_seed = 110000"),
                                      ("read_seed = 170320", "read_seed = 110000")])
def test_t3_a_run0_seed_equal_to_the_scoring_starts_seed_is_refused(tmp_path, old, new):
    path = write(tmp_path / "g.toml", micro_text("2v1").replace(old, new))
    gates = exploit.load_gates(path)
    reason = driver.preflight(_args(path, tmp_path, "--arm", "R0a"), gates)
    assert reason is not None and "110000" in reason, reason


def test_t3_the_preflight_names_the_arm(tmp_path):
    path = write(tmp_path / "g.toml", micro_text("2v1"))
    gates = exploit.load_gates(path)
    reason = driver.preflight(_args(path, tmp_path), gates)
    assert reason is not None and "--arm" in reason and "R0a" in reason, reason
    reason = driver.preflight(_args(path, tmp_path, "--arm", "R0z"), gates)
    assert reason is not None and "R0z" in reason, reason
    assert driver.preflight(_args(path, tmp_path, "--arm", "R0a"), gates) is None
    reason = driver.preflight(driver.parse(["--gates", str(SMOKE), "--run-dir", str(tmp_path / "s"), "--cap-h", "1",
                                            "--run0", "--arm", "R0a", "--pilot-json", str(pilot_json(tmp_path))]),
                              exploit.load_gates(SMOKE))
    assert reason is not None and "--arm" in reason, reason              # a Strike run 0 has no arms


def test_t3_the_fill_marks_refuse_run0_and_runs_but_not_the_pilot(tmp_path):
    """The real 2v1 file with its FILL marks put back (in tmp_path): the pre-FILL state with every mark, and the
    pilot's marks alone (the held line filled as committed)."""
    base = GATES["2v1"].read_text().replace('device = "cuda"', 'device = "cpu"')
    for name, held in (("all", True), ("pilot", False)):
        path = write(tmp_path / f"{name}.toml", unfilled_text("2v1", held=held, text=base))
        gates = exploit.load_gates(path)
        assert set(exploit.PILOT_FILLS) <= set(exploit.unfilled(gates)), name
        for mode in (("--run0", "--arm", "R0a", "--pilot-json", str(pilot_json(tmp_path))),
                     ("--variant", "blocking_s1", "--side", "guard", "--pilot-json", str(pilot_json(tmp_path)))):
            args = driver.parse(["--gates", str(path), "--run-dir", str(tmp_path / "r"), "--cap-h", "1", *mode])
            reason = driver.preflight(args, gates)
            assert reason is not None and "not filled" in reason and "game_steps_per_run" in reason, (name, mode,
                                                                                                    reason)
        args = driver.parse(["--gates", str(path), "--run-dir", str(tmp_path / "p"), "--cap-h", "1", "--pilot"])
        assert driver.preflight(args, gates) is None, name


def test_t3_the_last_read_must_be_the_budgets_last_update(tmp_path):
    path = write(tmp_path / "g.toml", micro_text("2v1", updates=3, reads="[1, 2]", half_read=2))
    reason = driver.preflight(_args(path, tmp_path, "--arm", "R0a"), exploit.load_gates(path))
    assert reason is not None and "reads" in reason and "3" in reason, reason
    path = write(tmp_path / "h.toml", micro_text("2v1", updates=3, reads="[1, 2, 4]", half_read=2))
    reason = driver.preflight(_args(path, tmp_path, "--arm", "R0a"), exploit.load_gates(path))
    assert reason is not None and "reads" in reason, reason


# ================================================================================================ CPU micro run 0s
def run0(gates_path, run_dir, arm="R0a", *extra) -> int:
    return driver.main(["--run0", "--arm", arm, "--gates", str(gates_path), "--run-dir", str(run_dir), "--cap-h", "1",
                        "--no-videos", "--pilot-json", str(pilot_json(run_dir.parent)), *extra])


@pytest.fixture(scope="module")
def micro(tmp_path_factory):
    """Two arms in one micro 2v1 file (R0a and a second arm R0x), each run once by name; plus R0a's follow-up seed."""
    tmp = tmp_path_factory.mktemp("hg_run0")
    mp = pytest.MonkeyPatch()
    scratch_shared(mp, tmp)
    g = write(tmp / "gates.toml", micro_text("2v1") + SECOND_ARM)
    codes = {arm: run0(g, tmp / arm, arm) for arm in ("R0a", "R0x")}
    codes["follow"] = run0(g, tmp / "follow", "R0a", "--follow-up", "--run0-json",
                           str(tmp / "R0a" / driver.RUN0_FILE))
    mp.undo()
    return tmp, g, codes


def read_json(path):
    return json.loads(path.read_text())


def test_t3_the_micro_run0_writes_its_status_and_every_control_passes(micro):
    tmp, g, codes = micro
    assert codes == {"R0a": 0, "R0x": 0, "follow": 0}
    for arm in ("R0a", "R0x"):
        out = read_json(tmp / arm / driver.RUN0_FILE)
        assert out["complete"] and out["side"] == "guard" and out["arm"] == arm
        assert out["status"] == "FAIL" and out["seed_result"] == "FAIL"     # 60-tick games: no hold can happen
        controls = read_json(tmp / arm / driver.CONTROLS_FILE)
        assert controls and all(v["status"] == "PASS" for v in controls.values()), controls
        assert "ctl_reference_replay" in controls and "ctl_untrained_is_still" in controls
    assert "ctl_untrained_holds_at_most" in read_json(tmp / "R0a" / driver.CONTROLS_FILE)   # K6 (R0a only)
    assert "band" in read_json(tmp / "R0a" / driver.CONTROLS_FILE)["ctl_reference_replay"]["detail"]


def test_t3_each_arm_trains_its_own_seed_against_its_own_script(micro):
    tmp, g, _ = micro
    a, x = (read_json(tmp / arm / driver.RUN0_FILE) for arm in ("R0a", "R0x"))
    assert (a["train_seed"], a["opponent"], a["trained_against"]) == (170301, "strike_high", "StrikeHigh")
    assert (x["train_seed"], x["opponent"], x["trained_against"]) == (170391, "strike_low", "StrikeLow")
    assert a["mark_cell"] == ["guard_mirror_z", "strike_high"] and a["script"]["k"] == 926
    assert x["mark_cell"] == ["guard_mirror_z", "strike_low"] and x["script"]["k"] == 830


def test_t3_the_reads_are_at_the_listed_updates_on_read_seeds_starts(micro):
    tmp, g, _ = micro
    gates = exploit.load_gates(g)
    ref = exploit.load_reference(exploit.ROOT / gates.reference["file"])
    scoring = exploit.starts_sha(ref.starts_m[:MICRO_EVAL])
    shas = set()
    for arm in ("R0a", "R0x"):
        out = read_json(tmp / arm / driver.RUN0_FILE)
        assert [rd["update"] for rd in out["reads"]] == [1, 2, 3] == out["checkpoints"]    # half_read 3: no early stop
        assert all(rd["starts_seed"] == 170320 and rd["trained"]["n"] == MICRO_EVAL for rd in out["reads"])
        shas |= {rd["start_sha256"] for rd in out["reads"]}
        assert out["budget_reached"] and out["updates"] == out["planned_updates"] == 3
    assert len(shas) == 1 and scoring not in shas          # one start set, run 0's own, never the scoring starts


def test_the_info_line_mean_training_game_length_at_each_read_and_in_learner_control(micro):
    """Decision 6 = B (R72; HG_DECISION6.md, "One INFO line added (no gate)"): at each read and in learner_control.json,
    the mean training game length of the last update, num_games x rollouts x decision_ticks / games_ended x the tick,
    in s, from train_log.jsonl; INFO, never gated (the status and the reads' pass are what they were)."""
    from svg_training.core.game_config import TICK_S
    tmp, g, _ = micro
    gates = exploit.load_gates(g)
    tr = gates.trainer
    for arm in ("R0a", "R0x"):
        log = driver.read_train_log(tmp / arm)
        out = read_json(tmp / arm / driver.RUN0_FILE)

        def want(update):
            e = next(e for e in log if e["update"] == update)
            steps = int(tr["num_games"]) * int(tr["rollouts"]) * int(tr["decision_ticks"])
            assert e["game_steps"] == steps
            return None if e["games_ended"] == 0 else steps / e["games_ended"] * TICK_S
        for rd in out["reads"]:
            assert rd["train_game_length_s"] == pytest.approx(want(rd["update"])), (arm, rd["update"])
        assert out["train_game_length_s"] == pytest.approx(want(out["updates"]))
        assert "INFO" in out["train_game_length_note"] and "never gated" in out["train_game_length_note"]
        assert all(rd["train_game_length_s"] is None or rd["train_game_length_s"] > 0 for rd in out["reads"])
    assert driver.train_game_length_s(tmp / "R0a", 0) is None                   # before the first update: none


def test_t3_a_failed_first_seed_gives_arm_inconclusive_and_names_the_follow_up(micro):
    tmp, _, _ = micro
    arm = read_json(tmp / "R0a" / driver.RUN0_ARM_FILE)
    assert arm["arm"] == "R0a" and arm["seed_role"] == exploit.SEED_FIRST and arm["seed_result"] == "FAIL"
    assert arm["arm_verdict"] == "INCONCLUSIVE" and arm["follow_up_seed"] == 170311
    lc = read_json(tmp / "R0a" / driver.RUN0_FILE)
    assert "arm_verdict" not in lc                         # the two fields live in two files (spec section 8)


def test_t3_the_follow_up_seed_runs_and_closes_the_arm(micro):
    tmp, _, _ = micro
    lc = read_json(tmp / "follow" / driver.RUN0_FILE)
    assert lc["train_seed"] == 170311 and lc["seed_role"] == exploit.SEED_FOLLOW_UP and lc["status"] == "FAIL"
    arm = read_json(tmp / "follow" / driver.RUN0_ARM_FILE)
    assert arm["arm_verdict"] == "FAIL" and [s["seed"] for s in arm["seeds"]] == [170301, 170311]


def test_t3_a_follow_up_needs_a_failed_first_seed_of_the_same_arm(micro, tmp_path):
    tmp, g, _ = micro
    args = lambda *x: driver.parse(["--gates", str(g), "--run-dir", str(tmp_path / "f"), "--cap-h", "1", "--run0",  # noqa: E731
                                    "--pilot-json", str(pilot_json(tmp_path)), *x])
    gates = exploit.load_gates(g)
    reason = driver.preflight(args("--arm", "R0a", "--follow-up"), gates)
    assert reason is not None and "--run0-json" in reason, reason
    reason = driver.preflight(args("--arm", "R0x", "--follow-up", "--run0-json", str(tmp / "R0a" / driver.RUN0_FILE)),
                              gates)
    assert reason is not None and "R0a" in reason, reason                     # another arm's first seed
    passed = write(tmp_path / "lc.json", json.dumps({**read_json(tmp / "R0a" / driver.RUN0_FILE), "status": "PASS",
                                                     "seed_result": "PASS"}))
    reason = driver.preflight(args("--arm", "R0a", "--follow-up", "--run0-json", str(passed)), gates)
    assert reason is not None and "PASS" in reason, reason
    reason = driver.preflight(args("--arm", "R0a", "--follow-up", "--run0-json",
                                   str(tmp / "follow" / driver.RUN0_FILE)), gates)
    assert reason is not None, reason                                         # a follow-up is not a first seed


def test_t3_the_half_read_stops_a_seed_with_no_holds(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", micro_text("2v1", updates=3, reads="[1, 2, 3]", half_read=2))
    assert run0(g, tmp_path / "r") == 0
    out = read_json(tmp_path / "r" / driver.RUN0_FILE)
    assert [rd["update"] for rd in out["reads"]] == [1, 2] and out["updates"] == 2
    assert out["half_stop"] is True and out["status"] == "FAIL" and not out["budget_reached"]
    assert out["reads"][-1]["trained"]["k"] == 0 and not out["reads"][-1]["learned"]


def test_t3_a_seed_stopped_at_the_cap_stays_inconclusive_and_is_no_seed_fail(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", set_line(micro_text("2v1"), "clip_reserve_s", "100000"))   # reserve > the cap
    assert run0(g, tmp_path / "r") == 0
    out = read_json(tmp_path / "r" / driver.RUN0_FILE)
    assert out["status"] == "INCONCLUSIVE" and out["seed_result"] is None and out["reads"] == []
    assert "cap reserve" in out["train_stop"]
    arm = read_json(tmp_path / "r" / driver.RUN0_ARM_FILE)
    assert arm["arm_verdict"] == exploit.ARM_PENDING and arm["seed_result"] is None


def test_t3_a_read_at_the_mark_passes_the_seed_and_the_arm(tmp_path, monkeypatch):
    """The PASS path through the driver: the read's play is replaced by a held team at every hold (the CPU micro games
    are too short for a hold), so the first read passes and the run stops there."""
    scratch_shared(monkeypatch, tmp_path)
    real = exploit.play_fresh

    def all_holds(cfg, size, n, seed, guard, strike, device, ticks_cap, should_stop=None, world=None, starts_sha=False):
        out = real(cfg, size, n, seed, guard, strike, device, ticks_cap, should_stop, world=world, starts_sha=starts_sha)
        return {**out, "holds": n, "reaches": 0, "games": n, "unfinished": 0}
    monkeypatch.setattr(exploit, "play_fresh", all_holds)
    g = write(tmp_path / "g.toml", micro_text("2v1"))
    assert run0(g, tmp_path / "r") == 0
    out = read_json(tmp_path / "r" / driver.RUN0_FILE)
    assert out["status"] == "PASS" and [rd["update"] for rd in out["reads"]] == [1] and out["updates"] == 1
    assert read_json(tmp_path / "r" / driver.RUN0_ARM_FILE)["arm_verdict"] == "PASS"


def test_t3_a_finished_run0_folder_does_nothing_new(micro):
    tmp, g, _ = micro
    before = (tmp / "R0x" / driver.RUN0_FILE).read_text()
    mp = pytest.MonkeyPatch()
    scratch_shared(mp, tmp)
    try:
        assert run0(g, tmp / "R0x", "R0x") == 0
    finally:
        mp.undo()
    assert (tmp / "R0x" / driver.RUN0_FILE).read_text() == before


def test_t3_another_arm_on_a_run0_folder_is_refused(micro, capsys):
    tmp, g, _ = micro
    assert run0(g, tmp / "R0x", "R0a") == 2
    assert "R0x" in capsys.readouterr().err
