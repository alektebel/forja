"""Provided, not an exercise: a small GPT as a list of layers, and the rule that trains it.

    layers, params = small(blocks=2)        # params: one dict of arrays for each layer
    y, saved = layer.forward(w, x)          # w: the dict of this layer
    gx, grads = layer.backward(w, saved, g) # g: the gradient of y. grads: a dict like w
    loss, g = cross_entropy(scores, y)      # the mean over all tokens, and its gradient

The layers are Embed, then Attention and Think again and again, and Head. Attention and
Think both return x + part(x), and you will need their parts alone:

    y, saved = layer.part(w, x)
    gx, grads = layer.part_back(w, saved, g)

The gradients are written by hand. Building a machine that finds them is its own course,
`autograd-from-scratch`, and what the layers do is in `llm-from-scratch`.
"""

import numpy as np

from cluster import WORK

TEXT = ("the smith heats the iron and the iron turns red. the smith lifts the hammer and the "
        "hammer falls. a cold iron breaks but a red iron bends. the smith turns the iron and "
        "the hammer falls again. when the iron is cold the smith heats it again. ")
LETTERS = sorted(set(TEXT))


def times(a, b):
    """a @ b, and count the multiplications."""
    out = a @ b
    WORK[0] += out.size * a.shape[-1]
    return out


def flip(a):
    return np.swapaxes(a, -1, -2)


def flat_rows(a):
    return a.reshape(-1, a.shape[-1])


def norm(gain, x):
    size = np.sqrt((x * x).mean(-1, keepdims=True) + 1e-6)
    return x / size * gain, (x, size)


def norm_back(gain, saved, g):
    x, size = saved
    unit = x / size
    g_unit = g * gain
    return (g_unit - unit * (g_unit * unit).mean(-1, keepdims=True)) / size, (flat_rows(g) * flat_rows(unit)).sum(0)


class Embed:
    """A vector for each token. w: table (tokens, width)."""

    def forward(self, w, ids):
        return w["table"][ids], ids

    def backward(self, w, ids, g):
        table = np.zeros_like(w["table"])
        np.add.at(table, ids, g)
        return None, {"table": table}


class _Block:
    def forward(self, w, x):
        y, saved = self.part(w, x)
        return x + y, saved

    def backward(self, w, saved, g):
        gx, grads = self.part_back(w, saved, g)
        return g + gx, grads


class Think(_Block):
    """w: gain (width), up (width, 4 width), down (4 width, width)."""

    def part(self, w, x):
        x, before = norm(w["gain"], x)
        h = times(x, w["up"])
        s = 1 / (1 + np.exp(-h))
        return times(h * s, w["down"]), (before, x, h, s)

    def part_back(self, w, saved, g):
        before, x, h, s = saved
        gh = times(g, w["down"].T) * (s + h * s * (1 - s))
        gx, gain = norm_back(w["gain"], before, times(gh, w["up"].T))
        return gx, {"gain": gain, "up": times(flat_rows(x).T, flat_rows(gh)),
                    "down": times(flat_rows(h * s).T, flat_rows(g))}


