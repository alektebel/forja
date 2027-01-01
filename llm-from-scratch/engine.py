"""Provided, not an exercise: arrays that remember how they were made.

A `Tensor` wraps a NumPy array. Every operation records how to send a gradient back
to its inputs, so `loss.backward()` fills `.grad` on every parameter. Building this
engine is its own course (`autograd-from-scratch`); here you use it.

What you can do with a Tensor `x`:

    x + y   x - y   x * y   x / y   x ** 0.5   x @ y      (y: Tensor, array or number)
    x[ids]  x.reshape(a, b)  x.transpose(0, 2, 1, 3)  x.swap()   (swap last two axes)
    x.sum(axis, keepdims)    x.mean(axis, keepdims)   x.shape    x.data

And these functions:

    softmax(x)          over the last axis
    log_softmax(x)      log of softmax, computed without overflow
    silu(x)             x * sigmoid(x)
    fill(x, mask, v)    x with v written wherever mask is True
    rope(x, start)      your rotate(), for a whole (batch, heads, time, size) array
    causal_mask(q, k)   True where a query may NOT look; the q queries are the newest
    concat(a, b)        join along the time axis (second from last)
"""

import numpy as np

WORK = [0]      # multiply-adds done by `@`; the caching stages read it


def _shrink(grad, shape):
    """Undo broadcasting: sum a gradient back down to `shape`."""
    while grad.ndim > len(shape):
        grad = grad.sum(0)
    for axis, size in enumerate(shape):
        if size == 1 and grad.shape[axis] != 1:
            grad = grad.sum(axis, keepdims=True)
    return grad


class Tensor:
    __array_priority__ = 100        # let array @ Tensor reach Tensor.__rmatmul__

    def __init__(self, data, parents=(), back=None):
        self.data = np.asarray(data, dtype=np.float64)
        self.grad = None
        self._parents = parents
        self._back = back

    @property
    def shape(self):
        return self.data.shape

    def __repr__(self):
        return f"Tensor(shape={self.shape})"

    def _give(self, grad):
        grad = _shrink(grad, self.shape)
        self.grad = grad.copy() if self.grad is None else self.grad + grad

    def backward(self):
        """Fill .grad on everything this scalar depends on. Gradients ADD UP."""
        assert self.data.size == 1, "backward() starts from one number, the loss"
        order, seen, stack = [], set(), [(self, False)]
        while stack:
            node, ready = stack.pop()
            if ready:
                order.append(node)
            elif id(node) not in seen:
                seen.add(id(node))
                stack.append((node, True))
                stack.extend((p, False) for p in node._parents)
        self.grad = np.ones_like(self.data)
        for node in reversed(order):
            if node._back is not None:
                node._back(node.grad)

    def __add__(self, other):
        other = tensor(other)
        def back(g): self._give(g); other._give(g)
        return Tensor(self.data + other.data, (self, other), back)

    def __mul__(self, other):
        other = tensor(other)
        def back(g): self._give(g * other.data); other._give(g * self.data)
        return Tensor(self.data * other.data, (self, other), back)

    def __pow__(self, power):
        def back(g): self._give(g * power * self.data ** (power - 1))
        return Tensor(self.data ** power, (self,), back)

    def __matmul__(self, other):
        other = tensor(other)
        out = self.data @ other.data
        WORK[0] += out.size * self.shape[-1]
        def back(g):
            self._give(g @ np.swapaxes(other.data, -1, -2))
            other._give(np.swapaxes(self.data, -1, -2) @ g)
        return Tensor(out, (self, other), back)

    def __neg__(self): return self * -1.0
    def __sub__(self, other): return self + tensor(other) * -1.0
    def __rsub__(self, other): return tensor(other) + self * -1.0
    def __truediv__(self, other): return self * tensor(other) ** -1.0
    def __rtruediv__(self, other): return tensor(other) * self ** -1.0
    def __rmatmul__(self, other): return tensor(other) @ self
    __radd__, __rmul__ = __add__, __mul__

    def __getitem__(self, index):
        def back(g):
            full = np.zeros_like(self.data)
            np.add.at(full, index, g)
            self._give(full)
        return Tensor(self.data[index], (self,), back)

    def reshape(self, *shape):
        def back(g): self._give(g.reshape(self.shape))
        return Tensor(self.data.reshape(*shape), (self,), back)

    def transpose(self, *axes):
        def back(g): self._give(g.transpose(*np.argsort(axes)))
        return Tensor(self.data.transpose(*axes), (self,), back)

    def swap(self):
        def back(g): self._give(np.swapaxes(g, -1, -2))
        return Tensor(np.swapaxes(self.data, -1, -2), (self,), back)

    def sum(self, axis=None, keepdims=False):
        def back(g):
            if axis is not None and not keepdims:
                g = np.expand_dims(g, axis)
            self._give(np.broadcast_to(g, self.shape))
        return Tensor(self.data.sum(axis=axis, keepdims=keepdims), (self,), back)

    def mean(self, axis=None, keepdims=False):
        total = self.sum(axis, keepdims)
        return total * (total.data.size / self.data.size)


