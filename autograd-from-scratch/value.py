"""
Numbers that remember how they were made.

DESIGN DECISION: what does a result remember?
  It could remember the operation, and somebody would need a long list of rules at the end.
  CHOSEN: each result keeps its inputs, and for each the slope at this place. Then going back
  is the same for all operations: multiply and add.
"""

from math import tanh

from slope import slopes


class Value:
    """Given: data, the number. inputs, pairs (Value, slope). grad, filled by backward."""

    def __init__(self, data, inputs=()):
        self.data, self.inputs, self.grad = float(data), tuple(inputs), 0.0

    def __repr__(self):
        return f"Value({self.data:g})"

    def __add__(self, other):
        """self + other. If one of them grows by a little, the sum grows by the same."""
        # TODO: stage 3: A sum that remembers
        raise NotImplementedError("Value.__add__")

    def __mul__(self, other):
        """self * other. The slope for one of them is the other one."""
        # TODO: stage 4: A product
        raise NotImplementedError("Value.__mul__")

    def __pow__(self, n):
        """self ** n, where n is a plain number. The slope is n * self ** (n - 1)."""
        # TODO: stage 5: A power
        raise NotImplementedError("Value.__pow__")

    def tanh(self):
        """Squeezes any number to between -1 and 1. The slope is 1 - result * result."""
        # TODO: stage 6: A bend
        raise NotImplementedError("Value.tanh")

    # Given: the rest is made of these.
    def __neg__(self): return self * -1
    def __sub__(self, other): return self + value(other) * -1
    def __rsub__(self, other): return value(other) + self * -1
    def __truediv__(self, other): return self * value(other) ** -1
    def __rtruediv__(self, other): return value(other) * self ** -1
    def __radd__(self, other): return self + other
    def __rmul__(self, other): return self * other


def value(x):
    """Given: x as a Value."""
    return x if isinstance(x, Value) else Value(x)


def order(end):
    """Everything that `end` was made of, once each, inputs before results. `end` is the last."""
    # TODO: stage 7: Who comes first?
    raise NotImplementedError("order")


def backward(end):
    """Fill the grad of everything in `end`: how much `end` grows if this one grows a little.

    All begin with 0, and `end` with 1. Then each result gives its grad to its inputs,
    times the slope. An input that was used twice gets two parts.
    """
    # TODO: stage 8: Walk back
    raise NotImplementedError("backward")


def largest_gap(f, xs):
    """The largest difference between the slopes from backward and those from `slopes`."""
    # TODO: stage 9: Trust, but check
    raise NotImplementedError("largest_gap")
