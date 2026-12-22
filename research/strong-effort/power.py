#!/usr/bin/env python3
"""What this sample can and cannot show: the gap part of the rule on simulated results. Free, about two minutes.

ASSUMPTION: each key item has its own chance of being found, drawn from SPREAD, the same in every run, and the true gap
moves every chance by the same amount. The cost and false-alarm conditions of the rule are not simulated.
"""
import random
from statistics import mean, pstdev

KEY_SIZES, SPREAD, TRIALS, SHUFFLES = (9, 7, 11), (.15, .4, .6, .8, .95), 600, 400


def runs_of(base, shift, runs):
    return [[mean(random.random() < p + shift for p in chances) for _ in range(runs)] for chances in base]


def gap(high, medium):
    return mean(mean(h) - mean(m) for h, m in zip(high, medium))


def p_value(high, medium, runs):
    observed, reached = gap(high, medium), 0
    for _ in range(SHUFFLES):
        pools = [random.sample(h + m, 2 * runs) for h, m in zip(high, medium)]
        reached += gap([p[:runs] for p in pools], [p[runs:] for p in pools]) >= observed - 1e-9
    return reached / SHUFFLES


random.seed(418)
print("rounds | true gap | says high | says medium | no clear difference | spread of the measured gap")
for rounds in (2, 3):
    for true_gap in (0, .05, .10, .15, .20, .30):
        said, gaps = {"high": 0, "medium": 0, "unclear": 0}, []
        for _ in range(TRIALS):
            base = [[random.choice(SPREAD) for _ in range(size)] for size in KEY_SIZES]
            high, medium = runs_of(base, true_gap / 2, rounds), runs_of(base, -true_gap / 2, rounds)
            gaps.append(gap(high, medium))
            if gaps[-1] >= .10 and p_value(high, medium, rounds) <= .10:
                said["high"] += 1
            else:
                said["medium" if gaps[-1] <= .05 else "unclear"] += 1
        print(f"{rounds} | {true_gap:.2f} | " + " | ".join(f"{v / TRIALS:.0%}" for v in said.values()) + f" | {pstdev(gaps):.3f}")
