"""Provided, not an exercise: a small GPT that sorts digits. It runs on your engine.

It reads "31420=" and writes the next characters one by one. Nobody tells it what sorting is.
Everything here uses only the operations of your Tensor, and none of them knows how to go back
except through your code.
"""

import numpy as np

from layers import checkpoint, fill, log_softmax, surprise
from tensor import Tensor

DIGITS, WIDTH, LAYERS = 5, 32, 2
CHARACTERS = "0123456789="
LONG = 2 * DIGITS               # how many characters it sees: all but the last one


def questions(random, count, exam=False):
    """`count` rows such as 3 1 4 2 0 = 0 1 2 3 4, as numbers from 0 to 10.

    If the digits add up to a multiple of 10, the question is for the exam. So it never trains with those.
    """
    digits = random.integers(0, 10, (count, DIGITS))
    more = -digits.sum(1) if exam else np.where(digits.sum(1) % 10, 0, random.integers(1, 10, count))
    digits[:, -1] = (digits[:, -1] + more) % 10
    return np.concatenate([digits, np.full((count, 1), 10), np.sort(digits, 1)], 1)


def weights(random):
    """All weights, by name."""
    def small(*shape):
        return Tensor(random.normal(0, 0.1, shape))
    w = {"characters": small(len(CHARACTERS), WIDTH), "places": small(LONG, WIDTH)}
    for i in range(LAYERS):
        for name in ("ask", "key", "tell", "out"):
            w[f"{name}{i}"] = small(WIDTH, WIDTH)
        w[f"up{i}"], w[f"down{i}"] = small(WIDTH, 2 * WIDTH), small(2 * WIDTH, WIDTH)
    return w


def normal(x):
    """Each row gets the same length."""
    return x * ((x * x).sum(-1) / x.shape[-1] + 1e-6) ** -0.5


def layer(x, ask, key, tell, out, up, down):
    """Attention: each place looks at those before it. Then each place thinks for itself."""
    n = normal(x)
    fit = (n @ ask) @ (n @ key).transpose(0, 2, 1) * WIDTH ** -0.5
    late = np.triu(np.ones(fit.shape[-2:], bool), 1)
    look = log_softmax(fill(fit, late, -1e9)).exp()
    x = x + look @ (n @ tell) @ out
    return x + (normal(x) @ up).relu() @ down


def scores(w, ids, save=False):
    """For each place: a score for each character that could come next."""
    x = w["characters"][ids] + w["places"][np.arange(ids.shape[1])]
    for i in range(LAYERS):
        inside = [w[name + str(i)] for name in ("ask", "key", "tell", "out", "up", "down")]
        x = checkpoint(layer, x, *inside) if save else layer(x, *inside)
    return normal(x) @ w["characters"].transpose(1, 0)


def loss(w, rows, save=False):
    """The surprise about each sorted digit. The question itself is chance, so it does not count."""
    guess = scores(w, rows[:, :-1], save)[:, DIGITS:]
    return surprise(guess.reshape(-1, len(CHARACTERS)), rows[:, DIGITS + 1:].reshape(-1))


def answer(w, rows):
    """What it writes after the "=", one digit after the other."""
    ids = rows[:, :DIGITS + 1]
    for _ in range(DIGITS):
        ids = np.concatenate([ids, scores(w, ids).data[:, -1].argmax(-1)[:, None]], 1)
    return ids[:, DIGITS + 1:]


def train(w, random, steps, rate=0.004, count=64):
    """Adam, as in llm-from-scratch. Yields (step, loss)."""
    mean = {name: 0.0 for name in w}
    size = {name: 0.0 for name in w}
    for t in range(1, steps + 1):
        now = loss(w, questions(random, count))
        now.backward()
        for name, x in w.items():
            mean[name] = 0.9 * mean[name] + 0.1 * x.grad
            size[name] = 0.99 * size[name] + 0.01 * x.grad ** 2
            move = mean[name] / (1 - 0.9 ** t) / (np.sqrt(size[name] / (1 - 0.99 ** t)) + 1e-8)
            x.data = x.data - rate * min(1, t / 50, 2 - 2 * t / steps + 0.02) * move
        yield t, float(now.data)
