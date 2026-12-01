"""STE task L2.8a Position noise on by default (owner ruling R70 point 1, 1 Dec 2026: "noise only in gated runs; unit
tests stay noiseless"; task plan ste_learning/drafts/HG_TASK_PLAN.md, "L2.8a").

The rule: every run with a gate file plays a game file whose ``[estimate_error]`` is on (tier 1's position noise). A
gated run without noise says so in its gate file (``[run] position_noise = "noiseless"``) and is labelled
:data:`NOISELESS_LABEL`, INFO only.

- :func:`game_file_noise_on`: a game file has the position noise on. Tier 1 (backend "fitted"): ``[estimate_error]
  enabled = true`` and ``pos_sigma_m`` above 0. Tier 2 (backend "physics", Isaac Lab, which refuses ``[estimate_error]``,
  ``core/game_config.py``): a position sigma (``state_error_pos*``, not a tau) above 0 in its physics parameter file
  (``[starling_layer] physics_params``, the code default when absent, resolved from ``svg_training/``); a velocity or
  attitude sigma alone is not position noise, as in tier 1 (lead's addition, L2.10 spec review, and review round 1).
- :func:`is_game_file`: a TOML table is a game file (it has ``[game]`` and ``[arena]``).
- :func:`scan_gate_files`: the scan of rule item 4 (``tests/test_r70_noise_default.py``): every ``*gates*.toml`` under
  ``configs/`` and every gate file they name. The pre-R70 files (:data:`FROZEN_GATE_FILES`) must be unchanged; every
  other gate file must say ``[run] position_noise``; every string ending in ".toml" anywhere in it is resolved from
  ``svg_training/`` and the scan FAILS CLOSED on one that does not resolve or does not read; with "on" every game file
  it reaches must have the noise on, unless ``noiseless_game_files`` lists its ``[games]`` name or its path (a gate
  file format without ``[games]`` lists paths). A
  named gate file is scanned as a gate file; a FROZEN gate file named by another is also followed under the naming
  file's rule (its own [games] names do not count; list its noiseless files by path); any other named TOML (cells,
  parameters) is followed under the naming gate file's rule. A sweep-format gate file (``[groups]`` and ``[shortlist]``) must also load (``ste/sweep.py``).
"""
from __future__ import annotations

import fnmatch
import hashlib
import tomllib
from pathlib import Path

from ..core.game_config import StarlingLayerCfg
from . import shared

POSITION_NOISE_KEY = "position_noise"          # [run] position_noise, optional in a sweep gate file (ste/sweep.py)
NOISELESS_FILES_KEY = "noiseless_game_files"   # [run]: [games] names or file paths a "on" file may still play
NOISE_ON, NOISELESS = "on", "noiseless"
POSITION_NOISE_VALUES = (NOISE_ON, NOISELESS)
GATE_GLOB = "*gates*.toml"                     # a gate file's name (the scan's glob and a named file's test)
TOML_SUFFIX = ".toml"
GAMES_TABLE = "games"
ROOT = shared.PACKAGE_DIR.parents[2]           # svg_training/: game and parameter paths resolve from here
STARLING_TABLE, PHYSICS_BACKEND = "starling_layer", "physics"
STATE_ERROR_POS_PREFIX, TAU_MARK = "state_error_pos", "_tau_"   # tier 2's position error sigma (its tau is not noise)
DEFAULT_PHYSICS_PARAMS = StarlingLayerCfg().physics_params      # an absent physics_params reads the code default
GAMES_FILE_PATH_LEN = 3                        # games.<name>.file: the key path of a [games] entry's file
NOISELESS_LABEL = "noiseless (R70): INFO only"


