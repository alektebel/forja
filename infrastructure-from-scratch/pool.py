"""
A pool: open a few connections, keep them, and lend them out.

Opening a connection takes twice as long as a read, and the database refuses to have many.
"""

from collections import deque


class Pool:
    def __init__(self, sim, connect, size):
        self.sim, self.connect, self.size = sim, connect, size
        self.idle = []              # open connections that nobody uses
        self.opened = 0             # how many we ever opened: never more than size
        self.waiting = deque()      # one event for each caller in the queue

    async def acquire(self):
        """An idle connection; else a new one, up to `size`; else wait for one in the queue."""
        # TODO: stage 12: Borrow a connection
        raise NotImplementedError("Pool.acquire")

    def release(self, connection):
        """Hand it to whoever has waited longest, or put it with the idle ones."""
        # TODO: stage 13: Give it back
        raise NotImplementedError("Pool.release")

    async def use(self, work):
        """The result of `await work(connection)`. The connection always comes back."""
        # TODO: stage 14: Always give it back
        raise NotImplementedError("Pool.use")
