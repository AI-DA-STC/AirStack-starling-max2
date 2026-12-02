"""L2.11 C-dwell FAIL diagnosis (CPU-free GPU experiment, writes nothing in the repo).
Same batch (T123's r2v2/b00), same game 17712 (guard_mark_edge v strike_flank, game 712): play it with N = 1 and N = 40
and find the first tick its drones' positions differ. Then the same with the filter's early stop off (check_every 0)."""
import sys, json, time, dataclasses, numpy as np, torch
from pathlib import Path
from svg_training.ste import sweep
from svg_training.viz import replay3d as r3
T123 = Path('runs/2026-12-02_ste_l29_main')
G = sweep.load_gates(T123 / 'gates.toml')
GROUP, BATCH, KEEP = 'r2v2', 'r2v2/b00', [17712]
STAGE = sys.argv[1]
OUT = Path('/tmp/claude-1000/-home-jeremychia/e48a5158-8f2c-4d56-8be8-c95db842539a/scratchpad/diverge_out'); OUT.mkdir(exist_ok=True)
spec = G.group(GROUP)
game_name, size = sweep.group_game(G, spec)
base = sweep.variant_cfg(G, game_name)
meta = json.loads((T123 / 'cells' / (BATCH.replace('/', '__') + '.json')).read_text())
cells = tuple(tuple(c) for c in meta['cells'])
run = dict(G.run, ticks_cap=spec.ticks_cap(G.run), device='cuda')
with np.load(T123 / 'cells' / (BATCH.replace('/', '__') + '.npz')) as d:
    record = {k: d[k] for k in r3.EXACT_KEYS + r3.CLOSE_KEYS if k in d.files}

def cfg_with(n, check):
    c = dataclasses.replace(base, rules=dataclasses.replace(base.rules, win_steps_in_zone=n))
    if check is not None:
        c = dataclasses.replace(c, starling=dataclasses.replace(c.starling, filter_check_every=check))
    return c

def cap(n, check=None, ticks=None):
    t0 = time.time()
    rr = run if ticks is None else dict(run, ticks_cap=ticks)
    c = r3.capture_batch(cfg_with(n, check), size, cells, rr, KEEP, strike_start_dz_m=spec.strike_start_dz_m or 0,
                         unfinished=ticks is not None)
    np.savez(OUT / f'cap_n{n}_c{check}_t{ticks}.npz', pos=c.trajectories[0].pos_m, end=c.per_game['end_step'],
             outcome=c.per_game['outcome'])
    print(f'  N={n} check_every={check if check is not None else base.starling.filter_check_every}: {time.time()-t0:.0f} s', flush=True)
    return c

def first_diff(a, b, label):
    for k, g in enumerate(KEEP):
        pa, pb = a.trajectories[k].pos_m, b.trajectories[k].pos_m
        L = min(len(pa), len(pb))
        diff = np.nonzero(np.any(pa[:L] != pb[:L], axis=(1, 2)))[0]
        t = int(diff[0]) if diff.size else None
        ea, eb = a.per_game['end_step'], b.per_game['end_step']
        mates = None if t is None else int(np.sum(((ea > 0) & (ea < t)) != ((eb > 0) & (eb < t))))
        print(flush=True); print(f'{label} game {g}: end ticks {int(ea[g])} v {int(eb[g])}; first tick positions differ: {t}'
              f'{"" if t is None else f" (max |dpos| there {np.abs(pa[t]-pb[t]).max():.2e} m; batch-mates whose game had ended by then in one run and not the other: {mates})"}')

if STAGE == '1':
    a1 = cap(1)
    bc = r3.check_against_record(a1.per_game, record, tol_m=0.0)
    print('  N=1 replay v T123 record: equal' if bc['equal'] else f'  N=1 replay v T123: NOT EQUAL {bc["mismatches"]}', flush=True)
    b40 = cap(40)
    first_diff(a1, b40, 'early stop on  (as run):')
else:
    a1o = cap(1, 0, 200); b40o = cap(40, 0, 200)
    first_diff(a1o, b40o, 'early stop off (check 0, 200 ticks):')
