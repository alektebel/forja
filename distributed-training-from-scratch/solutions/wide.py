"""
Wide layers: every machine works on the same rows, with a part of each layer.

A layer that is too large for one machine is cut between its two multiplications. The
machines need no message in the middle, only one sum at the end.

DESIGN DECISION — how do you cut an attention?
  Heads do not talk to each other.
  CHOSEN: some heads for each machine. Think is cut in the same way, between its neurons.
"""

import numpy as np

from model import LETTERS
from talk import all_gather, slices, total

COLUMNS = {"query", "key", "value", "up", "scores"}     # cut from left to right
ROWS = {"out", "down", "table"}                         # cut from top to bottom


def cut(w, rank, size):
    """My part of one layer. What is in neither COLUMNS nor ROWS stays whole."""
    part = {}
    for name, a in w.items():
        if name in COLUMNS:
            a = a[:, slices(a.shape[1], size)[rank]]
        if name in ROWS:
            a = a[slices(a.shape[0], size)[rank]]
        part[name] = a
    return part


async def forward(me, layer, w, x):
    """One Attention or Think, with my part w. Returns (whole output, what I saved)."""
    y, saved = await me.do(layer.part, w, x)
    return x + await total(me, y), saved


async def share_gain(me, grads):
    """`gain` is whole on every machine, but each found only a part of its gradient."""
    return {**grads, "gain": await total(me, grads["gain"])}


async def backward(me, layer, w, saved, g):
    """Back through forward. Returns (whole gradient of x, gradients of my part)."""
    gx, grads = await me.do(layer.part_back, w, saved, g)
    return g + await total(me, gx), await share_gain(me, grads)


async def look_up(me, table, ids):
    """The rows of the whole table for these ids. I have only my rows of it."""
    mine = slices(len(LETTERS), me.size)[me.rank]
    here = (ids >= mine.start) & (ids < mine.stop)
    y = np.zeros((*ids.shape, table.shape[1]))
    y[here] = table[ids[here] - mine.start]
    return await total(me, y)


def look_up_back(me, table, ids, g):
    """The gradient of my rows of the table."""
    mine = slices(len(LETTERS), me.size)[me.rank]
    here = (ids >= mine.start) & (ids < mine.stop)
    grad = np.zeros_like(table)
    np.add.at(grad, ids[here] - mine.start, g[here])
    return grad


async def log_sum(me, scores):
    """log(sum(exp(scores))) over the last axis of the whole scores. I have some columns."""
    top = scores.max(-1)
    mine = top + np.log(np.exp(scores - top[..., None]).sum(-1))
    all_ = (await all_gather(me, mine.reshape(-1))).reshape(me.size, *mine.shape)
    top = all_.max(0)
    return top + np.log(np.exp(all_ - top).sum(0))


async def loss(me, scores, y):
    """cross_entropy with my columns of the scores. Returns (loss, gradient of my columns)."""
    mine = slices(len(LETTERS), me.size)[me.rank]
    right = y[..., None] == np.arange(mine.start, mine.stop)
    whole = await log_sum(me, scores)
    found = await total(me, (scores * right).sum(-1))
    g = np.exp(scores - whole[..., None]) - right
    return float((whole - found).mean()), g / y.size


async def forward_all(me, layers, params, x):
    """Returns (my columns of the scores, what each layer saved)."""
    h, saved = await look_up(me, params[0]["table"], x), [x]
    for layer, w in zip(layers[1:-1], params[1:-1]):
        h, keep = await forward(me, layer, w, h)
        saved.append(keep)
    scores, keep = await me.do(layers[-1].forward, params[-1], h)
    return scores, saved + [keep]


async def backward_all(me, layers, params, saved, g):
    """g is the gradient of my scores. Returns the gradients of my part of each layer."""
    g, grad = await me.do(layers[-1].backward, params[-1], saved[-1], g)
    g, grads = await total(me, g), [await share_gain(me, grad)]
    for i in reversed(range(1, len(layers) - 1)):
        g, grad = await backward(me, layers[i], params[i], saved[i], g)
        grads.append(grad)
    grads.append({"table": look_up_back(me, params[0]["table"], saved[0], g)})
    return grads[::-1]
