"""
The service: the pieces that stand between a visitor and the database, put together, and the
numbers that say how many machines you need.
"""

import math

from cache import LRU, SingleFlight, read_through
from faults import Breaker, Budget, read_or_stale, retry, should_refuse
from limits import Limiter
from links import respond
from pool import Pool
from world import Unavailable


def servers_needed(rate, seconds, slots):
    """How many servers for `rate` requests per second that take `seconds` each.

    A server handles `slots` at once, but plan for 70% of that. Add one that may fail.
    """
    # TODO: stage 47: How many servers?
    raise NotImplementedError("servers_needed")


def hits_needed(rate, database_rate):
    """The share of reads, 0 to 1, that the cache must answer to save the database."""
    # TODO: stage 48: How good must the cache be?
    raise NotImplementedError("hits_needed")


class Service:
    def __init__(self, sim, database, rng, rate=5.0, burst=10):
        self.sim, self.database, self.rng = sim, database, rng
        self.limiter = Limiter(rate, burst)
        self.cache = LRU(1000)
        self.flights = SingleFlight(sim)
        self.pool = Pool(sim, database.connect, size=8)
        self.breaker = Breaker()
        self.budget = Budget()

    async def ask_database(self, code):
        """One read, with half a second to answer. The breaker hears how it went.

        Unavailable at once if the breaker is open or the pool's queue is too long.
        """
        # TODO: stage 49: A careful question
        raise NotImplementedError("Service.ask_database")

    async def load(self, code):
        """Given: ask_database, once for all who want the same code.

        Tried twice, but only once if the breaker is open: it would just say no again.
        """
        self.budget.earn()
        attempts = 2 if self.breaker.opened is None else 1
        return await self.flights.run(code, lambda: retry(
            self.sim, lambda: self.ask_database(code), attempts, self.budget, self.rng))

    async def visit(self, client, code):
        """The answer to one visit: (status, url), as in respond().

        (429, None) if the client is over its limit, and (503, None) if there is no answer.
        """
        # TODO: stage 50: Two bad minutes
        raise NotImplementedError("Service.visit")
