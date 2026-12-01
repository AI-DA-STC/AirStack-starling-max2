# L0.11 pilot: rate and memory per team size and batch size

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory).

| size | cells | games | ms per tick | game-steps/s | drone-steps/s | peak reserved (GiB) |
|---|---|---|---|---|---|---|
| 1v1 | 72 | 72000 | 37.7 | 1,911,102 | 3,822,205 | 0.45 |
| 2v1 | 72 | 72000 | 42.7 | 1,684,840 | 5,054,521 | 0.73 |
| 3v1 | 72 | 72000 | 50.8 | 1,418,342 | 5,673,369 | 0.88 |
| 4v1 | 72 | 72000 | 58.8 | 1,224,243 | 6,121,214 | 1.14 |
| 5v1 | 72 | 72000 | 75.8 | 950,315 | 5,701,890 | 1.39 |
| 1v2 | 72 | 72000 | 42.0 | 1,714,340 | 5,143,019 | 0.69 |
| 2v2 | 72 | 72000 | 50.9 | 1,415,133 | 5,660,530 | 0.92 |
| 3v2 | 72 | 72000 | 58.1 | 1,239,189 | 6,195,943 | 1.16 |
| 4v2 | 72 | 72000 | 73.2 | 984,061 | 5,904,366 | 1.39 |
| 5v2 | 72 | 72000 | 158.0 | 455,754 | 3,190,275 | 1.75 |
| 1v3 | 72 | 72000 | 47.7 | 1,509,807 | 6,039,226 | 0.88 |
| 2v3 | 72 | 72000 | 56.5 | 1,274,344 | 6,371,720 | 1.12 |
| 3v3 | 72 | 72000 | 67.1 | 1,072,983 | 6,437,901 | 1.39 |
| 4v3 | 72 | 72000 | 148.0 | 486,613 | 3,406,291 | 1.73 |
| 5v3 | 72 | 72000 | 185.5 | 388,085 | 3,104,679 | 1.88 |

Projection of the full plan (worst case: every batch plays 2400 ticks), against the L0.11 cap of 3.1 GPU-h (less the pilot's own hours):

| cells per batch | batches | projected GPU-h | with safety factor and clip reserve | fits | [projection.seconds_per_batch_tick] lines |
|---|---|---|---|---|---|
| 72 | 1 | 0.12 | 0.30 | yes | "1v1" = 0.0376746; "2v1" = 0.042734; "3v1" = 0.0507635; "4v1" = 0.0588119; "5v1" = 0.0757644; "1v2" = 0.0419987; "2v2" = 0.0508786; "3v2" = 0.0581025; "4v2" = 0.0731662; "5v2" = 0.15798; "1v3" = 0.0476882; "2v3" = 0.0564997; "3v3" = 0.0671026; "4v3" = 0.147962; "5v3" = 0.185526 |
