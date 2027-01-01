"""Check the parts of the course that a learner never edits.

The provided engine's gradients are compared with finite differences, and the stage
pages must match lessons.json. The critic (.claude/skills/stage-critic) does the rest.
"""

import json
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT.parent), str(ROOT)]


def gradients():
    import numpy as np
    import engine as e
    rng = np.random.default_rng(0)
    a, b = (e.Tensor(rng.normal(size=(2, 3, 4))) for _ in range(2))
    row, m = e.Tensor(rng.normal(size=4)), e.Tensor(rng.normal(size=(4, 5)))
    mask, ids = e.causal_mask(3, 4), np.array([[0, 2], [1, 1]])
    cases = {
        "+": lambda: a + row, "-": lambda: a - row, "*": lambda: a * row,
        "/": lambda: a / (b * b + 1), "scalar /": lambda: 2 / (a * a + 1),
        "**": lambda: (a * a + 1) ** 0.5, "@": lambda: a @ m, "swap": lambda: a @ b.swap(),
        "[]": lambda: m[ids], "[slice]": lambda: a[:, -1:], "reshape": lambda: a.reshape(6, 4) @ m,
        "transpose": lambda: a.transpose(2, 0, 1), "mean": lambda: a.mean(-1, keepdims=True) * a,
        "sum": lambda: a.sum(1), "softmax": lambda: e.softmax(a), "log_softmax": lambda: e.log_softmax(a),
        "silu": lambda: e.silu(a), "fill": lambda: e.fill(a, mask, 1.5), "concat": lambda: e.concat(a, b),
        "rope": lambda: e.rope(a, 3), "exp": lambda: e.exp(a * 0.3), "log_sigmoid": lambda: e.log_sigmoid(a * 3),
        "minimum": lambda: e.minimum(a, b), "clamp": lambda: e.clamp(a, -0.5, 0.5),
    }
    for name, make in cases.items():
        weight = rng.normal(size=make().shape)
        for t in (a, b, row, m):
            t.grad = None
        (make() * weight).sum().backward()
        for t in (a, b, row, m):
            if t.grad is None:
                continue
            flat, grad = t.data.reshape(-1), t.grad.reshape(-1)
            for i in range(flat.size):
                keep = flat[i]
                flat[i] = keep + 1e-6; up = (make().data * weight).sum()
                flat[i] = keep - 1e-6; down = (make().data * weight).sum()
                flat[i] = keep
                assert abs((up - down) / 2e-6 - grad[i]) < 1e-6, f"engine: wrong gradient for {name}"
    return len(cases)


def examples():
    """The examples of the data stages say what the official code really does.

    Earlier pages show sketches that need more set-up, so they are not run here.
    """
    import doctest
    import importlib
    sys.path.insert(0, str(ROOT / "solutions"))
    import web
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    import engine
    import model
    names = {"web": web, "np": __import__("numpy"), "Tensor": engine.Tensor, "Config": engine.Config,
             "self_attention": model.self_attention, "init_params": engine.init_params,
             "new_state": __import__("train").new_state}
    for file in dict.fromkeys(lesson["file"][:-3] for lesson in lessons):
        names.update({k: v for k, v in vars(importlib.import_module(file)).items() if k[0] != "_"})
    for lesson in lessons[48:]:
        own = {**names, **vars(importlib.import_module(lesson["file"][:-3]))}
        test = doctest.DocTestParser().get_doctest(lesson["example"] + "\n", own, f"stage {lesson['id']}", None, 0)
        result = doctest.DocTestRunner(verbose=False).run(test)
        assert result.attempted and not result.failed, f"stage {lesson['id']}: the example is wrong"
    return len(lessons) - 48


def pages():
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    from stage_checks import CHECKS
    course = load("llm-from-scratch")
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
    print(f"{gradients()} engine operations match finite differences")
    print(f"{pages()} stage pages match lessons.json")
    print(f"{examples()} examples of the data stages are true")
