"""Provided, not an exercise: machines that send each other arrays, in simulated time.

    async def hello(me, x):             # every machine runs the same function
        me.send((me.rank + 1) % me.size, x + me.rank)
        return await me.recv((me.rank - 1) % me.size)

    cluster = Cluster(4)
    cluster.run(hello, 10)              # [13, 10, 11, 12]: what each machine returned
    cluster.now                         # the time when the last one was ready

What a machine can do with `me`:

    me.rank, me.size         my number, from 0, and how many we are
    me.send(to, x)           send x. No `await`: the bytes leave while you go on
    await me.recv(from_)     wait for the next message from this machine
    await me.do(f, ...)      f(...), and the time that its multiplications take
    me.start(f, ...)         begin `await f(me, ...)` in the background. `await` it later
    me.team(ranks)           the same as `me`, but only with these machines, numbered from 0

A message takes LATENCY to arrive, and one time unit for each SPEED numbers in it. Each
machine sends one message after the other, and receives one after the other.
"""

import copy
import heapq
from collections import deque

import numpy as np

WORK = [0]                  # multiplications so far. model.py counts them


class Stuck(Exception):
    """Everybody waits for a message, and nobody will send one."""


class Died(Exception):
    """A machine broke. The whole run ends, as with real clusters."""

    def __init__(self, rank, now):
        super().__init__(f"machine {rank} died at {now:g}")
        self.rank = rank


class Each(list):
    """An argument for run() that is different for each machine."""


def count(x):
    """How many numbers are in this message?"""
    if isinstance(x, np.ndarray):
        return x.size
    if isinstance(x, dict):
        return sum(map(count, x.values()))
    return sum(map(count, x)) if isinstance(x, (list, tuple)) else 1


class _Wait:
    """What a machine waits for. `ready` calls everybody who waits."""

    def __init__(self, about):
        self.about, self.done, self.value, self.friends = about, False, None, []

    def ready(self, value=None):
        self.done, self.value = True, value
        for friend in self.friends:
            friend()

    def __await__(self):
        if not self.done:
            yield self
        return self.value


class Me:
    def __init__(self, cluster, ranks, rank, tag=()):
        self.cluster, self.ranks, self.rank, self.size, self.tag = cluster, ranks, rank, len(ranks), tag
        self.started = 0

    def __deepcopy__(self, memo):
        return self

    def _key(self, src, dst):
        for rank in (src, dst):
            if not (isinstance(rank, (int, np.integer)) and 0 <= rank < self.size):
                raise ValueError(f"there is no machine {rank!r}, only 0 to {self.size - 1}")
        return self.tag, self.ranks[src], self.ranks[dst]

    def send(self, to, x):
        self.cluster._send(self._key(self.rank, to), copy.deepcopy(x))

    def recv(self, from_):
        return self.cluster._recv(self._key(from_, self.rank))

    async def do(self, function, *args):
        before = WORK[0]
        value = function(*args)
        me = self.ranks[self.rank]
        seconds = (WORK[0] - before) / self.cluster.power * self.cluster.slow.get(me, 1)
        self.cluster.worked[me] += seconds
        wait = _Wait("its own work")
        self.cluster._at(max(self.cluster.now, self.cluster.busy[me]) + seconds, wait.ready)
        self.cluster.busy[me] = max(self.cluster.now, self.cluster.busy[me]) + seconds
        await wait
        return value

    def start(self, function, *args):
        self.started += 1
        inner = Me(self.cluster, self.ranks, self.rank, self.tag + (self.started,))
        return self.cluster._start(function(inner, *args), self.ranks[self.rank], "a job that it started")

    def team(self, ranks):
        ranks = list(ranks)
        if self.rank not in ranks:
            raise ValueError(f"machine {self.rank} is not in its own team {ranks}")
        return Me(self.cluster, [self.ranks[r] for r in ranks], ranks.index(self.rank), self.tag + (tuple(ranks),))


class Cluster:
    """`slow`: {rank: 3} works 3 times slower. `dies`: {rank: time}."""

    def __init__(self, size, latency=1.0, speed=100.0, power=1000.0, slow=None, dies=None):
        self.size, self.latency, self.speed, self.power = size, latency, speed, power
        self.slow, self.dies = slow or {}, dies or {}
        self.now = 0.0

    def _at(self, when, call):
        self.order += 1
        heapq.heappush(self.events, (when, self.order, call))

    def _send(self, key, x):
        _, src, dst = key
        size = count(x)
        self.sent[src] += size
        self.flying[key] = self.flying.get(key, 0) + 1
        self.messages[src] += 1
        start = max(self.now, self.out[src])
        self.out[src] = start + size / self.speed

        def first_number():
            self.into[dst] = max(self.now, self.into[dst]) + size / self.speed
            self._at(self.into[dst], lambda: self._arrive(key, x))
        self._at(start + self.latency, first_number)

    def _arrive(self, key, x):
        self.flying[key] -= 1
        waiting = self.waiting.get(key)
        if waiting:
            waiting.popleft().ready(x)
        else:
            self.letters.setdefault(key, deque()).append(x)

    def _recv(self, key):
        wait = _Wait(f"a message from machine {key[1]}")
        if self.letters.get(key):
            wait.ready(self.letters[key].popleft())
        else:
            self.waiting.setdefault(key, deque()).append(wait)
        return wait

    def _start(self, work, rank, about):
        job = _Wait(about)
        self.jobs[id(job)] = (work, rank)

        def step():
            if rank in self.gone:
                return
            try:
                wait = work.send(None)
            except StopIteration as end:
                self.jobs.pop(id(job))
                self.stuck.pop(id(job), None)
                job.ready(end.value)
                return
            except Exception as error:
                if not hasattr(error, "machine"):
                    error.machine = rank
                raise
            self.stuck[id(job)] = (rank, wait.about)
            wait.friends.append(lambda: self._at(self.now, step))
        self._at(self.now, step)
        return job

    def run(self, function, *args):
        """Run function(me, ...) on every machine. Returns what each of them returned."""
        self.now, self.order, self.events = 0.0, 0, []
        self.sent, self.messages, self.worked = [0] * self.size, [0] * self.size, [0.0] * self.size
        self.out, self.into, self.busy = [0.0] * self.size, [0.0] * self.size, [0.0] * self.size
        self.letters, self.waiting, self.jobs, self.stuck, self.gone = {}, {}, {}, {}, set()
        self.flying = {}
        ends = []
        for rank in range(self.size):
            mine = [copy.deepcopy(a[rank] if isinstance(a, Each) else a) for a in args]
            work = function(Me(self, list(range(self.size)), rank), *mine)
            if not hasattr(work, "send"):
                raise TypeError(f"{function.__name__} should be an `async def`")
            ends.append(self._start(work, rank, "itself"))
        for rank, when in self.dies.items():
            self._at(when, lambda rank=rank: self._die(rank))
        try:
            while self.events and not all(end.done for end in ends):
                self.now, _, call = heapq.heappop(self.events)
                call()
        finally:
            for work, _ in list(self.jobs.values()):
                work.close()
        if not all(end.done for end in ends):
            raise Stuck("; ".join(f"machine {rank} waits for {about}" for rank, about in self.stuck.values()))
        self.unread = sorted({key[1:] for key, letters in self.letters.items() if letters}
                             | {key[1:] for key, flying in self.flying.items() if flying})
        return [end.value for end in ends]

    def _die(self, rank):
        self.gone.add(rank)
        raise Died(rank, self.now)
