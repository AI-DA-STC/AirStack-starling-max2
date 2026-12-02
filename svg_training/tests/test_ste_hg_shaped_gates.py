"""Decision 6 = B (owner, R72, 2 Dec 2026; ste_learning/drafts/HG_DECISION6.md, "How run 0 would be re-run under B";
TRAIN_HG_SPEC.md sections 6, 20, 22): the two shaped gate files ``configs/ste_hg/route1_{2v1,4v3}_shaped_gates.toml``.

Each is the frozen win-only file of its size (``route1_<size>_gates.toml``, byte for byte unchanged: D4) with exactly two
changes: ``[trainer] side_overrides.guard = {"shaping_weight": 1.0}`` and the training seeds (run 0 1704xx; the main and
control variants and their Strike seeds 1705xx). Everything else, key for key, is the frozen file's: marks, reads, half
read, read starts, held line pin, pool, game, evaluation, section 10's gates. The R70 scan, the loader, the held line,
``exploit.run0_mark`` (587, 344, 324) and the Guard run 0 preflight (CPU, dry) accept them; a CPU micro run 0 runs on the
2v1 file; the Guard's per-tick training reward includes the shaping term and nothing else changes. CPU only.
"""
import copy
import hashlib
import json
import re
import sys
import tomllib

import pytest
import torch

from svg_training.ste import exploit, noise_rule

from _ste_hg_tools import MICRO_EVAL, micro_text, pilot_json, scratch_shared, write
from _ste_tools import SCRIPTS

sys.path.insert(0, str(SCRIPTS))
import ste_exploit_l012 as driver  # noqa: E402

HG = exploit.ROOT / "configs" / "ste_hg"
FROZEN = {"2v1": HG / "route1_2v1_gates.toml", "4v3": HG / "route1_4v3_gates.toml"}
SHAPED = {"2v1": HG / "route1_2v1_shaped_gates.toml", "4v3": HG / "route1_4v3_shaped_gates.toml"}
FROZEN_SHA = {"2v1": "169eda2ef81c1a3e9c101fc14431bf24c6cc94446798efa8ac2737bcc313b017",
              "4v3": "b75c46539f07631c73213ffa82d092a72e3a57f422e4da5f23c00daaba7a8b00"}
SHAPED_SHA = {"2v1": "cfdcd679dafbb9563a25aaf784d7c41eccd42e49ecfb75f83e65602b3d852007",
              "4v3": "fcd3c19cf3a2668f2d9d5cbbb18e735af854dfa9a6b28458822688212bb4ea4f"}   # frozen at the commit (spec section 20)
GUARD_B = {"shaping_weight": 1.0}

# The seed keys that change (frozen -> shaped), every one of them; nothing else may differ but side_overrides.guard.
SEEDS = {
    "2v1": {("variants", "blocking_s1", "train_seed", "guard"): (170211, 170511),
            ("variants", "blocking_s1", "train_seed", "strike"): (170711, 170561),
            ("variants", "blocking_s2", "train_seed", "guard"): (170212, 170512),
            ("variants", "blocking_s2", "train_seed", "strike"): (170712, 170562),
            ("variants", "blocking_s3", "train_seed", "guard"): (170213, 170513),
            ("variants", "blocking_s3", "train_seed", "strike"): (170713, 170563),
            ("run0", "arms", "R0a", "seed"): (170301, 170401),
            ("run0", "arms", "R0a", "follow_up_seed"): (170311, 170411)},
    "4v3": {("variants", "blocking_s1", "train_seed", "guard"): (170231, 170531),
            ("variants", "blocking_s1", "train_seed", "strike"): (170731, 170581),
            ("variants", "blocking_s2", "train_seed", "guard"): (170232, 170532),
            ("variants", "blocking_s2", "train_seed", "strike"): (170732, 170582),
            ("variants", "blocking_s3", "train_seed", "guard"): (170233, 170533),
            ("variants", "blocking_s3", "train_seed", "strike"): (170733, 170583),
            ("run0", "arms", "R0b", "seed"): (170302, 170402),
            ("run0", "arms", "R0b", "follow_up_seed"): (170312, 170412),
            ("run0", "arms", "R0c", "seed"): (170303, 170403),
            ("run0", "arms", "R0c", "follow_up_seed"): (170313, 170413)}}
MARKS = {"R0a": ("2v1", 587), "R0b": ("4v3", 344), "R0c": ("4v3", 324)}   # held-12 637 / closed 394 / held-12 374, - 0.05


def raw(path) -> dict:
    return tomllib.loads(path.read_text())


