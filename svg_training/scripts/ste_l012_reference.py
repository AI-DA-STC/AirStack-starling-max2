#!/usr/bin/env python
"""STE task L0.12 Best-response test: write the T44 reference file from T44's run folder (read only).

    ste_l012_reference.py --t44 <T44 run folder> --out configs/ste_l012/t44_reference.npz [--variants base,tag_1p2,tag_1p4]

T44 (the L0.11 Screening sweep, records/2026-11-21_ste_l011_screen_record.md) ran on CUDA. A CPU generator does not
reproduce its start draw, so L0.12 replays T44's OWN starts: this script copies them (``start_pos_m`` of the first cell of
the first variant, 1,000 games) and the per-game results of every cell of the named variants (``ste/exploit.PER_GAME``)
into one compressed file, with T44's gate sha256 and seed. It refuses (exit 2, nothing written) when a variant is missing
or when any cell of the named variants started from other positions (they must share one start set: T44's
``paired_starts`` control). It also refuses (L0.12b, QC 1) a run folder whose job did not exit 0 (``exit_code``, written
by scripts/ste_job.py) or whose ``controls.json`` holds a control that is not PASS: a reference comes from a finished,
readable run only. The L0.12 gate file pins the file's sha256 and the start sha256.

STE L2.7 (R68 ratio test): ``--as-variant <game name>`` stores the cells of ONE group of another run (T70's
``ctl_tag_off_landing``) under the game name that the replaying gate file's ``[reference] variant`` uses, and
``--source <text>`` names the run it came from; the meta then also lists the source ``groups``. Without the two options
the file is written exactly as before."""
from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))

import numpy as np  # noqa: E402

from svg_training.ste import exploit  # noqa: E402

DEFAULT_VARIANTS = "base,tag_1p2,tag_1p4"
DEFAULT_SOURCE = "T44 (L0.11 Screening sweep) run folder"


def unreadable(run: Path) -> str | None:
    """Why a run folder may not give a reference (its job did not exit 0, or a control is not PASS), or None."""
    code = (run / "exit_code").read_text().strip() if (run / "exit_code").is_file() else None
    if code != "0":
        return f"{run}: the job's exit_code is {code!r}, not 0 (launch through scripts/ste_job.py; a finished run only)"
    if not (run / "controls.json").is_file():
        return f"{run}: no controls.json"
    bad = {k: v["status"] for k, v in json.loads((run / "controls.json").read_text()).items() if v["status"] != "PASS"}
    return f"{run}: control(s) not PASS: {bad}" if bad else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--t44", type=Path, required=True, help="T44's run folder (cells/*.json and *.npz; read only)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--variants", default=DEFAULT_VARIANTS)
    ap.add_argument("--as-variant", help="store the one group of --variants under this game name (STE L2.7)")
    ap.add_argument("--source", default=DEFAULT_SOURCE, help="where the cells come from (the meta's source)")
    a = ap.parse_args(argv)
    variants = [v.strip() for v in a.variants.split(",") if v.strip()]
    if a.as_variant is not None and len(variants) != 1:
        print(f"refused: --as-variant renames one group, --variants names {len(variants)}", file=sys.stderr)
        return 2
    problem = unreadable(a.t44)
    if problem:
        print(f"refused: {problem}", file=sys.stderr)
        return 2
    starts = miss = None
    sha = None
    cells: dict = {}
    for v in variants:
        batches = sorted((a.t44 / "cells").glob(f"{v}__b*.json"))
        if not batches:
            print(f"refused: no cell file of variant {v!r} in {a.t44 / 'cells'}", file=sys.stderr)
            return 2
        for path in batches:
            data = json.loads(path.read_text())
            z = np.load(path.with_suffix(".npz"))
            n = data["games"] // len(data["cells"])
            for k, (g, s) in enumerate(data["cells"]):
                sl = slice(k * n, (k + 1) * n)
                here = exploit.starts_sha(z["start_pos_m"][sl])
                if here != data["start_sha256"][k]:
                    print(f"refused: {path.name} cell {g} v {s}: start sha256 {here} is not the recorded "
                          f"{data['start_sha256'][k]}", file=sys.stderr)
                    return 2
                if sha is None:
                    starts, miss, sha = z["start_pos_m"][sl].copy(), z["start_miss"][sl].copy(), here
                elif here != sha:
                    print(f"refused: {path.name} cell {g} v {s} started from other positions ({here[:12]} v "
                          f"{sha[:12]}): the variants must share one start set", file=sys.stderr)
                    return 2
                cells[(a.as_variant or v, g, s)] = {f: z[f][sl] for f in exploit.PER_GAME}
    gates_sha = (a.t44 / "gates.sha256").read_text().strip() if (a.t44 / "gates.sha256").is_file() else "unknown"
    seed = None
    if (a.t44 / "gates.toml").is_file():
        seed = int(tomllib.loads((a.t44 / "gates.toml").read_text())["run"]["seed"])
    meta = {"source": a.source, "t44_run": a.t44.name, "t44_gates_sha256": gates_sha,
            "seed": seed, "variants": [a.as_variant] if a.as_variant else variants, "games": int(starts.shape[0]),
            "start_sha256": sha}
    if a.as_variant:
        meta["groups"] = variants
    a.out.parent.mkdir(parents=True, exist_ok=True)
    exploit.write_reference(a.out, starts, miss, cells, meta)
    print(f"wrote {a.out}: {len(cells)} cells of {variants}, {starts.shape[0]} starts (sha256 {sha[:16]}), "
          f"file sha256 {exploit.sha256_file(a.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
