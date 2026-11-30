"""Section 2 step 1 of LS1R_BUILD_1P15_PLAN.md (scratch, CPU, not of record): rows at the 1.15 m tag with the existing
collector (ste/distil.py ``collect``, ``keep``, ``round_seed``), the R52 gate file's [data] and seeds, per team:
round index 0 (the scripts fly, script share 1) and round index 3 (the E pilot assembly flies, share 0; its errors set
the keep weights). Measured before the keep, at the collected size: the natural share of rows with a mate absent
(``Rows.absent()``) and the near-switch share (``near_switch``), per round, into <out>/shares_<side>.json.

The keep errors go through the assembly's all_flat (each skill once per row), not distil._flat_codes's K-fold repeat:
``distil._flat_codes`` is patched for networks with ``all_flat`` (the stock path otherwise, as harness.py patches
``skill_net.all_codes``); every round 3 checks the patched path against the unpatched one on 300 collected rows (1e-6).
Rows are saved as scripts/ste_ls1_distil.py saves them (ROW_FIELDS + team_size), where lsr.load_rows reads them.

usage (from svg_training/):
  collect1.py <side> [--games N] [--ticks T] [--keep-rows K] [--rounds 0,3] [--data DIR] [--out DIR]
              [--assembly e|check-s1] [--script-share S] [--stats NAME]
Defaults: [data] games 4096, ticks_per_round 600, keep_rows 2,000,000; data and shares in the run folder.

Step one of section 2's FAIL row ("Step one, data"): --rounds 4 --assembly check-s1 --script-share 0 --stats
shares_step1_<side>.json. check-s1 flies this check's own seed-1 refits (<run>/nets/P4s1_<skill>.pt, rung from
<run>/s1/P4s1_<skill>.json) in place of step E's pilot assembly. [dagger] script_share lists rounds 0 to 3 only, so a
round past it needs --script-share (no default is guessed). For any round other than 0 and 3, its starts
(round_seed(seed, r, "game")) are checked to differ from rounds 0 and 3 and from T44's stored starts before it is
collected. Defaults (assembly e, shares from [dagger], shares_<side>.json) are unchanged."""
import argparse
import json
import os
import time
from pathlib import Path

import torch

import lsr
from svg_training.ste import distil, exploit

torch.set_num_threads(6)
RUN = lsr.RUN
GATES = "configs/ste_ls1/distil_gates_1p15.toml"
GATES_SHA = "d5fdd0135e757f0fb0b462cc5291de476fb961745133508e360448ae5f91cfae"   # R52 filled
PILOTS = lsr.SVG / "runs/2026-11-27_ste_ls1r_pilots_scratch"                    # nets/ and s1/ of the R50 pilots
E_ASSEMBLY = {   # step E's deciding seed-1 assemblies (e/code/jobs.txt): Guard S1, Strike S2
    "guard": {"guard_parked_ring": "B_guard_parked_ring", "guard_mark_edge": "B_guard_mark_edge",
              "guard_mirror": "B_guard_mirror", "guard_field": "B_guard_field"},
    "strike": {"strike_straight": "B_strike_straight", "strike_flank": "B_strike_flank", "strike_high": "B_strike_high",
               "strike_low": "B_strike_low", "strike_sacrifice": "A3_strike_sacrifice",
               "strike_converge": "A3_strike_converge"}}

_orig_flat_codes = distil._flat_codes


def _patched_flat_codes(net, obs, slot, clip):
    """Pilot assemblies: every code of each row from all_flat (each skill once per row); every other network the
    stock path (K-fold repeat)."""
    if hasattr(net, "all_flat"):
        return net.all_flat_rows(obs, slot, clip)
    return _orig_flat_codes(net, obs, slot, clip)


distil._flat_codes = _patched_flat_codes


CHECK_S1 = {   # this check's own seed-1 refits (fit2.py, seed 150003): Guard all R2; Strike R3 on sacrifice, converge
    "guard": {sk: f"P4s1_{sk}" for sk in ("guard_parked_ring", "guard_mark_edge", "guard_mirror", "guard_field")},
    "strike": {sk: f"P4s1_{sk}" for sk in ("strike_straight", "strike_flank", "strike_high", "strike_low",
                                            "strike_sacrifice", "strike_converge")}}
CHECK_S1_RUNGS = {"strike_sacrifice": "R3", "strike_converge": "R3"}   # every other skill R2


def pilot_assembly(side, which="e"):
    parts = {}
    if which == "e":
        src, table = PILOTS, E_ASSEMBLY[side]
    else:
        src, table = RUN, CHECK_S1[side]
    for sk, tag in table.items():
        meta = json.loads((src / "s1" / f"{tag}.json").read_text())
        assert meta["skill"] == sk and meta["side"] == side
        if which == "check-s1":
            assert meta["seed"] == 150003 and meta["steps"] == 40000 and meta["rung"] == CHECK_S1_RUNGS.get(sk, "R2"), meta
        parts[sk] = (torch.load(src / "nets" / f"{tag}.pt", weights_only=False).eval().requires_grad_(False),
                     meta["rung"])
    return lsr.Assembly(side, parts)


