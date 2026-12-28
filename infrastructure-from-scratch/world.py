"""Provided, not an exercise: a small world with its own clock.

Nothing here really waits. `Sim` runs `async` functions and jumps straight to the next
moment when something happens, so two minutes of heavy traffic take about a second, and
every run is the same.

If `async` is new to you, three facts are enough:

    async def f(): ...      calling f() only prepares the work
    x = await f()           does it, and lets other tasks run while it waits
    work = lambda: f()      a function you can call later, once or several times

What you can do with `sim`:

    sim.now                       the time, in seconds
    await sim.sleep(2)            wait
    task = sim.start(f())         run f in the background; `await task` gives its result
    await sim.within(1, f())      the result, or Unavailable after 1 second
    await sim.first(2, [f(), g(), h()])     the first 2 results; Unavailable if too many fail
    gate = sim.event()            `await gate` waits until someone calls gate.set(value)
"""

import hashlib
import heapq
import itertools
from dataclasses import dataclass
from typing import Optional


class Unavailable(Exception):
    """The other side is down, too busy or too slow. Trying again later may work."""


class Stuck(AssertionError):
    """The world has nothing left to do, and somebody is still waiting."""


@dataclass
class Link:
    url: str
    expires: Optional[float] = None     # None: never


def place(text):
    """A number from 0 to 2**32 - 1 for any text: always the same, and well spread."""
    return int.from_bytes(hashlib.md5(text.encode()).digest()[:4], "big")


class Event:
    def __init__(self, sim):
        self.sim, self.done, self.value, self.error, self._then = sim, False, None, None, []

    def set(self, value=None, error=None):
        if not self.done:
            self.done, self.value, self.error = True, value, error
            for call in self._then:
                self.sim._at(self.sim.now, call)

    def _when_done(self, call):
        self.sim._at(self.sim.now, call) if self.done else self._then.append(call)

    def __await__(self):
        if not self.done:
            yield self
        if self.error:
            raise self.error
        return self.value


class Sim:
    MOST = 2_000_000        # moments in one run
    STILL = 100_000         # moments without the clock moving: a loop that never waits

    def __init__(self):
        self.now, self._queue, self._order, self._lost = 0.0, [], itertools.count(), None

    def _at(self, when, call):
        heapq.heappush(self._queue, (when, next(self._order), call))

    def event(self):
        return Event(self)

    def sleep(self, seconds):
        gate = Event(self)
        self._at(self.now + max(0.0, seconds), gate.set)
        return gate

    def start(self, work):
        task = Event(self)

        def step():
            try:
                work.send(None)._when_done(step)
            except StopIteration as stop:
                task.set(stop.value)
            except Exception as error:      # noqa: BLE001 - kept for whoever awaits the task
                self._lost = error
                task.set(error=error)
        self._at(self.now, step)
        return task

    def run(self, work):
        """Let the world move until `work` is finished. Returns its result."""
        task = self.start(work)
        still = 0
        for _ in range(self.MOST):
            if task.done:
                break
            if not self._queue:
                raise Stuck("Everybody is waiting and nobody will wake them"
                            + (f" (a task failed: {self._lost!r})" if self._lost else ""))
            when, _, call = heapq.heappop(self._queue)
            still = still + 1 if when == self.now else 0
            if still > self.STILL:
                raise Stuck("This never ends: a loop goes on without moving the clock")
            self.now = when
            call()
        else:
            raise Stuck(f"This does not end: {self.now:.0f} seconds have passed and the work still goes on")
        if task.error:
            raise task.error
        return task.value

    async def within(self, seconds, work):
        gate, task = Event(self), self.start(work)
        task._when_done(gate.set)
        self._at(self.now + seconds, gate.set)
        await gate
        if not task.done:       # the work goes on without us, as in real life
            raise Unavailable(f"no answer in {seconds} s")
        return await task

    async def first(self, need, works):
        gate, good, bad = Event(self), [], []
        tasks = [self.start(work) for work in works]

        def arrived(task):
            (bad if task.error else good).append(task)
            if len(good) == need or len(bad) > len(tasks) - need:
                gate.set()
        for task in tasks:
            task._when_done(lambda task=task: arrived(task))
        if need > len(tasks):
            raise Unavailable(f"{need} needed, and there are only {len(tasks)}")
        if need > 0:
            await gate
        for task in bad:
            if len(good) < need and not isinstance(task.error, Unavailable):
                raise task.error            # a bug, not a machine that is down
        if len(good) < need:
            raise Unavailable(f"{need} needed, but {len(bad)} of {len(tasks)} failed")
        return [task.value for task in good[:need]]


class Database:
    """Slow, and it accepts few connections. Opening one costs more than a read."""

    CONNECT, READ, WRITE = 0.10, 0.05, 0.05

    def __init__(self, sim, links=None, limit=10):
        self.sim, self.links, self.limit = sim, dict(links or {}), limit
        self.open = self.opened = self.reads = self.writes = 0
        self.down = False

    async def connect(self):
        if self.open >= self.limit:
            raise Unavailable("too many connections")
        self.open += 1
        self.opened += 1
        await self.sim.sleep(self.CONNECT)
        return Connection(self)

    async def read(self, code):
        """Open a connection, read once, close it: simple and wasteful."""
        connection = await self.connect()
        try:
            return await connection.read(code)
        finally:
            connection.close()

    async def write(self, code, link):
        connection = await self.connect()
        try:
            await connection.write(code, link)
        finally:
            connection.close()

    async def _work(self, seconds):
        if self.down:
            await self.sim.sleep(1.0)       # a dead database does not say no: it says nothing
            raise Unavailable("the database does not answer")
        await self.sim.sleep(seconds)


class Connection:
    def __init__(self, database):
        self.database = database

    async def read(self, code):
        self.database.reads += 1
        await self.database._work(Database.READ)
        return self.database.links.get(code)

    async def write(self, code, link):
        self.database.writes += 1
        await self.database._work(Database.WRITE)
        self.database.links[code] = link

    def close(self):
        self.database.open -= 1


class Replica:
    """One copy of the data. Each item is (version, value), and an older one never wins."""

    def __init__(self, sim, name, seconds=0.01):
        self.sim, self.name, self.seconds = sim, name, seconds
        self.items, self.down = {}, False

    async def _answer(self):
        await self.sim.sleep(self.seconds)
        if self.down:
            raise Unavailable(f"{self.name} is down")

    async def read(self, key):
        await self._answer()
        return self.items.get(key)

    async def write(self, key, item):
        await self._answer()
        if key not in self.items or item[0] > self.items[key][0]:
            self.items[key] = item
