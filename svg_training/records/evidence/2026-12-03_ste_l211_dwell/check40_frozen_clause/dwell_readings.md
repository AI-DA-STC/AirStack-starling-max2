# L2.11 strike-dwell comparison (all checks)

Spec `ste_learning/drafts/L2_11_SPEC.md` (frozen). Runs: N = 1: `/home/jeremychia/AirStack-starling-max2-dev/svg_training/runs/2026-12-02_ste_l29_main`, N = 40: `runs/2026-12-02_ste_l211_n40`. Observed in the training simulator, tier 1.

## Checks

| Check | Status | Detail |
|---|---|---|
| C-code | PASS | N1-REPRO EQUAL at 19d825fb6500; every N > 1 run's code.json at 19d825fb6500, no diff |
| C-pair N=40 | PASS | 15 batch(es): cells and starts equal |
| C-mono N=40 | PASS | 2 nesting violation(s) in 990 cells (none over 1%); 8387 games won at N = 1 held at N |
| C-dwell N=40 | FAIL | sweep: 14 game(s) won at both N with the N tick < the N = 1 tick + N - 1 |
| H2 N=40 | PASS | silent at N = 40 |

**A check failed or H2 fired: every word is withheld; the lead stops before the next launch.**

