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
        self.count += 1
        timer = Timer(self.clock() + seconds, self.count, work)
        heapq.heappush(self.timers, timer)
        return timer

    def cancel(self, timer):
        """It must not be called any more. The timer stays in the heap, without work. None is fine too."""
        if timer:
            timer.work = None

    def ring(self):
        """Call all functions whose time has come, the earliest first. New timers wait for the next turn."""
        now, due = self.clock(), []
        while self.timers and self.timers[0].when <= now:
            due.append(heapq.heappop(self.timers))
        for timer in due:
            if timer.work:                      # an earlier one may have cancelled it
                timer.work()

    def run_soon(self):
        """Call what is waiting now. What these functions add has to wait for the next turn."""
        for _ in range(len(self.waiting)):
            self.waiting.popleft()()

    def patience(self):
        """How long may poll wait? 0 if something is waiting, None: for ever."""
        while self.timers and not self.timers[0].work:
            heapq.heappop(self.timers)
        if self.waiting:
            return 0
        return max(0, self.timers[0].when - self.clock()) if self.timers else None

    def turn(self):
        """Wait until something can be done, and do it."""
        readers, writers = self.poll(list(self.readers), list(self.writers), self.patience())
        for table, ready in ((self.readers, readers), (self.writers, writers)):
            for sock in ready:
                if sock in table:               # an earlier function may have closed it
                    table[sock]()
        self.ring()
        self.run_soon()

    def run(self):
        """Turn until nothing is left that could ever happen."""
        while self.readers or self.writers or self.waiting or self.patience() is not None:
            self.turn()
