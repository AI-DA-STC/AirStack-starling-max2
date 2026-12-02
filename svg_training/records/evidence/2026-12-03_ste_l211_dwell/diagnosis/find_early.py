import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, 'scripts')
import ste_dwell_compare as c
from svg_training.ste import sweep
T123 = Path('runs/2026-12-02_ste_l29_main'); R = Path('runs/2026-12-02_ste_l211_n40')
og = sweep.load_gates(R / 'gates.toml')
n_games = int(og.run['games_per_cell'])
for name, p in c.sweep_groups(og).items():
    for i in range(len(p.batches)):
        bid = p.batch_id(i)
        x, y = c.batch_arrays(T123, bid), c.batch_arrays(R, bid)
        cells = json.loads((R / 'cells' / (bid.replace('/', '__') + '.json')).read_text())['cells']
        both = (x['outcome'] == c.STRIKE_WIN) & (y['outcome'] == c.STRIKE_WIN)
        early = np.nonzero(both & (y['end_step'] < x['end_step'] + 39))[0]
        viol = np.nonzero((x['outcome'] == c.GUARD_WIN) & (y['outcome'] == c.STRIKE_WIN))[0] if hasattr(c,'GUARD_WIN') else []
        for kind, idx in (('EARLY', early), ('NEST', viol)):
            for j in idx:
                cell = cells[j // n_games]
                print(kind, bid, 'game', j, 'cell', cell, 'g', j % n_games, 'N1 tick', int(x['end_step'][j]), 'N40 tick', int(y['end_step'][j]), 'N1 out', int(x['outcome'][j]), 'N40 out', int(y['outcome'][j]))
        # distribution of N1 end ticks of all games in batch, for context
