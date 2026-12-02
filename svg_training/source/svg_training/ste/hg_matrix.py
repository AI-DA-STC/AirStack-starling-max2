"""HG-I B12x: the held-12 matrix, its candidates, its teachers and its committed file (spec
ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 2, 5 and 7 step 1; FROZEN for the build at 344907a6). The matrix
job is ``scripts/ste_hg_held_line.py --matrix`` (task HG-I.0); this module holds the rules it applies and the reader
of its file, so the imitation code (B-I1, ``ste/imitate.py``) and the gate files (B-G1) read the teachers from the
committed file through the same code. Pure functions of counts: no game is played here.

**Candidates (spec section 2, the inclusion rule, computed from L2.9's closed-loop cells).** The height scripts
(``height_guards``: the Guard scripts of ``opponents/height_scripts.HEIGHT_SCRIPTS``, in that order: guard_mirror_z,
guard_mark_edge_z, guard_field_z) are always candidates. A parent script (any other Guard script of the gate file's
``[players] guards``) is a candidate when, in at least one cell of the gated set, its closed-loop hold count is the
best of all ``[players] guards`` or within ``WITHIN_GAMES`` = 50 games of it (50 admitted, 51 not). Candidate order
(used for ties): the height scripts, then the admitted parents in ``parent_order``: first the parents of the height
scripts in the height scripts' order (guard_mirror, guard_mark_edge, guard_field), then the other Guard scripts in
``opponents/scripted.REGISTRY`` order. One candidate set and order per size, for every arm. MEASURED on L2.9's
reference: 2v1 admits guard_mirror, guard_mark_edge, guard_field (strike_flank: 987, 998, 990 against 1000); 4v3 none.

**Teachers (spec section 2, computed by code from the held-12 counts, never typed).**
- S rule (arm C at 2v1, arm S at 4v3): the maximin over the candidates of the worst held-12 hold over the gated set,
  ``sweep._maximin`` (L2.9's tie rule: the higher worst Wilson 95 % lower bound, then candidate order).
- M rule (arm M, 4v3 only): per gated cell, the candidate with the highest held-12 hold (ties: candidate order). When it
  gives the S teacher in every cell, M is S (``m_is_s`` true; arm m4v3 = null) and M does not run.

**The matrix file** (``configs/ste_hg_imit/held12_matrix_<size>.json``: the job's ``results.json`` of record committed
byte for byte, pinned by sha256 in the HG-I gate files). JSON object, ``FORMAT`` 1:

- ``kind`` = "hg_held_matrix" (``MATRIX_KIND``; never B12's "hg_held_line", so neither file can stand for the other),
  ``format`` = 1, ``complete`` true (written last), ``of_record`` (true only for every one of the reference's starts,
  ``eval_games``, at ``decision_ticks``, noise on, every control PASS), ``synthetic`` (true only in test fixtures).
- Provenance, as B12's file: ``what``, ``simulator``, ``size`` ("2v1" / "4v3"), ``games`` (games a cell),
  ``hold_ticks`` (12), ``device``, ``position_noise`` ("on"), ``noise_label``, ``gates_sha256``, ``gate_file``,
  ``reference_sha256``, ``start_sha256``, ``reference_label``, ``game`` {``file``, ``sha256``}, ``ticks_cap``,
  ``machine`` (``gpu``, ``torch``, ``python``: never the host name, which can carry a user name; the run's
  ``results.json`` is then committed byte for byte under the privacy rule, and the reader refuses a ``host`` key),
  ``code``, ``effective_s``, ``cap_h``.
- ``gated_set``: the Strike scripts of the gated set, in the gate file's ``[hg] gated_set`` order.
- ``inclusion``: {``within_games``: 50, ``rule``: text, ``closed_best``: {strike: {``k``, ``n``, ``guards``: the
  scripts at the best count}}, ``parents``: {parent: {``admitted``, ``cells``: the gated scripts where it is within}}}.
- ``candidates``: [{``guard``, ``kind`` ("height" or "parent"), ``why``}], in candidate order.
- ``controls``: {name: {``status``, ``phase``, ``detail``}}: the hold-1 band control (``ctl_hold1_band``) and the
  plumbing controls of both batches; every one PASS in a committed file.
- ``cells``: candidate-major (``matrix_cells``: for each candidate in order, each gated script in order), each
  {``guard``, ``strike``, ``roles``, ``closed`` (the reference's closed-loop holds), ``hold1`` (hold 1 with ``band``,
  ``k_ref``, ``status``), ``held`` (held ``hold_ticks`` ticks), ``held_minus_closed``, ``held_v_hold1``}; every count
  {``k``, ``n``, ``rate``, ``ci``} (holds of ``n`` = ``games`` games, Wilson 95 %).
- ``teachers`` (``pick_teachers`` of the ``held`` counts; the reader recomputes and refuses a mismatch):
  {``rule``: text, ``maximin``: {``guard``, ``worst_strike``, ``worst_k``, ``n``, ``worst_ci_low``}, ``per_cell``:
  {strike: {``guard``, ``k``, ``n``}}, ``m_is_s``, ``worst_of``: {candidate: {``strike``, ``k``, ``n``}} (each
  candidate's worst held cell, INFO), ``arms``: 2v1 {"c2v1": guard}; 4v3 {"s4v3": guard, "m4v3": {strike: guard} or
  null when M is S}}.

Reading it: ``load_matrix(path, sha256, gates)`` checks the pin and the document (``matrix_problems``), then
``teacher(doc, arm, strike)`` gives an arm's teacher (for m4v3 the teacher of the game's gated Strike script). Test
fixtures in this format: ``tests/ste_hg_imit_held12_matrix_{2v1,4v3}_synthetic.json`` (synthetic, not of record).
Training simulator, tier 1: "observed in the training simulator"."""
from __future__ import annotations

