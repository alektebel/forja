"""
One machine: the training step that all others must agree with.

`layers` is the list of layers, and `params` the list of their weights: one dict of
arrays for each layer. Gradients have the same form.

DESIGN DECISION — how do you know that a distributed step is right?
  A wrong one also trains, only a little worse. Nobody sees it.
  CHOSEN: one machine is the truth. Every other way has to give the same numbers.
"""

import numpy as np

from model import cross_entropy
from talk import slices


async def forward(me, layers, params, x):
    """x through all layers. Returns (the last output, what each layer saved)."""
    saved = []
    for layer, w in zip(layers, params):
        x, keep = await me.do(layer.forward, w, x)
        saved.append(keep)
    return x, saved


async def backward(me, layers, params, saved, g):
    """g back through all layers. Returns (the gradient of the input, the gradients)."""
    grads = []
    for layer, w, keep in reversed(list(zip(layers, params, saved))):
        g, grad = await me.do(layer.backward, w, keep, g)
        grads.append(grad)
    return g, grads[::-1]


async def gradients(me, layers, params, x, y):
    """Returns (loss, gradients)."""
    scores, saved = await forward(me, layers, params, x)
    loss, g = cross_entropy(scores, y)
    return loss, (await backward(me, layers, params, saved, g))[1]


def flatten(params):
    """All arrays of all layers, one after the other in one vector."""
    return np.concatenate([a.reshape(-1) for w in params for a in w.values()])


def unflatten(flat, shapes):
    """Undo flatten. `shapes` is like params, with a shape in place of each array."""
    params, at = [], 0
    for layer in shapes:
        params.append({})
        for name, shape in layer.items():
            size = int(np.prod(shape))
            params[-1][name] = flat[at:at + size].reshape(shape)
            at += size
    return params


def add(grads, more, share):
    """grads + more * share, as new arrays."""
    return [{name: a + b[name] * share for name, a in w.items()} for w, b in zip(grads, more)]


async def accumulate(me, layers, params, x, y, parts):
    """The same as gradients, but only a few rows of x at a time."""
    loss, grads = 0.0, [{name: 0.0 for name in w} for w in params]
    for part in slices(len(x), parts):
        some, more = await gradients(me, layers, params, x[part], y[part])
        share = len(x[part]) / len(x)
        loss, grads = loss + some * share, add(grads, more, share)
    return loss, grads


async def light(me, layers, params, x, y):
    """The same as gradients, but each layer saves only its input."""
    inputs = []
    for layer, w in zip(layers, params):
        inputs.append(x)
        x, _ = await me.do(layer.forward, w, x)
    loss, g = cross_entropy(x, y)
    grads = []
    for layer, w, x in reversed(list(zip(layers, params, inputs))):
        _, saved = await me.do(layer.forward, w, x)
        g, grad = await me.do(layer.backward, w, saved, g)
        grads.append(grad)
    return loss, grads[::-1]
