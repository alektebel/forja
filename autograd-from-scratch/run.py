"""Provided, not an exercise: your engine, as far as it goes.

    python3 run.py
"""

import json
import pathlib
import time
from random import Random


def line(label, text):
    print(f"  {label:<14} {text}", flush=True)


def ring(random, count=100):
    """Points in a square. Those less than 1 from the middle should get 1, and the others -1."""
    points = [(random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5)) for _ in range(count)]
    return [((x, y), 1.0 if x * x + y * y < 1 else -1.0) for x, y in points]


def draw(answer):
    """# where the answer is above 0."""
    for row in range(11):
        print("  " + " " * 15 + "".join("#" if answer(((column - 11.5) / 7.7, (5 - row) / 3.4)) > 0 else "."
                                       for column in range(24)))


def run():
    from slope import slope, slopes
    line("trying", f"x * x at 3 has slope {slope(lambda x: x * x, 3):.6f}")
    line("", f"a * b at 2 and 5 has slopes {[round(s, 6) for s in slopes(lambda p: p[0] * p[1], [2.0, 5.0])]}")

    from value import Value, backward, largest_gap
    a, b = Value(0.5), Value(2)
    end = (a * b + a ** 3).tanh() * 7
    backward(end)
    line("going back", f"one walk gives all slopes: {a.grad:.6f} and {b.grad:.6f}")
    gap = largest_gap(lambda v: (v[0] * v[1] + v[2] ** 3).tanh() / v[2], [0.3, 0.8, 0.9])
    line("check", f"your slopes and those found by trying differ by {gap:.0e} at most")

    from net import error, network, step
    random = Random(2)
    points = ring(random)
    layers = [[[Value(random.gauss(0, 1)) for _ in range(inputs + 1)] for _ in range(size)]
              for inputs, size in ((2, 6), (6, 1))]
    print()
    before, start = error(layers, points).data, time.time()
    for _ in range(300):
        step(layers, points, 0.3)
    seconds = time.time() - start
    right = sum((network(layers, xs)[0].data > 0) == (wanted > 0) for xs, wanted in points)
    line("a network", f"25 weights, 300 steps, {seconds:.1f} seconds: error {before:.2f} -> {error(layers, points).data:.2f}, "
                      f"{right} of {len(points)} points right")
    line("", "it never heard of circles:")
    draw(lambda xs: network(layers, xs)[0].data)
    print()

    try:
        import numpy as np
    except ImportError:
        line("arrays", "the next part needs NumPy: pip install numpy")
        return
    from tensor import Tensor, worst_gap
    rng = np.random.default_rng(0)
    gap = worst_gap(lambda t: ((t[0] @ t[1]).relu() * t[2]).sum(), [rng.normal(size=s) for s in ((3, 4), (4, 2), (1, 2))])
    line("arrays", f"your slopes and those found by trying differ by {gap:.0e} at most")
    layers_too = [Tensor(np.array([[w.data for w in weights] for weights in layer])) for layer in layers]
    xs, wanted = np.array([xs for xs, _ in points]), np.array([[w] for _, w in points])

    def tanh(x):
        return 1 - 2 * ((x * 2).exp() + 1) ** -1

    start = time.time()
    for _ in range(300):
        x = Tensor(xs)
        for w in layers_too:
            x = tanh(x @ w[:, :-1].transpose(1, 0) + w[:, -1])
        now = ((x - wanted) ** 2).sum() / len(points)
        now.backward()
        for w in layers_too:
            w.data = w.data - 0.3 * w.grad
    line("the same net", f"300 steps with arrays: {seconds / (time.time() - start):.0f} times faster")

    from layers import memory
    import gpt
    print()
    weights, rows = gpt.weights(rng), gpt.questions(rng, 64)
    exam = gpt.questions(np.random.default_rng(99), 200, exam=True)

    def correct():
        return (gpt.answer(weights, exam) == exam[:, gpt.DIGITS + 1:]).all(1).mean()

    line("a GPT", f"{sum(w.data.size for w in weights.values())} weights. It should sort 5 digits that it never saw. At first {correct():.0%} are right")
    for t, loss in gpt.train(weights, rng, 400):
        if t % 100 == 0:
            line("", f"after {t} steps: loss {loss:.3f}, {correct():.0%} right")
    for row, digits in zip(exam[:3], gpt.answer(weights, exam[:3])):
        line("", "".join(gpt.CHARACTERS[i] for i in row[:gpt.DIGITS + 1]) + "".join(gpt.CHARACTERS[i] for i in digits))

    print()
    grads, held = [], []
    for save in (False, True):
        loss = gpt.loss(weights, rows, save)
        held.append(memory(loss))
        loss.backward()
        grads.append([w.grad for w in weights.values()])
    same = max(np.abs(a - b).max() for a, b in zip(*grads))
    line("memory", f"{held[0]} numbers wait for the way back. With checkpoints {held[1]}: the layers are calculated again, one at a time")
    line("", f"the grads with and without checkpoints differ by {same:.0e} at most")


def next_stage():
    """The number and the name of the first function that is not written yet."""
    here = pathlib.Path(__file__).resolve().parent
    for lesson in json.loads((here / "lessons.json").read_text(encoding="utf-8")):
        if f'NotImplementedError("{lesson["target"]}")' in (here / lesson["file"]).read_text(encoding="utf-8"):
            return f"stage {lesson['id']}, {lesson['target']} in {lesson['file']}"
    return "the function that is missing"


if __name__ == "__main__":
    print()
    try:
        run()
    except NotImplementedError:
        print(f"\n  Next: {next_stage()}. Then run this again.")