# The gate files under configs/ that existed before R70 (commit 87defebb, 1 Dec 2026), by path from svg_training/ and the
# sha256 of their bytes: they keep loading without ``position_noise`` (run before the rule, or written for it). A frozen
# file that changes, or any other gate file, falls under the rule (tests/test_r70_noise_default.py).
FROZEN_GATE_FILES = {
    "configs/ste_l011/cuda_smoke_gates.toml": "b51cb9ce6bfaf1a78f8e98a0fa6afc943f0d20034173868b82fdf7bee9628b05",
    "configs/ste_l011/gates.toml": "8bfbc2cb8f1d6551fb3060bc750c24f9b2220ebafb19fcd44e9e3baa1c24e5d4",
    "configs/ste_l012/gates.toml": "6e2e606053a593185480f8671c406625dc844002395801023005945f58cfbc5b",
    "configs/ste_l012/smoke_gates.toml": "e5bf5edef096346c66ea29058dac82496b0e4cf05a6f87977dd7c9505e6a88c4",
    "configs/ste_l012b/gates.toml": "ace5e18d77c214ca0a3e31d3613a20c3291e0f873ff6d1c5b90b8fec246fb592",
    "configs/ste_l012b/screen_gates.toml": "881375f054a78ae33c7fd330e271a4e3b27a0a1cf3d58eca4b893cdca8ce2479",
    "configs/ste_l012c/guard_gates.toml": "b52dcc23580640c7a9d5a99f95e523eaa9c21b00125e3ff56172f6a5210d4c81",
    "configs/ste_l012c/strike_gates.toml": "362b9126cab72a20577bd12508d3a8f2f9008a75847ea6c1f2f79d6f340dfee9",
    "configs/ste_l013/gates.toml": "db4f9bf34aa815358f052de41109a2bf9c88bd237d1c0c6fbb8cef3eccf98871",
    "configs/ste_l013/smoke_gates.toml": "930564dab2e9263d51331d070e8f9214eac00baf33f29ccf09d0a4a14d8dd4bb",
    "configs/ste_l02/gates.toml": "9475a9333990e3fdf867d349fa719a36e5b899ae505824319deaef46d2200877",
    "configs/ste_l02/smoke_gates.toml": "b96d3a7ea70b57531d35e57c17537771f489a67115c58761ca0ec19242d8b38e",
    "configs/ste_l03/gates.toml": "cdbaffb01b6a3f0cb1d0892993edf03b3aa2e22fa6761431fc25d275c98a799c",
    "configs/ste_l1/l110_gates.toml": "ae597e378a475abfff2196a993a29ea664258ae76be324263a2738ed9906ddc0",
    "configs/ste_l1/l111_strike_gates.toml": "84aea8592800f0d3fc205bbf879df9252ce3b6775fe3515b070d73ae9df80ef0",
    "configs/ste_l1/l113_gates.toml": "e602a4e68553f80e28dca728c6794dd7eec980dc4a33ed176c311516482cfa13",
    "configs/ste_l1/l19_gates.toml": "9c029096f703ae19938f0a04c500a8ac9acd3a773a34116489b5508de9555fba",
    "configs/ste_l1/l19_screen_gates.toml": "fd79fd861e9f32bddf6ad3ddb317286b20109213e09ee685da8642f82c9ecef1",
    "configs/ste_l2/l25_screen_gates.toml": "bc5a585dcdc49ef2dac711cf4af1d7d661a1dffef9abe914702edf83ecca02ba",
    "configs/ste_l2/l26_gates.toml": "7cf3fd28ced129f89982e44ebacd8568029fa33c0ba7bafd8a9789f033579a35",
    "configs/ste_l2/optb_1p15_screen_gates.toml": "a69ae50eeda9456cf4fea80307a3f20835f1fe60888350d9fe1b8a651762b0d6",
    "configs/ste_l2/ratio_t70_replay_gates.toml": "7ada6b39042b56b21ddf748240e64610c235efeea1d5205027a69eeee1e71225",
    "configs/ste_l2/ratio_test_gates.toml": "ef1ae046374294b356ba1aa2bda07d709d7d6b5f2caeb48aa3f5f92ac9b2a9c5",
    "configs/ste_l3/skills_gates.toml": "e16e77298833ca1a74b8154a175f88fe5b71f87c9559e565994db1a881060f5e",
    "configs/ste_l3/skills_poolonly_gates.toml": "37e7dff182e5bb97e018f1ebe4a5cfaae9176b6a84a7e45e231bfcd5f4d18b19",
    "configs/ste_l3/velocity_gates.toml": "c3c9c84845d65b42b80713f1d901fe6ee30f98e173ce3914a374a5bd43b986ba",
    "configs/ste_l3/velocity_poolonly_gates.toml": "0a1314e742cde46f03289422b7b417660fe2ed080d5860794adecb9c9329da64",
    "configs/ste_ls1/distil_gates.toml": "5cce1245052f2e9ef87d6a3c83d2301f1161100ed818224b932b0248735ee6bb",
    "configs/ste_ls1/distil_gates_1p15.toml": "6563b24bcc6b98d1464cbcc17c33ae0f120dd58839490d1f33ae02b5fbd5c24d",
    "configs/ste_ls1/heads_gates.toml": "ab7690ecb30d66f27a83c36388ba349cc881e7bac48be408bdfb298e6056502a",
    "configs/ste_ls1/heads_gates_1p15.toml": "84756670b83999ead23508a577e6fde7dc9f528fc3a3225db37eebe3670c2759",
    "configs/ste_ls1/skills_gates_1p15.toml": "9d5bcf923fc425b3794d8b80120ddae9c7aa53523a01fcb57a261f09445a365b",
    "configs/ste_ls1/skills_seed1_gates_1p15.toml": "2a59bb759d9074148f2ea924a373114ea6e9c3efbdbf4d66650006c448884d32",
    "configs/ste_ls1/skills_seed2_gates.toml": "af81761bc3fbb7674d8c8216659a12f6626fc05704a8d91a50e793b076342bc6",
    "configs/ste_ls1/skills_seed2_gates_1p15.toml": "3a9d4b8a0101721ca08a1e01f109b33887b4ac5e75008f952f3654900dfa90aa",
}


