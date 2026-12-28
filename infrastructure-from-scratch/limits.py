"""
Limits: one client must not use up what belongs to everyone.

DESIGN DECISION — which algorithm does the service use?
  A fixed window is simple, but has a weak spot at its edge. A sliding count has not,
  but it only says yes or no.
  CHOSEN: the token bucket. It allows a short burst, holds the average, and can tell the
  client how long to wait.
"""


def fixed_window(counts, client, now, limit, seconds):
    """May this request pass? `counts` maps (client, window number) to requests let through.

    Window 0 is the first `seconds` seconds, window 1 the next, and so on.
    """
    # TODO: stage 15: Count per minute
    raise NotImplementedError("fixed_window")


def sliding_count(before, current, now, seconds):
    """About how many requests came in the last `seconds` seconds.

    `before` and `current` are the counts of the previous window and of this one.
    """
    # TODO: stage 16: Count without an edge
    raise NotImplementedError("sliding_count")


def refill(tokens, last, now, rate, size):
    """The tokens at `now`: `rate` more for each second since `last`, up to `size`."""
    # TODO: stage 17: Tokens come back
    raise NotImplementedError("refill")


class Bucket:
    """Holds up to `size` tokens and gains `rate` per second. A request costs one."""

    def __init__(self, rate, size, now):
        self.rate, self.size = rate, size
        self.tokens, self.last = size, now      # starts full

    def take(self, now):
        """Take one token if there is a whole one. Returns whether it did."""
        # TODO: stage 18: Pay with a token
        raise NotImplementedError("Bucket.take")

    def wait(self, now):
        """Seconds until there is a whole token; 0 if there is one. Takes nothing."""
        # TODO: stage 19: When may I come back?
        raise NotImplementedError("Bucket.wait")


class Limiter:
    def __init__(self, rate, size):
        self.rate, self.size = rate, size
        self.buckets = {}       # client -> Bucket

    def check(self, client, now):
        """0 if the request may pass, else the seconds to wait. Each client has its bucket."""
        # TODO: stage 20: One bucket each
        raise NotImplementedError("Limiter.check")

    def forget(self, now):
        """Drop every bucket that is full again: a new one would be exactly the same."""
        # TODO: stage 21: Forget who is quiet
        raise NotImplementedError("Limiter.forget")
