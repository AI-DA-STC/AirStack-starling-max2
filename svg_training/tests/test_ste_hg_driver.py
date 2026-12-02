"""R70 point 5 route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md, FROZEN for the build), build
items B1 and B2 in the route-1 training driver (``scripts/ste_exploit_l012.py``, ``ste/exploit.py``). CPU only; no game
is played (the preflight and the loader only).

- T1 (B1): the tag-off blocking game is refused without the explicit flag ``[run] game = "blocking"`` (today's refusal:
  "must have the study tag on") and accepted with it; with the flag a tag-on game is refused (the flag names the game);
  the flag needs ``[run] position_noise`` (a post-R70 key); every existing gate file loads as before (no flag: today's
  tag game).
- T10 (spec section 18 step 9, CPU smoke): the real HG gate files (B10) cut to CPU micro runs through the real driver: a
  2v1 Guard run 0 (arm R0a, 3 updates on the noise file) that stops inside a read, keeps its checkpoint and resumes;
  a 4v3 run of record (pool of six, two held out, the absent-drone mask, 1 update) and a 4v3 run 0 (arm R0c), so the
  first 4-Guard-slot game is played on the CPU, not first on the GPU; every control PASS, every action finite.
- T2 (B2): ``[run] position_noise`` (optional, ``ste/noise_rule.py``'s values): "on" refuses a noiseless game file
  (exit 2, before any game; the shared rule ``noise_rule.game_noise`` and the gate-file scan ``noise_rule.scan_gate_file``),
  for a run, run 0 and the pilot alike; "noiseless" labels the results "noiseless (R70): INFO only"; absent (every gate
  file before R70): no check, no label, as before.
"""
import json
import sys
from pathlib import Path

import pytest

from svg_training.ste import exploit, noise_rule

from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_exploit_l012 as driver  # noqa: E402

SMOKE = exploit.ROOT / "configs" / "ste_l012" / "smoke_gates.toml"
TEMPLATE = exploit.ROOT / "configs" / "ste_l3" / "velocity_gates.toml"   # L5.1's file: one variant, one game, the pool
BASE_LINE = ('base = { file = "configs/ste_l011/base.toml", sha256 = '
             '"96e0e7f61a49999da54eee81a544bf64c519cd80833f0dcdfa2a07edfc10cc4d" }')
NOISY = "configs/ste_l2/blocking_1p15_noise.toml"          # L2.9's main game: tag off, noise on (spec section 5)
QUIET = "configs/ste_l2/ratio_1p15_tag_off.toml"           # its parent: tag off, no noise
TAG_ON = "configs/ste_l011/base.toml"                      # T44's base game: the study tag on, no noise
TAG_REFUSAL = "must have the study tag on"


def gate_file(folder: Path, game: str = NOISY, run_keys: str = "") -> Path:
    """L5.1's gate file (one variant, base, one game; the spec's recipe source) on the CPU, with base's game swapped to
    ``game`` (pinned by its sha256) and ``run_keys`` added to [run]."""
    folder.mkdir(parents=True, exist_ok=True)
    text = TEMPLATE.read_text().replace('device = "cuda"', 'device = "cpu"', 1)
    assert BASE_LINE in text
    text = text.replace(BASE_LINE, f'base = {{ file = "{game}", sha256 = "{exploit.sha256_file(exploit.ROOT / game)}" }}')
    text = text.replace('[run]\n', '[run]\n' + run_keys, 1)
    p = folder / "gates.toml"
    p.write_text(text)
    return p


def blocking(noise: str = "on") -> str:
    return f'game = "blocking"\nposition_noise = "{noise}"\n'


def pilot_json(folder: Path) -> Path:
    path = folder / "pilot.json"
    path.write_text(json.dumps({"strike_recipe": {"recipe": exploit.RECIPE_SHAPED,     # as L5.1's file was filled
                                                  "side_overrides_strike": {"shaping_weight": 1.0}}}))
    return path


def preflight(gates_path: Path, tmp: Path, *extra: str) -> str | None:
    mode = list(extra) if extra else ["--variant", "base", "--side", "guard", "--pilot-json", str(pilot_json(tmp))]
    args = driver.parse(["--gates", str(gates_path), "--run-dir", str(tmp / "run"), "--cap-h", "1", *mode])
    return driver.preflight(args, exploit.load_gates(gates_path))


# ================================================================================================ T1 (B1): the flag
def test_t1_a_tag_off_game_is_refused_without_the_flag(tmp_path):
    for game in (NOISY, QUIET):
        reason = preflight(gate_file(tmp_path / game.split("/")[-1], game), tmp_path)
        assert reason is not None and TAG_REFUSAL in reason, (game, reason)


def test_t1_a_tag_off_game_is_accepted_with_the_flag(tmp_path):
    g = gate_file(tmp_path, NOISY, blocking())
    gates = exploit.load_gates(g)
    assert exploit.game_kind(gates) == exploit.GAME_BLOCKING
    assert preflight(g, tmp_path) is None
    assert preflight(g, tmp_path, "--run0", "--pilot-json", str(pilot_json(tmp_path))) is None   # run 0's preflight


