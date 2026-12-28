"""
Balance: several servers, one address. Who gets the next request?

DESIGN DECISION — how is a server chosen for a code?
  Any free server would do, but each has its own cache, so all of them would load the same link.
  CHOSEN: a ring of hashes. A code always goes to the same server, and when a server comes
  or goes only its share of the codes moves.
"""

from bisect import bisect_left
from dataclasses import dataclass

from world import place


@dataclass
class Health:
    up: bool = True
    streak: int = 0         # checks in a row that disagree with `up`


def observe(health, ok):
    """Note one health check. 3 bad in a row take a server down, 2 good bring it back."""
    # TODO: stage 23: Is it really down?
    raise NotImplementedError("observe")


def take_turns(servers, up, last):
    """The next server after `last`, in order and round again, that is in the set `up`.

    `last` is None the first time. Returns None if no server is up.
    """
    # TODO: stage 22: Take turns
    raise NotImplementedError("take_turns")


def least_busy(busy, up):
    """The server in `up` with the fewest requests. `busy` maps server to requests.

    On a tie, the first by name. None if no server is up.
    """
    # TODO: stage 24: Who has time?
    raise NotImplementedError("least_busy")


def build_ring(servers, copies=100):
    """A sorted list of (position, server). Each server is placed `copies` times.

    The positions of server "a" are place("a-0"), place("a-1"), and so on.
    """
    # TODO: stage 25: Put servers on a ring
    raise NotImplementedError("build_ring")


def owner(ring, key):
    """The server at the first position at or after place(key). After the last, the first."""
    # TODO: stage 26: Whose code is it?
    raise NotImplementedError("owner")


def owners(ring, key, n):
    """The first `n` different servers from place(key) onwards. All, if there are fewer."""
    # TODO: stage 27: Who else has a copy?
    raise NotImplementedError("owners")