import json
from pathlib import Path

from ..core.metrics import wilson_interval
from ..opponents import scripted
from ..opponents.height_scripts import HEIGHT_SCRIPTS
from . import sweep

MATRIX_KIND = "hg_held_matrix"
FORMAT = 1
WITHIN_GAMES = 50                  # spec section 2: a parent within 50 games of the closed-loop best is a candidate
HEIGHT, PARENT = "height", "parent"
ARMS = {"2v1": ("c2v1",), "4v3": ("s4v3", "m4v3")}      # spec section 5: C at 2v1; S and M at 4v3
S_ARM = {"2v1": "c2v1", "4v3": "s4v3"}
M_ARM = "m4v3"
INCLUSION_RULE = ("a height script is always a candidate; a parent script is one when, in any gated cell, its "
                  f"closed-loop hold count is the best of every Guard script or within {WITHIN_GAMES} games of it "
                  "(spec section 2)")
TEACHER_RULE = ("S/C: the maximin of the worst held-12 hold over the gated set (sweep._maximin: ties to the higher "
                "worst Wilson lower bound, then candidate order); M: per gated cell the highest held-12 hold (ties: "
                "candidate order); M is S when it gives the S teacher in every cell (spec section 2)")


def machine_block(machine: dict) -> dict:
    """The matrix file's ``machine``: the run's machine record without its host name (privacy rule; QC of B12x)."""
    return {k: v for k, v in machine.items() if k != "host"}


# ================================================================================================ candidates
def height_guards(guards: list[str]) -> list[str]:
    """The height Guard scripts among ``guards``, in ``HEIGHT_SCRIPTS`` order."""
    return [name for name in HEIGHT_SCRIPTS if name.startswith("guard_") and name in guards]


def parent_order(guards: list[str]) -> list[str]:
    """The parent scripts among ``guards`` (every Guard script that is not a height script), in candidate order: the
    parents of the height scripts in the height scripts' order, then the rest in ``scripted.REGISTRY`` order (then, for
    a name in neither, ``guards`` order)."""
    name_of = {cls: name for name, cls in scripted.REGISTRY.items()}
    heights = set(height_guards(guards))
    first = [name_of[HEIGHT_SCRIPTS[z].PARENT] for z in height_guards(guards)]
    order = list(dict.fromkeys([*first, *scripted.REGISTRY, *guards]))
    return [g for g in order if g in guards and g not in heights]


