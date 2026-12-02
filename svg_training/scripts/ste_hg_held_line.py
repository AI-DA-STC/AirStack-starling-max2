#!/usr/bin/env python
"""HG B12: the held-script line of the route 1 height-guard training (spec ste_learning/drafts/TRAIN_HG_SPEC.md sections
5, 12, 18 row 10 and 21 D1). Scoring only, no training.

    ste_hg_held_line.py --gates configs/ste_hg/route1_<size>_gates.toml --run-dir runs/<date>_ste_hg_b12_<size>
                        --cap-h <H> [--device cuda|cpu] [--games <n>] [--hold <ticks>] [--expect-gates-sha256 <hex>]
                        [--allow-code-change] [--matrix]

Why: the trained Guard team decides every 12 ticks (0.6 s) and holds its command; the scripts behind the run 0 marks
and the no-drop line react every tick. This line plays those scripts with their command held 12 ticks, so a mark the
decision rate alone cannot reach is seen before run 0 is read (section 5) and, by section 21 D1, each run 0 mark and the
C-2v1 no-drop line become min(closed loop, held 12) less their margins (``exploit.run0_mark``,
``exploit.hg_no_drop_line``, reading this script's result file once it is committed and pinned in ``[hg] held_line``).

The cells (``exploit.held_line_cells``): BEST_<size> ([hg] best_script) against every script of the gated set, then each
run 0 arm's mark script against the arm's script (2v1: guard_mirror_z v straight, flank, high, low, R0a's cell among
them; 4v3: guard_mark_edge_z v the six pool scripts, R0c's cell among them, and guard_field_z v strike_straight, R0b's),
on the reference's (L2.9's) first ``--games`` starts (default ``[run] eval_games``, 1,000), on the gate file's game
(the blocking game, tag off, position noise on), through ``exploit.play_cells`` with each Guard script wrapped in
``HeldPlayer`` (one script object per cell), the Strike scripts closed loop. Two batches of the same shape:

1. HOLD 1, the control (before anything is published): each cell's hold count within ``exploit.band_tol`` of the
   reference cell's (B11's band, ``[controls] replay_mode = "band"``, required: the noise is drawn over the whole batch,
   so this batch, of another shape than L2.9's, plays other noise per game and only counts compare); paired starts, one
   for one, no non-finite action (``scoring.plumbing_controls``). A count out of its band: exit 6, controls.json only.
2. HELD ``--hold`` ticks (default ``[trainer] decision_ticks``, 12). The same batch shape and seed as step 1, so the
   noise per game row is the same draw and held against hold 1 is paired game for game.

Run contract (``ste/run_contract.py``): the run folder pins the gate file (sha256) and the code at the first launch; the
same command resumes at the batch it stopped in; SIGINT / SIGTERM stop with a checkpoint (exit 4); the cap is effective
seconds = --cap-h x 3600 (exit 3); a finished folder does nothing (exit 0); another game count, hold, device or gate file
on the folder is refused (exit 2). ``--device`` cuda (the default, the run of record, launched through
``scripts/ste_job.py launch --task HG.3 ... --gpu-h H -- ... --cap-h H``: the driver refuses other hours than the
launcher's, a GPU job on the CPU and a CPU job on cuda) or cpu (tests). Exit codes: 0 done; 2 refused; 3 cap; 4 stopped
on request; 5 a non-finite action; 6 a control failed (terminal: the same folder ends with 6 again).

Writes, in the run folder: controls.json; results.json (``kind`` "hg_held_line": per cell the closed-loop reference
holds, hold-1 holds with its band and verdict, held holds, each with its Wilson 95 % interval, held against hold 1
paired, and the cell's roles; the marks D1 would give with this file as the held line (``marks_preview``, INFO);
``of_record`` true only for every one of the reference's starts (= ``eval_games``, 1,000) at ``decision_ticks`` with
the noise on and every control PASS;
``complete`` last); results.md; per_game.npz (per cell, outcome and end step at hold 1 and held). The lead commits
results.json of the run of record byte for byte as ``[hg] held_line``'s file and pins its sha256 (section 21).
Training simulator, tier 1: "observed in the training simulator".

**Matrix mode** (``--matrix``; HG-I build step B12x, spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 2, 5 and 7
step 1; task HG-I.0). The same two batches, the same hold-1 band control, run contract, exit codes and folder files, on
other cells: every teacher candidate of the size (``ste/hg_matrix.reference_inclusion``: the three height scripts, then
each parent script within 50 games of the closed-loop best in a gated cell of the reference) against every script of
the gated set, candidate-major. Its results.json is the matrix file (``kind`` "hg_held_matrix", the format written in
``ste/hg_matrix``'s docstring): the cells as above (roles: the candidate's kind and why), the candidates and the
inclusion rule's numbers, and the teachers picked by code from the held counts (``hg_matrix.pick_teachers``: S / C the
maximin, M per cell); no ``marks_preview``. ``of_record`` as above. The lead commits the run of record's results.json
byte for byte as ``configs/ste_hg_imit/held12_matrix_<size>.json`` and pins its sha256 in the HG-I gate files. It reads
the frozen ``configs/ste_hg/route1_<size>_gates.toml`` (spec section 5), launched through
``scripts/ste_job.py launch --task HG-I.0 ... --gpu-h H -- ... --matrix --cap-h H``. A matrix folder is another run than
a held-line folder (``run.json`` ``mode``): either command on the other's folder is refused (exit 2). Scripts only, a
measurement, not a training run: no clips (spec section 6); its record says so."""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402
import torch  # noqa: E402