def check_starts(cfg, size, games, seed, r):
    """Round r's starts (SvgGame seeded round_seed(seed, r, "game"), as distil.collect builds it, then reset) differ
    from rounds 0 and 3 (no game with the same start as the same game of either) and from T44's stored starts (no
    round-r game equal to any T44 start)."""
    from svg_training.core.game import SvgGame
    from svg_training.ste import sweep
    import numpy as np
    guards, strikes = sweep.parse_size(size)
    pos = {}
    for q in (0, 3, r):
        gs = distil.round_seed(seed, q, "game")
        game = SvgGame(cfg, games, guards, strikes, device="cpu", seed=gs)
        game.reset()
        pos[q] = game.pos_m.detach().cpu().clone()
    out = {"game_seeds": {str(q): distil.round_seed(seed, q, "game") for q in pos}}
    for q in (0, 3):
        same = (pos[r] == pos[q]).flatten(1).all(1)
        out[f"same_games_as_round_{q}"] = int(same.sum())
        if torch.equal(pos[r], pos[q]) or same.any():
            raise SystemExit(f"round {r}'s starts repeat round {q}'s ({int(same.sum())} games)")
    sg_ref = exploit.load_reference(lsr.SVG / distil.load_distil_gates(GATES).skills_gates.reference["file"])
    t44 = torch.as_tensor(np.asarray(sg_ref.starts_m, dtype=np.float32))
    mine = pos[r].to(torch.float32)
    assert mine.shape[1:] == t44.shape[1:], (mine.shape, t44.shape)
    eq_t44 = torch.zeros(mine.shape[0], dtype=torch.bool)
    for i in range(0, t44.shape[0], 256):
        eq_t44 |= (mine[:, None] == t44[None, i:i + 256]).flatten(2).all(2).any(1)
    out["t44_seed"] = int(sg_ref.meta["seed"]); out["games_equal_to_a_t44_start"] = int(eq_t44.sum())
    if eq_t44.any() or distil.round_seed(seed, r, "game") == int(sg_ref.meta["seed"]):
        raise SystemExit(f"round {r}'s starts meet T44's ({int(eq_t44.sum())} games)")
    return out


def check_patch(net, rows, n=300):
    """The patched _flat_codes equals the stock one (net(obs x K, slot x K, z)) on n rows spread evenly over the round
    (every slot, absent-mate and late rows included), clip on and off."""
    sel = torch.linspace(0, rows.obs.shape[0] - 1, n).round().long().unique()
    obs, slot = rows.obs[sel], rows.slot[sel]
    worst = 0.0
    for clip in (True, False):
        with torch.no_grad():
            a = _patched_flat_codes(net, obs, slot, clip)
            b = _orig_flat_codes(net, obs, slot, clip)
        assert a.shape == b.shape == (obs.shape[0], net.k, 4), (a.shape, b.shape)
        worst = max(worst, float((a - b).abs().max()))
    if worst > 1e-6:
        raise SystemExit(f"patched _flat_codes differs from the stock path by {worst:.3e} (> 1e-6)")
    return worst