def inclusion(closed: dict, guards: list[str], gated: list[str], within: int = WITHIN_GAMES) -> dict:
    """The candidates of a size from the closed-loop counts ``closed`` {(guard, strike): (holds, games)} over
    ``guards`` (the gate file's ``[players] guards``) x ``gated``. Returns {"candidates": [{guard, kind, why}],
    "inclusion": {within_games, rule, closed_best, parents}} (the module docstring)."""
    best = {}
    for s in gated:
        k = max(int(closed[(g, s)][0]) for g in guards)
        best[s] = {"k": k, "n": int(closed[(guards[0], s)][1]), "guards": [g for g in guards
                                                                             if int(closed[(g, s)][0]) == k]}
    parents = {}
    for p in parent_order(guards):
        cells = [s for s in gated if best[s]["k"] - int(closed[(p, s)][0]) <= within]
        parents[p] = {"admitted": bool(cells), "cells": cells}
    cands = [{"guard": z, "kind": HEIGHT, "why": "height script (always a candidate)"} for z in height_guards(guards)]
    for p, info in parents.items():
        if info["admitted"]:
            text = ", ".join(f"{s} {int(closed[(p, s)][0])} v best {best[s]['k']}" for s in info["cells"])
            cands.append({"guard": p, "kind": PARENT, "why": f"parent within {within} games of the best: {text}"})
    return {"candidates": cands,
            "inclusion": {"within_games": int(within), "rule": INCLUSION_RULE, "closed_best": best,
                          "parents": parents}}


def reference_inclusion(gates, ref) -> dict:
    """``inclusion`` from an HG gate file's reference (L2.9's closed-loop cells, the run variant's reference cells)."""
    from . import exploit                      # imported here: exploit is large and imports much
    rv = exploit.ref_variant(gates, gates.verdict["order"][0])
    guards, gated = list(gates.players["guards"]), exploit.hg_gated_set(gates)
    closed = {}
    for g in guards:
        for s in gated:
            c = exploit.counts(ref.cell(rv, g, s))
            closed[(g, s)] = (c["holds"], c["games"])
    return inclusion(closed, guards, gated)


def role_of(candidate: dict) -> str:
    return f"teacher candidate ({candidate['kind']}: {candidate['why']})"


def matrix_cells(candidates: list[str], gated: list[str]) -> list[tuple[str, str]]:
    """The matrix's cells, candidate-major: each candidate in order against each gated script in order."""
    return [(g, s) for g in candidates for s in gated]


# ================================================================================================ teachers
def _low(k: int, n: int) -> float:
    return float(wilson_interval(int(k), int(n))[0])


def pick_teachers(held: dict, candidates: list[str], gated: list[str], size: str) -> dict:
    """The teachers of ``size`` from the held counts ``held`` {(candidate, strike): (holds, games)} (the module
    docstring's ``teachers``). ValueError for a size without arms."""
    if size not in ARMS:
        raise ValueError(f"size {size!r}: the HG-I arms are at {sorted(ARMS)} only (spec section 5)")
    rows = [{"guard": g, "strike": s, "holds": int(held[(g, s)][0]),
             "hold_ci": list(wilson_interval(int(held[(g, s)][0]), int(held[(g, s)][1])))}
            for g in candidates for s in gated]
    _, s_teacher = sweep._maximin(rows, "holds", "hold_ci", "guard", "strike", list(candidates))
    worst_of = {}
    for g in candidates:
        s = min(gated, key=lambda x: (int(held[(g, x)][0]), gated.index(x)))        # ties to the earlier gated script
        worst_of[g] = {"strike": s, "k": int(held[(g, s)][0]), "n": int(held[(g, s)][1])}
    w = worst_of[s_teacher]
    per_cell = {}
    for s in gated:
        g = max(candidates, key=lambda c: (int(held[(c, s)][0]), -candidates.index(c)))
        per_cell[s] = {"guard": g, "k": int(held[(g, s)][0]), "n": int(held[(g, s)][1])}
    m_is_s = all(c["guard"] == s_teacher for c in per_cell.values())
    arms = {S_ARM[size]: s_teacher}
    if M_ARM in ARMS[size]:
        arms[M_ARM] = None if m_is_s else {s: c["guard"] for s, c in per_cell.items()}
    return {"rule": TEACHER_RULE,
            "maximin": {"guard": s_teacher, "worst_strike": w["strike"], "worst_k": w["k"], "n": w["n"],
                        "worst_ci_low": min(_low(*held[(s_teacher, s)]) for s in gated)},
            "per_cell": per_cell, "m_is_s": bool(m_is_s), "worst_of": worst_of, "arms": arms}


