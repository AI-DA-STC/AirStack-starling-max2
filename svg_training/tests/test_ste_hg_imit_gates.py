"""HG-I B-G1: the I gate files ``configs/ste_hg_imit/imit_{c2v1,s4v3,m4v3}_gates.toml`` (spec
ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 5 and 7 row 5): they load (``ste/imitate.load_imit_gates``), name and
pin the frozen route 1 gate file of their size, carry exactly the FILL keys the spec names, and pass the R70 scan (its
glob finds them); every file under ``configs/ste_hg/`` keeps its sha256 and its resolved config; the seed test of section
5 (the block 171xxx unused outside the spec and the new files, no seed equal to another or to 110000, 1717as included,
171606 only for the second gate I read, the start sets of the I data, the gate I reads, the F run 0 reads, the pilot reads
and L2.9's scoring starts all different). CPU only."""
from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import tomllib

import pytest

from svg_training.ste import distil, exploit, hg_imit_verdict, imitate, noise_rule

ROOT = exploit.ROOT
IMIT = ROOT / "configs" / "ste_hg_imit"
FILES = {arm: IMIT / f"imit_{name}_gates.toml" for arm, name in imitate.ARM_FILE_NAMES.items()}
HG = ROOT / "configs" / "ste_hg"
FROZEN_SHA = {
    "held12_2v1.json": "4208ffbfe2acfde5e252f3ae73d28d6c2cd4c5b4fd970e5709246ac229a7fd18",
    "held12_4v3.json": "d74b8a3506d9c92991ab69e596c08b4e98113bcbd31c8be45df46f80f389997c",
    "l29_r2v1_reference.npz": "a01ff1179d3ef24d5b158e02a85c3564f145c318807ae01909c74d9b07da5cc9",
    "l29_r4v3_reference.npz": "d59ccfa138432e257ded2a4f58b3ed9d79ae04ed6d8ca0257aa7f0685bc1c68f",
    "route1_2v1_gates.toml": "169eda2ef81c1a3e9c101fc14431bf24c6cc94446798efa8ac2737bcc313b017",
    "route1_2v1_shaped_gates.toml": "cfdcd679dafbb9563a25aaf784d7c41eccd42e49ecfb75f83e65602b3d852007",
    "route1_4v3_gates.toml": "b75c46539f07631c73213ffa82d092a72e3a57f422e4da5f23c00daaba7a8b00",
    "route1_4v3_shaped_gates.toml": "fcd3c19cf3a2668f2d9d5cbbb18e735af854dfa9a6b28458822688212bb4ea4f",
}
RESOLVED_SHA = {   # sha256 of the loader's resolved config (path left out), 2 Dec 2026
    "route1_2v1_gates.toml": "915ba76fd9e2998d3cca538d038e103e8bdc61509022d50ed72554dffa415fe9",
    "route1_2v1_shaped_gates.toml": "dbde414ec08ef0b389adfe2b6c6d7d04bfeb5a3abf4bd16544cd5e11754fc25d",
    "route1_4v3_gates.toml": "1b1e89a3550cdcb78f6e31af4ca169379b4738edca0e35596ab991aa95f36de3",
    "route1_4v3_shaped_gates.toml": "d093f56213c6544c03981bbe11cb0e52dc5e7d3aad992af19d9c711949e8e35c",
}
SCORING_SEED = 110000
F_RUN0_READ_SEED = 171502            # spec section 5: the F run 0 read starts (B-G2's F files; in the start test now)
FILLS = ["[teacher] matrix_sha256", "[fit] epochs", "[fit] hidden", "[caps] job_gpu_h"]
BLOCK = re.compile(r"\b171\d{3}\b")
ALLOWED = re.compile(r"(hg_imit|imitate\.py|TRAIN_HG_IMIT|held12_matrix|ste_hg_held_matrix|ste_hg_held_line)")


def _toml(path):
    return tomllib.loads(path.read_text())


@pytest.fixture(scope="module")
def gates():
    return {arm: imitate.load_imit_gates(p) for arm, p in FILES.items()}


def test_every_file_under_configs_ste_hg_keeps_its_sha256_and_resolved_config():
    assert sorted(p.name for p in HG.iterdir() if p.is_file()) == sorted(FROZEN_SHA)
    for name, sha in FROZEN_SHA.items():
        assert exploit.sha256_file(HG / name) == sha, name
    for name, sha in RESOLVED_SHA.items():
        d = dataclasses.asdict(exploit.load_gates(HG / name))
        d.pop("path")
        assert hashlib.sha256(json.dumps(d, sort_keys=True, default=repr).encode()).hexdigest() == sha, name