def share(mask):
    return float(mask.double().mean()) if mask.numel() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("side")
    ap.add_argument("--games", type=int); ap.add_argument("--ticks", type=int); ap.add_argument("--keep-rows", type=int)
    ap.add_argument("--rounds", default="0,3"); ap.add_argument("--data", default=str(RUN / "data"))
    ap.add_argument("--out", default=str(RUN / "results"))
    ap.add_argument("--assembly", choices=("e", "check-s1"), default="e")
    ap.add_argument("--script-share", type=float, default=None)
    ap.add_argument("--stats", default=None)
    a = ap.parse_args()
    import hashlib
    assert hashlib.sha256(Path(GATES).read_bytes()).hexdigest() == GATES_SHA, "gate file is not R52's"
    g = distil.load_distil_gates(GATES)
    d, sg, side = g.data, g.skills_gates, a.side
    cfg = exploit.variant_cfg(sg, distil.VARIANT)
    assert abs(float(cfg.tag.radius_m) - 1.15) < 1e-9, cfg.tag.radius_m
    games = a.games or d["games"]; ticks = a.ticks or d["ticks_per_round"]; keep_rows = a.keep_rows or d["keep_rows"]
    shares_cfg = tuple(d[f"{m}_share"] for m in distil.MODES)
    data_dir = Path(a.data) / side; data_dir.mkdir(parents=True, exist_ok=True)
    out_dir = Path(a.out); out_dir.mkdir(parents=True, exist_ok=True)
    stats_path = out_dir / (a.stats or f"shares_{side}.json")
    report = {"side": side, "gates": GATES, "gates_sha256": GATES_SHA, "tag_m": float(cfg.tag.radius_m), "games": games,
              "ticks": ticks, "keep_rows": keep_rows, "absent_min_share": d["absent_min_share"],
              "switch_jump": d["switch_jump"], "switch_window_ticks": d["switch_window_ticks"],
              "switch_floor": d["switch_floor"], "seed": d["seed"], "pool_seed": d["pool_seed"],
              "e_assembly": E_ASSEMBLY[side], "threads": torch.get_num_threads(), "rounds": {}}
    if a.assembly != "e":
        report["assembly"] = a.assembly; report["flying_assembly"] = CHECK_S1[side]
    for r in [int(x) for x in a.rounds.split(",")]:
        if a.script_share is not None:
            script_share = float(a.script_share)
        elif r < len(g.dagger["script_share"]):
            script_share = float(g.dagger["script_share"][r])
        else:
            raise SystemExit(f"round {r}: [dagger] script_share has rounds 0 to {len(g.dagger['script_share']) - 1}; "
                             "pass --script-share")
        starts = None
        if r not in (0, 3):
            starts = check_starts(cfg, sg.run["size"], games, d["seed"], r)
            print(f"[{side} round {r}] starts checked: {starts}", flush=True)
        net = None if script_share == 1.0 else pilot_assembly(side, a.assembly)
        t0 = time.time()
        print(f"[{side} round {r}] collect: {games} games x {ticks} ticks, script share {script_share}, "
              f"{'scripts' if net is None else ('E pilot assembly' if a.assembly == 'e' else 'check s1 assembly')} fly",
              flush=True)
        rows = distil.collect(cfg, g.specs[side], sg.players, side, net, script_share, games, ticks, d["hold"], d["seed"],
                              d["pool_seed"], "cpu", None, size=sg.run["size"], shares=shares_cfg,
                              switch_jump=d["switch_jump"], switch_window_ticks=d["switch_window_ticks"], round_index=r)
        t_col = time.time() - t0
        R = int(rows.obs.shape[0]); absent = rows.absent()
        nat = {"rows": R, "absent_share": share(absent), "near_switch_share": share(rows.near_switch),
               "near_switch_share_absent_rows": share(rows.near_switch[absent]),
               "near_switch_share_full_rows": share(rows.near_switch[~absent]),
               "n_live_shares": {str(k): share(rows.n_live == k) for k in range(1, rows.team_size + 1)},
               "shares_by_mode": {m: share(rows.mode == i) for i, m in enumerate(distil.MODES)},
               "net_flown_share": share(rows.net_flown)}
        print(f"[{side} round {r}] collected {R} rows in {t_col:.0f} s; BEFORE KEEP: absent share "
              f"{nat['absent_share']:.4f}, near-switch share {nat['near_switch_share']:.4f}", flush=True)
        t1 = time.time()
        err, patch_diff = None, None
        if net is not None:
            patch_diff = check_patch(net, rows)
            print(f"[{side} round {r}] patched _flat_codes vs stock on 300 rows: max |diff| {patch_diff:.2e}", flush=True)
            err = distil.row_error(net, rows, "cpu")
        t_err = time.time() - t1
        gen = torch.Generator(); gen.manual_seed(distil.round_seed(d["seed"], r, "keep"))
        idx = distil.keep(rows, err, keep_rows, d["absent_min_share"], d["switch_floor"], gen)
        kept = distil.take_rows(rows, idx)
        kept_stats = {"kept": int(kept.obs.shape[0]), "absent_share": share(kept.absent()),
                      "near_switch_share": share(kept.near_switch),
                      "shares_by_mode": {m: share(kept.mode == i) for i, m in enumerate(distil.MODES)},
                      "prev_net_rmse": None if err is None else float((err.double() ** 2).mean().sqrt()),
                      "games_mod5_ne0_rows": int((kept.game % 5 != 0).sum())}
        del rows, err, absent
        path = data_dir / f"round_{r}.pt"
        tmp = path.with_suffix(".pt.tmp")
        torch.save({**{n: getattr(kept, n) for n in distil.ROW_FIELDS}, "team_size": kept.team_size}, tmp)
        os.replace(tmp, path)
        secs = {"collect": t_col, "error": t_err, "total": time.time() - t0}
        report["rounds"][str(r)] = {"round": r, "script_share": script_share, "before_keep": nat, "after_keep": kept_stats,
                                    "patch_check_max_abs": patch_diff, "file": str(path), "seconds": secs}
        if starts is not None:
            report["rounds"][str(r)]["starts_check"] = starts
        stats_path.write_text(json.dumps(report, indent=1))
        print(f"[{side} round {r}] kept {kept_stats['kept']} rows (absent {kept_stats['absent_share']:.4f}, near-switch "
              f"{kept_stats['near_switch_share']:.4f}, prev-net RMSE {kept_stats['prev_net_rmse']}); saved {path}; "
              f"{secs['total']:.0f} s", flush=True)
        del kept, net
    print(f"[{side}] done; shares in {stats_path}", flush=True)


if __name__ == "__main__":
    main()
