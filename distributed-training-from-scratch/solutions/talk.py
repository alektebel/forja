"""
Talking: what machines do together before they can train together.

Every function here is called by all machines at the same time, each with its own `me`.

DESIGN DECISION — a tree or a ring?
  A tree has few steps, but each step carries everything. A ring has many steps, but
  each one carries only a small piece.
  CHOSEN: both. `total` takes the tree for short arrays and the ring for long ones.
"""

import numpy as np

SHORT = 100             # numbers. Below this, waiting costs more than sending


async def shift(me, x):
    """Send x to the machine on the right, and return what comes from the left."""
    me.send((me.rank + 1) % me.size, x)
    return await me.recv((me.rank - 1) % me.size)


async def broadcast(me, x):
    """Everybody returns the x of machine 0."""
    have = 1
    while have < me.size:
        if have <= me.rank < 2 * have:
            x = await me.recv(me.rank - have)
        elif me.rank < have and me.rank + have < me.size:
            me.send(me.rank + have, x)
        have *= 2
    return x


async def reduce(me, x):
    """Machine 0 returns the sum of all x. The others return None."""
    step = 1
    while step < me.size:
        if me.rank % (2 * step):
            me.send(me.rank - step, x)
            return None
        if me.rank + step < me.size:
            x = x + await me.recv(me.rank + step)
        step *= 2
    return x


def slices(length, parts):
    """`parts` slices that cover range(length), in order. Longer ones come first."""
    size, more = divmod(length, parts)
    starts = [i * size + min(i, more) for i in range(parts + 1)]
    return [slice(a, b) for a, b in zip(starts, starts[1:])]


async def reduce_scatter(me, x):
    """Returns my piece of the sum of all x. x is a vector."""
    pieces = [x[s] for s in slices(len(x), me.size)]
    for step in range(1, me.size):
        me.send((me.rank + 1) % me.size, pieces[(me.rank - step) % me.size])
        at = (me.rank - step - 1) % me.size
        pieces[at] = pieces[at] + await me.recv((me.rank - 1) % me.size)
    return pieces[me.rank]


async def all_gather(me, piece):
    """Everybody returns all pieces, joined in the order of the machines."""
    pieces = {me.rank: piece}
    for step in range(me.size - 1):
        me.send((me.rank + 1) % me.size, pieces[(me.rank - step) % me.size])
        pieces[(me.rank - step - 1) % me.size] = await me.recv((me.rank - 1) % me.size)
    return np.concatenate([pieces[rank] for rank in range(me.size)])


async def all_reduce(me, x):
    """Everybody returns the sum of all x. x is a vector."""
    return await all_gather(me, await reduce_scatter(me, x))


async def total(me, x):
    """Everybody returns the sum of all x: an array of any shape."""
    if x.size < SHORT:
        return await broadcast(me, await reduce(me, x))
    return (await all_reduce(me, x.reshape(-1))).reshape(x.shape)
