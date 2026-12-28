"""
What a language model needs from the engine, and what makes it cheaper.
"""

import numpy as np

from tensor import Tensor, order


def log_softmax(x):
    """The logarithm of the chances along the last axis, also for very large numbers."""
    # TODO: stage 27: Scores become chances
    raise NotImplementedError("log_softmax")


def fill(x, mask, number):
    """x, but with `number` where mask is True. What was replaced gets no grad."""
    # TODO: stage 28: Nobody looks ahead
    raise NotImplementedError("fill")


def surprise(scores, targets):
    """The average of -log(chance of the right one). scores: (rows, choices). targets: one number per row."""
    # TODO: stage 29: The loss of a GPT
    raise NotImplementedError("surprise")


def detach(x):
    """The same data, but it does not remember how it was made. No grad goes through."""
    # TODO: stage 30: Cut the thread
    raise NotImplementedError("detach")


def memory(end):
    """How many numbers the results in `end` hold. What was not calculated does not count."""
    # TODO: stage 31: What is waiting?
    raise NotImplementedError("memory")


def checkpoint(f, *inputs):
    """f(*inputs), without remembering what happens inside. On the way back it is calculated again.

    The grads of f for some grad: those of (f(*inputs) * grad).sum(), calculated from copies.
    f may use only its inputs. Another Tensor from outside would lose its grad.
    """
    # TODO: stage 32: Forget, and do it again
    raise NotImplementedError("checkpoint")