def _get(d: dict, key: tuple):
    for k in key:
        d = d[k]
    return d


def _set(d: dict, key: tuple, value) -> None:
    for k in key[:-1]:
        d = d[k]
    d[key[-1]] = value


@pytest.fixture(scope="module")
def gates():
    return {size: exploit.load_gates(path) for size, path in SHAPED.items()}


# ================================================================================================ the pins
def test_the_frozen_files_are_unchanged():
    for size, path in FROZEN.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == FROZEN_SHA[size], size


def test_the_shaped_files_are_frozen_at_their_sha():
    for size, path in SHAPED.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == SHAPED_SHA[size], size


def test_the_shaped_files_equal_the_frozen_files_key_for_key_but_the_guard_override_and_the_seeds():
    """The recipe pin (B10's, for B): put the frozen values back into the two listed places and the files are equal."""
    for size in SHAPED:
        shaped, frozen = raw(SHAPED[size]), raw(FROZEN[size])
        assert shaped["trainer"]["side_overrides"] == {"strike": {}, "guard": GUARD_B}
        assert frozen["trainer"]["side_overrides"] == {"strike": {}, "guard": {}}
        assert shaped["trainer"]["shaping_weight"] == frozen["trainer"]["shaping_weight"] == 0.0     # the base
        back = copy.deepcopy(shaped)
        back["trainer"]["side_overrides"]["guard"] = {}
        for key, (old, new) in SEEDS[size].items():
            assert _get(frozen, key) == old and _get(shaped, key) == new, (size, key)
            _set(back, key, old)
        assert back == frozen, size


def test_every_seed_is_in_the_new_blocks_unique_and_off_the_scoring_starts(gates):
    for size, g in gates.items():
        seeds = [new for _, new in SEEDS[size].values()]
        assert all(170400 <= s < 170600 for s in seeds) and len(set(seeds)) == len(seeds)
        assert {a["seed"] for a in exploit.run0_arms(g).values()} <= set(range(170401, 170404))
        assert {a["follow_up_seed"] for a in exploit.run0_arms(g).values()} <= set(range(170411, 170414))
        every = seeds + [g.run["curve_seed"], g.run["clip_seed"], g.pool["seed"], g.run0["read_seed"]]
        assert len(every) == len(set(every)) and 110000 not in every
        assert (g.run["curve_seed"], g.run["clip_seed"], g.run0["read_seed"], g.pool["seed"]) == \
               (170900, 170950, 170320, 170001)                                 # the frozen file's (eval, reads, pool)


def test_the_new_seeds_are_used_nowhere_else():
    """The grep of the draft: each new seed appears, as a word, in no file under configs/, source/, scripts/, tests/
    but the shaped gate files and this test."""
    seeds = {new for size in SEEDS for _, new in SEEDS[size].values()}
    pattern = re.compile(r"\b(" + "|".join(str(s) for s in sorted(seeds)) + r")\b")
    mine = {*SHAPED.values(), exploit.ROOT / "tests" / "test_ste_hg_shaped_gates.py"}
    hits = []
    for top in ("configs", "source", "scripts", "tests"):
        for path in (exploit.ROOT / top).rglob("*"):
            if path.is_file() and path not in mine and path.suffix in {".py", ".toml", ".json", ".md", ".txt"}:
                if pattern.search(path.read_text(errors="ignore")):
                    hits.append(str(path.relative_to(exploit.ROOT)))
    assert hits == []


def test_the_header_names_decision_6_b_and_the_two_measures():
    for path in SHAPED.values():
        text = path.read_text()
        assert "decision 6 = B (R72)" in text
        assert "TRAINING AND THE GATE NOW MEASURE DIFFERENT THINGS" in text and "still scored" in text


# ================================================================================================ the loader and the scans
def test_the_loader_reads_the_guard_side_shaped_and_the_strike_side_unchanged(gates):
    for size, g in gates.items():
        frozen = exploit.load_gates(FROZEN[size])
        guard, strike = exploit.side_settings(g, "guard"), exploit.side_settings(g, "strike")
        assert guard["shaping_weight"] == 1.0 and strike["shaping_weight"] == 0.0
        assert {k: v for k, v in guard.items() if k != "shaping_weight"} == \
               {k: v for k, v in exploit.side_settings(frozen, "guard").items() if k != "shaping_weight"}
        assert strike == exploit.side_settings(frozen, "strike")
        assert exploit.recipe_label(g, "guard") == "T41 recipe with {'shaping_weight': 1.0}"
        assert exploit.unfilled(g) == [] and exploit.game_file_problems(g) == []
        assert exploit.noise_problems(g) == [] and exploit.game_kind(g) == exploit.GAME_BLOCKING


