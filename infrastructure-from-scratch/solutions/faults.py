"""
Faults: the database will fail. What matters is what you do next.

Trying again helps when a fault is short. When it is long, everyone trying again is what
keeps the database down, so each tool here also knows when to stop.
"""

from world import Unavailable


def backoff(attempt, r):
    """Seconds to wait after failed attempt 0, 1, 2...: a random part of 0.1, 0.2, 0.4...

    The limit doubles each time up to 5. `r` is a random number from 0 to 1.
    """
    return r * min(5.0, 0.1 * 2 ** attempt)


class Budget:
    """Retries may add at most a tenth to the traffic."""

    def __init__(self, saved=10.0):
        self.saved = saved

    def earn(self):
        """Called once for each request."""
        self.saved = min(10.0, self.saved + 0.1)

    def spend(self):
        """Pay 1 for one retry. Returns False, and pays nothing, if there is less than 1."""
        if self.saved < 1:
            return False
        self.saved -= 1
        return True


async def retry(sim, work, attempts, budget, rng):
    """The result of `await work()`, tried up to `attempts` times.

    Only Unavailable is worth another try, and only if the budget pays for it.
    Waits backoff(...) between tries. When it gives up, the last error goes to the caller.
    """
    for attempt in range(attempts):
        try:
            return await work()
        except Unavailable:
            if attempt == attempts - 1 or not budget.spend():
                raise
        await sim.sleep(backoff(attempt, rng.random()))


class Breaker:
    """Stops calling a service that keeps failing, and tests it now and then.

    closed   opened is None                  everything passes
    open     opened is the time it opened    nothing passes for `pause` seconds
    testing  testing is True                 one request is out to see if it works again
    """

    def __init__(self, limit=5, window=10.0, pause=5.0):
        self.limit, self.window, self.pause = limit, window, pause
        self.failures = []      # when the recent failures happened
        self.opened = None
        self.testing = False

    def failed(self, now):
        """Note a failure. Open if there are `limit` of them in the last `window` seconds."""
        self.failures = [t for t in self.failures if t > now - self.window] + [now]
        if len(self.failures) >= self.limit:
            self.opened = now

    def allow(self, now):
        """May a request go out? Once the pause is over, exactly one may: the test."""
        if self.opened is None:
            return True
        if self.testing or now < self.opened + self.pause:
            return False
        self.testing = True
        return True

    def tested(self, ok, now):
        """The test is back. Close and forget the failures, or open again from now."""
        self.testing = False
        if ok:
            self.opened, self.failures = None, []
        else:
            self.opened = now

    def record(self, ok, now):
        """Given: sends each result to the right place."""
        if self.testing:
            self.tested(ok, now)
        elif not ok and self.opened is None:
            self.failed(now)


async def read_or_stale(cache, read, code):
    """The result of `await read()`. If it is Unavailable, the old link from the cache.

    With nothing in the cache, the error goes to the caller.
    """
    try:
        return await read()
    except Unavailable:
        entry = cache.get(code)
        if entry is None:
            raise
        return entry[0]


def should_refuse(waiting, workers, seconds, patience):
    """Is it better to say no now? True if a new request would wait more than `patience`.

    `waiting` requests are ahead of it, and `workers` handle one each in `seconds`.
    """
    return waiting / workers * seconds > patience