def is_game_file(table: dict) -> bool:
    """A complete game file (``core/game_config.load_game_cfg``) has ``[game]`` and ``[arena]``."""
    return isinstance(table, dict) and isinstance(table.get("game"), dict) and isinstance(table.get("arena"), dict)


def game_noise(table: dict, root: Path = ROOT) -> tuple[bool, str | None]:
    """(noise on, problem). Tier 1: ``[estimate_error]`` enabled with ``pos_sigma_m`` above 0. Tier 2 (``[starling_layer]
    backend = "physics"``): a ``state_error_pos*`` sigma (not a ``_tau_`` key) above 0 anywhere in the physics parameter
    file (``physics_params``, else the code default); a parameter file that does not resolve or read is a problem (the
    scan fails closed)."""
    starling = table.get(STARLING_TABLE) if isinstance(table, dict) else None
    if isinstance(starling, dict) and starling.get("backend") == PHYSICS_BACKEND:
        params = starling.get("physics_params", DEFAULT_PHYSICS_PARAMS)
        data, _ = _read(Path(root) / params) if isinstance(params, str) else (None, None)
        if data is None:
            return False, f"its physics parameter file {params} does not resolve or read (R70 scan fails closed)"
        return any(_number(v) and v > 0 for k, v in _items(data) if k.startswith(STATE_ERROR_POS_PREFIX)
                   and TAU_MARK not in k), None
    err = table.get("estimate_error") if isinstance(table, dict) else None
    if not isinstance(err, dict) or err.get("enabled") is not True:
        return False, None
    sigma = err.get("pos_sigma_m", 0)
    return _number(sigma) and sigma > 0, None


def game_file_noise_on(table: dict, root: Path = ROOT) -> bool:
    """True when the game file has position noise (:func:`game_noise`); absent, disabled, a zero sigma or an unreadable
    physics parameter file is noiseless."""
    return game_noise(table, root)[0]


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _items(table: dict):
    """Every (key, value) of a TOML table, nested tables included."""
    for k, v in table.items():
        if isinstance(v, dict):
            yield from _items(v)
        else:
            yield k, v


def toml_strings(value, path: tuple = ()) -> list[tuple[tuple, str]]:
    """Every string ending in ".toml" anywhere in a TOML value (tables, arrays, nested), with its key path."""
    if isinstance(value, dict):
        return [hit for k, v in value.items() for hit in toml_strings(v, path + (k,))]
    if isinstance(value, list):
        return [hit for i, v in enumerate(value) for hit in toml_strings(v, path + (i,))]
    return [(path, value)] if isinstance(value, str) and value.endswith(TOML_SUFFIX) else []


def _where(path: tuple) -> str:
    return ".".join(str(p) for p in path)


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


def _read(path: Path) -> tuple[dict | None, str | None]:
    try:
        return tomllib.loads(path.read_text()), None
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        return None, f"{type(err).__name__}: {err}"


