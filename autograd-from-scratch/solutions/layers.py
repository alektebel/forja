"""
What a language model needs from the engine, and what makes it cheaper.
"""

import numpy as np

from tensor import Tensor, order


def log_softmax(x):
    """The logarithm of the chances along the last axis, also for very large numbers."""
    top = x.data - x.data.max(-1, keepdims=True)
    result = top - np.log(np.exp(top).sum(-1, keepdims=True))
    return Tensor(result, (x,), lambda grad: (grad - np.exp(result) * grad.sum(-1, keepdims=True),))


def fill(x, mask, number):
    """x, but with `number` where mask is True. What was replaced gets no grad."""
    return Tensor(np.where(mask, number, x.data), (x,), lambda grad: (np.where(mask, 0, grad),))


def surprise(scores, targets):
    """The average of -log(chance of the right one). scores: (rows, choices). targets: one number per row."""
    rows = np.arange(len(targets))
    return -log_softmax(scores)[rows, targets].sum() / len(targets)


def detach(x):
    """The same data, but it does not remember how it was made. No grad goes through."""
    return Tensor(x.data)


def memory(end):
    """How many numbers the results in `end` hold. What was not calculated does not count."""
    return sum(node.data.size for node in order(end) if node.inputs)


def checkpoint(f, *inputs):
    """f(*inputs), without remembering what happens inside. On the way back it is calculated again.

    The grads of f for some grad: those of (f(*inputs) * grad).sum(), calculated from copies.
    f may use only its inputs. Another Tensor from outside would lose its grad.
    """
    def back(grad):
        copies = [detach(x) for x in inputs]
        (f(*copies) * grad).sum().backward()
        return [x.grad for x in copies]
    return Tensor(f(*[detach(x) for x in inputs]).data, inputs, back)
