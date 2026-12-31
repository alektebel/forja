"""Check the course itself, not a learner: python3 validate_course.py [torch]

Random models on random numbers of machines must give the same numbers as one machine, the
examples on the pages must be true, and the same functions must work in real processes.
With `torch`, the results are compared with PyTorch and its DistributedDataParallel.
"""

import json
import os
import pathlib
import random
import sys

import numpy as np

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "solutions"), str(ROOT), str(ROOT.parent)]
os.environ["PYTHONPATH"] = os.pathsep.join(sys.path[:2])

import copies
import grid
import line
import one
import shards
import wide
from cluster import Cluster, Each
from model import Adam, cross_entropy, examples, shapes, small
from talk import slices

near = lambda a, b: np.allclose(a, b, rtol=1e-8, atol=1e-10)


def ways(seed):
    """Every way to share the work, with a random model and cluster, against one machine."""
    rng = random.Random(seed)
    heads = rng.choice((2, 4))
    layers, params = small(blocks=rng.randint(1, 3), width=2 * heads * rng.randint(1, 2), heads=heads, seed=seed)
    x, y = examples(24, rng.randint(2, 12))
    town = lambda size: Cluster(size, latency=rng.choice((0.1, 1, 5)), speed=rng.choice((10, 100, 5000)), slow={rng.randrange(size): rng.uniform(1, 9)})
    loss, grads = Cluster(1).run(one.gradients, layers, params, x, y)[0]
    flat = one.flatten(grads)
    parts = rng.randint(1, 9)
    for way in (one.light, lambda *a: one.accumulate(*a, parts)):
        async def go(*args):
            return await way(*args)
        got = Cluster(1).run(go, layers, params, x, y)[0]
        assert near(got[0], loss) and near(one.flatten(got[1]), flat)

    size = rng.choice((1, 2, 3, 4, 6, 8))
    mine = lambda a: Each([a[rank::size] for rank in range(size)])
    boxes = copies.buckets([one.flatten([w]).size for w in params], rng.randint(1, 3000))

    async def early(me, x, y):
        return await copies.early(me, layers, params, x, y, copies.Reducer(me, boxes))
    for _, got in town(size).run(early, mine(x), mine(y)):
        assert near(one.flatten(got), flat), "copies"

    async def pieces(me, x, y):
        own = shards.cut(params, me.rank, me.size)
        scores, saved = await shards.ahead(me, layers, own, shapes(params), x)
        return (await shards.backward(me, layers, own, shapes(params), saved, cross_entropy(scores, y)[1]))[1]
    got = town(size).run(pieces, mine(x), mine(y))
    whole = [np.concatenate([got[rank][i] for rank in range(size)]) for i in range(len(layers))]
    assert near(np.concatenate(whole), flat), "shards"

    lines = rng.randint(1, min(4, len(layers)))
    own = lambda things: Each([things[s] for s in slices(len(layers), lines)])
    got = town(lines).run(line.gradients, own(layers), own(params), x, y, parts)
    assert near(got[-1][0], loss) and near(one.flatten([w for _, g in got for w in g]), flat), "line"

    columns, rows = rng.choice([n for n in (1, 2, 4) if heads % n == 0]), rng.choice((1, 2, 3))
    part = Each([[wide.cut(w, rank % columns, columns) for w in params] for rank in range(rows * columns)])
    turn = lambda a: Each([a[rank // columns::rows] for rank in range(rows * columns)])
    for rank, (value, got) in enumerate(town(rows * columns).run(grid.gradients, layers, part, turn(x), turn(y), columns)):
        assert near(value, loss), "grid: loss"
        assert near(one.flatten(got), one.flatten([wide.cut(w, rank % columns, columns) for w in grads])), "grid"


def surviving(seed):
    """train on any number of machines, and after deaths, gives the weights of one machine."""
    import tempfile
    from survive import keep_going, train
    rng = random.Random(seed)
    layers, params = small(seed=seed)
    x, y = examples(30, 6)
    steps, batch = rng.randint(3, 9), rng.randint(5, 12)
    alone = Cluster(1).run(train, layers, params, x, y, tempfile.mkdtemp(), steps, batch, 2)[0]
    size = rng.randint(2, min(8, batch))
    got = Cluster(size).run(train, layers, params, x, y, tempfile.mkdtemp(), steps, batch, 2)[0]
    assert near(got, alone), f"train with {size} machines and batches of {batch}"
    deaths = {size: {rng.randrange(size): rng.uniform(100, 350)}}
    made = []
    got = keep_going(lambda n: made.append(n) or Cluster(n, dies=deaths.get(n)), size, train, layers, params, x, y, tempfile.mkdtemp(), steps, batch, 2)[0]
    assert near(got, alone) and made == [size, size - 1], f"train with {size} machines, one of which dies"


def processes():
    """Four real processes, and one, must learn the same."""
    import real
    losses, flat = real.run(4, real.lesson, 60)[0]
    alone, other = Cluster(1).run(real.lesson, 60)[0]
    assert near(losses, alone) and near(flat, other) and losses[-1] < 0.5 * losses[0]
    return losses[-1]


def examples_are_true():
    """The examples on the pages say what the official code really does."""
    import doctest
    import importlib
    import tempfile
    from types import SimpleNamespace
    import cluster
    import model
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    names = {}
    for file in dict.fromkeys(lesson["file"][:-3] for lesson in lessons):
        module = importlib.import_module(file)
        names.update(vars(module), **{file: module})
    for module in (model, cluster):
        names.update({name: value for name, value in vars(module).items() if name[0] != "_"})
    names.update(np=np, Path=pathlib.Path, SimpleNamespace=SimpleNamespace, tempfile=tempfile)
    for lesson in lessons:
        own = {name: value for name, value in vars(importlib.import_module(lesson["file"][:-3])).items() if name[:2] != "__"}
        test = doctest.DocTestParser().get_doctest(lesson["example"] + "\n", {**names, **own}, f"stage {lesson['id']}", None, 0)
        result = doctest.DocTestRunner(verbose=False).run(test)
        assert result.attempted and not result.failed, f"stage {lesson['id']}: the example is wrong"
    return len(lessons)


def unfinished():
    """run.py must explain itself, however many functions are written."""
    import shutil
    import subprocess
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))

    def look(n):
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder)
            for name in ("cluster.py", "model.py", "run.py", "lessons.json"):
                shutil.copy(ROOT / name, folder)
            for name in dict.fromkeys(lesson["file"] for lesson in lessons):
                text = (ROOT / "solutions" / name).read_text(encoding="utf-8")
                for lesson in lessons[n:]:
                    if lesson["file"] == name:
                        text = _stub(text, lesson["target"])
                (folder / name).write_text(text, encoding="utf-8")
            out = subprocess.run([sys.executable, "run.py"], cwd=folder, capture_output=True, text=True)
            assert not out.stderr and "stopped" not in out.stdout, f"after {n} stages: {out.stdout[-300:]} {out.stderr[-500:]}"
            if "next" in out.stdout:
                assert int(out.stdout.split("stage ")[1].split(",")[0]) > n, f"after {n} stages run.py asks for an old one"
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(look, range(len(lessons) + 1)))
    return len(lessons)


