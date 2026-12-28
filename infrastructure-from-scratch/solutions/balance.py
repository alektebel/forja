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
    if ok == health.up:
        health.streak = 0
        return
    health.streak += 1
    if health.streak >= (3 if health.up else 2):
        health.up, health.streak = ok, 0


def take_turns(servers, up, last):
    """The next server after `last`, in order and round again, that is in the set `up`.

    `last` is None the first time. Returns None if no server is up.
    """
    start = 0 if last is None else servers.index(last) + 1
    for i in range(len(servers)):
        server = servers[(start + i) % len(servers)]
        if server in up:
            return server
    return None


def least_busy(busy, up):
    """The server in `up` with the fewest requests. `busy` maps server to requests.

    On a tie, the first by name. None if no server is up.
    """
    return min(up, key=lambda server: (busy.get(server, 0), server), default=None)


def build_ring(servers, copies=100):
    """A sorted list of (position, server). Each server is placed `copies` times.

    The positions of server "a" are place("a-0"), place("a-1"), and so on.
    """
    return sorted((place(f"{server}-{i}"), server) for server in servers for i in range(copies))


def owner(ring, key):
    """The server at the first position at or after place(key). After the last, the first."""
    i = bisect_left(ring, (place(key), ""))
    return ring[i % len(ring)][1]


def owners(ring, key, n):
    """The first `n` different servers from place(key) onwards. All, if there are fewer."""
    start, found = bisect_left(ring, (place(key), "")), []
    for i in range(len(ring)):
        server = ring[(start + i) % len(ring)][1]
        if server not in found:
            found.append(server)
        if len(found) == n:
            break
    return found
