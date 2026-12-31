"""
Survive: with thousands of machines, one of them breaks every few hours.

DESIGN DECISION — repair the run, or start again?
  CHOSEN: start again from the last checkpoint, with the machines that are left. So a
  checkpoint must be complete or invisible, and must fit any number of machines.
"""

import os
import statistics
import zlib
from pathlib import Path

import numpy as np

from cluster import Died
from copies import weigh
from data import my_rows
from model import Adam, shapes
from one import flatten, gradients, unflatten
from shards import share_update
from talk import all_gather, slices, total


def write(path, arrays):
    """A file with this dict of arrays. Whoever looks sees all of it, or nothing."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    with open(temporary, "wb") as file:
        np.savez(file, **arrays)
        file.flush()
        os.fsync(file.fileno())
    os.replace(temporary, path)


async def save(me, folder, step, piece):
    """Everybody writes a dict of pieces. When all are there, machine 0 writes `done`."""
    write(Path(folder) / str(step) / f"{me.rank}.npz", piece)
    await total(me, np.array(1.0))
    if me.rank == 0:
        write(Path(folder) / str(step) / "done.npz", {"size": np.array(me.size)})


def newest(folder):
    """The last step with a complete checkpoint, or None."""
    return max((int(done.parent.name) for done in Path(folder).glob("*/done.npz")), default=None)


def load(folder, step, rank, size):
    """My piece of a checkpoint. It may have been written by more or fewer machines."""
    place = Path(folder) / str(step)
    before = int(np.load(place / "done.npz")["size"])
    pieces = [np.load(place / f"{i}.npz") for i in range(before)]
    whole = {name: np.concatenate([p[name] for p in pieces]) for name in pieces[0].files}
    return {name: a[slices(len(a), size)[rank]] for name, a in whole.items()}


async def resume(me, folder, params):
    """Returns (step, flat weights, my Adam): from the checkpoint, or from the start."""
    flat = flatten(params)
    mine = slices(len(flat), me.size)[me.rank]
    adam, step = Adam(mine.stop - mine.start), newest(folder)
    if step is None:
        return 0, flat, adam
    piece = load(folder, step, me.rank, me.size)
    adam.m, adam.v, adam.t = piece["m"], piece["v"], step
    return step, await all_gather(me, piece["weights"]), adam


async def train(me, layers, params, x, y, folder, steps, batch=12, every=5, lr=0.01):
    """Train up to `steps`, with a checkpoint after each `every`. Returns the flat weights."""
    step, flat, adam = await resume(me, folder, params)
    mine = slices(len(flat), me.size)[me.rank]
    for step in range(step, steps):
        rows = my_rows(step, len(x), batch, me.rank, me.size)
        _, grads = await gradients(me, layers, unflatten(flat, shapes(params)), x[rows], y[rows])
        grads = await weigh(me, grads, y[rows].size)
        flat = await share_update(me, flat, flatten(grads), adam, lr)
        if (step + 1) % every == 0:
            await save(me, folder, step + 1, {"weights": flat[mine], "m": adam.m, "v": adam.v})
    return flat


def keep_going(make, size, work, *args):
    """make(size) gives a cluster. Run the work, with one machine less after each death."""
    while True:
        try:
            return make(size).run(work, *args)
        except Died:
            size -= 1


async def odd_ones(me, flat):
    """The machines whose copy of the weights is not the one that most have."""
    mark = np.array([float(zlib.crc32(flat.tobytes()))])
    marks = (await all_gather(me, mark)).tolist()
    common = statistics.mode(marks)
    return [rank for rank, mark in enumerate(marks) if mark != common]


def slow_ones(seconds):
    """The machines that need more than 1.5 times as long as the one in the middle."""
    middle = statistics.median(seconds)
    return [rank for rank, s in enumerate(seconds) if s > 1.5 * middle]


def pause(save, between):
    """The best time between two checkpoints, if saving takes `save`, and a machine
    breaks after `between` on average."""
    return (2 * save * between) ** 0.5
