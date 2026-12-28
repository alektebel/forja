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
    at_once = rate * seconds
    return math.ceil(at_once / (slots * 0.7)) + 1


def hits_needed(rate, database_rate):
    """The share of reads, 0 to 1, that the cache must answer to save the database."""
    return max(0.0, 1 - database_rate / rate)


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
        if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3):
            raise Unavailable("too many are waiting")
        if not self.breaker.allow(self.sim.now):
            raise Unavailable("the breaker is open")
        ok = False
        try:
            link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
            ok = True
            return link
        finally:
            self.breaker.record(ok, self.sim.now)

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
        if self.limiter.check(client, self.sim.now) > 0:
            return 429, None
        try:
            link = await read_or_stale(self.cache, lambda: read_through(
                self.cache, self.load, code, self.sim, self.rng), code)
        except Unavailable:
            return 503, None
        return respond(link, self.sim.now)
