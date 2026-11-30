"""Section 2 step 3 of LS1R_BUILD_1P15_PLAN.md (scratch, CPU, not of record): step E's replay (e/code/e_run.py) for this
check's 1.15 m refits. Every gated cell (T94's R1 network batches; Strike's 26 INFO cells too, reported) at 1,000 games a
cell on T44's starts, paired with step C's stored script games (runs/2026-11-27_ste_ls12_1p15_scripts_<side>), the
R52-filled gate file (harness.py), plus the controls:
  --oracle      the script-oracle arm (stage c2): equal to the scripted arm game for game in every cell (0 changed games)
  --unfitted    the C4 analogue: an unfitted R2 assembly (seed 150003, all-ones mask, normaliser from 50,000 of this
                check's 1.15 m training rows), the 30 fixed gated cells; mark: at least 15 miss
  --permuted    the permuted-code analogue of C3 / C5: the assembly under eq.PermutedNet (cells.toml [permutation]: code
                k flies the network of code perm[k], each code moved one place on) in the read's own c5_permuted batches
                (the 30 fixed gated cells); mark: at least 15 miss
The log prints batch names and seconds only; results go to <run>/results/<name>.json.

usage (from svg_training/):
  replay3.py <name> <side> <skill>=<fit tag> [...]               the assembly, every gated (and INFO) cell
  replay3.py <name> <side> --permuted <skill>=<fit tag> [...]    the permuted-code analogue of that assembly
  replay3.py <name> <side> --unfitted | --oracle
  --batches N (tiny test only): play only the first N batches (games per cell stay 1,000: the stored script games are
  1,000 a cell); recorded in the json, and the judge refuses such a file."""
import json
import os
import sys
import time
from pathlib import Path

import torch

import lsr
from harness import ctx_of, net_batches, cells, eq, SHA

torch.set_num_threads(6)
RUN = Path(os.environ.get("P4_RUN", str(lsr.RUN)))     # nets/, s1/, results/ (P4_RUN: the tiny test only)
OUT = RUN / "results"
OUT.mkdir(parents=True, exist_ok=True)
args = sys.argv[1:]
max_batches = None
if "--batches" in args:
    i = args.index("--batches"); max_batches = int(args[i + 1]); del args[i:i + 2]
name, side, rest = args[0], args[1], args[2:]


def log(s):
    print(s, flush=True)


def load_parts(specs):
    parts = {}
    for spec in specs:
        sk, tag = spec.split("=")
        meta = json.loads((RUN / "s1" / f"{tag}.json").read_text())
        assert meta["skill"] == sk and meta["side"] == side, (spec, meta["skill"], meta["side"])
        parts[sk] = (torch.load(RUN / "nets" / f"{tag}.pt", weights_only=False).to(DEVICE).eval().requires_grad_(False),
                     meta["rung"])
    return parts


def cut(bs):
    return bs if max_batches is None else bs[:max_batches]


ctx = ctx_of(side)
DEVICE = os.environ.get("P4_DEVICE", "cpu")          # GPU-against-CPU measurement (owner "ok", 30 Nov): cuda
ctx.device = DEVICE
batches_all = eq.plan_batches(ctx)
reader = eq.Reader(ctx, batches_all)
limits, controls = ctx.g.limits, ctx.g.controls
t_start = time.time()
base = {"name": name, "device": DEVICE, "side": side, "n": ctx.n, "tag_m": float(ctx.cfg.tag.radius_m), "gates_sha256": SHA, "max_batches": max_batches}

if rest == ["--oracle"]:
    bs = cut([b for b in batches_all if b.stage == eq.STAGE_C2])
    ok, flips, n_cells = True, 0, 0
    for b in bs:
        t0 = time.perf_counter()
        pg = eq.play_batch(ctx, b, reader, None, lambda: False)
        ctl = eq.batch_control(ctx, b, pg, reader)
        ok &= ctl["status"] == "PASS"
        for i, c in enumerate(b.cells):
            e = eq.cell_entry(eq.exploit.slice_cell(pg, i, ctx.n), reader.reference(c), side, ctx.z_cell)
            flips += int(e["flips"]); n_cells += 1
        log(f"  {b.name}: {len(b.cells)} cells, {time.perf_counter() - t0:.0f} s, {ctl['status']}")
    out = {**base, "control": "oracle", "oracle_pass": bool(ok), "cells": n_cells, "changed_games": flips,
           "pass": bool(ok and flips == 0), "seconds": time.time() - t_start}
    json.dump(out, open(OUT / f"{name}.json", "w"), indent=1)
    log(f"[{name}] script-oracle arm {side}: {n_cells} cells, {flips} changed games ({time.time() - t_start:.0f} s); done")
    sys.exit(0)

