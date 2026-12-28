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
        if self.idle:
            return self.idle.pop()
        if self.opened < self.size:
            self.opened += 1
            return await self.connect()
        gate = self.sim.event()
        self.waiting.append(gate)
        return await gate

    def release(self, connection):
        """Hand it to whoever has waited longest, or put it with the idle ones."""
        if self.waiting:
            self.waiting.popleft().set(connection)
        else:
            self.idle.append(connection)

    async def use(self, work):
        """The result of `await work(connection)`. The connection always comes back."""
        connection = await self.acquire()
        try:
            return await work(connection)
        finally:
            self.release(connection)
