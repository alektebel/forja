"""
A small network that learns. It is made of Values, so all slopes come for free.
"""

from value import Value, backward


def neuron(weights, xs):
    """tanh of: the last weight, plus each x times its own weight."""
    # TODO: stage 10: One neuron
    raise NotImplementedError("neuron")


def network(layers, xs):
    """Each layer is a list of neurons, each neuron a list of weights. One layer feeds the next."""
    # TODO: stage 11: Layer after layer
    raise NotImplementedError("network")


def error(layers, points):
    """The average of (answer - wanted) ** 2. points: a list of (xs, wanted). One answer each."""
    # TODO: stage 12: How wrong?
    raise NotImplementedError("error")


def step(layers, points, rate):
    """Move each weight a little against its slope. Returns the error before, as a number."""
    # TODO: stage 13: Learn once
    raise NotImplementedError("step")