def test_the_r70_scan_covers_and_passes_them():
    found = {p for p in (exploit.ROOT / "configs").rglob(noise_rule.GATE_GLOB)}
    assert set(SHAPED.values()) <= found                     # the repository scan (test_r70_noise_default) reaches them
    for path in SHAPED.values():
        assert noise_rule.scan_gate_file(path, exploit.ROOT) == []
    assert noise_rule.scan_gate_files(exploit.ROOT) == []


def test_the_held_line_and_the_reference_resolve(gates):
    for size, g in gates.items():
        assert driver.held_line_problem(g) is None and driver.reference_problem(g) is None
        assert g.hg["held_line"] == raw(FROZEN[size])["hg"]["held_line"]


def test_run0_mark_gives_the_frozen_files_marks(gates):
    for arm, (size, mark) in MARKS.items():
        g, frozen = gates[size], exploit.load_gates(FROZEN[size])
        ref = exploit.load_reference(exploit.ROOT / g.reference["file"])
        got = exploit.run0_mark(ref, g, arm, held=driver.held_line_of(g))
        assert got == exploit.run0_mark(ref, frozen, arm, held=driver.held_line_of(frozen))
        assert round((got["k"] / got["n"] - g.run0["margin"]) * 1000) == mark, (arm, got)


# ================================================================================================ the dry preflight (CPU)
def _cpu(size: str, tmp_path):
    """The shaped file with device "cpu" (this machine's test): the only change; every other check is the real file's."""
    text = SHAPED[size].read_text()
    assert text.count('device = "cuda"') == 1
    return write(tmp_path / f"{size}.toml", text.replace('device = "cuda"', 'device = "cpu"'))


@pytest.mark.parametrize("arm", sorted(MARKS))
def test_the_run0_preflight_accepts_each_arm(arm, tmp_path):
    size = MARKS[arm][0]
    path = _cpu(size, tmp_path)
    g = exploit.load_gates(path)
    args = driver.parse(["--gates", str(path), "--run-dir", str(tmp_path / "run"), "--cap-h", "1", "--run0", "--arm",
                         arm, "--pilot-json", str(pilot_json(tmp_path))])
    assert driver.preflight(args, g) is None
    assert (args.variant, args.side) == ("blocking_s1", "guard")
    assert driver.planned_updates(g) == 176 and g.run0["reads"] == [20, 44, 88, 132, 176] and g.run0["half_read"] == 88


def test_a_pilot_json_of_another_gate_sha_is_accepted_and_a_wrong_expected_sha_refused(tmp_path):
    """The Guard run 0 names the pilot, never reads its gate sha (the frozen run 0 followed pilots made before the
    FILL); --expect-gates-sha256 is what pins the file: the frozen file's sha refuses the shaped file."""
    path = _cpu("2v1", tmp_path)
    g = exploit.load_gates(path)
    other = write(tmp_path / "p" / "pilot.json", json.dumps({"gates_sha256": "0" * 64, "strike_recipe": {"recipe": None}}))
    base = ["--gates", str(path), "--run-dir", str(tmp_path / "run"), "--cap-h", "1", "--run0", "--arm", "R0a"]
    assert driver.preflight(driver.parse([*base, "--pilot-json", str(other)]), g) is None
    reason = driver.preflight(driver.parse([*base, "--pilot-json", str(other), "--expect-gates-sha256",
                                            FROZEN_SHA["2v1"]]), g)
    assert reason is not None and "expected" in reason, reason


def test_a_follow_up_needs_a_first_seed_of_the_shaped_file(tmp_path):
    path = _cpu("4v3", tmp_path)
    g = exploit.load_gates(path)
    args = driver.parse(["--gates", str(path), "--run-dir", str(tmp_path / "run"), "--cap-h", "1", "--run0", "--arm",
                         "R0b", "--follow-up", "--pilot-json", str(pilot_json(tmp_path))])
    reason = driver.preflight(args, g)
    assert reason is not None and "--run0-json" in reason, reason


# ================================================================================================ the reward (CPU micro)
def _micro_learner(size: str, path, seed: int, arm_script: str):
    g = exploit.load_gates(write(path, micro_text(size, source=SHAPED[size] if "shaped" in path.name else None)))
    return g, driver.build_learner(g, g.run0["variant"], "guard", 16, seed, 3, opponent=arm_script)