def test_the_files_load_with_their_arm_size_rule_and_base(gates):
    for arm, g in gates.items():
        size, rule = imitate.ARMS[arm]
        assert g.arm == arm and g.size == size and g["teacher"]["rule"] == rule
        base = HG / f"route1_{size}_gates.toml"
        assert g["run"]["base_gates"] == str(base.relative_to(ROOT))
        assert g["run"]["base_gates_sha256"] == FROZEN_SHA[base.name]
        assert g["teacher"]["matrix"] == f"configs/ste_hg_imit/held12_matrix_{size}.json"
        assert g["data"]["hold_ticks"] == g.base.trainer["decision_ticks"] == 12
        assert g["run"]["position_noise"] == noise_rule.NOISE_ON
    assert ("hg" in gates["C"].data) and "hg" not in gates["S"].data and "hg" not in gates["M"].data
    assert gates["C"]["hg"]["held_line"] == gates["C"].base.hg["held_line"]
    assert gates["C"]["controls"]["zero_hold_max_games"] == 50
    assert "zero_hold_max_games" not in gates["S"]["controls"]


def test_exactly_the_spec_fill_keys(gates):
    """Spec section 7 row 5: the FILL keys are the I epochs, the hidden sizes and the I caps (and the matrix pin of FILL
    step 1); nothing else is a FILL mark. Both FILL steps are done (step 1 HG-I.0, step 2 HG-I.P-I, 2 Dec 2026): no mark
    is left, each FILL key's line says FILLED, and the values are the pilots' rule outputs (the pilot.json of each
    arm's I pilot: E = 40 everywhere; [128, 128] for C and S, which passed every cell; [256, 256] for M, which passed
    none, by the larger worst-cell margin) and the lead's job caps."""
    expected = {"C": (40, [128, 128], 0.4), "S": (40, [128, 128], 2.0), "M": (40, [256, 256], 2.0)}
    for g in gates.values():
        assert imitate.unfilled(g) == []
        text = FILES[g.arm].read_text()
        assert re.findall(r'= "FILL_', text) == []
        for key in FILLS:
            table, name = key[1:].split("] ")
            body = text.split(f"[{table}]\n", 1)[1]
            line = next(l for l in body.splitlines() if l.startswith(f"{name} ="))
            assert "FILLED 2 Dec 2026" in line, (g.arm, key)
        assert (g["fit"]["epochs"], list(g["fit"]["hidden"]), g["caps"]["job_gpu_h"]) == expected[g.arm]


def test_the_files_share_one_template(gates):
    """The three files differ only in the arm's own keys (arm, size, rule, base, matrix, seeds, hard cells, K6 script,
    the pilot and job caps, the hidden sizes, C's [hg] and K6 bound)."""
    def strip(g):
        d = json.loads(json.dumps(g.data))
        for k in ("arm", "size", "base_gates", "base_gates_sha256"):
            d["run"].pop(k)
        d["teacher"].pop("rule"), d["teacher"].pop("matrix"), d["teacher"].pop("matrix_sha256")   # per size since FILL step (1)
        d.pop("seeds"), d.pop("hg", None)
        d["videos"].pop("hard_cells"), d["controls"].pop("k6_strike"), d["controls"].pop("zero_hold_max_games", None)
        d["caps"].pop("pilot_gpu_h"), d["caps"].pop("job_gpu_h"), d["fit"].pop("hidden")   # per arm since FILL step (2)
        return d
    assert strip(gates["C"]) == strip(gates["S"]) == strip(gates["M"])


def test_r70_scan_finds_and_passes_them():
    found = {p.resolve() for p in (ROOT / "configs").rglob(noise_rule.GATE_GLOB)}
    assert all(p.resolve() in found for p in FILES.values())
    assert noise_rule.scan_gate_files(ROOT) == []
    for p in FILES.values():
        assert noise_rule.scan_gate_file(p, ROOT) == []
        assert noise_rule.NOISELESS_FILES_KEY not in _toml(p)["run"]


def test_a_changed_base_or_a_wrong_seed_is_refused(tmp_path):
    text = FILES["S"].read_text()
    bad = tmp_path / "x_gates.toml"
    bad.write_text(text.replace(FROZEN_SHA["route1_4v3_gates.toml"], "0" * 64))
    with pytest.raises(ValueError, match="pins"):
        imitate.load_imit_gates(bad)
    bad.write_text(text.replace("data = 171121", "data = 171131"))
    with pytest.raises(ValueError, match="seeds.s1.data"):
        imitate.load_imit_gates(bad)
    bad.write_text(text.replace('arm = "S"', 'arm = "M"'))
    with pytest.raises(ValueError):
        imitate.load_imit_gates(bad)
    bad.write_text(FILES["C"].read_text().replace("s3 = {", "s9 = { data = 171119, fit = 171219, strike = 171719 }\ns3 = {"))
    with pytest.raises(ValueError, match="seed digits"):
        imitate.load_imit_gates(bad)