def test_t1_the_flag_refuses_a_tag_on_game(tmp_path):
    g = gate_file(tmp_path, TAG_ON, blocking("noiseless"))
    reason = preflight(g, tmp_path)
    assert reason is not None and "blocking" in reason and "tag" in reason, reason


def test_t1_the_flag_takes_known_values_and_needs_position_noise(tmp_path):
    with pytest.raises(ValueError, match=r"\[run\] game"):
        exploit.load_gates(gate_file(tmp_path / "a", NOISY, 'game = "chess"\nposition_noise = "on"\n'))
    with pytest.raises(ValueError, match="position_noise"):
        exploit.load_gates(gate_file(tmp_path / "b", NOISY, 'game = "blocking"\n'))
    g = gate_file(tmp_path / "c", TAG_ON, 'game = "tag"\n')                       # the default, written out
    assert exploit.game_kind(exploit.load_gates(g)) == exploit.GAME_TAG and preflight(g, tmp_path) is None


def test_t1_without_the_flag_every_existing_gate_file_reads_the_tag_game():
    """Every gate file but the HG ones (configs/ste_hg/, B10: the flag on, tests/test_ste_hg_gates.py)."""
    for path in sorted((exploit.ROOT / "configs").rglob("*gates*.toml")):
        if path.parent.name == "ste_hg":
            continue
        try:
            gates = exploit.load_gates(path)
        except (ValueError, KeyError, TypeError):
            continue                                       # another driver's format (sweep, tier 2, ...)
        assert exploit.game_kind(gates) == exploit.GAME_TAG, path
        assert exploit.position_noise(gates) is None and exploit.noise_label(gates) is None, path
        assert exploit.noise_problems(gates) == [], path


def test_t1_the_simulator_label_names_the_game(tmp_path):
    assert driver.simulator_of(exploit.load_gates(SMOKE)) == driver.SIMULATOR          # unchanged without the flag
    text = driver.simulator_of(exploit.load_gates(gate_file(tmp_path, NOISY, blocking())))
    assert "tag off" in text and "study tag on" not in text and "position noise on" in text


# ================================================================================================ T2 (B2): R70 in the driver
def test_t2_position_noise_on_refuses_a_noiseless_game_for_every_mode(tmp_path):
    g = gate_file(tmp_path, QUIET, blocking("on"))
    gates = exploit.load_gates(g)
    problems = exploit.noise_problems(gates)
    assert problems and QUIET in problems[0] and "R70" in problems[0], problems
    pj = str(pilot_json(tmp_path))
    for mode in ((), ("--run0", "--pilot-json", pj), ("--pilot",)):
        reason = preflight(g, tmp_path, *mode) if mode else preflight(g, tmp_path)
        assert reason is not None and "position noise" in reason and QUIET in reason, (mode, reason)


def test_t2_main_exits_2_before_any_game_on_a_noiseless_game(tmp_path, capsys):
    g = gate_file(tmp_path, QUIET, blocking("on"))
    code = driver.main(["--gates", str(g), "--variant", "base", "--side", "guard", "--run-dir", str(tmp_path / "run"),
                        "--cap-h", "1", "--pilot-json", str(pilot_json(tmp_path))])
    assert code == 2 and "position noise" in capsys.readouterr().err
    assert not (tmp_path / "run").exists()                 # refused before the run folder is touched


def test_t2_position_noise_on_passes_a_noisy_game(tmp_path):
    gates = exploit.load_gates(gate_file(tmp_path, NOISY, blocking("on")))
    assert exploit.position_noise(gates) == noise_rule.NOISE_ON
    assert exploit.noise_problems(gates) == [] and exploit.noise_label(gates) is None


def test_t2_noiseless_is_allowed_and_labelled_info_only(tmp_path):
    g = gate_file(tmp_path, QUIET, blocking("noiseless"))
    gates = exploit.load_gates(g)
    assert preflight(g, tmp_path) is None and exploit.noise_problems(gates) == []
    assert exploit.noise_label(gates) == noise_rule.NOISELESS_LABEL == "noiseless (R70): INFO only"
    block = driver.noise_block(gates)
    assert block == {"position_noise": "noiseless", "noise_label": noise_rule.NOISELESS_LABEL}
    assert noise_rule.NOISELESS_LABEL in driver.simulator_of(gates)
    assert driver.noise_block(exploit.load_gates(SMOKE)) == {}                          # absent: nothing added


def test_t2_position_noise_takes_the_rule_values_only(tmp_path):
    with pytest.raises(ValueError, match="position_noise"):
        exploit.load_gates(gate_file(tmp_path, NOISY, 'position_noise = "maybe"\n'))