def teachers_of_doc(doc: dict) -> dict:
    """``pick_teachers`` recomputed from a matrix document's cells."""
    held = {(c["guard"], c["strike"]): (int(c["held"]["k"]), int(c["held"]["n"])) for c in doc["cells"]}
    return pick_teachers(held, [c["guard"] for c in doc["candidates"]], list(doc["gated_set"]), doc["size"])


def teacher(doc: dict, arm: str, strike: str | None = None) -> str:
    """The teacher of ``arm`` in a (checked) matrix document; for m4v3 the teacher of the gated Strike script
    ``strike``. ValueError for an arm of another size, M when M is S, or a Strike script outside the gated set."""
    arms = doc["teachers"]["arms"]
    if arm not in arms:
        raise ValueError(f"arm {arm!r} is not an arm of the {doc['size']} matrix (arms {sorted(arms)})")
    if arm != M_ARM:
        return arms[arm]
    if arms[arm] is None:
        raise ValueError("M is S in this matrix (the M rule gives the S teacher in every cell): M does not run "
                         "(spec section 2)")
    if strike is None or strike not in arms[arm]:
        raise ValueError(f"m4v3's teacher needs a Strike script of the gated set {list(arms[arm])}, got {strike!r}")
    return arms[arm][strike]


# ================================================================================================ the file
def _games_ok(c: dict, games) -> bool:
    h = c.get("held")
    return (isinstance(h, dict) and h.get("n") == games and isinstance(h.get("k"), int)
            and not isinstance(h.get("k"), bool) and 0 <= h["k"] <= games)


