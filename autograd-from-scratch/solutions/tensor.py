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
    while grad.ndim > len(shape):
        grad = grad.sum(0)
    for axis, size in enumerate(shape):
        if size == 1:
            grad = grad.sum(axis, keepdims=True)
    return grad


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
        other = tensor(other)
        return Tensor(self.data + other.data, (self, other),
                      lambda grad: (shrink(grad, self.shape), shrink(grad, other.shape)))

    def backward(self):
        """Fill the grad of everything that this one number was made of."""
        nodes = order(self)
        for node in nodes:
            node.grad = np.zeros(node.shape)
        self.grad = np.ones(self.shape)
        for node in reversed(nodes):
            if node.back:
                for other, grad in zip(node.inputs, node.back(node.grad)):
                    other.grad = other.grad + grad

    def __mul__(self, other):
        """self * other, number by number."""
        other = tensor(other)
        return Tensor(self.data * other.data, (self, other),
                      lambda grad: (shrink(grad * other.data, self.shape), shrink(grad * self.data, other.shape)))

    def __pow__(self, n):
        """self ** n, where n is a plain number."""
        return Tensor(self.data ** n, (self,), lambda grad: (grad * n * self.data ** (n - 1),))

    def exp(self):
        """e ** self. The slope is the result."""
        result = np.exp(self.data)
        return Tensor(result, (self,), lambda grad: (grad * result,))

    def relu(self):
        """Negative numbers become 0, and the others stay. At 0 the slope is 0."""
        return Tensor(np.maximum(self.data, 0), (self,), lambda grad: (grad * (self.data > 0),))

    def sum(self, axis=None):
        """The sum of all numbers, or along one axis. That axis stays, with size 1."""
        return Tensor(self.data.sum(axis, keepdims=axis is not None), (self,),
                      lambda grad: (np.broadcast_to(grad, self.shape),))

    def __matmul__(self, other):
        """Matrix product. With more axes in front, NumPy does many products and may stretch one side."""
        other = tensor(other)
        return Tensor(self.data @ other.data, (self, other), lambda grad: (
            shrink(grad @ np.swapaxes(other.data, -1, -2), self.shape),
            shrink(np.swapaxes(self.data, -1, -2) @ grad, other.shape)))

    def reshape(self, *shape):
        """The same numbers in the same order, in another shape."""
        return Tensor(self.data.reshape(shape), (self,), lambda grad: (grad.reshape(self.shape),))

    def transpose(self, *axes):
        """The axes in another order: axis i of the result is axis axes[i] of self."""
        return Tensor(self.data.transpose(axes), (self,), lambda grad: (grad.transpose(np.argsort(axes)),))

    def __getitem__(self, index):
        """The numbers at this index. If one is taken twice, its grad is the sum of both."""
        def back(grad):
            full = np.zeros(self.shape)
            np.add.at(full, index, grad)
            return (full,)
        return Tensor(self.data[index], (self,), back)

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
    inputs = [Tensor(np.array(array, dtype=float)) for array in arrays]
    f(inputs).backward()
    worst = 0.0
    for x in inputs:
        for place in np.ndindex(x.shape):
            old = x.data[place]
            x.data[place] = old + step
            up = f(inputs).data.sum()
            x.data[place] = old - step
            down = f(inputs).data.sum()
            x.data[place] = old
            worst = np.maximum(worst, abs(x.grad[place] - (up - down) / (2 * step)))
    return float(worst)
