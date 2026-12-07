"""Feature flags: ship the code dark, then turn it on for a few users at a time.

A deploy puts code on servers. A release lets users reach it. Flags separate
the two, so a bad feature is switched off in seconds without a deploy.

DESIGN DECISION — why hash the user and not roll a die?
A random choice per request would show one user the new checkout page on
one click and the old one on the next. Hashing the user id gives the same
answer every time, and growing 10% to 20% keeps the first 10% in.
"""

import hashlib


def bucket(key, salt):
    """A stable number from 0 to 9999 for this key under this salt.

    sha256 of (salt + ":" + key) as UTF-8; take the first 8 hex digits as an
    integer, modulo 10000. Never use Python's hash(): it changes per process.
    """
    text = ("%s:%s" % (salt, key)).encode("utf-8")
    return int(hashlib.sha256(text).hexdigest()[:8], 16) % 10000


def in_rollout(key, salt, percent):
    """True when this key is inside a rollout of `percent` (0 to 100).

    The key is in when its bucket is below percent * 100. So 0 is nobody,
    100 is everybody, and raising the percentage never removes anyone.
    """
    return bucket(key, salt) < percent * 100


def enabled(flag, user):
    """Whether the flag is on for this user.

    flag is {"key", "on", "deny", "allow", "percent"}. In order: a flag
    that is not on is off for everyone (the kill switch); a denied user is
    off; an allowed user is on; otherwise the percentage rollout decides,
    salted with the flag's key so each flag picks its own users.
    """
    if not flag["on"]:
        return False
    if user in flag["deny"]:
        return False
    if user in flag["allow"]:
        return True
    return in_rollout(user, flag["key"], flag["percent"])
