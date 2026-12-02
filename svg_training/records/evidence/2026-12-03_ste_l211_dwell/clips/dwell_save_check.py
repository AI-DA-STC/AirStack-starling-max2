"""Dwell-save check of game 199 (4v3 guard_mark_edge_z v strike_straight): reads the three replayed trajectories in
trajectories/ (written by scripts/ste_l211_clips.py at commit fd4fbede3f7b; each replay was checked EQUAL to its run's
record, see replay3d.json) and prints (1) the largest position difference between the N = 20 hold and the N = 1 reach
over the N = 1 game's ticks 0 to 115, (2) per Strike drone the longest run of consecutive ticks inside the zone circle
(horizontal distance <= zone_radius_m of zone_centre_m, drone alive) and the total ticks inside, at N = 20 and at N = 1.
Usage: python3 -I dwell_save_check.py"""
import json
from pathlib import Path
import numpy as np

T = Path(__file__).resolve().parent / "trajectories"
a = np.load(T / "n20_4v3_hold_guard_mark_edge_z_v_strike_straight_g199.npz")
b = np.load(T / "n1_4v3_reach_guard_mark_edge_z_v_strike_straight_g199.npz")
meta = json.loads((T / "n20_4v3_hold_guard_mark_edge_z_v_strike_straight_g199.json").read_text())
R, zc, G = meta["zone_radius_m"], a["zone_centre_m"], meta["guards"]


def inside(z):
    h = np.linalg.norm(z["pos_m"][:, G:, :2] - z["zone_centre_m"], axis=2) <= R
    return h & z["alive"][:, G:].astype(bool)


n1 = b["pos_m"].shape[0]
d = np.abs(a["pos_m"][:n1] - b["pos_m"]).max()
print(f"rows compared (ticks 0 to {n1 - 1}): max |position difference| N=20 v N=1 = {d}")
print("alive equal over those rows:", bool((a["alive"][:n1] == b["alive"]).all()))
for label, z in (("N = 20 (hold, 2401 rows)", a), ("N = 1 (reach, 116 rows)", b)):
    h = inside(z)
    out = []
    for j in range(h.shape[1]):
        best = cur = 0
        for t in range(h.shape[0]):
            cur = cur + 1 if h[t, j] else 0
            best = max(best, cur)
        ticks = np.nonzero(h[:, j])[0]
        out.append(dict(strike_drone=j, longest_consecutive=best, ticks_inside=int(h[:, j].sum()),
                        first_tick=int(ticks[0]) if ticks.size else None,
                        last_tick=int(ticks[-1]) if ticks.size else None))
    print(label, out)
