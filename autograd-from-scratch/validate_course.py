"""Check the parts of the course that a learner never edits.

Calculations made at random, with numbers and with arrays, must have the slopes that you find
by trying. So must the GPT. The examples on the pages must be true. And the stage pages must
match lessons.json. The critic (.claude/skills/stage-critic) does the rest.

    python3 validate_course.py [calculations]
"""

import json
import pathlib
import random
import sys

import numpy as np

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "solutions"), str(ROOT.parent), str(ROOT)]


def numbers(count):
    """Random calculations with Values. The result of one step is the input of others."""
    from value import largest_gap
    for seed in range(count):
        def f(v, seed=seed):
            rng = random.Random(seed)
            pool = list(v)
            for _ in range(rng.randrange(3, 25)):
                a, b = rng.choice(pool), rng.choice(pool)
                pool.append(rng.choice([lambda: a + b, lambda: a * b, lambda: a - b, lambda: a.tanh(), lambda: 2 - a,
                                        lambda: a / (b * b + 1), lambda: (a * a + 1) ** 0.5, lambda: 3 / (a ** 2 + 2)])().tanh())
            return sum(pool[-4:])
        rng = random.Random(seed)
        gap = largest_gap(f, [rng.uniform(-2, 2) for _ in range(4)])
        assert gap < 1e-7, f"seed {seed}: {gap}"
    return count


def arrays(count):
    """The same with Tensors of 2 x 3 x 4 and what NumPy stretches to it."""
    from layers import checkpoint, fill, log_softmax
    from tensor import worst_gap
    shapes = [(2, 3, 4), (3, 4), (4,), (2, 1, 4), (1, 1), (4, 4), (2, 3, 4)]
    for seed in range(count):
        def f(t, seed=seed):
            rng = np.random.default_rng(seed)
            square, pool = t[5], [t[i] for i in (0, 1, 2, 3, 4, 6)]
            for _ in range(rng.integers(3, 12)):
                a, b = (pool[i] for i in rng.integers(0, len(pool), 2))
                full = a + t[0]
                pool.append([lambda: a + b, lambda: a * b, lambda: a - b, lambda: (full * 0.3).exp(), lambda: full @ square,
                             lambda: full.sum(int(rng.integers(3))), lambda: full.transpose(1, 0, 2).reshape(2, 3, 4),
                             lambda: full[:, [2, 0, 2]], lambda: log_softmax(full), lambda: a / (b * b + 1),
                             lambda: fill(full, rng.random((3, 4)) < 0.3, 0.5), lambda: full.relu() - (full * -0.2).relu(),
                             lambda: checkpoint(lambda x, y: (x * y - y).exp() ** -0.1, a, b)][rng.integers(13)]())
                pool[-1] = pool[-1] * (pool[-1] * pool[-1] + 1) ** -0.5       # keeps the numbers small
            return sum((x.sum() for x in pool[-3:]), start=0)
        rng = np.random.default_rng(seed)
        gap = worst_gap(f, [rng.normal(size=s) for s in shapes])
        assert gap < 1e-6, f"seed {seed}: {gap}"
    return count


def gpt_slopes(count):
    """Some weights of the GPT, with and without checkpoints."""
    import gpt
    rng = np.random.default_rng(5)
    weights, rows = gpt.weights(rng), gpt.questions(rng, 3)
    for save in (False, True):
        gpt.loss(weights, rows, save).backward()
        grads = {name: w.grad for name, w in weights.items()}
        for name, w in weights.items():
            for _ in range(count):
                place = tuple(rng.integers(0, n) for n in w.shape)
                old = w.data[place]
                w.data[place] = old + 1e-5
                up = float(gpt.loss(weights, rows).data)
                w.data[place] = old - 1e-5
                gap = abs(grads[name][place] - (up - float(gpt.loss(weights, rows).data)) / 2e-5)
                w.data[place] = old
                assert gap < 1e-6, f"{name}{place}: {gap}"
    return len(weights) * count


def examples():
    """The examples on the pages say what the official code really does."""
    import doctest
    import importlib
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    names = {"np": np}
    for file in dict.fromkeys(lesson["file"][:-3] for lesson in lessons):
        names.update(vars(importlib.import_module(file)))
    for lesson in lessons:
        own = {**names, **vars(importlib.import_module(lesson["file"][:-3]))}
        test = doctest.DocTestParser().get_doctest(lesson["example"] + "\n", own, f"stage {lesson['id']}", None, 0)
        result = doctest.DocTestRunner(verbose=False).run(test)
        assert result.attempted and not result.failed, f"stage {lesson['id']}: the example is wrong"
    return len(lessons)


def pages():
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    from stage_checks import CHECKS
    course = load("autograd-from-scratch")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    assert len(lessons) == len(CHECKS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(lessons)
    return len(lessons)


if __name__ == "__main__":
    number = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    print(f"{numbers(number)} calculations with numbers and {arrays(number // 3)} with arrays have the right slopes")
    print(f"{gpt_slopes(5)} weights of the GPT too")
    print(f"{examples()} examples are true")
    print(f"{pages()} stage pages match lessons.json")
