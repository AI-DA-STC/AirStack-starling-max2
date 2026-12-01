Simulators: tier 1 (fast engine; noise main file, commander reads the estimate) and tier 2 (Isaac Lab rigid-body Starling, nominal state error). Observed in the training simulator; nothing here is a flight result.

# L2.10: height scripts on tier 1 and tier 2 (INFO)

## Owner flag (reading 4)

No flag: no _z Guard falls 0.10 or more below tier 1 against strike_high or strike_low.

## 2v1

z_lift: tier 1 **PASS** (median live-Guard height at tick 40: _z v high 1.607 m (>= 1.4), _z v low 0.755 m (<= 1.0), parents 1.200 / 1.200 m (1.2 +- 0.05)); tier 2 **PASS** (median live-Guard height at tick 40: _z v high 1.598 m (>= 1.4), _z v low 0.736 m (<= 1.0), parents 1.195 / 1.204 m (1.2 +- 0.05)).

Reading 2: **the fast engine does not predict tier 2 in this rule set (a gap larger than T13's 0.10)**.

| Guard | Strike | tier 1 | tier 1 true (INFO) | tier 2 | tier 2 - tier 1 | reading 1 | true arm (INFO) | same outcome | pass dz median t1 / t2 (m) |
|---|---|---|---|---|---|---|---|---|---|
| guard_mirror_z | strike_straight | 1000/1000 (0.996-1.000) | 1000/1000 (0.996-1.000) | 1000/1000 (0.996-1.000) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.000 / +0.000 |
| guard_mirror_z | strike_high | 907/1000 (0.887-0.923) | 929/1000 (0.911-0.943) | 1000/1000 (0.996-1.000) | +0.093 | tier 2 differs, inside T13's 0.10 | tier 2 differs, inside T13's 0.10 | 0.907 | +0.007 / +0.003 |
| guard_mirror_z | strike_low | 812/1000 (0.787-0.835) | 811/1000 (0.786-0.834) | 1000/1000 (0.996-1.000) | +0.188 | tier 2 differs by more than T13's 0.10 | tier 2 differs by more than T13's 0.10 | 0.812 | -0.007 / -0.004 |
| guard_mirror_z | strike_late_low | 620/1000 (0.590-0.650) | 603/1000 (0.572-0.633) | 997/1000 (0.991-0.999) | +0.377 | tier 2 differs by more than T13's 0.10 | tier 2 differs by more than T13's 0.10 | 0.623 | -0.093 / -0.005 |
| guard_mirror_z | strike_late_high | 768/1000 (0.741-0.793) | 766/1000 (0.739-0.791) | 1000/1000 (0.996-1.000) | +0.232 | tier 2 differs by more than T13's 0.10 | tier 2 differs by more than T13's 0.10 | 0.768 | +0.079 / +0.005 |
| guard_mirror | strike_straight | 7/1000 (0.003-0.014) | 6/1000 (0.003-0.013) | 4/1000 (0.002-0.010) | -0.003 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 0.989 | +0.001 / +0.003 |
| guard_mirror | strike_high | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.734 / +0.759 |
| guard_mirror | strike_low | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | -0.830 / -0.845 |
| guard_mirror | strike_late_low | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | -0.810 / -0.827 |
| guard_mirror | strike_late_high | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.704 / +0.739 |

Reading 3 (parent -> _z):

| Strike | tier 1 | tier 2 | across tiers | true arm across (INFO) |
|---|---|---|---|---|
| strike_straight | 7 -> 1000: raises the Guard team's hold | 4 -> 1000: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_high | 0 -> 907: raises the Guard team's hold | 0 -> 1000: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_low | 0 -> 812: raises the Guard team's hold | 0 -> 1000: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_late_low | 0 -> 620: raises the Guard team's hold | 0 -> 997: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_late_high | 0 -> 768: raises the Guard team's hold | 0 -> 1000: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |

Reading 5 (maximin, T114's 'defended'):

- tier1: guard_mirror_z, worst 620/1000 against strike_late_low: **defended**
- tier1_true: guard_mirror_z, worst 603/1000 against strike_late_low: **defended**
- tier2: guard_mirror_z, worst 997/1000 against strike_late_low: **defended**

Clips (pick rule): hold {'guard': 'guard_mirror_z', 'strike': 'strike_late_low', 'game': 0}, reach {'guard': 'guard_mirror', 'strike': 'strike_high', 'game': 0}.

## 3v2

z_lift: tier 1 **PASS** (median live-Guard height at tick 40: _z v high 1.607 m (>= 1.4), _z v low 0.756 m (<= 1.0), parents 1.200 / 1.200 m (1.2 +- 0.05)); tier 2 **PASS** (median live-Guard height at tick 40: _z v high 1.598 m (>= 1.4), _z v low 0.736 m (<= 1.0), parents 1.186 / 1.210 m (1.2 +- 0.05)).

Reading 2: **the fast engine does not predict tier 2 in this rule set (a gap larger than T13's 0.10)**.

| Guard | Strike | tier 1 | tier 1 true (INFO) | tier 2 | tier 2 - tier 1 | reading 1 | true arm (INFO) | same outcome | pass dz median t1 / t2 (m) |
|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 697/1000 (0.668-0.725) | 698/1000 (0.669-0.726) | 689/1000 (0.660-0.717) | -0.008 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 0.958 | -0.000 / -0.001 |
| guard_field_z | strike_high | 722/1000 (0.693-0.749) | 743/1000 (0.715-0.769) | 834/1000 (0.810-0.856) | +0.112 | tier 2 differs by more than T13's 0.10 | tier 2 differs, inside T13's 0.10 | 0.858 | +0.009 / +0.005 |
| guard_field_z | strike_low | 712/1000 (0.683-0.739) | 741/1000 (0.713-0.767) | 820/1000 (0.795-0.843) | +0.108 | tier 2 differs by more than T13's 0.10 | tier 2 differs, inside T13's 0.10 | 0.860 | -0.009 / -0.005 |
| guard_field_z | strike_late_low | 704/1000 (0.675-0.731) | 742/1000 (0.714-0.768) | 821/1000 (0.796-0.844) | +0.117 | tier 2 differs by more than T13's 0.10 | tier 2 differs, inside T13's 0.10 | 0.845 | -0.127 / -0.010 |
| guard_field_z | strike_late_high | 719/1000 (0.690-0.746) | 765/1000 (0.738-0.790) | 845/1000 (0.821-0.866) | +0.126 | tier 2 differs by more than T13's 0.10 | tier 2 differs, inside T13's 0.10 | 0.844 | +0.111 / +0.009 |
| guard_field | strike_straight | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.000 / +0.000 |
| guard_field | strike_high | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.738 / +0.748 |
| guard_field | strike_low | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | -0.836 / -0.858 |
| guard_field | strike_late_low | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | -0.809 / -0.821 |
| guard_field | strike_late_high | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.696 / +0.733 |

Reading 3 (parent -> _z):

| Strike | tier 1 | tier 2 | across tiers | true arm across (INFO) |
|---|---|---|---|---|
| strike_straight | 0 -> 697: raises the Guard team's hold | 0 -> 689: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_high | 0 -> 722: raises the Guard team's hold | 0 -> 834: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_low | 0 -> 712: raises the Guard team's hold | 0 -> 820: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_late_low | 0 -> 704: raises the Guard team's hold | 0 -> 821: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_late_high | 0 -> 719: raises the Guard team's hold | 0 -> 845: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |

Reading 5 (maximin, T114's 'defended'):

- tier1: guard_field_z, worst 697/1000 against strike_straight: **defended**
- tier1_true: guard_field_z, worst 698/1000 against strike_straight: **defended**
- tier2: guard_field_z, worst 689/1000 against strike_straight: **defended**

Clips (pick rule): hold {'guard': 'guard_field_z', 'strike': 'strike_straight', 'game': 0}, reach {'guard': 'guard_field_z', 'strike': 'strike_straight', 'game': 3}.

## 4v3

z_lift: tier 1 **PASS** (median live-Guard height at tick 40: _z v high 1.607 m (>= 1.4), _z v low 0.756 m (<= 1.0), parents 1.198 / 1.200 m (1.2 +- 0.05)); tier 2 **PASS** (median live-Guard height at tick 40: _z v high 1.600 m (>= 1.4), _z v low 0.737 m (<= 1.0), parents 1.178 / 1.220 m (1.2 +- 0.05)).

Reading 2: **the fast engine predicts tier 2 in every scripted cell of this rule set**.

| Guard | Strike | tier 1 | tier 1 true (INFO) | tier 2 | tier 2 - tier 1 | reading 1 | true arm (INFO) | same outcome | pass dz median t1 / t2 (m) |
|---|---|---|---|---|---|---|---|---|---|
| guard_field_z | strike_straight | 377/1000 (0.347-0.407) | 381/1000 (0.351-0.412) | 365/1000 (0.336-0.395) | -0.012 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 0.960 | +0.000 / -0.001 |
| guard_field_z | strike_high | 391/1000 (0.361-0.422) | 408/1000 (0.378-0.439) | 444/1000 (0.413-0.475) | +0.053 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 0.939 | +0.010 / +0.008 |
| guard_field_z | strike_low | 395/1000 (0.365-0.426) | 412/1000 (0.382-0.443) | 442/1000 (0.411-0.473) | +0.047 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 0.933 | -0.012 / -0.007 |
| guard_field_z | strike_late_low | 394/1000 (0.364-0.425) | 415/1000 (0.385-0.446) | 429/1000 (0.399-0.460) | +0.035 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 0.943 | -0.233 / -0.253 |
| guard_field_z | strike_late_high | 409/1000 (0.379-0.440) | 421/1000 (0.391-0.452) | 441/1000 (0.411-0.472) | +0.032 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 0.936 | +0.190 / +0.019 |
| guard_field | strike_straight | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | -0.000 / +0.001 |
| guard_field | strike_high | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.747 / +0.730 |
| guard_field | strike_low | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | -0.841 / -0.848 |
| guard_field | strike_late_low | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | -0.808 / -0.759 |
| guard_field | strike_late_high | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | 0/1000 (0.000-0.004) | +0.000 | tier 1 predicts tier 2 | tier 1 predicts tier 2 | 1.000 | +0.691 / +0.716 |

Reading 3 (parent -> _z):

| Strike | tier 1 | tier 2 | across tiers | true arm across (INFO) |
|---|---|---|---|---|
| strike_straight | 0 -> 377: raises the Guard team's hold | 0 -> 365: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_high | 0 -> 391: raises the Guard team's hold | 0 -> 444: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_low | 0 -> 395: raises the Guard team's hold | 0 -> 442: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_late_low | 0 -> 394: raises the Guard team's hold | 0 -> 429: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |
| strike_late_high | 0 -> 409: raises the Guard team's hold | 0 -> 441: raises the Guard team's hold | both tiers agree on the rule's effect | both tiers agree on the rule's effect |

Reading 5 (maximin, T114's 'defended'):

- tier1: guard_field_z, worst 377/1000 against strike_straight: **not defended**
- tier1_true: guard_field_z, worst 381/1000 against strike_straight: **not defended**
- tier2: guard_field_z, worst 365/1000 against strike_straight: **not defended**

Clips (pick rule): hold {'guard': 'guard_field_z', 'strike': 'strike_straight', 'game': 1}, reach {'guard': 'guard_field_z', 'strike': 'strike_straight', 'game': 0}.

Tier 2 is another drone model, not a correction of tier 1: a difference between the two is a difference between two simulators.
