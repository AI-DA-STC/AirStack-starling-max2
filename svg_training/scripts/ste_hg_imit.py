#!/usr/bin/env python
"""HG-I B-I2: the imitation driver of the route 1 height guard (R73 option 1; spec
ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 2, 3, 5, 6 and 7 row 4). One arm, one seed: the controls on L2.9's
starts, the DAgger rounds (collect, fit), the gate I read, the 2-D clips, the verdict. Logic in ``ste/imitate.py`` and
``ste/hg_imit_verdict.py``.

    ste_hg_imit.py --gates configs/ste_hg_imit/imit_<arm>_gates.toml --run-dir runs/<date>_ste_hgi_<arm>_s<s>
                   --cap-h <H> --seed-digit <s> [--second-read --first-results <run 0 seed's results.json>]
                   [--device cuda|cpu] [--expect-gates-sha256 <hex>] [--allow-code-change]
    ste_hg_imit.py --gates ... --run-dir runs/<date>_ste_hgi_pilot_<arm> --cap-h <H> --pilot

Order (one checkpoint after each step; the same command resumes at the step it stopped in):

1. Controls (spec section 6), one batch on L2.9's starts (the base gate file's reference, ``[controls] games``): K1-r
   (BEST_<size> closed loop v the gated set, B11's band), K1-h (the arm's teacher held 12 ticks, ``exploit.HeldPlayer``,
   v the committed held-12 counts of the B12x matrix, B11's band), K6 (the untrained zero-mean Guard team v the
   ``zero`` script in the band; at 2v1 at most ``zero_hold_max_games`` holds), the driver set. A failure: exit 6.
2. The rounds r = 0..R-1 ([dagger] script_share), each two steps (step = 2r + phase): collect (``imitate.collect_round``;
   then the I-labels control, the labels recomputed from the stored observations: exit 6 if any row differs) and fit
   (``imitate.fit_copy`` on the rounds' aggregated rows, a fresh network from the fit seed). Data and copy files are
   written atomically with their sha256 (``data_r<r>.pt``, ``copy_r<r>.pt``); a resume checks them.
3. The read (spec section 3): on the gate I read starts (``[gate_i] read_seed``; the second read after the fix round:
   ``second_read_seed``, 171606, after a FAIL read on an older version of the I file), ``[gate_i] read_games`` games
   a cell, per gated cell the copy of record held 12 (and its command error against the teacher at its decisions,
   INFO), the teacher held 12 (M: the cell's own), the teacher again as a copy (I-oracle) and the zero-mean copy
   (I-zero), in one batch; I-load (the copy file through the scoring
   loader and the fine-tune's Learner); the read's driver set. A failed control: exit 6. Then gate I
   (``hg_imit_verdict.gate_i``; C: the copy's worst cell also at the no-drop line of ``exploit.hg_no_drop_line`` from the
   pinned held file) and the seed's word (``hg_imit_verdict.seed_outcome``).
4. The 2-D clips (STANDARDS section 8, spec section 6), on the CPU: in the copy's worst cell and the hard cells, the
   copy and the teacher held 12 on the clip starts, both drawn on every picked game index (``imitate.clip_picks``).

The pilot (``--pilot``, HG-I.P-I; spec section 3): seeds of ``[pilot]``; the rounds at [128, 128] fitted at
``[pilot] dagger_epochs``; round R-1's rows fitted at every ``epochs_tried`` (the epoch rule, ``imitate.epoch_rule``, on
the validation RMSE) and a [256, 256] copy at E on the same rows; both copies and the teacher read on the pilot read
starts (171603); the size rule (``imitate.hidden_rule`` on gate I's cell rule only, ``pilot_sizes``: C's 515 line
printed beside, not applied). It writes ``pilot.json`` with the two FILL values (never a
gate file) and runs on a file whose [fit] and [caps] job values are FILL marks (the matrix pin must be filled).

Teachers: by B12x's pick functions on the pinned matrix file (``ste_hg_held_line.teacher_s`` for the S rule,
``teachers_m`` for M; built on branch hgi-a: the names are this branch's assumption, checked at the merge). M whose
rule gives the S teacher in every cell is refused ("M is S": M does not run).

Run contract (``ste/run_contract.py``): the gate file pinned (sha256) at the first launch, the code pinned
(``--allow-code-change`` records a change), SIGINT / SIGTERM stop with a checkpoint (exit 4), the cap is effective
seconds = --cap-h x 3600 (exit 3), a finished folder does nothing (exit 0). Launch through ``scripts/ste_job.py launch
--task HG-I.1`` (pilot: ``HG-I.P-I``) ``--gpu-h H ... -- ... --cap-h H``: the driver refuses other hours than the
launcher's, a GPU job on the CPU, a CPU job on cuda, and a cap above the file's ``[caps]``. Exit codes: 0 done; 2
refused; 3 cap; 4 stopped on request; 5 a non-finite value; 6 a control failed (terminal).

Writes, in the run folder: controls.json; data_r<r>.pt, copy_r<r>.pt; results.json (``kind`` "hg_imit_gate_i") or, for
the pilot, pilot.json; results.md; read_per_game.npz; videos/. Training simulator, tier 1: "observed in the training
simulator"."""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402
import torch  # noqa: E402

import ste_exploit_l012 as l012  # noqa: E402  (preflight parts: noise, reference, held line, simulator label)
import ste_hg_held_line as held_line  # noqa: E402  (B12x: the matrix and its teacher pick functions)
import ste_sweep_l011 as l011  # noqa: E402  (code pinning, JSON writing)
from svg_training.opponents.scripted import make_strategy  # noqa: E402
from svg_training.ste import atomic, distil, exploit, imitate, noise_rule, pool, scoring, sweep  # noqa: E402
from svg_training.ste import hg_imit_verdict as verdict  # noqa: E402
from svg_training.ste.run_contract import (EXIT_CONTROL_FAILED, EXIT_DONE, EXIT_FOR_STOP, EXIT_INTERRUPTED,  # noqa: E402
                                           EXIT_NONFINITE, EXIT_REFUSED, STOP_CAP, NonFiniteError, RunBusyError,
                                           RunGuard)