if rest == ["--unfitted"] or (rest and rest[0] == "--permuted"):
    if rest == ["--unfitted"]:
        train, _ = lsr.load_rows(side, n_train=50_000)
        parts = {}
        for sk in lsr.SKILLS[side]:
            torch.manual_seed(150003)
            x, fr, ex = lsr.feats_chunked(train["obs"], train["slot"], side, sk, "R2")
            net = lsr.SkillMLP(x.shape[1], lsr.out_dim_of(sk), 1, [128, 128, 128], x.mean(0), x.std(0).clamp(min=0.01),
                               ((x == 0) | (x == 1)).all(0))
            net.register_buffer("out_mask", torch.ones(4))
            parts[sk] = (net.eval().requires_grad_(False), "R2")
        del train
        control, key = "c4_unfitted", "unfitted_min_miss_cells"
        bs = [b for b in net_batches(ctx, info=False) if all(c.kind == cells.FIXED for c in b.cells)]
        assembly = {sk: "unfitted" for sk in parts}
    else:
        parts = load_parts(rest[1:])
        control, key = "permuted", "permuted_min_miss_cells"
        bs = [b for b in batches_all if b.stage == eq.STAGE_C5]       # PermutedNet(asm, [permutation]) by eq.arms
        assembly = {sk: spec.split("=")[1] for sk, spec in zip(parts, rest[1:])}
    bs = cut(bs)
    asm = lsr.Assembly(side, parts)
    ctx.net, ctx.net_sha = asm, "pilot"
    log(f"[{name}] {side} {control}: {len(bs)} batches")
    rows = []
    for b in bs:
        t0 = time.perf_counter()
        pg = eq.play_batch(ctx, b, reader, None, lambda: False)
        for i, c in enumerate(b.cells):
            assert c.kind == cells.FIXED
            e = eq.cell_entry(eq.exploit.slice_cell(pg, i, ctx.n), reader.reference(c), side, ctx.z_cell)
            rows.append({"kind": c.kind, "codes": list(c.choice["flies"]), "opponent": c.opponent, "b": int(e["b"]),
                         "c": int(e["c"]), "flips": int(e["flips"]), "diff": float(e["diff"]), "ci": e["ci"]})
        log(f"  {b.name}: {len(b.cells)} cells, {time.perf_counter() - t0:.0f} s")
    miss = sum(1 for r in rows if eq.cell_failures(r, limits))
    need = int(controls[key])
    out = {**base, "control": control, "assembly": assembly, "perm": ctx.g.cells["permutation"][side]
           if control == "permuted" else None, "fixed_cells": len(rows), "miss": miss, "need": need,
           "pass": bool(miss >= need and len(rows) == 30), "rows": rows, "seconds": time.time() - t_start}
    json.dump(out, open(OUT / f"{name}.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    log(f"[{name}] {control} written: {len(rows)} cells ({time.time() - t_start:.0f} s); done")
    sys.exit(0)

parts = load_parts(rest)
bs = cut(net_batches(ctx))                    # gated (r1) and info (r2) network batches, every cell
assembly = {sk: spec.split("=")[1] for sk, spec in zip(parts, rest)}
asm = lsr.Assembly(side, parts)
ctx.net, ctx.net_sha = asm, "pilot"
log(f"[{name}] {side}: {len(bs)} batches; " + ", ".join(f"{sk}@{r}" for sk, (_, r) in parts.items()))
rows, accs, arm_pgs, ref_pgs, kinds = [], [], {}, {}, {}
players = list(ctx.spec.players)
for b in bs:
    t0 = time.perf_counter()
    pg = eq.play_batch(ctx, b, reader, None, lambda: False)
    for i, c in enumerate(b.cells):
        mine = eq.exploit.slice_cell(pg, i, ctx.n)
        ref = reader.reference(c)
        e = eq.cell_entry(mine, ref, side, ctx.z_cell)
        rows.append({"kind": c.kind, "codes": list(c.choice["flies"]), "opponent": c.opponent, "b": int(e["b"]),
                     "c": int(e["c"]), "flips": int(e["flips"]), "diff": float(e["diff"]), "ci": e["ci"],
                     "ref_wins": int(eq._wins(ref, side).sum()), "arm_wins": int(eq._wins(mine, side).sum())})
        arm_pgs[c.index], ref_pgs[c.index], kinds[c.index] = mine, ref, c.kind
        if c.kind != cells.INFO:
            accs.append(eq.acc_of(pg, i, players))
    log(f"  {b.name}: {len(b.cells)} cells, {time.perf_counter() - t0:.0f} s")
gk = {k: v for k, v in kinds.items() if v != cells.INFO}
read = eq.interval_step({k: arm_pgs[k] for k in gk}, {k: ref_pgs[k] for k in gk}, gk, side, ctx.alpha, ctx.m)
errors = eq.arm_errors(ctx, accs)
out = {**base, "assembly": assembly, "rows": rows, "pooled": read["pooled"]["all"], "errors": errors,
       "seconds": time.time() - t_start}
json.dump(out, open(OUT / f"{name}.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
log(f"[{name}] written: {len(rows)} cells ({time.time() - t_start:.0f} s); done")
