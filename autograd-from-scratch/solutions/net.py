"""
A small network that learns. It is made of Values, so all slopes come for free.
"""

from value import Value, backward


def neuron(weights, xs):
    """tanh of: the last weight, plus each x times its own weight."""
    total = weights[-1]
    for weight, x in zip(weights, xs):
        total = total + weight * x
    return total.tanh()


def network(layers, xs):
    """Each layer is a list of neurons, each neuron a list of weights. One layer feeds the next."""
    for layer in layers:
        xs = [neuron(weights, xs) for weights in layer]
    return xs


def error(layers, points):
    """The average of (answer - wanted) ** 2. points: a list of (xs, wanted). One answer each."""
    parts = [(network(layers, xs)[0] - wanted) ** 2 for xs, wanted in points]
    return sum(parts) / len(parts)


def step(layers, points, rate):
    """Move each weight a little against its slope. Returns the error before, as a number."""
    now = error(layers, points)
    backward(now)
    for layer in layers:
        for weights in layer:
            for weight in weights:
                weight.data -= rate * weight.grad
    return now.data
