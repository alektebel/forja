"""
Real threads. In the simulation a task only stops at an `await`. Real threads can stop
anywhere, even between reading a number and writing it back.
"""

import threading


class SafeLimiter:
    """Your Limiter, for a server that handles each request in its own thread."""

    def __init__(self, limiter):
        self.limiter = limiter
        self.lock = threading.Lock()

    def check(self, client, now):
        """The same answer as limiter.check, with one thread inside at a time."""
        with self.lock:
            return self.limiter.check(client, now)
