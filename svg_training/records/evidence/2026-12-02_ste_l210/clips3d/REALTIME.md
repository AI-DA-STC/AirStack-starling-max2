Real-time 3-D videos (owner ruling R73 (b), 2 Dec 2026): each `*_realtime.mp4` is the whole game at 1x, every 0.05 s tick
drawn (20 frames/s), from the first tick to the game's end, then the last frame (the result banner) held 2 s. One file per
camera (`_3d`, `_top`). Isaac Lab for viewing only (drones drawn level), replaying the training simulator's (tier 1 or
tier 2, as the GIF's caption says) recorded game; observed in the training simulator, not a flight. Re-rendered on the
RTX 5090 on 2 Dec 2026 with the merged tool (commit e43c8dfe); each game checked against this folder's
`clips3d_picks.json` (same game, outcome, result and end time) before commit. The GIFs beside them are unchanged.
