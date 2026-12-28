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
    window = (client, int(now // seconds))
    if counts.get(window, 0) >= limit:
        return False
    counts[window] = counts.get(window, 0) + 1
    return True


def sliding_count(before, current, now, seconds):
    """About how many requests came in the last `seconds` seconds.

    `before` and `current` are the counts of the previous window and of this one.
    """
    passed = (now % seconds) / seconds
    return before * (1 - passed) + current


def refill(tokens, last, now, rate, size):
    """The tokens at `now`: `rate` more for each second since `last`, up to `size`."""
    return min(size, tokens + (now - last) * rate)


class Bucket:
    """Holds up to `size` tokens and gains `rate` per second. A request costs one."""

    def __init__(self, rate, size, now):
        self.rate, self.size = rate, size
        self.tokens, self.last = size, now      # starts full

    def take(self, now):
        """Take one token if there is a whole one. Returns whether it did."""
        self.tokens = refill(self.tokens, self.last, now, self.rate, self.size)
        self.last = now
        if self.tokens < 1:
            return False
        self.tokens -= 1
        return True

    def wait(self, now):
        """Seconds until there is a whole token; 0 if there is one. Takes nothing."""
        tokens = refill(self.tokens, self.last, now, self.rate, self.size)
        return max(0.0, (1 - tokens) / self.rate)


class Limiter:
    def __init__(self, rate, size):
        self.rate, self.size = rate, size
        self.buckets = {}       # client -> Bucket

    def check(self, client, now):
        """0 if the request may pass, else the seconds to wait. Each client has its bucket."""
        if client not in self.buckets:
            self.buckets[client] = Bucket(self.rate, self.size, now)
        bucket = self.buckets[client]
        return 0 if bucket.take(now) else bucket.wait(now)

    def forget(self, now):
        """Drop every bucket that is full again: a new one would be exactly the same."""
        self.buckets = {
            client: b for client, b in self.buckets.items()
            if refill(b.tokens, b.last, now, b.rate, b.size) < b.size}