# ================================================================================================ the seed test (section 5)
def _seed_values(g) -> dict:
    """{(role, where): seed} of one file."""
    out = {}
    for key, table in g["seeds"].items():
        for purpose, v in table.items():
            out[(f"{purpose}:{g.arm}{key}", f"seeds.{key}.{purpose}")] = v
    for k in ("data_seed", "fit_seed", "read_seed"):
        out[(f"pilot.{k}", f"pilot.{k}")] = g["pilot"][k]
    for k in ("read_seed", "second_read_seed"):
        out[(f"gate_i.{k}", f"gate_i.{k}")] = g["gate_i"][k]
    out[("videos.clip_seed", "videos.clip_seed")] = g["videos"]["clip_seed"]
    return out


def test_no_seed_equals_another_or_the_scoring_starts(gates):
    """Per-seed values (data, fit, strike of each seed digit of each arm) are each used once over the three files; the
    shared seeds (pilot, gate I reads, clips) are the same in every file and differ from each other and from every
    per-seed value; none is 110000; every one is in the block 171xxx; 1717as (the Strike side) included."""
    role_value: dict = {}
    for g in gates.values():
        for (role, where), v in _seed_values(g).items():
            assert 171000 <= v < 172000 and v != SCORING_SEED, (g.arm, where, v)
            role_value.setdefault(role, set()).add(v)
    assert all(len(vals) == 1 for vals in role_value.values()), role_value
    values = [next(iter(v)) for v in role_value.values()]
    assert len(values) == len(set(values))
    assert {next(iter(v)) for r, v in role_value.items() if r.startswith("strike:")} == \
        {171710, 171711, 171712, 171713, 171720, 171729, 171721, 171722, 171723, 171730, 171739, 171731, 171732, 171733}
    assert role_value["gate_i.second_read_seed"] == {171606}


def test_the_verdict_module_seeds_equal_the_files(gates):
    """``hg_imit_verdict`` names the gate I read seeds (the second read's goes into the seed outcome): they equal every
    I file's ``[gate_i]`` values, so the module cannot drift from the files."""
    for g in gates.values():
        assert g["gate_i"]["read_seed"] == hg_imit_verdict.FIRST_READ_SEED, g.arm
        assert g["gate_i"]["second_read_seed"] == hg_imit_verdict.SECOND_READ_SEED, g.arm


def test_171606_only_for_the_second_gate_i_read(gates):
    for p in FILES.values():
        lines = [ln for ln in p.read_text().splitlines() if re.search(r"\b171606\b", ln.split("#")[0])]
        assert lines == ["second_read_seed = 171606"], (p.name, lines)


def test_the_block_is_unused_outside_the_spec_and_the_new_files():
    hits = []
    for top in ("configs", "source", "scripts", "tests", "ste_learning", "records"):
        for path in (ROOT / top).rglob("*"):
            if not path.is_file() or path.suffix not in {".py", ".toml", ".json", ".md", ".txt", ".csv"}:
                continue
            rel = str(path.relative_to(ROOT))
            if ALLOWED.search(rel):
                continue
            if BLOCK.search(path.read_text(errors="ignore")):
                hits.append(rel)
    assert hits == []


@pytest.mark.parametrize("size", ["2v1", "4v3"])
def test_the_start_sets_all_differ(gates, size):
    """The first 1,000 starts of: the gate I read (171501), the second read (171606), the F run 0 read (171502), the
    pilot read (171603) (``sweep.SweepGame``'s draw, the reads' own); round 0 of every I data seed of the size's arms
    and every round of the pilot's data (``exploit_train.TrainGame``'s draw); and L2.9's scoring starts (the base
    file's pinned start sha256): all different sha256."""
    arms = [g for g in gates.values() if g.size == size]
    g0 = arms[0]
    cfg = exploit.variant_cfg(g0.base, g0.base.run0["variant"])
    n = 1000
    shas = {"L2.9 scoring": g0.base.reference["start_sha256"]}
    for name, seed in (("gate I read", g0["gate_i"]["read_seed"]), ("second read", g0["gate_i"]["second_read_seed"]),
                       ("F run 0 read", F_RUN0_READ_SEED), ("pilot read", g0["pilot"]["read_seed"])):
        shas[name] = imitate.starts_sha_of_seed(cfg, size, n, seed, "read")
    for g in arms:
        for key, table in g["seeds"].items():
            shas[f"I data {g.arm} {key}"] = imitate.starts_sha_of_seed(
                cfg, size, n, distil.round_seed(table["data"], 0, "game"), "train")
    for r in range(len(g0["dagger"]["script_share"])):
        shas[f"pilot data round {r}"] = imitate.starts_sha_of_seed(
            cfg, size, n, distil.round_seed(g0["pilot"]["data_seed"], r, "game"), "train")
    assert len(set(shas.values())) == len(shas), shas