def test_t2_the_gate_file_scan_follows_named_tomls(tmp_path):
    """The driver also runs the R70 scan of the gate file (``noise_rule.scan_gate_file``): a game file named anywhere in
    it, not only in [games], must have the noise on."""
    g = gate_file(tmp_path, NOISY, blocking("on"))
    g.write_text(g.read_text() + f'\n[videos_extra]\nnot_a_key = "{QUIET}"\n')
    problems = noise_rule.scan_gate_file(g, noise_rule.ROOT)
    assert problems and QUIET in problems[0]
    gates = exploit.load_gates(gate_file(tmp_path / "ok", NOISY, blocking("on")))
    assert driver.noise_preflight(gates) is None


# ================================================================================================ T10: CPU smoke
from _ste_hg_tools import micro_text, scratch_shared, write  # noqa: E402
from _ste_hg_tools import pilot_json as guard_pilot_json  # noqa: E402
from svg_training.ste import sweep  # noqa: E402


def _all_pass(run_dir: Path) -> dict:
    controls = json.loads((run_dir / driver.CONTROLS_FILE).read_text())
    assert controls and all(v["status"] == "PASS" for v in controls.values()), controls
    return controls


def _run0(g: Path, r: Path, arm: str) -> int:
    return driver.main(["--run0", "--arm", arm, "--gates", str(g), "--run-dir", str(r), "--cap-h", "1", "--no-videos",
                        "--pilot-json", str(guard_pilot_json(r.parent))])


def test_t10_a_2v1_guard_run0_trains_checkpoints_stops_and_resumes(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", micro_text("2v1"))
    r = tmp_path / "r"

    def stopped(*a, **k):
        raise sweep.SweepStopped("forced by the test")
    monkeypatch.setattr(exploit, "play_fresh", stopped)          # the first read (update 1) stops
    assert _run0(g, r, "R0a") == 4
    assert json.loads((r / "progress.json").read_text())["step"] == 1 and not (r / driver.RUN0_FILE).exists()
    monkeypatch.undo()
    scratch_shared(monkeypatch, tmp_path)
    assert _run0(g, r, "R0a") == 0
    out = json.loads((r / driver.RUN0_FILE).read_text())
    assert out["complete"] and [rd["update"] for rd in out["reads"]] == [1, 2, 3] and out["updates"] == 3
    assert out["simulator"] == driver.simulator_of(exploit.load_gates(g)) and "tag off" in out["simulator"]
    assert out["position_noise"] == "on"
    log = [json.loads(x) for x in (r / driver.TRAIN_LOG).read_text().splitlines()]
    assert [x["update"] for x in log] == [1, 2, 3]
    _all_pass(r)
    assert (r / driver.AGENT_FINAL).is_file()


def test_t10_a_4v3_run_of_record_plays_the_pool_and_the_held_out_scripts(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", micro_text("4v3", updates=1, reads="[1]", half_read=1))
    r = tmp_path / "run"
    code = driver.main(["--gates", str(g), "--variant", "blocking_s1", "--side", "guard", "--run-dir", str(r),
                        "--cap-h", "1", "--no-videos", "--pilot-json", str(guard_pilot_json(tmp_path))])
    assert code == 0
    controls = _all_pass(r)
    assert any(k.endswith("_final") for k in controls) and any(k.endswith("_info") for k in controls)
    res = json.loads((r / driver.RESULTS).read_text())
    assert res["complete"] and res["side"] == "guard" and res["trained_updates"] == 1
    assert "strike_late_low" not in res["trained_against"] and "strike_sacrifice" in res["trained_against"]
    assert res["held_out"] == ["strike_late_low", "strike_late_high"]
    assert len(res["info"]) == 8 and all(c["games"] + c["unfinished"] == 8 for c in res["info"].values())
    assert res["mask"] == {"mask_absent": True, "time_limit_bootstrap": False}
    assert res["position_noise"] == "on" and "tag off" in res["simulator"]
    assert res["tag_shares"]["edge_m"] is None
    for phase in ("ctl_reference_replay", "ctl_reference_replay_final"):     # spec section 11 K1-r (QC fix round)
        detail = controls[phase]["detail"]
        assert all(f"guard_mark_edge_z v {s}:" in detail for s in
                   ("strike_straight", "strike_flank", "strike_high", "strike_low", "strike_sacrifice",
                    "strike_converge"))
        assert "guard_field_z v" not in detail and detail.count(": ok") == 6


def test_t10_a_4v3_guard_run0_against_the_sacrifice_attack(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "g.toml", micro_text("4v3", updates=1, reads="[1]", half_read=1))
    assert _run0(g, tmp_path / "r0c", "R0c") == 0
    out = json.loads((tmp_path / "r0c" / driver.RUN0_FILE).read_text())
    assert out["opponent"] == "strike_sacrifice" and out["train_seed"] == 170303
    assert out["mark_cell"] == ["guard_mark_edge_z", "strike_sacrifice"] and out["script"]["k"] == 510
    _all_pass(tmp_path / "r0c")

