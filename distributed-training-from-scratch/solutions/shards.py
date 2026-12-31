"""
Shards: nobody has everything. Each machine keeps one piece of every array.

Adam needs three more numbers for each weight. With copies, every machine keeps all of
them, and all copies are the same: that is memory for nothing.

DESIGN DECISION — keep whole weights, or only pieces?
  CHOSEN: step by step. First the state of Adam is cut, then the gradients, and at the
  end the weights too. Then a layer is whole only for the moment when it works.
"""

import numpy as np

from model import cross_entropy
from one import flatten, unflatten
from talk import all_gather, reduce_scatter, slices, total


async def share_update(me, flat, grad, adam, lr):
    """Each machine updates its piece of the weights. Returns all new weights.

    flat and grad are vectors with everything, adam knows only my piece.
    """
    mine = slices(len(flat), me.size)[me.rank]
    return await all_gather(me, adam.step(flat[mine], grad[mine], lr))


async def share_gradient(me, flat):
    """My piece of the mean of everybody's gradients. flat is one vector."""
    return await reduce_scatter(me, flat) / me.size


async def clip(me, piece, limit):
    """Make the whole gradient at most `limit` long. I have only a piece of it."""
    length = float(await total(me, np.array((piece * piece).sum()))) ** 0.5
    return piece * min(1.0, limit / length) if length else piece


def cut(params, rank, size):
    """My piece of each layer: a list of vectors."""
    flats = [flatten([w]) for w in params]
    return [flat[slices(len(flat), size)[rank]].copy() for flat in flats]


async def open_layer(me, piece, shape):
    """The whole weights of one layer, from everybody's pieces."""
    return unflatten(await all_gather(me, piece), [shape])[0]


async def close_layer(me, grad):
    """My piece of the mean gradient of one layer. grad is its dict of arrays."""
    return await share_gradient(me, flatten([grad]))


async def forward(me, layers, pieces, shapes, x):
    """The same as one.forward, but each layer is opened only when it works."""
    saved = []
    for layer, piece, shape in zip(layers, pieces, shapes):
        w = await open_layer(me, piece, shape)
        x, keep = await me.do(layer.forward, w, x)
        saved.append(keep)
    return x, saved


async def backward(me, layers, pieces, shapes, saved, g):
    """The same as one.backward. Returns (g, my pieces of the mean gradients)."""
    grads = []
    for layer, piece, shape, keep in reversed(list(zip(layers, pieces, shapes, saved))):
        w = await open_layer(me, piece, shape)
        g, grad = await me.do(layer.backward, w, keep, g)
        grads.append(await close_layer(me, grad))
    return g, grads[::-1]


async def ahead(me, layers, pieces, shapes, x):
    """The same as forward, but the next layer is opened while this one works."""
    saved = []
    coming = me.start(open_layer, pieces[0], shapes[0])
    for i, layer in enumerate(layers):
        w = await coming
        if i + 1 < len(layers):
            coming = me.start(open_layer, pieces[i + 1], shapes[i + 1])
        x, keep = await me.do(layer.forward, w, x)
        saved.append(keep)
    return x, saved


async def train_step(me, layers, pieces, shapes, adam, x, y, lr, limit):
    """One step with my rows and my pieces. Returns (my loss, my new pieces)."""
    scores, saved = await ahead(me, layers, pieces, shapes, x)
    loss, g = cross_entropy(scores, y)
    _, grads = await backward(me, layers, pieces, shapes, saved, g)
    grad = await clip(me, np.concatenate(grads), limit)
    flat = adam.step(np.concatenate(pieces), grad, lr)
    ends = np.cumsum([len(piece) for piece in pieces])[:-1]
    return loss, np.split(flat, ends)