def tensor(value):
    return value if isinstance(value, Tensor) else Tensor(value)


def softmax(x):
    e = np.exp(x.data - x.data.max(-1, keepdims=True))
    p = e / e.sum(-1, keepdims=True)
    def back(g): x._give(p * (g - (g * p).sum(-1, keepdims=True)))
    return Tensor(p, (x,), back)


def log_softmax(x):
    top = x.data - x.data.max(-1, keepdims=True)
    out = top - np.log(np.exp(top).sum(-1, keepdims=True))
    def back(g): x._give(g - np.exp(out) * g.sum(-1, keepdims=True))
    return Tensor(out, (x,), back)


def silu(x):
    s = 1.0 / (1.0 + np.exp(-x.data))
    def back(g): x._give(g * (s + x.data * s * (1.0 - s)))
    return Tensor(x.data * s, (x,), back)


def exp(x):
    e = np.exp(x.data)
    def back(g): x._give(g * e)
    return Tensor(e, (x,), back)


def log_sigmoid(x):
    """log(1 / (1 + e^-x)), without overflow for large |x|."""
    out = -np.logaddexp(0.0, -x.data)
    def back(g): x._give(g * np.exp(-np.logaddexp(0.0, x.data)))
    return Tensor(out, (x,), back)


def minimum(a, b):
    """The smaller of a and b, element by element. On a tie, the gradient goes to a."""
    a, b = tensor(a), tensor(b)
    left = a.data <= b.data
    def back(g): a._give(np.where(left, g, 0.0)); b._give(np.where(left, 0.0, g))
    return Tensor(np.where(left, a.data, b.data), (a, b), back)


def clamp(x, low, high):
    """x kept between low and high. Outside, the gradient is 0."""
    inside = (x.data >= low) & (x.data <= high)
    def back(g): x._give(np.where(inside, g, 0.0))
    return Tensor(np.clip(x.data, low, high), (x,), back)


def fill(x, mask, value):
    def back(g): x._give(np.where(mask, 0.0, g))
    return Tensor(np.where(mask, value, x.data), (x,), back)


def concat(a, b):
    a, b = tensor(a), tensor(b)
    cut = a.shape[-2]
    def back(g): a._give(g[..., :cut, :]); b._give(g[..., cut:, :])
    return Tensor(np.concatenate([a.data, b.data], axis=-2), (a, b), back)


def causal_mask(queries, keys):
    return np.triu(np.ones((queries, keys), dtype=bool), keys - queries + 1)


def rope(x, start=0):
    """Rotate each pair of x[..., t, :] by the angles of position start + t."""
    time, size = x.shape[-2:]
    angle = np.arange(start, start + time)[:, None] * 10000.0 ** (-np.arange(0, size, 2) / size)
    c, s = np.cos(angle), np.sin(angle)
    def turn(data, sin):
        out = np.empty_like(data)
        out[..., 0::2] = data[..., 0::2] * c - data[..., 1::2] * sin
        out[..., 1::2] = data[..., 0::2] * sin + data[..., 1::2] * c
        return out
    def back(g): x._give(turn(g, -s))
    return Tensor(turn(x.data, s), (x,), back)


# --- the model's weights --------------------------------------------------------

class Config:
    def __init__(self, vocab, width=32, heads=4, layers=2, context=48):
        self.vocab, self.width, self.heads = vocab, width, heads
        self.layers, self.context = layers, context


def init_params(cfg, seed=0):
    """Small random weights. `params["embed"]` both reads tokens and scores them."""
    rng = np.random.default_rng(seed)
    def weight(rows, cols): return Tensor(rng.normal(0.0, 0.08, (rows, cols)))
    w, hidden = cfg.width, cfg.width * 2
    return {
        "embed": weight(cfg.vocab, w),
        "blocks": [{
            "norm1": Tensor(np.ones(w)), "norm2": Tensor(np.ones(w)),
            "query": weight(w, w), "key": weight(w, w), "value": weight(w, w),
            "out": weight(w, w),
            "up": weight(w, hidden), "gate": weight(w, hidden), "down": weight(hidden, w),
        } for _ in range(cfg.layers)],
        "norm": Tensor(np.ones(w)),
    }


def leaves(params):
    """Every trainable Tensor with a name: [("embed", T), ("blocks.0.norm1", T), ...]"""
    found = []
    for name, value in params.items():
        if isinstance(value, list):
            for i, block in enumerate(value):
                found.extend((f"{name}.{i}.{key}", t) for key, t in block.items())
        else:
            found.append((name, value))
    return found