def scan_gate_files(root: Path, folder: Path | None = None, frozen: dict | None = None) -> list[str]:
    """Rule item 4 on every ``*gates*.toml`` under ``folder`` (default ``root/configs``) and every gate file they name;
    paths resolve from ``root`` (``svg_training/``). ``frozen``: path from ``root`` -> sha256 (default
    :data:`FROZEN_GATE_FILES`). Returns one line per problem; an empty list is a pass."""
    root = Path(root)
    frozen = FROZEN_GATE_FILES if frozen is None else frozen
    problems = [f"{rel}: a frozen pre-R70 gate file is missing" for rel in sorted(frozen) if not (root / rel).is_file()]
    return problems + _scan(sorted((Path(folder) if folder is not None else root / "configs").rglob(GATE_GLOB)), root,
                            frozen)


def scan_gate_file(path: Path, root: Path, frozen: dict | None = None) -> list[str]:
    """Rule item 4 on one gate file and the gate files it names (the driver's pre-flight for a gate file that says
    ``position_noise``); a frozen file is checked by its sha256 only."""
    return _scan([Path(path)], Path(root), FROZEN_GATE_FILES if frozen is None else frozen)


def _scan(todo: list[Path], root: Path, frozen: dict) -> list[str]:
    problems: list[str] = []
    seen: set[Path] = set()
    while todo:
        path = todo.pop(0)
        if path.resolve() in seen:
            continue
        seen.add(path.resolve())
        rel = _rel(path, root)
        if rel in frozen:
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            if sha != frozen[rel]:
                problems.append(f"{rel}: a frozen pre-R70 gate file changed (sha256 {sha}, frozen {frozen[rel]})")
            continue
        problems += _scan_gate(path, rel, root, todo, frozen)
    return problems


def _scan_gate(path: Path, rel: str, root: Path, todo: list[Path], frozen: dict) -> list[str]:
    data, err = _read(path)
    if data is None:
        return [f"{rel}: cannot be read as TOML ({err})"]
    run = data.get("run") if isinstance(data.get("run"), dict) else {}
    noise = run.get(POSITION_NOISE_KEY)
    problems = []
    if noise is None:
        problems.append(f'{rel}: no [run] {POSITION_NOISE_KEY} (R70: every gate file written after R70 says "on" or '
                        f'"noiseless")')
    elif noise not in POSITION_NOISE_VALUES:
        problems.append(f"{rel}: [run] {POSITION_NOISE_KEY} must be one of {POSITION_NOISE_VALUES}, got {noise!r}")
    quiet = run.get(NOISELESS_FILES_KEY, [])
    quiet = set(quiet) if isinstance(quiet, list) else set()
    followed: set[Path] = set()
    stack = [(key, s, None) for key, s in toml_strings(data)]
    while stack:
        key, s, via = stack.pop(0)
        where = _where(key) if via is None else f"{via} -> {_where(key)}"
        target = root / s
        if not target.is_file():
            problems.append(f"{rel}: {where} names {s}, which does not resolve from svg_training/ (R70 scan fails "
                            f"closed)")
            continue
        table, err = _read(target)
        if table is None:
            problems.append(f"{rel}: {where} names {s}, which cannot be read as TOML ({err})")
            continue
        if is_game_file(table):
            name = key[1] if via is None and len(key) == GAMES_FILE_PATH_LEN and key[0] == GAMES_TABLE else None
            on, trouble = game_noise(table, root)
            if noise == NOISE_ON and not on and name not in quiet and s not in quiet:
                problems.append(f"{rel}: game file {s} ({where}): {trouble}" if trouble else
                                f"{rel}: game file {s} ({where}) has no position noise and its [games] name is not in "
                                f"[run] {NOISELESS_FILES_KEY} (R70)")
        elif fnmatch.fnmatch(target.name, GATE_GLOB) and _rel(target, root) not in frozen:
            todo.append(target)                      # scanned as a gate file in its own right
        elif target.resolve() not in followed:       # a frozen gate file, cells, parameters: under this file's rule
            if fnmatch.fnmatch(target.name, GATE_GLOB):
                todo.append(target)                  # a frozen gate file also gets its own sha256 check
            followed.add(target.resolve())
            stack += [(k, x, where) for k, x in toml_strings(table)]
    if "groups" in data and "shortlist" in data:     # the sweep format: its own checks too (ste/sweep.py load_gates)
        from . import sweep
        try:
            sweep.load_gates(path)
        except (OSError, ValueError, KeyError, TypeError) as err:
            problems.append(f"{rel}: the sweep gate file does not load ({err})")
    return problems
