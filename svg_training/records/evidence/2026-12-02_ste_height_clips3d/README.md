Height clips (owner request, 2 Dec 2026): five games from the training simulator (tier 1, blocking game, tag off,
position noise on) where the drones change height, drawn in Isaac Lab for viewing only (drones drawn level: tier 1 has
no roll or pitch); observed in the training simulator, not a flight. Hand-written Guard scripts only (no trained team).
Three cameras per game: `_top`, `_3d` and the new `_side` view (level, height guide lines at 0.5 / 1.0 / 1.5 m). Each
camera: `*_realtime.mp4` (the whole game at 1x, every 0.05 s tick drawn, last frame held 2 s; ruling R73 (b)) and a GIF
(time-compressed to play on GitHub, its speed in its caption).

| Game | Source | Result | Height (per drone, min -> max) |
|---|---|---|---|
| 2v1 guard_mirror_z v strike_high, g320 | L2.10 tier 1 (m2v1) | hold, 120 s | all three about 1.20 -> 1.72-1.75 m |
| 2v1 guard_mirror_z v strike_low, g318 | L2.10 tier 1 (m2v1) | hold, 120 s | all three about 1.20 -> 0.56-0.58 m |
| 2v1 guard_mirror (level parent) v strike_high, g920 | L2.10 tier 1 (m2v1) | reach at 4.5 s | Strike 1.19 -> 1.80 m; one Guard level, the other 1.20 -> 0.77 m |
| 4v3 guard_mark_edge_z v strike_high, g966 | L2.9 main (r4v3), replayed on CUDA | hold, 120 s | all seven about 1.20 -> 1.72-1.77 m |
| 4v3 guard_mark_edge_z v strike_low, g359 | L2.9 main (r4v3), replayed on CUDA | hold, 120 s | all seven about 1.20 -> 0.57-0.58 m |

Pick rule (code, `scripts/ste_height_picks.py`): among the cell's recorded games with the wanted outcome, the game with
the largest per-drone height range; each replay checked equal to its run's record (batch and kept games). Picks:
`clips3d_picks.json`. Tools: commits bfeb7733 (side camera), 1dcddbab (picks), e43c8dfe (real-time MP4s).
GPU-hours under task HG.5 (lead's cap, no owner limit, R71).