import ste_exploit_l012 as driver  # noqa: E402  (the HG preflight parts: noise, reference, simulator label)
import ste_sweep_l011 as l011  # noqa: E402  (code pinning, JSON writing)
from svg_training.opponents.scripted import make_strategy  # noqa: E402
from svg_training.ste import atomic, exploit, hg_matrix, noise_rule, scoring, sweep  # noqa: E402
from svg_training.ste.run_contract import (EXIT_CONTROL_FAILED, EXIT_DONE, EXIT_FOR_STOP, EXIT_NONFINITE,  # noqa: E402
                                           EXIT_REFUSED, STOP_CAP, RunBusyError, RunGuard)

HOUR_S = 3600.0
PINNED_SHA, GATES_COPY, CONTROLS_FILE = "gates.sha256", "gates.toml", "controls.json"
RUN_FILE, RESULTS, RESULTS_MD, PER_GAME = "run.json", "results.json", "results.md", "per_game.npz"
PASS, FAIL = scoring.PASS, scoring.FAIL
HELD = "held:"                     # a held script's cell name prefix (never a registry name); one object per cell
PHASES = ("hold1", "held", "done")
CLOSEST_TOL_M = 1e-9               # closest 3-D approaches further apart than this differ (INFO)


def say(text: str) -> None:
    print(f"[held line] {text}", flush=True)


def refuse(text: str) -> int:
    print(f"refused: {text}", file=sys.stderr, flush=True)
    return EXIT_REFUSED


