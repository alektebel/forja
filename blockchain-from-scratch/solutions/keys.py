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
    x, y = point
    return 0 <= x < P and 0 <= y < P and (y * y - x * x * x - 7) % P == 0


def slope(a, b):
    """How steep the line through a and b is, modulo P. If a is b, the line that touches there.

    Two points: (y2 - y1) / (x2 - x1). One point: 3 * x * x / (2 * y).
    """
    if a == b:
        return 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    return (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P


def add(a, b):
    """The sum of two points. None is the zero: a + None is a.

    The line through a and b meets the curve once more. The sum is the mirror of that point.
    """
    if a is None or b is None:
        return a or b
    if a[0] == b[0] and a[1] != b[1]:
        return None
    s = slope(a, b)
    x = (s * s - a[0] - b[0]) % P
    return x, (s * (a[0] - x) - a[1]) % P


def times(number, point):
    """number * point, by doubling. 13 * p is 8 * p + 4 * p + p."""
    total = None
    while number:
        if number % 2:
            total = add(total, point)
        point = add(point, point)
        number //= 2
    return total


def public(secret):
    """Given: the public key for a secret."""
    return times(secret, G)


def challenge(point, owner, message):
    """A number that depends on all three, and that nobody can choose: from 0 to N - 1."""
    return int(digest([point, owner, message]), 16) % N


def sign(secret, message):
    """The signature (point, s).

    k = a number that only you know, and another one for each message
    point = k * G        s = k + challenge * secret, modulo N
    """
    k = int(digest([secret, message]), 16) % N
    point = public(k)
    return point, (k + challenge(point, public(secret), message) * secret) % N


def verify(owner, message, signature):
    """Whether the owner of this public key signed the message: s * G = point + challenge * owner.

    s must be from 0 to N - 1. Otherwise there would be many signatures for one, and a negative
    or very large s would keep you busy for ever.
    """
    point, s = signature
    return 0 <= s < N and on_curve(point) and times(s, G) == add(point, times(challenge(point, owner, message), owner))


def steal(owner, first, second):
    """The secret of somebody who used the same k twice. first and second are (message, signature).

    s1 - s2 = (challenge1 - challenge2) * secret, modulo N
    """
    (m1, (point, s1)), (m2, (_, s2)) = first, second
    difference = challenge(point, owner, m1) - challenge(point, owner, m2)
    return (s1 - s2) * pow(difference, -1, N) % N
