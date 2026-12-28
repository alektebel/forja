"""
The same idea for whole arrays. One operation now stands for thousands of numbers.

DESIGN DECISION: a slope for each pair of numbers?
  A product of two 100 x 100 matrices has a slope for each input and each output: 200 million.
  CHOSEN: each result has a function `back`. It gets the grad of the result and returns the
  grads for its inputs, without ever writing the slopes down.
"""

from itertools import count

import numpy as np

NUMBERS = count()


def shrink(grad, shape):
    """Sum a grad until it has this shape: the way back when NumPy has stretched an array."""
    # TODO: stage 14: The way back from stretching
    raise NotImplementedError("shrink")


class Tensor:
    """Given: data, a NumPy array. inputs, Tensors. back(grad) returns one grad for each input.

    number says when it was made: 0 for the first Tensor, then 1, and so on.
    """

    __array_priority__ = 1          # array + Tensor should ask the Tensor

    def __init__(self, data, inputs=(), back=None):
        self.data = np.asarray(data, dtype=float)
        self.inputs, self.back, self.grad = tuple(inputs), back, np.zeros(self.data.shape)
        self.number = next(NUMBERS)

    @property
    def shape(self):
        return self.data.shape

    def __repr__(self):
        return f"Tensor{self.shape}"

    def __add__(self, other):
        """self + other, also if NumPy has to stretch one of them."""
        # TODO: stage 15: Add arrays
        raise NotImplementedError("Tensor.__add__")

    def backward(self):
        """Fill the grad of everything that this one number was made of."""
        # TODO: stage 16: The same walk
        raise NotImplementedError("Tensor.backward")

    def __mul__(self, other):
        """self * other, number by number."""
        # TODO: stage 17: Multiply arrays
        raise NotImplementedError("Tensor.__mul__")

    def __pow__(self, n):
        """self ** n, where n is a plain number."""
        # TODO: stage 18: A power, for each number
        raise NotImplementedError("Tensor.__pow__")

    def exp(self):
        """e ** self. The slope is the result."""
        # TODO: stage 19: e to the power
        raise NotImplementedError("Tensor.exp")

    def relu(self):
        """Negative numbers become 0, and the others stay. At 0 the slope is 0."""
        # TODO: stage 20: The simplest bend
        raise NotImplementedError("Tensor.relu")

    def sum(self, axis=None):
        """The sum of all numbers, or along one axis. That axis stays, with size 1."""
        # TODO: stage 21: Add up
        raise NotImplementedError("Tensor.sum")

    def __matmul__(self, other):
        """Matrix product. With more axes in front, NumPy does many products and may stretch one side."""
        # TODO: stage 22: The matrix product
        raise NotImplementedError("Tensor.__matmul__")

    def reshape(self, *shape):
        """The same numbers in the same order, in another shape."""
        # TODO: stage 23: Another shape
        raise NotImplementedError("Tensor.reshape")

    def transpose(self, *axes):
        """The axes in another order: axis i of the result is axis axes[i] of self."""
        # TODO: stage 24: Turn the axes
        raise NotImplementedError("Tensor.transpose")

    def __getitem__(self, index):
        """The numbers at this index. If one is taken twice, its grad is the sum of both."""
        # TODO: stage 25: Look something up
        raise NotImplementedError("Tensor.__getitem__")

    # Given: the rest is made of these.
    def __neg__(self): return self * -1
    def __sub__(self, other): return self + tensor(other) * -1
    def __rsub__(self, other): return tensor(other) + self * -1
    def __truediv__(self, other): return self * tensor(other) ** -1
    def __rtruediv__(self, other): return tensor(other) * self ** -1
    def __radd__(self, other): return self + other
    def __rmul__(self, other): return self * other
    def __rmatmul__(self, other): return tensor(other) @ self


def tensor(x):
    """Given: x as a Tensor."""
    return x if isinstance(x, Tensor) else Tensor(x)


def order(end):
    """Given: like order() in value.py. Here it is simple: inputs were always made before the result."""
    found, new = {end.number: end}, [end]
    while new:
        for other in new.pop().inputs:
            if other.number not in found:
                found[other.number] = other
                new.append(other)
    return [found[number] for number in sorted(found)]


def worst_gap(f, arrays, step=1e-5):
    """The largest difference between the grads from backward and slopes that you find by trying.

    f gets a list of Tensors and returns a Tensor with one number. If a grad is nan, the result is nan.
    """
    # TODO: stage 26: Check again
    raise NotImplementedError("worst_gap")
