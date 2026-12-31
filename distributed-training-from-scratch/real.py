"""Provided, not an exercise: the same `me`, but every machine is a real process.

    python3 real.py            # after stage 20: 4 processes train together
    python3 real.py 2          # 2 processes

They talk through sockets of this computer. Your functions do not change. Only the time
is real now, and nobody can say in which order things happen.
"""

import asyncio
import multiprocessing
import pickle
import struct
import sys
import time

import numpy as np

sys.dont_write_bytecode = True


class Me:
    """The functions of cluster.Me, over one socket for each other process."""

    def __init__(self, wires, ranks, rank, tag=()):
        self.wires, self.ranks, self.rank, self.size, self.tag = wires, ranks, rank, len(ranks), tag
        self.started = 0

    def send(self, to, x):
        data = pickle.dumps((self.tag, x))
        self.wires.out[self.ranks[to]].write(struct.pack(">Q", len(data)) + data)

    def recv(self, from_):
        return self.wires.box((self.ranks[from_], self.tag)).get()

    async def do(self, function, *args):
        value = function(*args)
        await asyncio.sleep(0)          # the jobs in the background get a turn
        return value

    def start(self, function, *args):
        self.started += 1
        inner = Me(self.wires, self.ranks, self.rank, self.tag + (self.started,))
        return asyncio.ensure_future(function(inner, *args))

    def team(self, ranks):
        ranks = list(ranks)
        return Me(self.wires, [self.ranks[r] for r in ranks], ranks.index(self.rank), self.tag + (tuple(ranks),))


class Wires:
    def __init__(self):
        self.out, self.boxes = {}, {}

    def box(self, key):
        return self.boxes.setdefault(key, asyncio.Queue())

    async def listen(self, rank, reader):
        try:
            while True:
                size, = struct.unpack(">Q", await reader.readexactly(8))
                tag, x = pickle.loads(await reader.readexactly(size))
                self.box((rank, tag)).put_nowait(x)
        except (asyncio.IncompleteReadError, ConnectionError):
            pass


async def _machine(rank, size, ports, ready, function, args):
    wires, listeners, inside = Wires(), [], asyncio.Queue()

    async def hello(reader, writer):
        other = struct.unpack(">Q", await reader.readexactly(8))[0]
        wires.out[other] = writer
        inside.put_nowait(other)
        await wires.listen(other, reader)
    server = await asyncio.start_server(hello, "127.0.0.1", 0)
    ports[rank] = server.sockets[0].getsockname()[1]
    await asyncio.to_thread(ready.wait)
    for other in range(rank):
        reader, writer = await asyncio.open_connection("127.0.0.1", ports[other])
        writer.write(struct.pack(">Q", rank))
        wires.out[other] = writer
        listeners.append(asyncio.ensure_future(wires.listen(other, reader)))
    for _ in range(rank + 1, size):
        await inside.get()
    value = await function(Me(wires, list(range(size)), rank), *args)
    for writer in wires.out.values():
        await writer.drain()
    await asyncio.to_thread(ready.wait)         # nobody hangs up before all are done
    return value


def _process(rank, size, ports, ready, results, function, args):
    try:
        results.put((rank, asyncio.run(_machine(rank, size, ports, ready, function, args)), None))
    except Exception as error:
        results.put((rank, None, f"{type(error).__name__}: {error}"))


def run(size, function, *args):
    """function(me, ...) in `size` processes. An Each gives each its own argument."""
    from cluster import Each
    many = multiprocessing.get_context("spawn")
    ports, ready, results = many.Array("i", size), many.Barrier(size), many.Queue()
    workers = [many.Process(target=_process, daemon=True, args=(
        rank, size, ports, ready, results, function, [a[rank] if isinstance(a, Each) else a for a in args]))
        for rank in range(size)]
    for worker in workers:
        worker.start()
    try:
        found = {}
        for _ in workers:
            rank, value, error = results.get(timeout=60)
            if error:
                raise RuntimeError(f"process {rank} stopped with {error}")
            found[rank] = value
        return [found[rank] for rank in range(size)]
    finally:
        for worker in workers:
            worker.terminate()


async def lesson(me, steps):
    """Data parallel training, with your train_step."""
    from copies import train_step
    from data import my_rows
    from model import Adam, examples, small
    from one import flatten
    layers, params = small()
    x, y = examples()
    adam, losses = Adam(flatten(params).size), []
    for step in range(steps):
        rows = my_rows(step, len(x), 16, me.rank, me.size)
        loss, params = await train_step(me, layers, params, adam, x[rows], y[rows], 0.01)
        losses.append(loss)
    return losses, flatten(params)


if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    if 16 % size:
        raise SystemExit("A step has 16 rows. Take 1, 2, 4, 8 or 16 processes.")
    try:
        start = time.time()
        ends = run(size, lesson, 200)
    except RuntimeError as error:
        raise SystemExit(f"{error}\nYou need stage 20 for this: python3 check.py tells you where you are.")
    losses = ends[0][0]
    for step in (0, 50, 100, 199):
        print(f"  step {step + 1:>3}   loss {losses[step]:.3f}")
    same = all(np.array_equal(end[1], ends[0][1]) for end in ends)
    print(f"  {size} processes, {time.time() - start:.1f} seconds. All have {'the same' if same else 'DIFFERENT'} weights at the end")
