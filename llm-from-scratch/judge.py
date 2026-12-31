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
    # TODO: stage 64: What the judge reads
    raise NotImplementedError("features")


def grade(weights, found):
    """Between 0 and 1: the sigmoid of the mean weight. Features without a weight count as 0."""
    # TODO: stage 65: One number
    raise NotImplementedError("grade")


def nudge(weights, found, good, lr):
    """Change `weights` a little, so that grade() gets closer to `good` (0 or 1)."""
    # TODO: stage 66: Learn from one page
    raise NotImplementedError("nudge")


def study(graded, rounds=20, lr=20.0):
    """New weights, after reading all (text, good) pairs `rounds` times in the same order."""
    # TODO: stage 67: Learn from all pages
    raise NotImplementedError("study")


def f1(truth, guess):
    """2 * hits / (all that are good + all that we call good), for two lists of 0 and 1."""
    # TODO: stage 68: How good is the judge?
    raise NotImplementedError("f1")


def best(things, grades, share):
    """The things with the best grades: `share` of them, rounded down, in their old order."""
    # TODO: stage 69: Keep the best
    raise NotImplementedError("best")


if __name__ == "__main__":
    from web import GRADED
    weights = study(GRADED[:40])
    test = GRADED[40:]
    guess = [int(grade(weights, features(text)) > 0.5) for text, _ in test]
    print("F1 on pages it has not read:", round(f1([good for _, good in test], guess), 3))
    for name in sorted(weights, key=weights.get)[:3] + sorted(weights, key=weights.get)[-3:]:
        print(f"  {weights[name]:6.2f}  {name}")
