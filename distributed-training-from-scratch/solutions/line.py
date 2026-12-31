"""
A line: the first machine has the first layers, the last one has the last layers.

DESIGN DECISION — what do the others do while one works?
  With one large batch, all but one machine wait.
  CHOSEN: many small batches, one behind the other. Each machine goes back as soon as it
  can, so it has to keep only a few of them in memory.
"""

from model import cross_entropy
from one import add, backward, forward
from talk import slices


async def feed(me, layers, params, x):
    """My layers forward. Returns (their output, what they saved). x is for machine 0 only."""
    if me.rank > 0:
        x = await me.recv(me.rank - 1)
    y, saved = await forward(me, layers, params, x)
    if me.rank < me.size - 1:
        me.send(me.rank + 1, y)
    return y, saved


async def back(me, layers, params, saved, g):
    """My layers backward. Returns their gradients. g is for the last machine only."""
    if me.rank < me.size - 1:
        g = await me.recv(me.rank + 1)
    g, grads = await backward(me, layers, params, saved, g)
    if me.rank > 0:
        me.send(me.rank - 1, g)
    return grads


def plan(rank, size, parts):
    """What this machine does: a list of ("feed", i) and ("back", i), for `parts` batches."""
    first = min(size - 1 - rank, parts)
    jobs = [("feed", i) for i in range(first)]
    for i in range(parts):
        if first + i < parts:
            jobs.append(("feed", first + i))
        jobs.append(("back", i))
    return jobs


async def gradients(me, layers, params, x, y, parts):
    """Returns (loss, gradients) for my layers. Only the last machine knows the loss."""
    loss, saved = 0.0, {}
    grads = [{name: 0.0 for name in w} for w in params]
    rows = slices(len(x), parts)
    for job, i in plan(me.rank, me.size, parts):
        share = len(x[rows[i]]) / len(x)
        if job == "feed":
            saved[i] = await feed(me, layers, params, x[rows[i]])
        else:
            out, kept = saved.pop(i)
            some, g = cross_entropy(out, y[rows[i]]) if me.rank == me.size - 1 else (0.0, None)
            loss += some * share
            grads = add(grads, await back(me, layers, params, kept, g), share)
    return loss, grads
