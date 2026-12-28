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
        other = value(other)
        return Value(self.data + other.data, [(self, 1.0), (other, 1.0)])

    def __mul__(self, other):
        """self * other. The slope for one of them is the other one."""
        other = value(other)
        return Value(self.data * other.data, [(self, other.data), (other, self.data)])

    def __pow__(self, n):
        """self ** n, where n is a plain number. The slope is n * self ** (n - 1)."""
        return Value(self.data ** n, [(self, n * self.data ** (n - 1))])

    def tanh(self):
        """Squeezes any number to between -1 and 1. The slope is 1 - result * result."""
        result = tanh(self.data)
        return Value(result, [(self, 1 - result * result)])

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
    done, seen, stack = [], set(), [(end, False)]
    while stack:
        node, inputs_done = stack.pop()
        if inputs_done:
            done.append(node)
        elif id(node) not in seen:
            seen.add(id(node))
            stack.append((node, True))
            stack.extend((other, False) for other, _ in node.inputs)
    return done


def backward(end):
    """Fill the grad of everything in `end`: how much `end` grows if this one grows a little.

    All begin with 0, and `end` with 1. Then each result gives its grad to its inputs,
    times the slope. An input that was used twice gets two parts.
    """
    nodes = order(end)
    for node in nodes:
        node.grad = 0.0
    end.grad = 1.0
    for node in reversed(nodes):
        for other, slope in node.inputs:
            other.grad += slope * node.grad


def largest_gap(f, xs):
    """The largest difference between the slopes from backward and those from `slopes`."""
    inputs = [Value(x) for x in xs]
    backward(f(inputs))
    tried = slopes(lambda numbers: f([Value(x) for x in numbers]).data, xs)
    return max(abs(a.grad - b) for a, b in zip(inputs, tried))