def matrix_problems(doc: dict, gates=None, of_record: bool = True) -> list[str]:
    """Why ``doc`` is not a usable matrix file ([] when it is): its kind, format, complete, every control PASS, noise
    on, a size with arms, the candidates and cells in the rule's shape and order, every held count k of the file's
    games, the teachers equal to ``teachers_of_doc``; with ``of_record``, ``of_record`` true; with ``gates`` (the HG
    gate file the job read), its size, games (``eval_games``), hold (``decision_ticks``), reference and starts, game
    file, gated set, and the candidates the inclusion rule gives from its reference."""
    out = []
    if doc.get("kind") != MATRIX_KIND:
        out.append(f"kind {doc.get('kind')!r} is not {MATRIX_KIND!r} (scripts/ste_hg_held_line.py --matrix)")
    if doc.get("format") != FORMAT:
        out.append(f"format {doc.get('format')!r} is not {FORMAT}")
    if doc.get("complete") is not True:
        out.append("the file is not complete")
    if of_record and doc.get("of_record") is not True:
        out.append("of_record is not true (not the run of record: 1,000 games a cell, held 12, noise on, controls "
                   "PASS)")
    bad = [k for k, v in (doc.get("controls") or {}).items() if not isinstance(v, dict) or v.get("status") != "PASS"]
    if bad or not doc.get("controls"):
        out.append(f"control(s) not PASS: {bad or 'none recorded'}")
    if "host" in (doc.get("machine") or {}):
        out.append("machine records a host name: the committed file carries none (privacy rule; machine_block)")
    if doc.get("position_noise") != "on":
        out.append(f"position_noise {doc.get('position_noise')!r}: the matrix plays noise-on games only (R70)")
    size = doc.get("size")
    if size not in ARMS:
        out.append(f"size {size!r} has no HG-I arm (sizes {sorted(ARMS)})")
    games = doc.get("games")
    if not isinstance(games, int) or isinstance(games, bool) or games < 1:
        out.append(f"games {games!r} is not a game count")
    gated = doc.get("gated_set")
    cands = doc.get("candidates")
    shape_ok = isinstance(gated, list) and bool(gated) and isinstance(cands, list) and bool(cands)
    if not shape_ok:
        out.append("gated_set and candidates must be non-empty lists")
    else:
        names = [c.get("guard") for c in cands if isinstance(c, dict)]
        kinds = [c.get("kind") for c in cands if isinstance(c, dict)]
        if len(names) != len(cands) or len(set(names)) != len(names) or any(k not in (HEIGHT, PARENT) for k in kinds):
            out.append("candidates: each {guard, kind, why} once, kind height or parent")
        elif kinds != sorted(kinds, key=lambda k: k != HEIGHT):
            out.append("candidates: the height scripts come first (candidate order)")
        cells = doc.get("cells") or []
        got = [(c.get("guard"), c.get("strike")) for c in cells if isinstance(c, dict)]
        if got != matrix_cells(names, gated):
            out.append(f"cells are not the candidates x gated set in candidate order ({len(got)} cells, "
                       f"{len(names) * len(gated)} expected)")
        off = [f"{c.get('guard')} v {c.get('strike')}" for c in cells if not _games_ok(c, games)]
        if off:
            out.append(f"cell(s) whose held count is not k of the file's {games!r} games (n = games, 0 <= k <= n): "
                       f"{off}")
        if not out and size in ARMS:
            if doc.get("teachers") != teachers_of_doc(doc):
                out.append("teachers differ from the rule's picks recomputed from the held counts")
    if gates is not None:
        out += _gate_problems(doc, gates)
    return out


def _gate_problems(doc: dict, gates) -> list[str]:
    from . import exploit
    out = []
    want = {"size": gates.run["size"], "games": int(gates.run["eval_games"]),
            "hold_ticks": int(gates.trainer["decision_ticks"]), "reference_sha256": gates.reference["sha256"],
            "start_sha256": gates.reference["start_sha256"], "gated_set": exploit.hg_gated_set(gates)}
    out += [f"{k} {doc.get(k)!r}, the gate file needs {v!r}" for k, v in want.items() if doc.get(k) != v]
    games = {(g.file, g.sha256) for g in gates.games.values()}
    got = doc.get("game") or {}
    if (got.get("file"), got.get("sha256")) not in games:
        out.append(f"game {got!r} is not a [games] file of the gate file")
    ref = exploit.load_reference(exploit.ROOT / gates.reference["file"])
    rule = reference_inclusion(gates, ref)["candidates"]
    if [(c.get("guard"), c.get("kind")) for c in doc.get("candidates") or []] != [(c["guard"], c["kind"])
                                                                                   for c in rule]:
        out.append(f"candidates {[c.get('guard') for c in doc.get('candidates') or []]} are not the inclusion rule's "
                   f"from the gate file's reference {[c['guard'] for c in rule]}")
    return out


def load_matrix(path: str | Path, sha256: str | None = None, gates=None, of_record: bool = True) -> dict:
    """A matrix file, read and checked: ValueError when it is missing, has another sha256 than ``sha256`` (when
    given), or ``matrix_problems`` finds anything."""
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"the matrix file {path} is missing")
    if sha256 is not None:
        from . import exploit
        got = exploit.sha256_file(path)
        if got != sha256:
            raise ValueError(f"the matrix file {path} has sha256 {got}, pinned {sha256}")
    doc = json.loads(path.read_text())
    problems = matrix_problems(doc, gates=gates, of_record=of_record)
    if problems:
        raise ValueError(f"the matrix file {path} is not usable: " + "; ".join(problems))
    return doc
