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
    # TODO: stage 28: Wait before you try again
    raise NotImplementedError("backoff")


class Budget:
    """Retries may add at most a tenth to the traffic."""

    def __init__(self, saved=10.0):
        self.saved = saved

    def earn(self):
        """Called once for each request."""
        self.saved = min(10.0, self.saved + 0.1)

    def spend(self):
        """Pay 1 for one retry. Returns False, and pays nothing, if there is less than 1."""
        # TODO: stage 29: Pay for each retry
        raise NotImplementedError("Budget.spend")


async def retry(sim, work, attempts, budget, rng):
    """The result of `await work()`, tried up to `attempts` times.

    Only Unavailable is worth another try, and only if the budget pays for it.
    Waits backoff(...) between tries. When it gives up, the last error goes to the caller.
    """
    # TODO: stage 30: Try again, but not for ever
    raise NotImplementedError("retry")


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
        # TODO: stage 31: Notice that it is broken
        raise NotImplementedError("Breaker.failed")

    def allow(self, now):
        """May a request go out? Once the pause is over, exactly one may: the test."""
        # TODO: stage 32: Test with one request
        raise NotImplementedError("Breaker.allow")

    def tested(self, ok, now):
        """The test is back. Close and forget the failures, or open again from now."""
        # TODO: stage 33: Read the result of the test
        raise NotImplementedError("Breaker.tested")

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
    # TODO: stage 34: An old answer is better than none
    raise NotImplementedError("read_or_stale")


def should_refuse(waiting, workers, seconds, patience):
    """Is it better to say no now? True if a new request would wait more than `patience`.

    `waiting` requests are ahead of it, and `workers` handle one each in `seconds`.
    """
    # TODO: stage 35: Say no early
    raise NotImplementedError("should_refuse")
