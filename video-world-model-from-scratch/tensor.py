"""Tiny list-of-floats tensor helpers. Provided, not an exercise.

A vector is a list of floats; a matrix is a list of rows. Everything in this
course fits in a few hundred numbers, so plain Python is fast enough and runs
the same on a laptop and in the phone app.
"""

import math


def add(a, b):
    return [x + y for x, y in zip(a, b, strict=True)]


def sub(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def mul(a, b):
    return [x * y for x, y in zip(a, b, strict=True)]


def scale(a, s):
    return [x * s for x in a]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def sqdist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b, strict=True))


def mse(a, b):
    return sqdist(a, b) / len(a)


def norm(a):
    return math.sqrt(dot(a, a))


def matvec(m, v):
    return [dot(row, v) for row in m]


def zeros(n):
    return [0.0] * n
