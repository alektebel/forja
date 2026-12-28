"""
One thread for everybody: it asks which sockets are ready, and serves only those.

DESIGN DECISION: how does the loop know what to do?
  It knows nothing about clients. CHOSEN: others give it functions, and it calls them: when a
  socket can be read or written, when a time has come, or simply soon. Such a function must never
  wait, because meanwhile everybody waits.
"""

import heapq
from collections import deque


class Timer:
    """Given: when to call work. work is None if it was cancelled. Timers are sorted by time, then by number."""

    def __init__(self, when, number, work):
        self.when, self.number, self.work = when, number, work

    def __lt__(self, other):
        return (self.when, self.number) < (other.when, other.number)


class Loop:
    """Given: the tables. `poll(readers, writers, seconds)` waits, and returns those that are ready.

    readers   socket -> function to call when it can be read
    writers   socket -> function to call when it can be written
    timers    a heap of Timers. timers[0] is the next one
    waiting   functions to call soon
    """

    def __init__(self, poll, clock):
        self.poll, self.clock = poll, clock
        self.readers, self.writers, self.timers, self.waiting, self.count = {}, {}, [], deque(), 0

    def soon(self, work):
        """Given: call work() in the next turn."""
        self.waiting.append(work)

    def later(self, seconds, work):
        """Call work() in so many seconds. Returns the Timer."""
        # TODO: stage 28: A list of alarms
        raise NotImplementedError("Loop.later")

    def cancel(self, timer):
        """It must not be called any more. The timer stays in the heap, without work. None is fine too."""
        # TODO: stage 29: Never mind
        raise NotImplementedError("Loop.cancel")

    def ring(self):
        """Call all functions whose time has come, the earliest first. New timers wait for the next turn."""
        # TODO: stage 30: Ring
        raise NotImplementedError("Loop.ring")

    def run_soon(self):
        """Call what is waiting now. What these functions add has to wait for the next turn."""
        # TODO: stage 31: Not now, but soon
        raise NotImplementedError("Loop.run_soon")

    def patience(self):
        """How long may poll wait? 0 if something is waiting, None: for ever."""
        # TODO: stage 32: How long may we sleep?
        raise NotImplementedError("Loop.patience")

    def turn(self):
        """Wait until something can be done, and do it."""
        # TODO: stage 33: One turn
        raise NotImplementedError("Loop.turn")

    def run(self):
        """Turn until nothing is left that could ever happen."""
        # TODO: stage 34: Turn, turn, turn
        raise NotImplementedError("Loop.run")