def parse(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="ste_hg_held_line.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--gates", type=Path, required=True, help="an HG gate file (configs/ste_hg/route1_<size>_gates.toml)")
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--cap-h", type=float, required=True, help="cap in effective hours (= the launcher's --gpu-h)")
    ap.add_argument("--device", default="cuda", help="cuda (the run of record) or cpu (tests)")
    ap.add_argument("--games", type=int, help="games a cell (default: the gate file's [run] eval_games)")
    ap.add_argument("--hold", type=int, help="ticks the command is held (default: [trainer] decision_ticks)")
    ap.add_argument("--expect-gates-sha256", help="refuse unless the gate file has this sha256")
    ap.add_argument("--allow-code-change", action="store_true",
                    help="resume although the code differs from the first launch's (recorded in code.json)")
    ap.add_argument("--matrix", action="store_true",
                    help="HG-I B12x: every teacher candidate against the gated set (the held-12 matrix file)")
    return ap.parse_args(argv)


def cell_roles(gates) -> dict:
    """{(guard, strike): [role, ...]}: BEST_<size> v a gated script, and/or a run 0 arm's mark cell."""
    size = str(gates.run["size"]).upper()
    roles: dict = {}
    for cell in exploit.k1r_cells(gates):
        roles.setdefault(cell, []).append(f"BEST_{size} v the gated set (no-drop line, decision-rate INFO)")
    for name, a in exploit.run0_arms(gates).items():
        roles.setdefault((a["mark_script"], a["script"]), []).append(f"run 0 {name} mark")
    return roles


def problem_of(args: argparse.Namespace, gates) -> str | None:
    """The reason to refuse, or None (every check before the run folder is touched)."""
    if gates.hg is None or exploit.run0_side(gates) != exploit.RUN0_GUARD:
        return "the held line runs on an HG gate file ([hg] and a Guard run 0: configs/ste_hg/route1_<size>_gates.toml)"
    if exploit.replay_mode(gates.controls) != exploit.REPLAY_BAND:
        return '[controls] replay_mode must be "band": the hold-1 control compares counts in a band (spec B11, B12)'
    problems = exploit.game_file_problems(gates)
    if problems:
        return "game file(s) differ from the gate file: " + "; ".join(problems)
    for check in (driver.noise_preflight, driver.reference_problem):
        reason = check(gates)
        if reason:
            return reason
    if args.expect_gates_sha256 and args.expect_gates_sha256 != gates.sha256:
        return f"the gate file has sha256 {gates.sha256}, expected {args.expect_gates_sha256}"
    ref = exploit.load_reference(exploit.ROOT / gates.reference["file"])
    if not 1 <= args.games <= ref.games:
        return f"--games must be 1..{ref.games} (the reference's starts), got {args.games}"
    if args.matrix and str(gates.run["size"]) not in hg_matrix.ARMS:
        return f"--matrix: size {gates.run['size']} has no HG-I arm (sizes {sorted(hg_matrix.ARMS)})"
    if args.hold < 2:
        return f"--hold must be at least 2 ticks (1 is the control, played anyway), got {args.hold}"
    if not (math.isfinite(args.cap_h) and args.cap_h > 0):
        return f"--cap-h must be a finite number of hours above 0, got {args.cap_h!r}"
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
    if pinned.is_file() and pinned.read_text().strip() != gates.sha256:
        return (f"the gate file changed since the first launch in {args.run_dir} (pinned {pinned.read_text().strip()}, "
                f"now {gates.sha256}): a new run needs a new run folder")
    run_file = args.run_dir / RUN_FILE
    if run_file.is_file():
        was, now = json.loads(run_file.read_text()), run_block(args, gates)
        keys = list(dict.fromkeys([*now, *was]))            # B12x: a key of either side (the matrix's "mode")
        differ = [f"{k} {was.get(k)!r} (this command: {now.get(k)!r})" for k in keys if was.get(k) != now.get(k)]
        if differ:
            return f"{run_file} was started as another run: {'; '.join(differ)}; resume it with its own command"
    return None


def run_block(args: argparse.Namespace, gates) -> dict:
    block = {"gates_sha256": gates.sha256, "size": gates.run["size"], "games": int(args.games), "hold": int(args.hold),
             "device": str(args.device)}
    if args.matrix:                                      # B12x; a held-line folder keeps its run.json as before
        block["mode"] = "matrix"
    return block


def play(gates, ref, cells: list, n: int, hold: int, device: str, should_stop) -> dict:
    """Every cell's Guard script held ``hold`` ticks (one script object per cell) against its Strike script closed loop,
    one batch on the reference's first ``n`` starts and its game seed (the noise stream's)."""
    cfg = exploit.variant_cfg(gates, gates.run0["variant"])
    seed = int(ref.meta["seed"])
    names = [(f"{HELD}{g}@{s}", s) for g, s in cells]
    players = {name: make_strategy(g, "guard", cfg, n, device, seed + exploit.GUARD_SEED_OFFSET)
               for (name, _), (g, _) in zip(names, cells)}
    return exploit.play_cells(cfg, gates.run["size"], ref, names, n, device, seed, int(gates.run["ticks_cap"]),
                              hold_ticks=hold, should_stop=should_stop, players=players)


def keep(pg: dict, cells: list, n: int) -> dict:
    """What the state keeps of a batch: per cell the per-game arrays the controls and results read, and the plumbing."""
    per = [exploit.slice_cell(pg, k, n) for k in range(len(cells))]
    return {"outcome": np.stack([p["outcome"] for p in per]), "end_step": np.stack([p["end_step"] for p in per]),
            "tags": np.stack([p["tags"] for p in per]), "strikes_left": np.stack([p["strikes_left"] for p in per]),
            "closest_3d_m": np.stack([p["closest_3d_m"] for p in per])}


def hold1_controls(gates, ref, pg: dict, cells: list, n: int, device: str) -> tuple[dict, list]:
    """The hold-1 control: each cell's hold count in its band around the reference cell's (``exploit.replay_ok``, band
    mode), and the plumbing controls of the batch. (controls, per-cell band rows)."""
    rv = exploit.ref_variant(gates, gates.run0["variant"])
    cap = int(gates.run["ticks_cap"])
    rows, bad, text = [], [], []
    sd, floor = gates.controls["replay_band_sd"], gates.controls["replay_band_floor_games"]
    for k, (g, s) in enumerate(cells):
        mine = exploit.slice_cell(pg, k, n)
        base = {key: v[:n] for key, v in ref.cell(rv, g, s).items()}
        good, detail = exploit.replay_ok(mine, base, device, gates.controls, ticks_cap=cap)
        k_ref = exploit.counts(exploit.truncated(base, cap))["holds"]
        rows.append({"band": exploit.band_tol(k_ref, n, sd, floor), "k_ref": k_ref, "status": PASS if good else FAIL})
        text.append(f"{g} v {s}: {'ok' if good else 'OUT'} ({detail})")
        if not good:
            bad.append(f"{g} v {s}")
    controls = {"ctl_hold1_band": {"status": FAIL if bad else PASS, "phase": "hold1",
                                   "detail": (f"hold 1 against the reference cell, counts in the band ({sd} SD of the "
                                              f"difference, floor {floor} games); cells out of the band: {bad}; "
                                              if bad else f"every cell's hold count in its band at hold 1 ({sd} SD of "
                                              f"the difference, floor {floor} games); ") + "; ".join(text)}}
    controls.update(scoring.plumbing_controls(pg, ref, n, "hold1"))
    return controls, rows


def _wins(outcome) -> np.ndarray:
    return np.asarray(outcome) == exploit.GUARD_WIN


def cell_rows(gates, ref, cells: list, n: int, hold1: dict, held: dict, bands: list, roles: dict | None = None) -> list:
    rv = exploit.ref_variant(gates, gates.run0["variant"])
    roles = cell_roles(gates) if roles is None else roles
    rows = []
    for k, (g, s) in enumerate(cells):
        base = {key: v[:n] for key, v in ref.cell(rv, g, s).items()}
        c, h1, h = _wins(base["outcome"]), _wins(hold1["outcome"][k]), _wins(held["outcome"][k])
        a = {key: hold1[key][k] for key in exploit.EXACT}
        b = {key: held[key][k] for key in exploit.EXACT}
        closest = np.abs(np.asarray(hold1["closest_3d_m"][k]) - np.asarray(held["closest_3d_m"][k])) > CLOSEST_TOL_M
        rows.append({"guard": g, "strike": s, "roles": roles.get((g, s), []),
                     "closed": exploit._rate(int(c.sum()), n),
                     "hold1": {**exploit._rate(int(h1.sum()), n), **bands[k]},
                     "held": exploit._rate(int(h.sum()), n),
                     "held_minus_closed": (int(h.sum()) - int(c.sum())) / n,
                     "held_v_hold1": {"both": int(np.sum(h & h1)), "held_only": int(np.sum(h & ~h1)),
                                      "hold1_only": int(np.sum(~h & h1)), "neither": int(np.sum(~h & ~h1)),
                                      "differ": exploit.agreement(b, a)["differ"],
                                      "closest_differ": int(np.sum(np.any(closest.reshape(n, -1), axis=1)))}})
    return rows


def marks_preview(gates, ref, result: dict) -> dict:
    """INFO: the run 0 marks and the no-drop line D1 gives with this result as the held line (the same code)."""
    run0 = {}
    for name in exploit.run0_arms(gates):
        m = exploit.run0_mark(ref, gates, name, held=result)
        margin = float(gates.run0["margin"])
        run0[name] = {**m, "cell": list(m["cell"]), "margin": margin,
                      "used_threshold": m["k"] / m["n"] - margin,
                      "closed_threshold": m["closed"]["k"] / m["closed"]["n"] - margin}
    return {"run0": run0, "no_drop": exploit.hg_no_drop_line(gates, ref, result),
            "note": "INFO: what spec section 21 D1 gives with this file as [hg] held_line (exploit.run0_mark, "
                    "exploit.hg_no_drop_line); the gate reads the committed, pinned file only"}


def main(argv: list[str] | None = None) -> int:
    args = parse(list(sys.argv[1:] if argv is None else argv))
    try:
        gates = exploit.load_gates(args.gates)
    except (OSError, ValueError) as err:
        return refuse(f"gate file {args.gates}: {err}")
    if gates.hg is not None:
        args.games = int(args.games if args.games is not None else gates.run["eval_games"])
        args.hold = int(args.hold if args.hold is not None else gates.trainer["decision_ticks"])
    reason = problem_of(args, gates)
    if reason:
        return refuse(reason)
    controls_file = args.run_dir / CONTROLS_FILE
    if controls_file.is_file():
        statuses = {v["status"] for v in json.loads(controls_file.read_text()).values()}
        if scoring.NONFINITE in statuses:
            print(f"a non-finite action was recorded in {controls_file}: exit {EXIT_NONFINITE}, no retry", file=sys.stderr)
            return EXIT_NONFINITE
        if FAIL in statuses:
            print(f"a control failed in {controls_file}: read it; a new run needs a new run folder (exit "
                  f"{EXIT_CONTROL_FAILED}, CONTROL_FAILED)", file=sys.stderr)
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
                atomic.write_text(args.run_dir / PINNED_SHA, gates.sha256 + "\n")
            if not (args.run_dir / RUN_FILE).is_file():
                l011.write_json(args.run_dir / RUN_FILE, run_block(args, gates))
            return run(gates, args, guard)
    except RunBusyError as err:
        return refuse(str(err))


def run(gates, args: argparse.Namespace, guard: RunGuard) -> int:
    ref = exploit.load_reference(exploit.ROOT / gates.reference["file"])
    n, device = int(args.games), str(args.device)
    inc = hg_matrix.reference_inclusion(gates, ref) if args.matrix else None
    cells = (hg_matrix.matrix_cells([c["guard"] for c in inc["candidates"]], exploit.hg_gated_set(gates))
             if args.matrix else exploit.held_line_cells(gates))
    resumed = guard.load_latest()
    state = resumed.state if resumed is not None else {"phase": "hold1"}
    if state["phase"] == "done":
        say(f"done already ({args.run_dir / RESULTS}); nothing to do")
        return EXIT_DONE
    every = int(gates.run["cap_check_every_ticks"])
    ticks = [0]

    def should_stop() -> bool:
        if guard.stop_requested:
            return True
        ticks[0] += 1
        return ticks[0] % every == 0 and guard.cap_reached()

    def stop() -> int:
        reason = guard.stop_reason() or STOP_CAP
        guard.save(PHASES.index(state["phase"]), state)
        say(f"stopped ({reason}) in phase {state['phase']}; the same command resumes")
        return EXIT_FOR_STOP.get(reason, EXIT_NONFINITE)

    say(f"{gates.run['size']}{' matrix' if args.matrix else ''}: {len(cells)} cells x {n} games, hold 1 then "
        f"{args.hold}, device {device}, phase {state['phase']}; gate sha256 {gates.sha256[:12]}")
    if state["phase"] == "hold1":
        try:
            pg = play(gates, ref, cells, n, 1, device, should_stop)
        except sweep.SweepStopped:
            return stop()
        controls, bands = hold1_controls(gates, ref, pg, cells, n, device)
        l011.write_json(args.run_dir / CONTROLS_FILE, controls)
        say("hold-1 controls: " + ", ".join(f"{k} {v['status']}" for k, v in controls.items()))
        code = scoring.ending(controls)
        if code is not None:
            say(f"{'NON-FINITE' if code == EXIT_NONFINITE else 'CONTROL FAILED'}: nothing published (exit {code})")
            return code
        state.update(phase="held", hold1=keep(pg, cells, n), bands=bands)
        guard.save(PHASES.index("held"), state)
    if state["phase"] == "held":
        try:
            pg = play(gates, ref, cells, n, int(args.hold), device, should_stop)
        except sweep.SweepStopped:
            return stop()
        controls = json.loads((args.run_dir / CONTROLS_FILE).read_text())
        controls.update(scoring.plumbing_controls(pg, ref, n, "held", suffix="_held"))
        l011.write_json(args.run_dir / CONTROLS_FILE, controls)
        code = scoring.ending(controls)
        if code is not None:
            say(f"{'NON-FINITE' if code == EXIT_NONFINITE else 'CONTROL FAILED'} in the held batch (exit {code})")
            return code
        state["held"] = keep(pg, cells, n)
    held_arrays, hold1 = state["held"], state["hold1"]
    np.savez(args.run_dir / PER_GAME, cells=np.array([f"{g} v {s}" for g, s in cells]),
             hold1_outcome=hold1["outcome"], hold1_end_step=hold1["end_step"], held_outcome=held_arrays["outcome"],
             held_end_step=held_arrays["end_step"])
    controls = json.loads((args.run_dir / CONTROLS_FILE).read_text())
    game = gates.games[exploit.train_game(gates, gates.run0["variant"])]
    noise = exploit.position_noise(gates)
    if args.matrix:
        result = matrix_result(gates, ref, args, guard, inc, cells, n, device, controls, state, game, noise)
        l011.write_json(args.run_dir / RESULTS, result)
        atomic.write_text(args.run_dir / RESULTS_MD, render_matrix(result))
        state["phase"] = "done"
        guard.save(PHASES.index("done"), state)
        say(f"done: {args.run_dir / RESULTS_MD}")
        return EXIT_DONE
    result = {
        "kind": exploit.HELD_LINE_KIND,
        "what": (f"HG B12, the held-script line (spec ste_learning/drafts/TRAIN_HG_SPEC.md sections 5, 12, 18 row 10, 21 "
                 f"D1; scripts/ste_hg_held_line.py): BEST_{str(gates.run['size']).upper()} against the gated set and "
                 f"each run 0 mark script in its cell, the Guard command held {args.hold} ticks and at hold 1, against "
                 f"the closed-loop reference cell; observed in the training simulator"),
        "simulator": driver.simulator_of(gates), "size": gates.run["size"], "games": n, "hold_ticks": int(args.hold),
        "device": device, "position_noise": noise, "noise_label": exploit.noise_label(gates),
        "gates_sha256": gates.sha256, "gate_file": str(args.gates),
        "reference_sha256": gates.reference["sha256"], "start_sha256": gates.reference["start_sha256"],
        "reference_label": exploit.reference_label(gates), "game": {"file": game.file, "sha256": game.sha256},
        "ticks_cap": int(gates.run["ticks_cap"]), "best_script": exploit.hg_best(gates),
        "gated_set": exploit.hg_gated_set(gates),
        "controls": controls,
        "cells": cell_rows(gates, ref, cells, n, hold1, held_arrays, state["bands"]),
        "machine": driver.machine(), "code": json.loads((args.run_dir / l011.CODE_FILE).read_text()),
        "effective_s": guard.effective_s(), "cap_h": args.cap_h,
    }
    result["of_record"] = bool(n == int(gates.run["eval_games"]) == ref.games
                               and int(args.hold) == int(gates.trainer["decision_ticks"])
                               and noise == noise_rule.NOISE_ON and all(v["status"] == PASS for v in controls.values()))
    result["marks_preview"] = marks_preview(gates, ref, result)
    result["complete"] = True                     # written last
    l011.write_json(args.run_dir / RESULTS, result)
    atomic.write_text(args.run_dir / RESULTS_MD, render(result))
    state["phase"] = "done"
    guard.save(PHASES.index("done"), state)
    say(f"done: {args.run_dir / RESULTS_MD}")
    return EXIT_DONE


def matrix_result(gates, ref, args: argparse.Namespace, guard: RunGuard, inc: dict, cells: list, n: int, device: str,
                  controls: dict, state: dict, game, noise: str) -> dict:
    """B12x: the matrix file (``ste/hg_matrix``'s docstring), ``complete`` last."""
    roles = {(c["guard"], s): [hg_matrix.role_of(c)] for c in inc["candidates"] for s in exploit.hg_gated_set(gates)}
    result = {
        "kind": hg_matrix.MATRIX_KIND, "format": hg_matrix.FORMAT,
        "what": (f"HG-I B12x, the held-12 matrix (spec ste_learning/drafts/TRAIN_HG_IMIT_SPEC.md sections 2, 5 and 7 "
                 f"step 1; scripts/ste_hg_held_line.py --matrix): every teacher candidate against the gated set, the "
                 f"Guard command held {args.hold} ticks and at hold 1, against the closed-loop reference cell; the "
                 f"teachers picked by code; scripts only (a measurement, no training, no clips); observed in the "
                 f"training simulator"),
        "synthetic": False,
        "simulator": driver.simulator_of(gates), "size": gates.run["size"], "games": n, "hold_ticks": int(args.hold),
        "device": device, "position_noise": noise, "noise_label": exploit.noise_label(gates),
        "gates_sha256": gates.sha256, "gate_file": str(args.gates),
        "reference_sha256": gates.reference["sha256"], "start_sha256": gates.reference["start_sha256"],
        "reference_label": exploit.reference_label(gates), "game": {"file": game.file, "sha256": game.sha256},
        "ticks_cap": int(gates.run["ticks_cap"]), "gated_set": exploit.hg_gated_set(gates),
        "inclusion": inc["inclusion"], "candidates": inc["candidates"],
        "controls": controls,
        "cells": cell_rows(gates, ref, cells, n, state["hold1"], state["held"], state["bands"], roles=roles),
        "machine": hg_matrix.machine_block(driver.machine()),       # no host name: committed byte for byte (privacy)
        "code": json.loads((args.run_dir / l011.CODE_FILE).read_text()),
        "effective_s": guard.effective_s(), "cap_h": args.cap_h,
    }
    result["teachers"] = hg_matrix.teachers_of_doc(result)
    result["of_record"] = bool(n == int(gates.run["eval_games"]) == ref.games
                               and int(args.hold) == int(gates.trainer["decision_ticks"])
                               and noise == noise_rule.NOISE_ON and all(v["status"] == PASS for v in controls.values()))
    result["complete"] = True                     # written last
    return result


def render_matrix(result: dict) -> str:
    t = result["teachers"]
    lines = [f"Simulator: {result['simulator']}", "",
             f"# HG-I B12x held-12 matrix, {result['size']}: every teacher candidate, the Guard command held "
             f"{result['hold_ticks']} ticks", "",
             f"{result['games']} games a cell on {result['reference_label']}'s starts, device {result['device']}, "
             f"position noise {result['position_noise']}"
             + (f" ({result['noise_label']})" if result.get("noise_label") else "")
             + f"; of record: {result['of_record']}. Control: {result['controls']['ctl_hold1_band']['status']} "
               f"(hold 1 in the band around the reference cell). Wilson 95 % intervals. Scripts only: no clips "
               f"(spec section 6).", "", "## Candidates (spec section 2, the inclusion rule)", ""]
    lines += [f"{i + 1}. {c['guard']} ({c['kind']}): {c['why']}" for i, c in enumerate(result["candidates"])]
    lines += ["", "| Guard script | Strike script | Closed loop (reference) | Hold 1 (band) | Held | Held - closed |",
              "|---|---|---|---|---|---|"]
    for c in result["cells"]:
        lines.append(f"| {c['guard']} | {c['strike']} | {_cell_text(c['closed'])} | {_cell_text(c['hold1'])} (+/- "
                     f"{c['hold1']['band']}, {c['hold1']['status']}) | {_cell_text(c['held'])} | "
                     f"{c['held_minus_closed']:+.3f} |")
    m = t["maximin"]
    lines += ["", "## Teachers (computed by code from the held counts; spec section 2)", "",
              f"- Maximin (S rule): {m['guard']}, worst {m['worst_k']}/{m['n']} v {m['worst_strike']}.",
              "- Per cell (M rule): " + "; ".join(f"{s} {c['guard']} {c['k']}/{c['n']}"
                                                   for s, c in t["per_cell"].items()) + ".",
              f"- M is S: {t['m_is_s']}.", "- Arms: " + "; ".join(
                  f"{arm} {v if not isinstance(v, dict) else ', '.join(f'{s} {g}' for s, g in v.items())}"
                  if v is not None else f"{arm} none (M is S: M does not run)" for arm, v in t["arms"].items()) + ".",
              "- Worst held cell of each candidate (INFO): " + "; ".join(
                  f"{g} {w['k']}/{w['n']} v {w['strike']}" for g, w in t["worst_of"].items()) + "."]
    return "\n".join(lines) + "\n"


def _cell_text(r: dict) -> str:
    lo, hi = r["ci"]
    return f"{r['k']}/{r['n']} ({100 * lo:.1f}-{100 * hi:.1f} %)"


def render(result: dict) -> str:
    size = str(result["size"]).upper()
    lines = [f"Simulator: {result['simulator']}", "",
             f"# HG B12 held-script line, {result['size']}: the Guard command held {result['hold_ticks']} ticks",
             "", f"{result['games']} games a cell on {result['reference_label']}'s starts, device {result['device']}, "
                 f"position noise {result['position_noise']}"
             + (f" ({result['noise_label']})" if result.get("noise_label") else "")
             + f"; of record: {result['of_record']}. Control: {result['controls']['ctl_hold1_band']['status']} "
               f"(hold 1 in the band around the reference cell). Wilson 95 % intervals.",
             "", "| Guard script | Strike script | Role | Closed loop (reference) | Hold 1 (band) | Held | Held - closed "
                 "| Held v hold 1: differ |", "|---|---|---|---|---|---|---|---|"]
    for c in result["cells"]:
        lines.append(f"| {c['guard']} | {c['strike']} | {'; '.join(c['roles'])} | {_cell_text(c['closed'])} | "
                     f"{_cell_text(c['hold1'])} (+/- {c['hold1']['band']}, {c['hold1']['status']}) | "
                     f"{_cell_text(c['held'])} | {c['held_minus_closed']:+.3f} | {c['held_v_hold1']['differ']} |")
    prev = result["marks_preview"]
    lines += ["", "## What spec section 21 D1 gives with this file as the held line (INFO)", "",
              "| Line | Cell | Closed loop | Held | Used | Threshold used | Closed-loop threshold (INFO) |",
              "|---|---|---|---|---|---|---|"]
    for name, m in prev["run0"].items():
        lines.append(f"| run 0 {name} | {m['cell'][0]} v {m['cell'][1]} | {m['closed']['k']}/{m['closed']['n']} | "
                     f"{m['held12']['k']}/{m['held12']['n']} | {m['source']} | {m['used_threshold']:.4f} | "
                     f"{m['closed_threshold']:.4f} |")
    nd = prev["no_drop"]
    if nd is not None:
        h = nd["held12"]
        lines.append(f"| C-{result['size']} no-drop (BAR_{size} - M_MARGIN) | closed {nd['closed_loop']['cell'][1]}, "
                     f"held {h['cell'][1]} | {nd['closed_loop']['k']}/{nd['closed_loop']['n']} | {h['k']}/{h['n']} | "
                     f"{nd['source']} | {nd['line']:.4f} (>= {nd['min_holds']} of {nd['n']}) | "
                     f"{nd['closed_loop']['line']:.4f} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main())