HOUR_S = 3600.0
PINNED_SHA, GATES_COPY, CONTROLS_FILE, RUN_FILE = "gates.sha256", "gates.toml", "controls.json", "run.json"
RESULTS, PILOT_FILE, RESULTS_MD, PER_GAME = "results.json", "pilot.json", "results.md", "read_per_game.npz"
RESULT_KIND, PILOT_KIND = "hg_imit_gate_i", "hg_imit_pilot"
PASS, FAIL = verdict.PASS, verdict.FAIL
NO_CLIPS = "no clips: [videos] games = 0 (a micro run)"
PILOT_SIZES = ((128, 128), (256, 256))
STOP_BEFORE_STEP: int | None = None      # tests: a stop requested before this round step (2r + phase), once
GUARD = "guard"


def say(text: str) -> None:
    print(f"[hg imit] {text}", flush=True)


def refuse(text: str) -> int:
    print(f"refused: {text}", file=sys.stderr, flush=True)
    return EXIT_REFUSED


def held(player, hold: int) -> exploit.HeldPlayer:
    """The held player of the reads and K1-h (B12's): the command decided at a game's ticks % hold == 0, held."""
    return exploit.HeldPlayer(player, int(hold))


def parse(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="ste_hg_imit.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--gates", type=Path, required=True, help="an I gate file (configs/ste_hg_imit/imit_<arm>_gates.toml)")
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--cap-h", type=float, required=True, help="cap in effective hours (= the launcher's --gpu-h)")
    ap.add_argument("--device", help="cuda (runs of record) or cpu (tests); default: the file's [run] device")
    ap.add_argument("--seed-digit", type=int, help="the seed digit s (0 run 0, 1-3 main, 9 follow-up; spec section 5)")
    ap.add_argument("--pilot", action="store_true", help="the I pilot (HG-I.P-I): [pilot] seeds, both sizes")
    ap.add_argument("--second-read", action="store_true",
                    help="the run 0 seed's second read after the one fix round (fresh starts, [gate_i] second_read_seed)")
    ap.add_argument("--first-results", type=Path, help="the run 0 seed's first gate I results.json (with --second-read)")
    ap.add_argument("--expect-gates-sha256", help="refuse unless the gate file has this sha256")
    ap.add_argument("--allow-code-change", action="store_true",
                    help="resume although the code differs from the first launch's (recorded in code.json)")
    return ap.parse_args(argv)


# ================================================================================================ the preflight
def matrix_of(g: imitate.ImitGates) -> dict:
    """The pinned held-12 matrix (B12x), read and checked: ValueError when its pin is a FILL mark, the file is missing,
    has another sha256, or is not a complete matrix of this size."""
    t = g["teacher"]
    if imitate.is_fill(t["matrix_sha256"]):
        raise ValueError(f"[teacher] matrix_sha256 is not filled ({t['matrix_sha256']}): the HG-I.0 matrix job (B12x) "
                         f"first, then the lead commits {t['matrix']} and fills its sha256")
    path = ROOT / t["matrix"]
    if not path.is_file():
        raise ValueError(f"[teacher] matrix {path} is missing")
    if exploit.sha256_file(path) != t["matrix_sha256"]:
        raise ValueError(f"[teacher] matrix {path} has sha256 {exploit.sha256_file(path)}, the file pins "
                         f"{t['matrix_sha256']}")
    doc = json.loads(path.read_text())
    if doc.get("size") != g.size or doc.get("complete") is not True or not doc.get("cells"):
        raise ValueError(f"[teacher] matrix {path}: not a complete {g.size} matrix (size {doc.get('size')!r}, complete "
                         f"{doc.get('complete')!r})")
    ns = sorted({(c.get("held") or {}).get("n") for c in doc["cells"]}, key=repr)
    if len(ns) != 1 or not isinstance(ns[0], int) or ns[0] < 1:
        raise ValueError(f"[teacher] matrix {path}: every cell must have the same n of games (K1-h reads one), got "
                         f"{ns}")
    return doc


def teachers_of(g: imitate.ImitGates, doc: dict) -> dict:
    """{gated Strike script: teacher Guard script} by B12x's pick functions (S rule: one script for every cell; M rule:
    per cell). ValueError when the functions are missing or M is S."""
    gated = exploit.hg_gated_set(g.base)
    try:
        best = held_line.teacher_s(doc)
        per = held_line.teachers_m(doc) if g["teacher"]["rule"] == "M" else None
    except AttributeError as err:
        raise ValueError(f"B12x's teacher pick functions are not on this branch (ste_hg_held_line.teacher_s / "
                         f"teachers_m): {err}") from err
    if per is None:
        return {s: str(best) for s in gated}
    if set(per) != set(gated):
        raise ValueError(f"the M rule names cells {sorted(per)}, the gated set is {gated}")
    if all(per[s] == best for s in gated):
        raise ValueError(f"M is S: the M rule gives the S teacher {best} in every cell; M does not run (spec section 2)")
    return {s: str(per[s]) for s in gated}


def problem_of(args: argparse.Namespace, g: imitate.ImitGates) -> str | None:
    """The reason to refuse, or None (every check before the run folder is touched)."""
    base = g.base
    if args.pilot:
        if args.seed_digit is not None or args.second_read:
            return "--pilot plays the [pilot] seeds: no --seed-digit, no --second-read"
    else:
        if args.seed_digit not in imitate.SEED_DIGITS[g.arm]:
            return (f"arm {g.arm}: --seed-digit one of {imitate.SEED_DIGITS[g.arm]}, got {args.seed_digit!r} (C has no "
                    f"follow-up seed, spec section 5)")
        left = imitate.unfilled(g)
        if left:
            return f"FILL marks left {left}: a run of record needs the filled, frozen I file (spec section 5)"
    if args.second_read:
        reason = second_read_problem(args, g)
        if reason:
            return reason
    problems = noise_rule.scan_gate_file(Path(g.path), noise_rule.ROOT)
    if g["run"]["position_noise"] != noise_rule.NOISE_ON:
        problems.append('[run] position_noise must be "on" (R70 point 1)')
    if problems:
        return "position noise (R70): " + "; ".join(dict.fromkeys(problems))
    problems = exploit.game_file_problems(base)
    if problems:
        return "game file(s) differ from the base gate file: " + "; ".join(problems)
    for check in (l012.noise_preflight, l012.reference_problem, l012.held_line_problem):
        reason = check(base)
        if reason:
            return f"base gate file: {reason}"
    if g.arm == "C" and str(base.hg["held_line"]["sha256"]).startswith(exploit.FILL_MARK):
        return "the base gate file's held line is not filled: the C no-drop line needs it"
    try:
        doc = matrix_of(g)
        teachers = teachers_of(g, doc)
        for s, t in teachers.items():
            exploit.held_share(doc, t, s)
    except (OSError, ValueError) as err:
        return str(err)
    ref = exploit.load_reference(ROOT / base.reference["file"])
    if not 1 <= int(g["controls"]["games"]) <= ref.games:
        return f"[controls] games must be 1..{ref.games} (the reference's starts)"
    if args.expect_gates_sha256 and args.expect_gates_sha256 != g.sha256:
        return f"the gate file has sha256 {g.sha256}, expected {args.expect_gates_sha256}"
    if not (math.isfinite(args.cap_h) and args.cap_h > 0):
        return f"--cap-h must be a finite number of hours above 0, got {args.cap_h!r}"
    cap = g["caps"]["pilot_gpu_h" if args.pilot else "job_gpu_h"]
    if not imitate.is_fill(cap) and args.cap_h > float(cap) + 1e-12:
        return f"--cap-h {args.cap_h} is above the file's [caps] {'pilot_gpu_h' if args.pilot else 'job_gpu_h'} {cap}"
    cuda = str(args.device).startswith("cuda")
    job_file = args.run_dir / "job.json"
    if job_file.is_file():
        job = json.loads(job_file.read_text())
        if job.get("gpu_h", 0) > 0:
            if abs(job["gpu_h"] - args.cap_h) > 1e-9:
                return f"the launcher asked for {job['gpu_h']} GPU-h, --cap-h is {args.cap_h}: keep the two equal"
            if not cuda:
                return f"a GPU job (--gpu-h {job['gpu_h']}) with --device {args.device!r}"
        elif cuda:
            return "--device cuda but the launcher asked for 0 GPU-h (a CPU job)"
    if cuda and not torch.cuda.is_available():
        return "--device cuda and PyTorch sees no GPU"
    pinned = args.run_dir / PINNED_SHA
    if pinned.is_file() and pinned.read_text().strip() != g.sha256:
        return (f"the gate file changed since the first launch in {args.run_dir} (pinned {pinned.read_text().strip()}, "
                f"now {g.sha256}): a new run needs a new run folder")
    run_file = args.run_dir / RUN_FILE
    if run_file.is_file():
        was, now = json.loads(run_file.read_text()), run_block(args, g)
        differ = [f"{k} {was.get(k)!r} (this command: {v!r})" for k, v in now.items() if was.get(k) != v]
        if differ:
            return f"{run_file} was started as another run: {'; '.join(differ)}; resume it with its own command"
    return None


def second_read_problem(args: argparse.Namespace, g: imitate.ImitGates) -> str | None:
    """The fix round's second read (spec section 3): the run 0 seed only, after its first read's gate I FAIL, on fresh
    starts (``second_read_seed``, never the first read's)."""
    if args.seed_digit != verdict.RUN0_SEED:
        return "--second-read is the run 0 seed's only (seed digit 0; spec section 3)"
    if args.first_results is None or not args.first_results.is_file():
        return "--second-read follows the first read: name its results.json (--first-results)"
    first = json.loads(args.first_results.read_text())
    if first.get("kind") != RESULT_KIND or first.get("complete") is not True:
        return f"--first-results {args.first_results}: not a complete gate I result"
    if first.get("arm") != g.arm or first.get("seed_digit") != verdict.RUN0_SEED:
        return f"--first-results {args.first_results}: arm {first.get('arm')!r} seed {first.get('seed_digit')!r}, not " \
               f"arm {g.arm}'s run 0 seed"
    if (first.get("read") or {}).get("kind") != verdict.FIRST_READ:
        return f"--first-results {args.first_results}: not a first read"
    if (first.get("gate_i") or {}).get("status") != FAIL:
        return f"--first-results {args.first_results}: its gate I reads {(first.get('gate_i') or {}).get('status')!r}; " \
               f"the fix round follows a FAIL only"
    if first.get("gates_sha256") == g.sha256:
        return (f"--first-results {args.first_results}: read on this same I file (sha256 {g.sha256}); the fix round is "
                f"a new version of the arm's I gate file (FILL values changed, new sha256, committed and announced "
                f"before the second read; spec section 3)")
    if int(g["gate_i"]["second_read_seed"]) == int(first["read"]["seed"]):
        return f"the second read must play fresh starts: second_read_seed {g['gate_i']['second_read_seed']} is the " \
               f"first read's seed"
    return None


def pilot_sizes(counts: dict, hidden: dict, n: int, sd: float, floor_share: float) -> dict:
    """The I pilot's size read (spec section 3): per pilot copy, gate I's cell rule in every cell against the teacher
    in the same batch, and the worst-cell margin (copy - teacher + TOL). The cell rule only: C's 515 no-drop line is
    gate I's of record, not the size rule's (it is printed beside, INFO). ``counts`` {label: {Strike: holds}} with a
    "teacher" entry; ``hidden`` {copy label: [h, h]}. Returns {json [h, h]: {pass, worst_margin, gate}}."""
    sizes = {}
    for label, h in hidden.items():
        gate = verdict.gate_i(counts[label], counts["teacher"], n, controls={}, sd=sd, floor_share=floor_share)
        sizes[json.dumps(list(h))] = {"pass": gate["status"] == PASS, "worst_margin": gate["worst_margin"],
                                      "gate": gate}
    return sizes


def run_block(args: argparse.Namespace, g: imitate.ImitGates) -> dict:
    return {"gates_sha256": g.sha256, "arm": g.arm, "seed_digit": args.seed_digit, "pilot": bool(args.pilot),
            "second_read": bool(args.second_read), "device": str(args.device)}


def main(argv: list[str] | None = None) -> int:
    args = parse(list(sys.argv[1:] if argv is None else argv))
    try:
        g = imitate.load_imit_gates(args.gates, ROOT)
    except (OSError, ValueError) as err:
        return refuse(f"gate file {args.gates}: {err}")
    args.device = args.device or g["run"]["device"]
    reason = problem_of(args, g)
    if reason:
        return refuse(reason)
    controls_file = args.run_dir / CONTROLS_FILE
    if controls_file.is_file():
        statuses = {v["status"] for v in json.loads(controls_file.read_text()).values()}
        if scoring.NONFINITE in statuses:
            print(f"a non-finite action was recorded in {controls_file}: exit {EXIT_NONFINITE}", file=sys.stderr)
            return EXIT_NONFINITE
        if FAIL in statuses:
            print(f"a control failed in {controls_file}: read it; a new run needs a new run folder (exit "
                  f"{EXIT_CONTROL_FAILED})", file=sys.stderr)
            return EXIT_CONTROL_FAILED
    args.run_dir.mkdir(parents=True, exist_ok=True)
    try:
        with RunGuard(args.run_dir, cap_s=args.cap_h * HOUR_S, dump=torch.save,
                      load=lambda p: torch.load(p, weights_only=False)) as guard:
            changed = l011.pin_code(args)
            if changed:
                return refuse(changed)
            if not (args.run_dir / PINNED_SHA).is_file():
                shutil.copyfile(args.gates, args.run_dir / GATES_COPY)
                atomic.write_text(args.run_dir / PINNED_SHA, g.sha256 + "\n")
            if not (args.run_dir / RUN_FILE).is_file():
                l011.write_json(args.run_dir / RUN_FILE, run_block(args, g))
            try:
                return Job(g, args, guard).run()
            except NonFiniteError as err:
                say(f"NON-FINITE: {err} (exit {EXIT_NONFINITE}); the last good checkpoint is kept")
                return EXIT_NONFINITE
    except RunBusyError as err:
        return refuse(str(err))


# ================================================================================================ the job
class Job:
    """One arm, one seed (or the pilot): the steps of the module docstring, state checkpointed after each."""

    def __init__(self, g: imitate.ImitGates, args: argparse.Namespace, guard: RunGuard):
        self.g, self.args, self.guard = g, args, guard
        self.base = g.base
        self.run_dir, self.device, self.pilot = args.run_dir, str(args.device), bool(args.pilot)
        self.ref = exploit.load_reference(ROOT / self.base.reference["file"])
        self.cfg = exploit.variant_cfg(self.base, self.base.run0["variant"])
        self.guards, self.strikes = sweep.parse_size(g.size)
        self.members = pool.pool_members(self.base.players, "strike", exploit.pool_held_out(self.base))
        self.gated = exploit.hg_gated_set(self.base)
        self.matrix = matrix_of(g)
        self.teachers = teachers_of(g, self.matrix)
        self.names_by_draw = imitate.teacher_names_by_draw(self.members, self.teachers)
        self.seeds = imitate.seeds_of(g, args.seed_digit, self.pilot)
        self.hold = int(g["data"]["hold_ticks"])
        self.rounds = len(g["dagger"]["script_share"])
        self._ticks = 0
        self._stop_used = False

    # ---------------------------------------------------------------------------------------------- stops
    def stop_now(self) -> bool:
        """Before a decision or an epoch: a stop request, or the cap."""
        return self.guard.stop_requested or self.guard.cap_reached()

    def stop_tick(self) -> bool:
        """Before a game tick: a stop request; the cap every ``cap_check_every_ticks`` ticks."""
        if self.guard.stop_requested:
            return True
        self._ticks += 1
        return self._ticks % int(self.g["run"]["cap_check_every_ticks"]) == 0 and self.guard.cap_reached()

    def stop(self, state: dict) -> int:
        reason = self.guard.stop_reason() or STOP_CAP
        self.guard.save(self.step_id(state), state)
        say(f"stopped ({reason}) in phase {state['phase']} (round step {state['step']}); the same command resumes")
        return EXIT_FOR_STOP.get(reason, EXIT_NONFINITE)

    def step_id(self, state: dict) -> int:
        order = ("controls", "rounds", "pilot_fits", "read", "clips", "done")
        return order.index(state["phase"]) * 1000 + int(state["step"])

    def save(self, state: dict) -> None:
        self.guard.save(self.step_id(state), state)

    # ---------------------------------------------------------------------------------------------- run
    def run(self) -> int:
        resumed = self.guard.load_latest()
        state = resumed.state if resumed is not None else {"phase": "controls", "step": 0, "data": [], "copies": [],
                                                           "timing": {"collect_s": [], "fit_s": []}}
        if state["phase"] == "done":
            say(f"done already ({self.run_dir / (PILOT_FILE if self.pilot else RESULTS)}); nothing to do")
            return EXIT_DONE
        say(f"arm {self.g.arm} {self.g.size} {'pilot' if self.pilot else f'seed digit {self.args.seed_digit}'}: "
            f"teachers {self.teachers}; phase {state['phase']}, round step {state['step']}; gate sha256 "
            f"{self.g.sha256[:12]}")
        try:
            if state["phase"] == "controls":
                code = self.controls(state)
                if code is not None:
                    return code
            if state["phase"] == "rounds":
                code = self.rounds_(state)
                if code is not None:
                    return code
            if state["phase"] == "pilot_fits":
                self.pilot_fits(state)
            if state["phase"] == "read":
                code = self.read(state)
                if code is not None:
                    return code
            if state["phase"] == "clips":
                self.clips(state)
                self.publish(state)
        except sweep.SweepStopped:
            return self.stop(state)
        return EXIT_DONE

    # ---------------------------------------------------------------------------------------------- 1. controls
    def controls(self, state: dict) -> int | None:
        base, ref, n = self.base, self.ref, int(self.g["controls"]["games"])
        cap = int(self.g["controls"]["ticks_cap"])
        rv = exploit.ref_variant(base, base.run0["variant"])
        k1r = exploit.k1r_cells(base)
        k1h = [(f"held:{self.teachers[s]}@{s}", s) for s in self.gated]
        k6s = self.g["controls"]["k6_strike"]
        cells = k1r + k1h + [(exploit.EXPLOITER, k6s), (exploit.ZERO, k6s)]
        seed = int(ref.meta["seed"])
        players = {name: make_strategy(self.teachers[s], GUARD, self.cfg, n, self.device,
                                       seed + exploit.GUARD_SEED_OFFSET) for name, s in k1h}
        hidden = [128, 128]
        untrained = imitate.zero_team(self.guards, hidden, self.device)
        started = time.perf_counter()
        pg = exploit.play_cells(self.cfg, self.g.size, ref, cells, n, self.device, seed, cap, learner=untrained,
                                hold_ticks=self.hold, should_stop=self.stop_tick, players=players)
        state["timing"]["controls_s"] = time.perf_counter() - started
        cell_pg = {c: exploit.slice_cell(pg, k, n) for k, c in enumerate(cells)}
        out, ok, text = {}, True, []
        for c in k1r:
            t44 = {key: v[:n] for key, v in ref.cell(rv, *c).items()}
            good, detail = exploit.replay_ok(cell_pg[c], t44, self.device, base.controls, ticks_cap=cap)
            ok &= good
            text.append(f"{c[0]} v {c[1]}: {'ok' if good else 'OUT'} ({detail})")
        out["ctl_reference_replay"] = {"status": PASS if ok else FAIL, "phase": "controls", "detail": "; ".join(text)}
        committed = {s: exploit.held_share(self.matrix, self.teachers[s], s) for s in self.gated}
        n_committed = {v[1] for v in committed.values()}
        if len(n_committed) != 1:
            raise ValueError(f"K1-h: the matrix's teacher cells have different n {sorted(n_committed)}")
        k1h_res = verdict.k1h_control({s: imitate.holds(pg, cells.index(c), n) for c, s in zip(k1h, self.gated)},
                                      {s: v[0] for s, v in committed.items()}, n, n_committed.pop(),
                                      sd=float(base.controls["replay_band_sd"]),
                                      floor_games=int(base.controls["replay_band_floor_games"]))
        out["ctl_k1h"] = {"status": k1h_res["status"], "phase": "controls", "detail": k1h_res["detail"],
                          "cells": k1h_res["cells"]}
        good, detail = exploit.replay_ok(cell_pg[cells[-2]], cell_pg[cells[-1]], self.device, base.controls)
        out["ctl_untrained_is_still"] = {"status": PASS if good else FAIL, "phase": "controls",
                                         "detail": f"untrained zero-mean Guard team v zero script, v {k6s}: {detail}"}
        most = self.g["controls"].get("zero_hold_max_games")
        k_u = imitate.holds(pg, len(cells) - 2, n)
        if most is not None:
            out["ctl_untrained_holds_at_most"] = {
                "status": PASS if k_u <= int(most) * n / 1000 else FAIL, "phase": "controls",
                "detail": f"untrained Guard team v {k6s}: {k_u} holds of {n}, at most {most} of 1,000 (K6)"}
        out.update(scoring.plumbing_controls(pg, ref, n, "controls"))
        state["k6_zero_holds"] = [k_u, n]
        l011.write_json(self.run_dir / CONTROLS_FILE, out)
        say("controls: " + ", ".join(f"{k} {v['status']}" for k, v in out.items()))
        code = scoring.ending(out)
        if code is not None:
            say(f"CONTROL not PASS before the collection (exit {code})")
            return code
        state.update(phase="rounds", step=0)
        self.save(state)
        return None

    def _add_control(self, name: str, entry: dict) -> dict:
        controls = json.loads((self.run_dir / CONTROLS_FILE).read_text())
        controls[name] = entry
        l011.write_json(self.run_dir / CONTROLS_FILE, controls)
        return controls

    # ---------------------------------------------------------------------------------------------- 2. rounds
    def _datas(self, state: dict) -> list[dict]:
        out = []
        for d in state["data"]:
            path = self.run_dir / d["file"]
            if exploit.sha256_file(path) != d["sha256"]:
                raise ValueError(f"{path} has another sha256 than when it was written: the run folder was changed")
            out.append(imitate.load_data(path))
        return out

    def _fit_kw(self) -> dict:
        f = self.g["fit"]
        return {"lr": float(f["learning_rate"]), "lr_final": float(f["learning_rate_final"]),
                "warmup_share": float(f["warmup_share"]), "batch": int(f["batch"])}

    def _provenance(self, state: dict, r: int, hidden, epochs: int) -> dict:
        return {"arm": self.g.arm, "size": self.g.size, "teachers": dict(self.teachers),
                "matrix": self.g["teacher"]["matrix"], "matrix_sha256": self.g["teacher"]["matrix_sha256"],
                "gates_sha256": self.g.sha256, "gate_file": str(self.args.gates),
                "data_sha256": [d["sha256"] for d in state["data"][:r + 1]], "round": r, "seeds": dict(self.seeds),
                "hidden": list(hidden), "epochs": int(epochs), "pilot": self.pilot,
                "seed_digit": self.args.seed_digit}

    def rounds_(self, state: dict) -> int | None:
        g, d = self.g, self.g["data"]
        shares = g["dagger"]["script_share"]
        hidden = list(PILOT_SIZES[0]) if self.pilot else list(g["fit"]["hidden"])
        epochs = int(g["pilot"]["dagger_epochs"]) if self.pilot else int(g["fit"]["epochs"])
        while state["step"] < 2 * self.rounds:
            step = int(state["step"])
            if STOP_BEFORE_STEP is not None and step == STOP_BEFORE_STEP and not self._stop_used:
                self._stop_used = True
                self.save(state)
                say(f"stopped on request (test hook) before round step {step}; the same command resumes")
                return EXIT_INTERRUPTED
            r, phase = divmod(step, 2)
            started = time.perf_counter()
            if phase == 0:
                prev = None
                if r > 0:
                    prev = imitate.copy_team(imitate.load_copy(self.run_dir / state["copies"][r - 1]["file"]),
                                             self.device)
                data = imitate.collect_round(
                    self.cfg, g.size, self.members, self.names_by_draw, prev, games=int(d["games"]),
                    decisions=int(d["ticks"]) // self.hold, hold=self.hold, beta=float(shares[r]),
                    sigma=float(d["copy_sigma"]), sampled_share=float(d["copy_sampled_share"]),
                    validation_share=float(d["validation_share"]), seed=self.seeds["data"],
                    strike_seed=self.seeds["strike"], round_index=r, device=self.device, should_stop=self.stop_now)
                bad = imitate.recompute_labels(data, self.names_by_draw, self.cfg, self.device)
                rows = int(data["obs"].shape[0])
                controls = json.loads((self.run_dir / CONTROLS_FILE).read_text())
                was = controls.get("ctl_i_labels", {"status": PASS, "phase": "rounds", "rounds": []})
                was["rounds"].append({"round": r, "rows": rows, "differ": bad})
                was["status"] = PASS if all(x["differ"] == 0 for x in was["rounds"]) else FAIL
                was["detail"] = "labels recomputed from the stored observations: " + "; ".join(
                    f"round {x['round']} {x['differ']} of {x['rows']} rows differ" for x in was["rounds"])
                self._add_control("ctl_i_labels", was)
                if bad:
                    say(f"CONTROL FAILED: I-labels, round {r}: {bad} rows differ (exit {EXIT_CONTROL_FAILED})")
                    return EXIT_CONTROL_FAILED
                name = f"data_r{r}.pt"
                sha = imitate.save_data(self.run_dir / name, data)
                state["data"].append({"file": name, "sha256": sha, "meta": data["meta"], "rows": rows})
                state["timing"]["collect_s"].append(time.perf_counter() - started)
                say(f"round {r} collected: {rows} decision states x {self.guards} slots, beta {shares[r]}, "
                    f"{data['meta']['mode_counts']} ({state['timing']['collect_s'][-1]:.1f} s)")
            else:
                copy = imitate.fit_copy(self._datas(state), hidden, epochs,
                                        seed=distil.round_seed(self.seeds["fit"], r, "schedule"), device=self.device,
                                        provenance=self._provenance(state, r, hidden, epochs),
                                        check_states=int(g["fit"]["check_states"]), should_stop=self.stop_now,
                                        check=lambda loss: self.guard.check_finite(loss=loss), **self._fit_kw())
                name = f"copy_r{r}.pt"
                state["copies"].append({"file": name, "sha256": imitate.save_copy(self.run_dir / name, copy),
                                        "hidden": hidden, "epochs": epochs})
                state["timing"]["fit_s"].append(time.perf_counter() - started)
                say(f"round {r} fitted: {hidden}, {epochs} epochs ({state['timing']['fit_s'][-1]:.1f} s)")
            state["step"] = step + 1
            self.save(state)
        state.update(phase="pilot_fits" if self.pilot else "read")
        self.save(state)
        return None

    # ---------------------------------------------------------------------------------------------- pilot fits
    def pilot_fits(self, state: dict) -> None:
        """The two rules' fits (spec section 3): round R-1's aggregated rows at every epochs_tried ([128, 128]), the
        validation RMSE of each, E by the epoch rule, a [256, 256] copy at E."""
        p, datas = self.g["pilot"], self._datas(state)
        r = self.rounds - 1
        rmse, files = {}, {}
        for e in p["epochs_tried"]:
            copy = imitate.fit_copy(datas, list(PILOT_SIZES[0]), int(e),
                                    seed=distil.round_seed(self.seeds["fit"], r, "schedule"), device=self.device,
                                    provenance=self._provenance(state, r, PILOT_SIZES[0], int(e)),
                                    check_states=int(self.g["fit"]["check_states"]), should_stop=self.stop_now,
                                    check=lambda loss: self.guard.check_finite(loss=loss), **self._fit_kw())
            rmse[int(e)] = imitate.validation_rmse(imitate.copy_team(copy, self.device), datas, self.device)["mean"]
            name = f"pilot_copy_128x128_e{e}.pt"
            files[int(e)] = {"file": name, "sha256": imitate.save_copy(self.run_dir / name, copy)}
        e = imitate.epoch_rule(rmse, float(p["epoch_rmse_tol"]), int(p["epochs_tried"][-1]))
        big = imitate.fit_copy(datas, list(PILOT_SIZES[1]), e, seed=distil.round_seed(self.seeds["fit"], r, "schedule"),
                               device=self.device, provenance=self._provenance(state, r, PILOT_SIZES[1], e),
                               check_states=int(self.g["fit"]["check_states"]), should_stop=self.stop_now,
                               check=lambda loss: self.guard.check_finite(loss=loss), **self._fit_kw())
        name = "pilot_copy_256x256.pt"
        state["pilot"] = {"epoch_rmse": {str(k): v for k, v in rmse.items()}, "epochs": e, "fits": files,
                          "copies": {"copy_128x128": files[e],
                                     "copy_256x256": {"file": name,
                                                      "sha256": imitate.save_copy(self.run_dir / name, big)}}}
        say(f"pilot fits: validation RMSE {rmse}, E = {e}")
        state.update(phase="read")
        self.save(state)

    # ---------------------------------------------------------------------------------------------- 3. read
    def _copies(self, state: dict) -> dict:
        """{label: copy dict} of the players read as copies (the copy of record; the pilot: both sizes)."""
        if self.pilot:
            return {k: imitate.load_copy(self.run_dir / v["file"]) for k, v in state["pilot"]["copies"].items()}
        return {"copy": imitate.load_copy(self.run_dir / state["copies"][-1]["file"])}

    def read_seed(self) -> tuple[int, str]:
        if self.pilot:
            return int(self.g["pilot"]["read_seed"]), verdict.FIRST_READ
        if self.args.second_read:
            return int(self.g["gate_i"]["second_read_seed"]), verdict.SECOND_READ
        return int(self.g["gate_i"]["read_seed"]), verdict.FIRST_READ

    def read(self, state: dict) -> int | None:
        gi = self.g["gate_i"]
        n, cap = int(gi["read_games"]), int(gi["ticks_cap"])
        seed, kind = self.read_seed()
        copies = self._copies(state)
        controls = json.loads((self.run_dir / CONTROLS_FILE).read_text())
        if not self.pilot:
            load = imitate.i_load_check(copies["copy"], self.base, self.device, seed=self.seeds["fit"])
            controls = self._add_control("ctl_i_load", {**load, "phase": "read"})
        else:
            load = imitate.i_load_check(copies["copy_128x128"], self.base, self.device, seed=self.seeds["fit"])
            controls = self._add_control("ctl_i_load", {**load, "phase": "read"})
        labels = list(copies) + ["teacher"] + ([] if self.pilot else ["oracle", "zero"])
        cells, players, probes = [], {}, {}
        for s in self.gated:
            t = self.teachers[s]
            for label in labels:
                name = f"{label}@{s}"
                cells.append((name, s))
                if label in copies:
                    probe = imitate.DecisionProbe(held(imitate.copy_team(copies[label], self.device, label), self.hold),
                                                  make_strategy(t, GUARD, self.cfg, n, self.device, 0))
                    players[name] = probe
                    probes[name] = probe
                elif label in ("teacher", "oracle"):
                    players[name] = held(make_strategy(t, GUARD, self.cfg, n, self.device,
                                                       seed + exploit.GUARD_SEED_OFFSET), self.hold)
                else:
                    players[name] = held(imitate.zero_team(self.guards, [128, 128], self.device), self.hold)
        started = time.perf_counter()
        pg = imitate.play_seed_cells(self.cfg, self.g.size, cells, n, self.device, seed, cap, players,
                                     should_stop=self.stop_tick)
        read_s = time.perf_counter() - started
        counts = {label: {s: imitate.holds(pg, cells.index((f"{label}@{s}", s)), n) for s in self.gated}
                  for label in labels}
        np.savez(self.run_dir / PER_GAME, cells=np.array([f"{a} v {b}" for a, b in cells]), outcome=pg["outcome"],
                 end_step=pg["end_step"])
        plumbing = imitate.read_plumbing(pg, n, "read")
        sd, floor = float(gi["tol_sd"]), float(gi["tol_floor_share"])
        datas = self._datas(state)
        info = {"probe": {name.split("@")[1] if not self.pilot else name: p.summary() for name, p in probes.items()},
                "committed_held12": {s: list(exploit.held_share(self.matrix, self.teachers[s], s)) for s in self.gated},
                "validation": {label: imitate.validation_rmse(imitate.copy_team(c, self.device), datas, self.device)
                               for label, c in copies.items()}}
        del datas
        if not self.pilot:
            info["validation"] = info["validation"]["copy"]
            oracle = verdict.oracle_control(counts["oracle"], counts["teacher"], n, sd, floor)
            zero = verdict.zero_control(counts["zero"], counts["teacher"], n, self.g.size, sd, floor)
            controls.update({"ctl_i_oracle": {"status": oracle["status"], "phase": "read", "detail": oracle["detail"]},
                             "ctl_i_zero": {"status": zero["status"], "phase": "read", "detail": zero["detail"]},
                             **plumbing})
            info["oracle_cells"] = oracle["cells"]
            info["zero_gate"] = verdict.gate_i(counts["zero"], counts["teacher"], n, controls={}, sd=sd,
                                               floor_share=floor)
        else:
            controls.update(plumbing)
        l011.write_json(self.run_dir / CONTROLS_FILE, controls)
        say("read controls: " + ", ".join(f"{k} {v['status']}" for k, v in controls.items()))
        code = scoring.ending(controls)
        if code is not None:
            say(f"CONTROL not PASS at the read (exit {code}): no verdict published")
            return code
        no_drop = self.no_drop(n)
        state["read"] = {"seed": seed, "games": n, "kind": kind, "ticks_cap": cap, "counts": counts, "info": info,
                         "no_drop": no_drop, "read_s": read_s}
        if self.pilot:
            state["read"]["sizes"] = pilot_sizes(counts, {label: c["hidden"] for label, c in copies.items()}, n, sd,
                                                 floor)
        else:
            gate = verdict.gate_i(counts["copy"], counts["teacher"], n, controls, sd=sd, floor_share=floor,
                                  no_drop_min_holds=None if no_drop is None else no_drop["min_holds"])
            state["read"]["gate_i"] = gate
            state["read"]["outcome"] = verdict.seed_outcome(self.g.arm, self.args.seed_digit, kind, gate["status"])
            say(f"gate I {gate['status']}: {state['read']['outcome']['word']} ({state['read']['outcome']['next']})")
        state.update(phase="clips")
        self.save(state)
        return None

    def no_drop(self, n: int) -> dict | None:
        """C only: the no-drop line by ``exploit.hg_no_drop_line`` from the base file's pinned held line, as the
        fewest holds of the read's n games (515 of 1,000)."""
        if self.g.arm != "C":
            return None
        line = exploit.hg_no_drop_line(self.base, self.ref, exploit.load_held_line(self.base))
        return {"min_holds": math.ceil(Fraction(line["exact"]) * int(n)), "exact": line["exact"],
                "min_holds_of_1000": line["min_holds"], "source": line["source"], "held12": line["held12"],
                "closed_loop": line["closed_loop"]}

    # ---------------------------------------------------------------------------------------------- 4. clips
    def clips(self, state: dict) -> None:
        v = self.g["videos"]
        if int(v["games"]) == 0:
            state["clips"] = NO_CLIPS
            return
        from svg_training.viz.replay import record_games, render_replay
        n, seed = int(v["games"]), int(v["clip_seed"])
        copies = self._copies(state)
        first = next(iter(copies))
        counts = state["read"]["counts"][first]
        worst = min(self.gated, key=lambda s: (counts[s], self.gated.index(s)))
        cells = list(dict.fromkeys([worst, *v["hard_cells"]]))
        out = []
        for s in cells:
            t = self.teachers[s]
            teams = {label: imitate.copy_team(c, "cpu", label) for label, c in copies.items()}
            teams["teacher"] = make_strategy(t, GUARD, self.cfg, n, "cpu", seed + exploit.GUARD_SEED_OFFSET)
            recs = {label: record_games(self.cfg, self.guards, self.strikes, held(team, self.hold), s, num_games=n,
                                        seed=seed, band=0, max_steps=int(v["max_ticks"]))
                    for label, team in teams.items()}
            picks = imitate.clip_picks([r.outcome for r in recs[first]], [r.outcome for r in recs["teacher"]])
            for idx in picks:
                entry = {"cell": s, "game": idx, "teacher_script": t}
                for label, rr in recs.items():
                    rec = rr[idx]
                    word = {exploit.GUARD_WIN: "hold", exploit.STRIKE_WIN: "reach"}.get(int(rec.outcome), "running")
                    rel = f"videos/{s}_game{idx}_{label}_{word}.gif"
                    render_replay(rec, self.run_dir / rel, speed=int(v["speed"]), fps=int(v["fps"]), dpi=int(v["dpi"]),
                                  playback_label=f"{int(v['speed']) * int(v['fps']) * 0.05:g}x real time")
                    entry[label] = rel
                    entry[f"{label}_outcome"] = word
                out.append(entry)
                say(f"clip {s} game {idx}: " + ", ".join(f"{k} {entry[k + '_outcome']}" for k in recs))
        state["clips"] = out or "no clip: no game of the picked cells ended within the clip length"

    # ---------------------------------------------------------------------------------------------- publish
    def publish(self, state: dict) -> None:
        controls = json.loads((self.run_dir / CONTROLS_FILE).read_text())
        rd = state["read"]
        common = {
            "simulator": l012.simulator_of(self.base), "arm": self.g.arm, "size": self.g.size,
            "seeds": dict(self.seeds), "read": {k: rd[k] for k in ("seed", "games", "kind", "ticks_cap")},
            "teachers": dict(self.teachers),
            "matrix": {"file": self.g["teacher"]["matrix"], "sha256": self.g["teacher"]["matrix_sha256"]},
            "gates_sha256": self.g.sha256, "gate_file": str(self.args.gates),
            "base": {"file": self.g["run"]["base_gates"], "sha256": self.g["run"]["base_gates_sha256"]},
            "data": [{k: d[k] for k in ("file", "sha256", "rows")} for d in state["data"]],
            "counts": rd["counts"], "no_drop": rd["no_drop"], "controls": controls, "info": rd["info"],
            "clips": state.get("clips"), "timing": {**state["timing"], "read_s": rd["read_s"]},
            "device": self.device, "position_noise": self.g["run"]["position_noise"], "machine": l012.machine(),
            "code": json.loads((self.run_dir / l011.CODE_FILE).read_text()), "effective_s": self.guard.effective_s(),
            "cap_h": self.args.cap_h}
        if self.pilot:
            sizes = rd["sizes"]
            hidden = imitate.hidden_rule({tuple(json.loads(k)): v for k, v in sizes.items()})
            result = {"kind": PILOT_KIND, **common, "epoch_rmse": state["pilot"]["epoch_rmse"],
                      "hidden_read": {k: {"pass": v["pass"], "worst_margin": v["worst_margin"]}
                                      for k, v in sizes.items()},
                      "gates": {k: v["gate"] for k, v in sizes.items()},
                      "copies": state["pilot"]["copies"],
                      "fills": {"[fit] epochs": state["pilot"]["epochs"], "[fit] hidden": hidden},
                      "what": ("HG-I.P-I, the I pilot (spec TRAIN_HG_IMIT_SPEC.md section 3): the epoch rule and the "
                               "hidden-size rule, computed by code; the lead fills them into the arm's I file"),
                      "complete": True}
            l011.write_json(self.run_dir / PILOT_FILE, result)
        else:
            copy = state["copies"][-1]
            of_record = bool(self.device.startswith("cuda") and rd["games"] == 1000
                             and int(self.g["controls"]["games"]) == 1000 and int(self.g["data"]["games"]) == 8192
                             and not imitate.unfilled(self.g)
                             and all(v["status"] == PASS for v in controls.values()))
            result = {"kind": RESULT_KIND, **common, "seed_digit": self.args.seed_digit,
                      "copy": {"file": copy["file"], "sha256": copy["sha256"], "hidden": copy["hidden"],
                               "epochs": copy["epochs"]},
                      "gate_i": rd["gate_i"], "outcome": rd["outcome"], "of_record": of_record,
                      "what": ("HG-I gate I (spec TRAIN_HG_IMIT_SPEC.md section 3): the copy of record against its "
                               "teacher held 12 ticks, in the same batch; observed in the training simulator"),
                      "complete": True}
            l011.write_json(self.run_dir / RESULTS, result)
        atomic.write_text(self.run_dir / RESULTS_MD, render(result))
        state["phase"] = "done"
        self.save(state)
        say(f"done: {self.run_dir / RESULTS_MD}")


def render(r: dict) -> str:
    """results.md: the gate I table (or the pilot's two rules), the controls and the clips."""
    title = "I pilot" if r["kind"] == PILOT_KIND else f"gate I, seed digit {r['seed_digit']}"
    lines = [f"Simulator: {r['simulator']}", "", f"# HG-I {title}: arm {r['arm']} ({r['size']})", "",
             f"Read: {r['read']['games']} games a cell on starts {r['read']['seed']} ({r['read']['kind']} read), "
             f"device {r['device']}, position noise {r['position_noise']}. Teachers (B12x matrix "
             f"{r['matrix']['sha256'][:12]}): {r['teachers']}.", ""]
    labels = list(r["counts"])
    lines += ["| Strike script | " + " | ".join(labels) + " |", "|---" * (len(labels) + 1) + "|"]
    for s in r["counts"][labels[0]]:
        lines.append(f"| {s} | " + " | ".join(str(r["counts"][x][s]) for x in labels) + " |")
    if r["kind"] == PILOT_KIND:
        lines += ["", f"Epoch rule: validation RMSE {r['epoch_rmse']} -> E = {r['fills']['[fit] epochs']}.",
                  f"Size rule (gate I's cell rule only): {r['hidden_read']} -> {r['fills']['[fit] hidden']}."]
        if r["no_drop"] is not None:
            lines.append(f"\nINFO, not applied by the size rule: C's no-drop line {r['no_drop']['min_holds']} of "
                         f"{r['read']['games']}; worst cell per copy "
                         f"{ {k: g['worst'] for k, g in r['gates'].items()} }.")
    else:
        g = r["gate_i"]
        lines += ["", f"**Gate I: {g['status']}** ({r['outcome']['word']}: {r['outcome']['next']}).", "",
                  "| Strike script | copy | teacher | TOL | line | pass |", "|---|---|---|---|---|---|"]
        lines += [f"| {c['strike']} | {c['copy']} | {c['teacher']} | {c['tol']} | {c['line']} | {c['pass']} |"
                  for c in g["cells"]]
        if r["no_drop"] is not None:
            nd = g["no_drop"]
            lines.append(f"\nC no-drop: worst cell {nd['worst']['strike']} {nd['worst']['k']} >= {nd['min_holds']} "
                         f"({r['no_drop']['exact']} of the games): {nd['pass']}.")
        if g["reasons"]:
            lines += ["", "Reasons: " + "; ".join(g["reasons"])]
    lines += ["", "Controls: " + ", ".join(f"{k} {v['status']}" for k, v in r["controls"].items())]
    clips = r.get("clips")
    if isinstance(clips, list):
        lines += ["", "Clips (the same game index for every player):"]
        lines += [f"- {c['cell']} game {c['game']}: " + ", ".join(f"{k} {c[k]}" for k in c
                                                                   if k.endswith(".gif") or str(c[k]).endswith(".gif"))
                  for c in clips]
    else:
        lines += ["", f"Clips: {clips}"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main())
