# L0.11 pilot: rate and memory per team size and batch size

Simulator: training simulator, tier 1 (fast engine; Starling layer: commander copy, safety filter on every pair, fitted PX4 response, exploratory).

| size | cells | games | ms per tick | game-steps/s | drone-steps/s | peak reserved (GiB) |
|---|---|---|---|---|---|---|
| 1v1 | 72 | 72000 | 37.4 | 1,925,351 | 3,850,702 | 0.55 |
| 2v1 | 72 | 72000 | 42.3 | 1,701,216 | 5,103,649 | 0.75 |
| 3v1 | 72 | 72000 | 50.2 | 1,433,385 | 5,733,541 | 0.88 |
| 4v1 | 72 | 72000 | 58.8 | 1,225,016 | 6,125,081 | 1.15 |
| 5v1 | 72 | 72000 | 76.8 | 937,371 | 5,624,224 | 1.41 |
| 1v2 | 72 | 72000 | 41.7 | 1,727,030 | 5,181,089 | 0.71 |
| 2v2 | 72 | 72000 | 50.2 | 1,432,952 | 5,731,806 | 0.90 |
| 3v2 | 72 | 72000 | 58.4 | 1,233,501 | 6,167,503 | 1.18 |
| 4v2 | 72 | 72000 | 73.1 | 984,387 | 5,906,325 | 1.39 |
| 5v2 | 72 | 72000 | 157.8 | 456,314 | 3,194,196 | 1.73 |
| 1v3 | 72 | 72000 | 48.6 | 1,480,204 | 5,920,816 | 0.86 |
| 2v3 | 72 | 72000 | 57.0 | 1,263,400 | 6,317,001 | 1.22 |
| 3v3 | 72 | 72000 | 68.2 | 1,056,446 | 6,338,675 | 1.41 |
| 4v3 | 72 | 72000 | 145.1 | 496,349 | 3,474,441 | 1.67 |
| 5v3 | 72 | 72000 | 205.3 | 350,653 | 2,805,226 | 1.92 |

Projection of the full plan (worst case: every batch plays 2400 ticks), against the L0.11 cap of 0.2 GPU-h (less the pilot's own hours):

| cells per batch | batches | projected GPU-h | with safety factor and clip reserve | fits | [projection.seconds_per_batch_tick] lines |
|---|---|---|---|---|---|
| 72 | 1 | 0.14 | 0.32 | NO | "1v1" = 0.0373958; "2v1" = 0.0423227; "3v1" = 0.0502307; "4v1" = 0.0587747; "5v1" = 0.0768106; "1v2" = 0.0416901; "2v2" = 0.0502459; "3v2" = 0.0583705; "4v2" = 0.0731419; "5v2" = 0.157786; "1v3" = 0.0486419; "2v3" = 0.0569891; "3v3" = 0.068153; "4v3" = 0.145059; "5v3" = 0.205331 |
