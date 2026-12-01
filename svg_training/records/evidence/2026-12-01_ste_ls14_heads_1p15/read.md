Simulator: tier 1 training simulator; observed in the training simulator; not for flight. Label: INFO. Draft until two independent reviewers have checked it (R22).

Gate file set: 1p15 (the 1.15 m tag).

Route 2: route 2 (the scripts fly the chosen skill); route 3: route 3 (the distilled skill network flies the chosen skill). Pair s1 = variant base (route 2 seed 1), pair s2 = route 2 seed 2 (route 3 variant base_s2). The rule is configs/ste_ls1/heads_gates_1p15.toml [reading].

## Strike team: **NO DROP BEYOND THE MARGIN**

Strike team: the run 0 cell (reaches against the parked Guard, the reference's first starts), each pair's score the mean of its run 0's last 3 reads.

Margin margin_cell = 0.02; route 2 mean 0.9928, route 3 mean 0.9937; no drop needs route 3's mean >= 0.9728 and each pair >= 0.9723; below when the mean < 0.9528.

| Pair | Route 2 score | Route 2 lowest read | Route 3 score | Route 3 lowest read | Seeds |
|---|---|---|---|---|---|
| s1 | 0.9923 (2977/3000) | 0.9910 | 0.9937 (2981/3000) | 0.9930 | 140203 / 140203 |
| s2 | 0.9933 (149/150) | 0.9930 | 0.9937 (2981/3000) | 0.9930 | 140213 / 140213 |

## Guard team: **NO DROP BEYOND THE MARGIN**

Guard team: the pooled row of the final INFO batch (every script of the pool, the reference starts), paired start by start.

Margin margin_pooled = 0.03; route 2 mean 0.7395, route 3 mean 0.7368; no drop needs route 3's mean >= 0.7095 and each pair >= 0.7040; below when the mean < 0.6795.

| Pair | Route 2 score | Route 2 lowest read | Route 3 score | Route 3 lowest read | Seeds |
|---|---|---|---|---|---|
| s1 | 0.7340 (367/500) | 0.6289 | 0.7357 (2207/3000) | 0.6289 | 140202 / 140202 |
| s2 | 0.7450 (149/200) | 0.6289 | 0.7378 (4427/6000) | 0.6289 | 140212 / 140212 |

- Pair s1, route 3 minus route 2, paired start by start (INFO): +0.0017 [-0.0038, +0.0072], not distinguishable.
- Pair s1, cells with route 3 below route 2 by more than margin_cell (INFO, never gated): none.
- Pair s2, route 3 minus route 2, paired start by start (INFO): -0.0072 [-0.0195, +0.0051], not distinguishable.
- Pair s2, cells with route 3 below route 2 by more than margin_cell (INFO, never gated): none.

## INFO

- Strike runs of record, pair s1: route2 pooled 0.7202, route3 pooled 0.7204; route 3 minus route 2, start by start: +0.0002 [-0.0030, +0.0034].
- Strike runs of record, pair s2: route2 pooled 0.7210, route3 pooled 0.7210; route 3 minus route 2, start by start: +0.0000 [-0.0018, +0.0018].
- Best single fixed choice per run: the scripts' best single fixed choice on the reference cells (a route 3 run's results.json computes it from the scripts' reference cells, not from the network): INFO (read.json).
- Choice shares per opponent, both arms: read.json (described, not worded).

## Departure from workflow section 6

Departure from workflow section 6 (W3): a run of record saves only curve.json reads (256 games on the curve starts against one opponent) and one final batch, so its last reads are not paired start by start. The Guard score is the final batch's pooled row, paired start by start (OP-30 (a)); the lowest and the mean of the last curve.json reads are written beside it as INFO. The Strike score is the run 0 cell (its reads are on the reference starts).

## What it cannot show

- two training pairs per arm: a spread over two seeds, not a population
- the run 0 cell is one opponent (the parked Guard); the Strike runs of record are INFO
- tier 1 training only; no flight
- the network's own errors beyond what LS1.2's equivalence read bounds
- the scripted opponents of the pool only (no unseen opponent in this read)
