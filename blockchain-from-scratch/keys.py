"""
Keys and signatures. A secret is a number. The public key is a point on a curve.

You can go from the secret to the point in a moment. Nobody knows a way back.

DESIGN DECISION: which kind of signature?
  Bitcoin began with ECDSA, which needs a division for each signature.
  CHOSEN: Schnorr. It is shorter, and Bitcoin can use it since 2021.
"""

from hashes import digest
from world import G, N, P


def on_curve(point):
    """Whether y*y = x*x*x + 7 modulo P, with x and y from 0 to P - 1."""
    # TODO: stage 7: Points
    raise NotImplementedError("on_curve")


def slope(a, b):
    """How steep the line through a and b is, modulo P. If a is b, the line that touches there.

    Two points: (y2 - y1) / (x2 - x1). One point: 3 * x * x / (2 * y).
    """
    # TODO: stage 8: How steep
    raise NotImplementedError("slope")


def add(a, b):
    """The sum of two points. None is the zero: a + None is a.

    The line through a and b meets the curve once more. The sum is the mirror of that point.
    """
    # TODO: stage 9: Add two points
    raise NotImplementedError("add")


def times(number, point):
    """number * point, by doubling. 13 * p is 8 * p + 4 * p + p."""
    # TODO: stage 10: A road with no way back
    raise NotImplementedError("times")


def public(secret):
    """Given: the public key for a secret."""
    return times(secret, G)


def challenge(point, owner, message):
    """A number that depends on all three, and that nobody can choose: from 0 to N - 1."""
    # TODO: stage 11: A question nobody can choose
    raise NotImplementedError("challenge")


def sign(secret, message):
    """The signature (point, s).

    k = a number that only you know, and another one for each message
    point = k * G        s = k + challenge * secret, modulo N
    """
    # TODO: stage 12: Sign
    raise NotImplementedError("sign")


def verify(owner, message, signature):
    """Whether the owner of this public key signed the message: s * G = point + challenge * owner.

    s must be from 0 to N - 1. Otherwise there would be many signatures for one, and a negative
    or very large s would keep you busy for ever.
    """
    # TODO: stage 13: Check a signature
    raise NotImplementedError("verify")


def steal(owner, first, second):
    """The secret of somebody who used the same k twice. first and second are (message, signature).

    s1 - s2 = (challenge1 - challenge2) * secret, modulo N
    """
    # TODO: stage 14: Steal a key
    raise NotImplementedError("steal")
