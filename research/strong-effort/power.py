#!/usr/bin/env python3
"""What this sample can and cannot show: the gap part of the rule on simulated results. Free, about three minutes.

ASSUMPTION: each key item has its own chance of being found, drawn from SPREAD, the same in every run, and the true gap
moves every chance by the same amount. The cost and false-alarm conditions of the rule are not simulated.
"""
import random
from statistics import mean, pstdev

SPREAD, TRIALS, SHUFFLES = (.15, .4, .6, .8, .95), 600, 400
# Items in the key of each slice, and the pairs each slice gets. One list per run of the seed.
DESIGNS = [
    [("three slices, 2 rounds", (9, 7, 11), (2, 2, 2)), ("three slices, 3 rounds", (9, 7, 11), (3, 3, 3))],
    [("two reviews, 2 rounds", (9, 7), (2, 2))],
    [("two reviews, 2 rounds, and a third pair of agents-gate", (9, 7), (3, 2))]]


def runs_of(base, shift, pairs):
    return [[mean(random.random() < p + shift for p in chances) for _ in range(n)] for chances, n in zip(base, pairs)]


def gap(high, medium):
    return mean(mean(h) - mean(m) for h, m in zip(high, medium))


def p_value(high, medium):
    observed, reached = gap(high, medium), 0
    for _ in range(SHUFFLES):
        pools = [random.sample(h + m, 2 * len(h)) for h, m in zip(high, medium)]
        reached += gap([p[:len(p) // 2] for p in pools], [p[len(p) // 2:] for p in pools]) >= observed - 1e-9
    return reached / SHUFFLES


print("design | true gap | says high | says medium | no clear difference | spread of the measured gap")
for family in DESIGNS:
    random.seed(418)
    for name, sizes, pairs in family:
        for true_gap in (0, .05, .10, .15, .20, .30):
            said, gaps = {"high": 0, "medium": 0, "unclear": 0}, []
            for _ in range(TRIALS):
                base = [[random.choice(SPREAD) for _ in range(size)] for size in sizes]
                high, medium = runs_of(base, true_gap / 2, pairs), runs_of(base, -true_gap / 2, pairs)
                gaps.append(gap(high, medium))
                if gaps[-1] >= .10 and p_value(high, medium) <= .10:
                    said["high"] += 1
                else:
                    said["medium" if gaps[-1] <= .05 else "unclear"] += 1
            print(f"{name} | {true_gap:.2f} | " + " | ".join(f"{v / TRIALS:.0%}" for v in said.values()) + f" | {pstdev(gaps):.3f}")