def _record(env) -> list:
    """Wrap the game's step: per tick (phi before, phi after, outcome, done, rewards, positions)."""
    game, ticks, step = env.game, [], env.game.step

    def recorded(act):
        before = game._phi.clone()
        out = step(act)
        ticks.append({"phi_prev": before, "phi_after": game._phi.clone(), "outcome": out.outcome.clone(),
                      "done": out.done.clone(), "guard": out.reward["guard"].clone(),
                      "strike": out.reward["strike"].clone(), "pos": game.pos_m.clone()})
        return out
    game.step = recorded
    return ticks


def test_the_guard_reward_has_the_shaping_term_and_nothing_else_changes(tmp_path):
    """Two micro Guard learners on one seed, the same actions, one decision (12 ticks), the R0a arm's attacker: the
    shaped file and the frozen file. The games are the same tick for tick; the Guard's per-tick reward differs by
    1.0 x (phi_now - phi_prev) (non-zero where the nearest attacker's distance changed); the win/loss term is the frozen
    file's (+1 hold, -1 reach, else 0); the Strike side's settings are unchanged (shaping 0, not trained: the game's
    Strike reward is the negative of the Guard's, as always, and nothing trains on it)."""
    torch.manual_seed(0)
    (gs, shaped), (gf, frozen) = (_micro_learner("2v1", tmp_path / f"{k}.toml", 170401, "strike_high")
                                  for k in ("shaped", "frozen"))
    assert shaped.env.game.cfg.rewards.shaping_weight == 1.0 and frozen.env.game.cfg.rewards.shaping_weight == 0.0
    assert exploit.side_settings(gs, "strike") == exploit.side_settings(gf, "strike")
    rec_s, rec_f = _record(shaped.env), _record(frozen.env)
    actions = {a: torch.full((16, 4), 0.3) for a in shaped.env._names["guard"]}   # the same command for both
    for env, rec in ((shaped.env, rec_s), (frozen.env, rec_f)):
        _, acc, _, _, info = env.step(actions)
        rec.append({"acc": acc, "ended": info["decision_ended"].clone()})
    assert len(rec_s) == len(rec_f) == 13
    shaping_seen = 0.0
    for s, f in zip(rec_s[:-1], rec_f[:-1]):
        assert torch.equal(s["pos"], f["pos"]) and torch.equal(s["outcome"], f["outcome"])     # the same games
        terminal = (f["outcome"] == 2).float() - (f["outcome"] == 1).float()
        assert torch.equal(f["guard"][:, 0], terminal)                                        # win-only, frozen
        live = ~s["done"]
        shaping = s["phi_after"] - s["phi_prev"]
        diff = s["guard"][:, 0] - f["guard"][:, 0]
        assert torch.allclose(diff[live], 1.0 * shaping[live], atol=1e-6)
        assert torch.allclose(s["guard"][:, 0] - diff, terminal)                              # the win/loss term
        assert torch.equal(s["strike"][:, 0], -s["guard"][:, 0]) and torch.equal(f["strike"][:, 0], -f["guard"][:, 0])
        shaping_seen = max(shaping_seen, float(diff[live].abs().max()) if live.any() else 0.0)
    assert shaping_seen > 1e-4                                   # the attacker moved: the term is not zero
    ended = rec_s[-1]["ended"]
    a = next(iter(rec_s[-1]["acc"]))
    d_acc = rec_s[-1]["acc"][a][:, 0] - rec_f[-1]["acc"][a][:, 0]
    total = rec_s[-2]["phi_after"] - rec_s[0]["phi_prev"]                 # the decision's sum telescopes
    assert torch.allclose(d_acc[~ended], total[~ended], atol=1e-5)


# ================================================================================================ a micro run 0 on B
def test_a_micro_run0_runs_on_the_shaped_file_with_its_seed_and_the_info_line(tmp_path, monkeypatch):
    scratch_shared(monkeypatch, tmp_path)
    g = write(tmp_path / "gates.toml", micro_text("2v1", source=SHAPED["2v1"]))
    code = driver.main(["--run0", "--arm", "R0a", "--gates", str(g), "--run-dir", str(tmp_path / "r0a"), "--cap-h",
                        "1", "--no-videos", "--pilot-json", str(pilot_json(tmp_path))])
    assert code == 0
    out = json.loads((tmp_path / "r0a" / driver.RUN0_FILE).read_text())
    assert out["train_seed"] == 170401 and out["settings"]["shaping_weight"] == 1.0
    assert out["recipe"] == "T41 recipe with {'shaping_weight': 1.0}"
    assert [r["update"] for r in out["reads"]] == [1, 2, 3] and all(r["trained"]["n"] == MICRO_EVAL for r in out["reads"])
    assert all("train_game_length_s" in r for r in out["reads"]) and "train_game_length_s" in out
