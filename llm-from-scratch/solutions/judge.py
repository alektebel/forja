"""
The judge: a small model that has read a few graded pages, and then grades all others.

Rules see the form of a page. The judge sees the words. FineWeb-Edu asks a large model to grade
460,000 pages, and trains a small one to do the same for the rest, because it is so much cheaper.

DESIGN DECISION — which grade is good enough?
  CHOSEN: none. Take the best tenth, or the best half. The grades of a judge are only good for
  sorting: 0.7 does not mean that 7 of 10 readers like the page.
"""

import math


def features(text):
    """All words, and all pairs of neighbours joined with a space."""
    words = text.split()
    return words + [f"{a} {b}" for a, b in zip(words, words[1:])]


def grade(weights, found):
    """Between 0 and 1: the sigmoid of the mean weight. Features without a weight count as 0."""
    mean = sum(weights.get(name, 0.0) for name in found) / max(1, len(found))
    return 1 / (1 + math.exp(-mean))


def nudge(weights, found, good, lr):
    """Change `weights` a little, so that grade() gets closer to `good` (0 or 1)."""
    miss = good - grade(weights, found)
    for name in found:
        weights[name] = weights.get(name, 0.0) + lr * miss / len(found)


def study(graded, rounds=20, lr=20.0):
    """New weights, after reading all (text, good) pairs `rounds` times in the same order."""
    weights, read = {}, [(features(text), good) for text, good in graded]
    for _ in range(rounds):
        for found, good in read:
            nudge(weights, found, good, lr)
    return weights


def f1(truth, guess):
    """2 * hits / (all that are good + all that we call good), for two lists of 0 and 1."""
    hits = sum(a and b for a, b in zip(truth, guess))
    return 2 * hits / max(1, sum(truth) + sum(guess))


def best(things, grades, share):
    """The things with the best grades: `share` of them, rounded down, in their old order."""
    count = int(len(things) * share)
    order = sorted(range(len(things)), key=lambda i: -grades[i])[:count]
    return [things[i] for i in sorted(order)]


if __name__ == "__main__":
    from web import GRADED
    weights = study(GRADED[:40])
    test = GRADED[40:]
    guess = [int(grade(weights, features(text)) > 0.5) for text, _ in test]
    print("F1 on pages it has not read:", round(f1([good for _, good in test], guess), 3))
    for name in sorted(weights, key=weights.get)[:3] + sorted(weights, key=weights.get)[-3:]:
        print(f"  {weights[name]:6.2f}  {name}")