def _stub(text, target):
    """The same file, but this function raises NotImplementedError."""
    import ast
    nodes = ast.parse(text).body
    for name in target.split("."):
        node = next(n for n in nodes if getattr(n, "name", None) == name)
        nodes = node.body
    lines = text.splitlines(keepends=True)
    first = node.body[1] if ast.get_docstring(node) else node.body[0]
    lines[first.lineno - 1:node.end_lineno] = [" " * first.col_offset + f'raise NotImplementedError("{target}")\n']
    return "".join(lines)


def pages():
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    from stage_checks import CHECKS
    course = load("distributed-training-from-scratch")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    assert len(lessons) == len(CHECKS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(lessons)
    return len(lessons)


def against_torch():
    """The model, the step with copies and the step with shards, against PyTorch."""
    import torch
    import torch.multiprocessing as many
    layers, params = small()
    x, y = examples()
    net = _net(params)
    value = torch.nn.functional.cross_entropy(net(torch.tensor(x)).flatten(0, 1), torch.tensor(y).flatten())
    value.backward()
    loss, grads = Cluster(1).run(one.gradients, layers, params, x, y)[0]
    theirs = np.concatenate([p.grad.numpy().ravel() for p in net.p])
    assert near(loss, value.item()) and near(one.flatten(grads), theirs)
    print(f"  autograd finds the same gradients: largest difference {abs(one.flatten(grads) - theirs).max():.0e}")
    size, spawn = 4, many.get_context("spawn")
    results = spawn.SimpleQueue()
    workers = many.spawn(_torch_worker, (size, results), size, join=False)
    theirs = results.get()
    workers.join()
    split = lambda a: Each([a[rank:16:size] for rank in range(size)])
    ends = Cluster(size).run(_five_steps, split(x), split(y))
    ours = np.concatenate([np.concatenate([end[i] for end in ends]) for i in range(len(layers))])
    assert near(ours, theirs)
    print(f"  5 steps in shards, and 5 steps of DistributedDataParallel with clip_grad_norm_ and Adam: "
          f"largest difference {abs(ours - theirs).max():.0e}")


async def _five_steps(me, x, y):
    layers, params = small()
    pieces = shards.cut(params, me.rank, me.size)
    adam = Adam(sum(map(len, pieces)))
    for _ in range(5):
        _, pieces = await shards.train_step(me, layers, pieces, shapes(params), adam, x, y, 0.01, 0.5)
    return pieces


def _net(params):
    import torch
    from torch.nn import functional as F
    torch.set_default_dtype(torch.float64)

    class Net(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.p = torch.nn.ParameterList([torch.nn.Parameter(torch.tensor(a)) for w in params for a in w.values()])
            self.names = [list(w) for w in params]

        def forward(self, ids):
            each = iter(self.p)
            w = [{name: next(each) for name in names} for names in self.names]
            norm = lambda gain, h: h / torch.sqrt((h * h).mean(-1, keepdim=True) + 1e-6) * gain
            h = w[0]["table"][ids]
            B, T, C = h.shape
            angle = torch.arange(T)[:, None] * 1.0

            def turn(a):
                left, right = a[..., :1], a[..., 1:]
                return torch.cat([left * torch.cos(angle) - right * torch.sin(angle), left * torch.sin(angle) + right * torch.cos(angle)], -1)
            for a, m in zip(w[1:-1:2], w[2:-1:2]):
                z = norm(a["gain"], h)
                q, k, v = ((z @ a[name]).view(B, T, 4, 2).transpose(1, 2) for name in ("query", "key", "value"))
                out = F.scaled_dot_product_attention(turn(q), turn(k), v, is_causal=True)
                h = h + out.transpose(1, 2).reshape(B, T, C) @ a["out"]
                h = h + F.silu(norm(m["gain"], h) @ m["up"]) @ m["down"]
            return norm(w[-1]["gain"], h) @ w[-1]["scores"]
    return Net()


def _torch_worker(rank, size, results):
    import torch
    import torch.distributed as dist
    os.environ.update(MASTER_ADDR="127.0.0.1", MASTER_PORT="29533")
    dist.init_process_group("gloo", rank=rank, world_size=size)
    x, y = examples()
    net = torch.nn.parallel.DistributedDataParallel(_net(small()[1]))
    adam = torch.optim.Adam(net.parameters(), lr=0.01, betas=(0.9, 0.99))
    for _ in range(5):
        adam.zero_grad()
        scores = net(torch.tensor(x[rank:16:size]))
        torch.nn.functional.cross_entropy(scores.flatten(0, 1), torch.tensor(y[rank:16:size]).flatten()).backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 0.5)
        adam.step()
    if rank == 0:
        results.put(np.concatenate([p.detach().numpy().ravel() for p in net.parameters()]))
    dist.barrier()
    dist.destroy_process_group()


if __name__ == "__main__":
    if sys.argv[1:2] == ["torch"]:
        against_torch()
    else:
        rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 40
        for seed in range(rounds):
            ways(seed)
            surviving(seed)
        print(f"{rounds} random models and clusters: every way gives the numbers of one machine, also after a death")
        print(f"4 real processes learn the same as one: loss {processes():.2f} after 60 steps")
        print(f"{examples_are_true()} examples are true")
        print(f"run.py explains itself after each of {unfinished()} stages")
        print(f"{pages()} stage pages match lessons.json")
