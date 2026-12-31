"""
Copies: every machine has the whole model, and its own rows.

DESIGN DECISION — when do the gradients travel?
  After the whole backward pass, the network is quiet while all compute, and all wait
  while the network works.
  CHOSEN: in buckets. The last layers are ready first, so their bucket leaves while the
  others are still computed.
"""

import numpy as np

from model import cross_entropy, shapes
from one import flatten, forward, gradients, unflatten
from talk import total


async def average(me, grads):
    """The mean of everybody's gradients."""
    return unflatten(await total(me, flatten(grads)) / me.size, shapes(grads))


async def train_step(me, layers, params, adam, x, y, lr):
    """One step with my rows. Returns (the loss of all rows, the new weights)."""
    loss, grads = await gradients(me, layers, params, x, y)
    grads = await average(me, grads)
    flat = adam.step(flatten(params), flatten(grads), lr)
    loss = await total(me, np.array(loss)) / me.size
    return float(loss), unflatten(flat, shapes(params))


async def weigh(me, grads, tokens):
    """The mean over all tokens. My grads are the mean over my own `tokens`."""
    everybody = await total(me, np.array(float(tokens)))
    mine = [{name: a * tokens / everybody * me.size for name, a in w.items()} for w in grads]
    return await average(me, mine)


def buckets(sizes, limit):
    """Lists of layer numbers, from the last layer to the first, at most `limit` numbers each."""
    found, room = [], 0
    for i in reversed(range(len(sizes))):
        if not found or sizes[i] > room:
            found.append([])
            room = limit
        found[-1].append(i)
        room -= sizes[i]
    return found


class Reducer:
    """Collects the gradients of the layers, and averages each full bucket at once."""

    def __init__(self, me, buckets):
        self.me, self.buckets = me, buckets
        self.grads = {}             # layer number -> its gradients
        self.jobs = []              # one for each bucket that has left, in order

    def launch(self):
        """Start `average` for the next buckets, as long as they are full."""
        for bucket in self.buckets[len(self.jobs):]:
            if any(i not in self.grads for i in bucket):
                return
            self.jobs.append(self.me.start(average, [self.grads[i] for i in bucket]))

    def ready(self, i, grad):
        """The gradients of layer i are ready. Keep them, and see if a bucket can leave."""
        self.grads[i] = grad
        self.launch()

    async def finish(self):
        """Wait for all buckets. Returns the averaged gradients, from the first layer on."""
        for bucket, job in zip(self.buckets, self.jobs):
            for i, grad in zip(bucket, await job):
                self.grads[i] = grad
        return [self.grads[i] for i in sorted(self.grads)]


async def early(me, layers, params, x, y, reducer):
    """gradients and average at the same time. Returns (my loss, averaged gradients)."""
    scores, saved = await forward(me, layers, params, x)
    loss, g = cross_entropy(scores, y)
    for i in reversed(range(len(layers))):
        g, grad = await me.do(layers[i].backward, params[i], saved[i], g)
        reducer.ready(i, grad)
    return loss, await reducer.finish()