class Attention(_Block):
    """w: gain (width), query, key, value (width, heads * size), out (heads * size, width).

    `size` is the width of one head. The number of heads is what fits into the arrays.
    """

    def __init__(self, size):
        self.size = size

    def _heads(self, x):
        B, T, C = x.shape
        return x.reshape(B, T, C // self.size, self.size).transpose(0, 2, 1, 3)

    def _turn(self, x, way=1):
        half = self.size // 2
        angle = np.arange(x.shape[2])[:, None] * 100.0 ** (-np.arange(half) / half) * way
        a, b = x[..., :half], x[..., half:]
        return np.concatenate([a * np.cos(angle) - b * np.sin(angle), a * np.sin(angle) + b * np.cos(angle)], -1)

    def part(self, w, x):
        x, before = norm(w["gain"], x)
        q, k, v = (self._heads(times(x, w[name])) for name in ("query", "key", "value"))
        q, k = self._turn(q), self._turn(k)
        scores = times(q, flip(k)) / self.size ** 0.5
        T = x.shape[1]
        scores = np.where(np.arange(T)[:, None] < np.arange(T), -np.inf, scores)
        p = np.exp(scores - scores.max(-1, keepdims=True))
        p /= p.sum(-1, keepdims=True)
        y = times(p, v).transpose(0, 2, 1, 3).reshape(*x.shape[:2], -1)
        return times(y, w["out"]), (before, x, q, k, v, p, y)

    def part_back(self, w, saved, g):
        before, x, q, k, v, p, y = saved
        gy = self._heads(times(g, w["out"].T))
        gp = times(gy, flip(v))
        gs = p * (gp - (gp * p).sum(-1, keepdims=True)) / self.size ** 0.5
        parts = {"query": self._turn(times(gs, k), -1), "key": self._turn(times(flip(gs), q), -1),
                 "value": times(flip(p), gy)}
        gx, grads = 0, {}
        for name, part in parts.items():
            part = part.transpose(0, 2, 1, 3).reshape(*x.shape[:2], -1)
            grads[name] = times(flat_rows(x).T, flat_rows(part))
            gx = gx + times(part, w[name].T)
        gx, gain = norm_back(w["gain"], before, gx)
        return gx, {"gain": gain, **grads, "out": times(flat_rows(y).T, flat_rows(g))}


class Head:
    """A score for each possible next token. w: gain (width), scores (width, tokens)."""

    def forward(self, w, x):
        x, before = norm(w["gain"], x)
        return times(x, w["scores"]), (before, x)

    def backward(self, w, saved, g):
        before, x = saved
        gx, gain = norm_back(w["gain"], before, times(g, w["scores"].T))
        return gx, {"gain": gain, "scores": times(flat_rows(x).T, flat_rows(g))}


def cross_entropy(scores, y):
    """The mean of -log(probability of the right token), and the gradient of the scores."""
    p = np.exp(scores - scores.max(-1, keepdims=True))
    p /= p.sum(-1, keepdims=True)
    right = np.take_along_axis(p, y[..., None], -1)
    g = p.copy()
    np.put_along_axis(g, y[..., None], right - 1, -1)
    return float(-np.log(right).mean()), g / y.size


def small(blocks=2, width=8, heads=4, seed=0):
    """A GPT that is small enough for a simulated machine: its layers and its weights."""
    random = np.random.default_rng(seed)
    make = lambda *shape: random.normal(0, shape[0] ** -0.5, shape)
    layers, params = [Embed()], [{"table": random.normal(0, 0.3, (len(LETTERS), width))}]
    for _ in range(blocks):
        layers += [Attention(width // heads), Think()]
        params += [{"gain": np.ones(width), "query": make(width, width), "key": make(width, width),
                    "value": make(width, width), "out": make(width, width) / (2 * blocks) ** 0.5},
                   {"gain": np.ones(width), "up": make(width, 4 * width),
                    "down": make(4 * width, width) / (2 * blocks) ** 0.5}]
    return layers + [Head()], params + [{"gain": np.ones(width), "scores": make(width, len(LETTERS))}]


def shapes(params):
    """The same list of dicts, with the shape in place of each array."""
    return [{name: a.shape for name, a in w.items()} for w in params]


def examples(count=64, length=12):
    """x and y, each (count, length): letters as numbers, and for each one the next letter."""
    ids = np.array([LETTERS.index(c) for c in TEXT])
    starts = np.arange(count) * 5 % (len(ids) - length)
    x = np.stack([ids[s:s + length] for s in starts])
    return x, np.stack([ids[s + 1:s + length + 1] for s in starts])


class Adam:
    """The rule that changes the weights. It works on each number alone."""

    def __init__(self, size):
        self.m, self.v, self.t = np.zeros(size), np.zeros(size), 0

    def step(self, weights, grad, lr):
        """Returns the new weights. All three are vectors of `size` numbers."""
        self.t += 1
        self.m = 0.9 * self.m + 0.1 * grad
        self.v = 0.99 * self.v + 0.01 * grad * grad
        return weights - lr * self.m / (1 - 0.9 ** self.t) / (np.sqrt(self.v / (1 - 0.99 ** self.t)) + 1e-8)
