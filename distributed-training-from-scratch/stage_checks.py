"""One check per stage. Reading this file gives the answers away: try the stage first."""

import gc
import inspect
import tempfile
import weakref
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import model
from cluster import Cluster, Died, Each, Stuck
from model import LETTERS, Adam, cross_entropy, examples, shapes, small

SIZES = (1, 2, 3, 4, 5, 8)


# --- helpers, written without your code -------------------------------------------

def _short(x):
    if isinstance(x, np.ndarray) and x.size > 8:
        return f"an array {x.shape} that begins with {np.round(x.reshape(-1)[:4], 4).tolist()}"
    if isinstance(x, np.ndarray):
        return repr(np.round(x, 4)) if x.dtype.kind == "f" else repr(x)
    text = repr(x)
    return text if len(text) < 200 else text[:197] + "..."


def _explain(name, error):
    if isinstance(error, Stuck):
        return f"{name}: everybody waits, and nobody sends. {error}"
    machine = f" on machine {error.machine}" if hasattr(error, "machine") else ""
    if "coroutine" in str(error) or "_Wait" in str(error):
        return f"{name}: is an `await` missing{machine}? {error}"
    return f"{name} stopped{machine} with {type(error).__name__}: {error}"


def _ask(name, work, *args):
    try:
        return work(*args)
    except (NotImplementedError, AssertionError):
        raise
    except Exception as error:
        raise AssertionError(_explain(name, error)) from None


def _run(name, cluster, work, *args):
    """work(me, ...) on all machines. Returns what they returned."""
    if not inspect.iscoroutinefunction(work):
        raise AssertionError(f"{name} should be an `async def`")
    got = _ask(name, cluster.run, work, *args)
    for x in got:
        assert not inspect.iscoroutine(x), f"{name} returned a coroutine: an `await` is missing"
        assert type(x).__name__ != "_Wait", f"{name} returned what me.recv gives before the message is there: an `await` is missing"
    assert not cluster.unread, f"{name}: machine {cluster.unread[0][0]} sent something to machine {cluster.unread[0][1]}, and nobody read it"
    return got


def _near(name, got, want, why="", rtol=1e-9):
    why = f". {why}" if why else ""
    if isinstance(want, dict):
        assert isinstance(got, dict) and list(got) == list(want), f"{name} should be a dict with {list(want)}; got {list(got) if isinstance(got, dict) else _short(got)}{why}"
        for key in want:
            _near(f"{name}, {key}", got[key], want[key], why[2:], rtol)
        return
    if isinstance(want, (list, tuple)):
        assert isinstance(got, (list, tuple)) and len(got) == len(want), f"{name} should have {len(want)} parts; got {len(got) if isinstance(got, (list, tuple)) else _short(got)}{why}"
        for i, (a, b) in enumerate(zip(got, want)):
            _near(f"{name}, part {i}", a, b, why[2:], rtol)
        return
    assert got is not None and not isinstance(got, (list, tuple, dict)), f"{name} should be {_short(want)}; got {_short(got)}{why}"
    have, right = np.asarray(got), np.asarray(want)
    assert have.shape == right.shape, f"{name} should have the shape {right.shape}; got {have.shape}{why}"
    scale = float(np.abs(right).max()) if right.size and right.dtype.kind in "fiu" else 0.0
    if np.allclose(have, right, rtol=rtol, atol=max(1e-9, rtol * scale)):
        return
    if have.size > 4 and have.dtype.kind in "fiu" and right.dtype.kind in "fiu":
        at = np.unravel_index(np.argmax(np.abs(have - right)), have.shape)
        raise AssertionError(f"{name}: at {list(map(int, at))} it should be {right[at]:.6g}; got {have[at]:.6g}{why}")
    raise AssertionError(f"{name} should be {_short(want)}; got {_short(got)}{why}")


def _same(name, got, want, why=""):
    assert got == want, f"{name} should be {_short(want)}; got {_short(got)}{'. ' + why if why else ''}"


def _random(*shape, seed=1):
    return np.random.default_rng(seed + sum(shape)).normal(size=shape)


def _flat(params):
    return np.concatenate([np.ravel(a) for w in params for a in w.values()])


def _cuts(length, parts):
    return [slice(a[0], a[-1] + 1) if len(a) else slice(0, 0) for a in np.array_split(np.arange(length), parts)]


def _piece(flat, rank, size):
    return np.array_split(flat, size)[rank]


def _truth(layers, params, x, y):
    """Loss and gradients on one machine, and what each layer got."""
    inputs, saved = [], []
    for layer, w in zip(layers, params):
        inputs.append(x)
        x, keep = layer.forward(w, x)
        saved.append(keep)
    loss, g = cross_entropy(x, y)
    grads, backs = [], []
    for layer, w, keep in reversed(list(zip(layers, params, saved))):
        backs.insert(0, g)
        g, grad = layer.backward(w, keep, g)
        grads.insert(0, grad)
    return SimpleNamespace(loss=loss, grads=grads, scores=x, inputs=inputs, backs=backs, first=g)


def _town(rows=12, seed=0):
    layers, params = small(seed=seed)
    x, y = examples()
    return layers, params, x[:rows], y[:rows]


def _shared(x, size):
    return Each([x[rank::size] for rank in range(size)])


def _kept(params):
    return [{k: a.copy() for k, a in w.items()} for w in params]


def _untouched(name, params, before):
    assert np.array_equal(_flat(params), _flat(before)), f"{name} changed the arrays that it got. Make new ones"


def _cut(w, rank, size):
    out = {}
    for name, a in w.items():
        axis = 1 if name in ("query", "key", "value", "up", "scores") else 0 if name in ("out", "down", "table") else None
        out[name] = a if axis is None else np.array_split(a, size, axis)[rank]
    return out


# --- talk ------------------------------------------------------------------------------------

def s01():
    from talk import shift
    for size in (5, 2, 1):
        x = _random(size, 3)
        cluster = Cluster(size)
        got = _run("shift", cluster, shift, Each(x))
        for rank in range(size):
            _near(f"shift with {size} machines, on machine {rank}", got[rank], x[rank - 1])
    cluster = Cluster(5)
    _run("shift", cluster, shift, np.zeros(100))
    assert cluster.now < 3, f"all machines can send at the same time, and that takes 2; you needed {cluster.now:g}. Send first, and then wait"


def _tree_time(size, numbers):
    steps = 0
    while 2 ** steps < size:
        steps += 1
    return steps * (1 + numbers / 100)


def s02():
    from talk import broadcast
    for size in SIZES:
        x = _random(size, 100)
        cluster = Cluster(size)
        got = _run("broadcast", cluster, broadcast, Each(x))
        for rank in range(size):
            _near(f"broadcast with {size} machines, on machine {rank}", got[rank], x[0])
        _same(f"broadcast with {size} machines: the number of messages", sum(cluster.messages), size - 1, "Everybody needs x once")
        best = _tree_time(size, 100)
        assert cluster.now <= best + 0.01, f"broadcast with {size} machines should take {best:g}; it took {cluster.now:g}. Everybody who has x already should pass it on"
    got = _run("broadcast", Cluster(3), broadcast, Each([{"a": 1}, None, None]))
    _same("broadcast of a dict", got, [{"a": 1}] * 3)


def s03():
    from talk import reduce
    for size in SIZES:
        x = _random(size, 100)
        before = x.copy()
        cluster = Cluster(size)
        got = _run("reduce", cluster, reduce, Each(x))
        _near(f"reduce with {size} machines, on machine 0", got[0], x.sum(0))
        assert all(value is None for value in got[1:]), f"only machine 0 has the sum. The others should return None; got {_short(got[1:])}"
        _same(f"reduce with {size} machines: the number of messages", sum(cluster.messages), size - 1)
        best = _tree_time(size, 100)
        assert cluster.now <= best + 0.01, f"reduce with {size} machines should take {best:g}; it took {cluster.now:g}. Add in pairs, all pairs at the same time"
    assert np.array_equal(x, before)
    kept = {}

    async def look(me, x):
        old = x.copy()
        await reduce(me, x)
        return np.array_equal(old, x)
    assert all(Cluster(4).run(look, Each(_random(4, 5)))), "reduce changed the x that it got. x = x + y makes a new array, x += y does not"


def s04():
    from talk import slices
    for length, parts in ((10, 3), (12, 4), (3, 5), (0, 2), (7, 1), (100, 7)):
        got = _ask(f"slices({length}, {parts})", slices, length, parts)
        assert isinstance(got, list) and all(isinstance(s, slice) for s in got), f"slices should return a list of slice(start, stop); got {_short(got)}"
        numbers = list(range(length))
        _same(f"slices({length}, {parts}) used on range({length})", [numbers[s] for s in got], [a.tolist() for a in np.array_split(np.arange(length), parts)])
        assert all(s.start is not None and s.stop is not None and s.start >= 0 for s in got), "later stages use .start and .stop, so give both"


def _ring(name, work, size, x, want, share):
    cluster = Cluster(size)
    got = _run(name, cluster, work, Each(x))
    for rank in range(size):
        _near(f"{name} with {size} machines, on machine {rank}", got[rank], want(rank))
    numbers = max(cluster.sent)
    limit = share * 1.3 + 2 * size
    assert numbers <= limit, f"{name} with {size} machines: each should send about {share:.0f} numbers; one sent {numbers}. Send one piece in each step, not everything"
    return cluster


def s05():
    from talk import reduce_scatter
    for size in SIZES:
        for length in (240, 7):
            x = _random(size, length)
            whole = x.sum(0)
            cluster = _ring("reduce_scatter", reduce_scatter, size, x, lambda rank: _piece(whole, rank, size), length * (size - 1) / size)
        _same(f"reduce_scatter with {size} machines: messages of each", set(cluster.messages), {size - 1})

    async def look(me, x):
        old = x.copy()
        await reduce_scatter(me, x)
        return np.array_equal(old, x)
    assert all(Cluster(4).run(look, Each(_random(4, 9)))), "reduce_scatter changed the x that it got. a = a + b makes a new array, a += b does not"
    cluster = Cluster(8)
    cluster.run(reduce_scatter, np.ones(800))
    assert cluster.now < 15, f"7 steps with 100 numbers should take 14; it took {cluster.now:g}. All machines should send at the same time"


def s06():
    from talk import all_gather
    for size in SIZES:
        for length in (240, 7):
            whole = _random(length)
            pieces = [_piece(whole, rank, size) for rank in range(size)]
            _ring("all_gather", all_gather, size, pieces, lambda rank: whole, length * (size - 1) / size)
    cluster = Cluster(8)
    cluster.run(all_gather, np.ones(100))
    assert cluster.now < 15, f"7 steps with 100 numbers should take 14; it took {cluster.now:g}. All machines should send at the same time"


def s07():
    from talk import all_reduce
    for size in SIZES:
        for length in (240, 7):
            x = _random(size, length)
            _ring("all_reduce", all_reduce, size, x, lambda rank: x.sum(0), 2 * length * (size - 1) / size)


def s08():
    from talk import SHORT, total
    for size in SIZES:
        for shape in ((), (3,), (4, 6), (10, 20, 3)):
            x = [_random(*shape, seed=s) if shape else np.array(float(s)) for s in range(size)]
            got = _run("total", Cluster(size), total, Each(x))
            for rank in range(size):
                _near(f"total of arrays {shape}, on machine {rank} of {size}", got[rank], np.sum(x, 0))
    for numbers, tree in ((SHORT - 1, True), (SHORT, False), (5000, False), ((2, SHORT), False)):
        cluster = Cluster(8)
        _run("total", cluster, total, np.ones(numbers))
        used = max(cluster.messages) <= 6
        assert used == tree, f"total with {numbers} numbers should use {'reduce and broadcast' if tree else 'all_reduce'}, because SHORT is {SHORT}"


# --- one ------------------------------------------------------------------------------------

def _record(layers):
    """Layers that note what they were asked, in order."""
    log = []

    class Spy:
        def __init__(self, i, layer):
            self.i, self.layer = i, layer
            if hasattr(layer, "part"):
                self.part = lambda *a: (log.append(("forward", i)), layer.part(*a))[1]
                self.part_back = lambda *a: (log.append(("backward", i)), layer.part_back(*a))[1]

        def forward(self, *args):
            log.append(("forward", self.i))
            return self.layer.forward(*args)

        def backward(self, *args):
            log.append(("backward", self.i))
            return self.layer.backward(*args)
    return [Spy(i, layer) for i, layer in enumerate(layers)], log


def _paid(name, cluster, want):
    done = sum(cluster.worked)
    assert abs(done - want) < 0.02 * want, f"{name}: the machine should work for {want:.0f}; it was {done:.0f}. Call the layers with `await me.do(...)`, and each one once"


def _layer_work(layers, params, x, y, forwards=1, back=True):
    """What the layers cost on one machine: `forwards` times forward, and once back."""
    truth = _truth(layers, params, x, y)
    saved = _saved(layers, params, truth)
    before = model.WORK[0]
    for _ in range(forwards):
        for layer, w, h in zip(layers, params, truth.inputs):
            layer.forward(w, h)
    for layer, w, keep, g in zip(layers, params, saved, truth.backs) if back else ():
        layer.backward(w, keep, g)
    return (model.WORK[0] - before) / 1000


def s09():
    from one import forward
    layers, params, x, y = _town()
    truth = _truth(layers, params, x, y)
    cluster = Cluster(1)
    out = _run("forward", cluster, forward, layers, params, x)[0]
    assert isinstance(out, tuple) and len(out) == 2, "forward should return (the last output, the list of what was saved)"
    _near("forward: the last output", out[0], truth.scores)
    _same("forward: how many things were saved", len(out[1]), len(layers))
    _near("forward: what the first layer saved", out[1][0], x, "Keep them in the order of the layers")
    _near("forward: what the last layer saved", out[1][-1][1], layers[-1].forward(params[-1], truth.inputs[-1])[1][1])
    work = model.WORK[0]
    _truth(layers, params, x, y)
    before = model.WORK[0]
    for layer, w, h in zip(layers, params, truth.inputs):
        layer.forward(w, h)
    _paid("forward", cluster, (model.WORK[0] - before) / 1000)
    y2, saved = _run("forward", cluster, forward, layers[1:3], params[1:3], truth.inputs[1])[0]
    _near("forward through layers 1 and 2 only", y2, truth.inputs[3])


def _saved(layers, params, truth):
    return [layer.forward(w, h)[1] for layer, w, h in zip(layers, params, truth.inputs)]


def s10():
    from one import backward
    layers, params, x, y = _town()
    truth = _truth(layers, params, x, y)
    saved = _saved(layers, params, truth)
    cluster = Cluster(1)
    before = model.WORK[0]
    for layer, w, keep, g in zip(layers, params, saved, truth.backs):
        layer.backward(w, keep, g)
    work = (model.WORK[0] - before) / 1000
    out = _run("backward", cluster, backward, layers, params, saved, truth.backs[-1])[0]
    assert isinstance(out, tuple) and len(out) == 2, "backward should return (the gradient of the input, the list of gradients)"
    _near("backward: the gradients", out[1], truth.grads, "In the order of the layers, the first layer first")
    _paid("backward", cluster, work)
    g, grads = _run("backward", cluster, backward, layers[1:3], params[1:3], saved[1:3], truth.backs[2])[0]
    _near("backward through layers 1 and 2: the gradient of the input", g, truth.backs[0])
    _near("backward through layers 1 and 2: the gradients", grads, truth.grads[1:3])


def _alone(name, work, *more, rows=12):
    layers, params, x, y = _town(rows)
    truth = _truth(layers, params, x, y)
    before = _kept(params)
    spies, log = _record(layers)
    cluster = Cluster(1)
    out = _run(name, cluster, work, spies, params, x, y, *more)[0]
    assert isinstance(out, tuple) and len(out) == 2, f"{name} should return (loss, gradients)"
    _near(f"{name}: the loss", out[0], truth.loss)
    _near(f"{name}: the gradients", out[1], truth.grads)
    _untouched(name, params, before)
    return log, cluster


def s11():
    from one import gradients
    log, _ = _alone("gradients", gradients)
    _same("gradients: how many times layers worked", len(log), 12)


def s12():
    from one import flatten
    params = small()[1]
    _near("flatten of one array", _ask("flatten", flatten, [{"a": np.array([[1.0, 2], [3, 4]])}]), np.array([1.0, 2, 3, 4]))
    got = _ask("flatten", flatten, [{"b": np.ones(2), "a": np.zeros(1)}, {"c": np.full((1, 2), 5.0)}])
    _near("flatten of two layers", got, np.array([1.0, 1, 0, 5, 5]), "In the order in which the arrays stand in the dicts")
    _near("flatten of a GPT", _ask("flatten", flatten, params), _flat(params))


def s13():
    from one import unflatten
    params = small()[1]
    got = _ask("unflatten", unflatten, np.array([1.0, 1, 0, 5, 6]), [{"b": (2,), "a": (1,)}, {"c": (1, 2)}])
    _near("unflatten of five numbers", got, [{"b": np.ones(2), "a": np.zeros(1)}, {"c": np.array([[5.0, 6]])}])
    _near("unflatten of a GPT", _ask("unflatten", unflatten, _flat(params), shapes(params)), params)


def s14():
    from one import add
    a, b = [{"w": np.array([1.0, 2]), "v": np.ones((2, 2))}, {"w": np.zeros(1)}], [{"w": np.array([10.0, 20]), "v": np.ones((2, 2))}, {"w": np.ones(1)}]
    before = _kept(a), _kept(b)
    got = _ask("add", add, a, b, 0.5)
    _near("add(a, b, 0.5)", got, [{"w": np.array([6.0, 12]), "v": np.full((2, 2), 1.5)}, {"w": np.array([0.5])}])
    _untouched("add", a, before[0])
    _untouched("add", b, before[1])
    _near("add, if the first is only 0.0", _ask("add", add, [{"w": 0.0}], [{"w": np.array([4.0])}], 0.25), [{"w": np.array([1.0])}])


def s15():
    from one import accumulate
    for parts in (1, 3, 5):
        log, _ = _alone(f"accumulate with {parts} parts", accumulate, parts)
        _same(f"accumulate with {parts} parts: how many times layers worked", len(log), 12 * parts)
    most = []
    layers, params, x, y = _town(12)
    first = layers[0].forward
    layers[0].forward = lambda w, x: (most.append(len(x)), first(w, x))[1]
    _run("accumulate", Cluster(1), accumulate, layers, params, x, y, 5)
    _same("accumulate with 5 parts of 12 rows: rows at once", most, [3, 3, 2, 2, 2])


def s16():
    from one import light
    log, cluster = _alone("light", light)
    _paid("light", cluster, _layer_work(*_town(12), forwards=2))
    _same("light: how many times layers worked forward", sum(1 for what, _ in log if what == "forward"), 12, "Each layer works forward once, and again just before it goes back")
    alive, most = [], [0]

    class Big:
        """What a layer saves. Counts how many are alive."""

        def __init__(self, keep):
            self.keep = keep
            alive.append(weakref.ref(self))
            most[0] = max(most[0], sum(1 for ref in alive if ref() is not None))
    layers, params, x, y = _town()

    def wrap(layer):
        def forward(w, h):
            out, keep = layer.forward(w, h)
            return out, Big(keep)
        return SimpleNamespace(forward=forward, backward=lambda w, big, g: layer.backward(w, big.keep, g))
    _run("light", Cluster(1), light, [wrap(layer) for layer in layers], params, x, y)
    assert most[0] <= 2, f"light kept what {most[0]} layers saved at the same time. Keep only the inputs, and forget the rest"


# --- data -----------------------------------------------------------------------------------

def s17():
    from data import order
    from random import Random
    for count, epoch in ((10, 0), (10, 1), (64, 7)):
        got = _ask("order", order, count, epoch)
        _same(f"order({count}, {epoch}), sorted", sorted(got), list(range(count)))
        want = list(range(count))
        Random(epoch).shuffle(want)
        _same(f"order({count}, {epoch})", list(got), want, "Use Random(epoch).shuffle")
    assert order(64, 1) != order(64, 2)


def s18():
    from data import my_rows
    for count, batch, size in ((24, 6, 3), (25, 6, 2), (24, 8, 8), (30, 10, 4), (12, 12, 5)):
        steps = count // batch
        for epoch in (0, 1, 3):
            seen = []
            for at in range(steps):
                step = epoch * steps + at
                parts = [list(_ask("my_rows", my_rows, step, count, batch, rank, size)) for rank in range(size)]
                together = sum(parts, [])
                _same(f"my_rows at step {step}, all {size} machines together: how many rows", len(together), batch)
                assert max(map(len, parts)) - min(map(len, parts)) <= 1, f"the machines should get equally many rows, or one more; got {[len(p) for p in parts]}"
                seen += together
            _same(f"my_rows in epoch {epoch}: how many different rows of {count}", len(set(seen)), steps * batch, "No row comes twice in one epoch")
        one = [sorted(sum((list(my_rows(step, count, batch, rank, size)) for rank in range(size)), [])) for step in range(2 * steps)]
        alone = [sorted(my_rows(step, count, batch, 0, 1)) for step in range(2 * steps)]
        _same(f"the rows of steps 0 to {2 * steps - 1} with {size} machines", one, alone, "They should be the same rows as with one machine. So you can go on with more or fewer machines")
    from random import Random
    want = list(range(24))
    Random(1).shuffle(want)
    _same("the rows of step 5 with one machine, if an epoch has 4 steps", list(my_rows(5, 24, 6, 0, 1)), want[6:12], "Step 5 is the second one of epoch 1")


# --- copies ----------------------------------------------------------------------------------

def _split_truth(size, rows=12):
    layers, params, x, y = _town(rows)
    parts = [_truth(layers, params, x[r::size], y[r::size]) for r in range(size)]
    return layers, params, x, y, parts


def s19():
    from copies import average
    layers, params, x, y, parts = _split_truth(4)
    want = _truth(layers, params, x, y).grads
    cluster = Cluster(4)
    got = _run("average", cluster, average, Each([p.grads for p in parts]))
    for rank in range(4):
        _near(f"average, on machine {rank}", got[rank], want, "The mean over 4 machines with 3 rows is the mean over 12 rows")
    assert max(cluster.messages) <= 6, f"one machine sent {max(cluster.messages)} messages. Send everything as one long vector: each message costs time"
    got = _run("average", Cluster(3), average, Each([[{"a": np.array([float(r)])}] for r in range(3)]))
    _near("average of 0, 1 and 2", got, [[{"a": np.array([1.0])}]] * 3)


def _adam_truth(params, steps, lr):
    adam = Adam(_flat(params).size)
    flat = _flat(params)
    for grad in steps:
        flat = adam.step(flat, grad, lr)
    return flat


def s20():
    from copies import train_step
    layers, params, x, y = _town(24)
    adam, flat, want = Adam(_flat(params).size), _flat(params), []
    current = params
    for step in range(3):
        truth = _truth(layers, current, x, y)
        flat = adam.step(flat, _flat(truth.grads), 0.02)
        want.append(truth.loss)
        current, at = [], 0
        for w in params:
            current.append({})
            for name, a in w.items():
                current[-1][name] = flat[at:at + a.size].reshape(a.shape)
                at += a.size

    async def train(me, layers, params, x, y):
        adam, losses = Adam(_flat(params).size), []
        for _ in range(3):
            loss, params = await train_step(me, layers, params, adam, x, y, 0.02)
            losses.append(loss)
        return losses, params
    for size in (1, 4):
        got = _run("train_step", Cluster(size), train, layers, params, _shared(x, size), _shared(y, size))
        for rank, (losses, weights) in enumerate(got):
            _near(f"train_step with {size} machines, on machine {rank}: the losses of three steps", losses, want, "The loss is the mean over all machines")
            _near(f"train_step with {size} machines, on machine {rank}: the weights after three steps", weights, current)


def s21():
    from copies import weigh
    rows = (1, 4, 2, 5)
    layers, params, x, y = _town(12)
    ends = np.cumsum((0,) + rows)
    parts = [_truth(layers, params, x[a:b], y[a:b]).grads for a, b in zip(ends, ends[1:])]
    before = _kept(parts[1])
    got = _run("weigh", Cluster(4), weigh, Each(parts), Each([r * 12 for r in rows]))
    want = _truth(layers, params, x, y).grads
    for rank in range(4):
        _near(f"weigh, on machine {rank}", got[rank], want, "Whoever has more tokens counts more")
    got = _run("weigh", Cluster(2), weigh, Each([[{"a": np.array([10.0])}], [{"a": np.array([0.0])}]]), Each([1, 9]))
    _near("weigh of 10 with 1 token and 0 with 9 tokens", got, [[{"a": np.array([1.0])}]] * 2)
    got = _run("weigh", Cluster(2), weigh, Each([[{"a": np.array([10.0])}], [{"a": np.array([0.0])}]]), Each([3, 0]))
    _near("weigh, if one machine has no tokens", got, [[{"a": np.array([10.0])}]] * 2)


def s22():
    from copies import buckets
    for sizes, limit, want in (([5, 5, 5, 5], 10, [[3, 2], [1, 0]]), ([1, 2, 3], 100, [[2, 1, 0]]), ([4, 4, 9, 1], 5, [[3], [2], [1], [0]]),
                               ([3, 3, 3], 8, [[2, 1], [0]]), ([50, 1, 1], 10, [[2, 1], [0]]), ([], 5, []), ([7], 7, [[0]]), ([2, 6, 4], 6, [[2], [1], [0]])):
        _same(f"buckets({sizes}, {limit})", _ask("buckets", buckets, sizes, limit), want)


def _reducer(buckets):
    from copies import Reducer
    started = []

    class Fake:
        size, rank = 1, 0

        def start(self, function, *args):
            started.append((function, args))
            return SimpleNamespace()
    return Reducer(Fake(), buckets), started


def s23():
    from copies import average
    reducer, started = _reducer([[3, 2], [1], [0]])
    g = {i: {"a": np.array([float(i)])} for i in range(4)}
    _ask("launch", reducer.launch)
    _same("launch, if nothing is ready: started jobs", len(started), 0)
    reducer.grads[3] = g[3]
    _ask("launch", reducer.launch)
    _same("launch, if half of the first bucket is ready: started jobs", len(started), 0)
    reducer.grads[1] = g[1]
    _ask("launch", reducer.launch)
    _same("launch, if bucket 1 is full, but bucket 0 is not: started jobs", len(started), 0, "Another machine may see them in another order. So nobody jumps the queue")
    reducer.grads[2] = g[2]
    _ask("launch", reducer.launch)
    _same("launch, if buckets 0 and 1 are full: started jobs", len(started), 2)
    _same("len(self.jobs)", len(reducer.jobs), 2)
    assert started[0][0] is average, "start should get the function average, and then its arguments. Do not call it yourself"
    _near("the gradients in the first bucket", list(started[0][1][0]), [g[3], g[2]], "In the order of the bucket")
    _near("the gradients in the second bucket", list(started[1][1][0]), [g[1]])
    _ask("launch", reducer.launch)
    _same("launch again: started jobs", len(started), 2, "Each bucket leaves once")


def s24():
    reducer, started = _reducer([[2, 1], [0]])
    g = {"a": np.ones(1)}
    _ask("ready", reducer.ready, 2, g)
    assert reducer.grads.get(2) is g, "ready should keep the gradients in self.grads[i]"
    _same("started jobs, if one of two layers is ready", len(started), 0)
    _ask("ready", reducer.ready, 1, g)
    _same("started jobs, if both are ready", len(started), 1)


def s25():
    from copies import Reducer

    async def work(me, order):
        reducer = Reducer(me, [[3, 2], [1], [0]])
        for i in order:
            reducer.ready(i, {"a": np.full(2, i * 10.0 + me.rank)})
            await me.do(lambda: None)
        return await reducer.finish()
    for order in ([3, 2, 1, 0], [0, 3, 1, 2]):
        got = _run("finish", Cluster(3), work, Each([order, [3, 2, 1, 0], order]))
        for rank in range(3):
            _near(f"finish, on machine {rank}, if the layers were ready in the order {order}", got[rank], [{"a": np.full(2, i * 10.0 + 1)} for i in range(4)], "From layer 0 on, each with the mean of 3 machines")


def s26():
    from copies import Reducer, average, early
    layers, params, x, y, parts = _split_truth(4, 24)
    want = _truth(layers, params, x, y).grads

    async def work(me, layers, params, x, y):
        return await early(me, layers, params, x, y, Reducer(me, [[5], [4], [3], [2], [1], [0]]))
    cluster = Cluster(4, speed=10)
    got = _run("early", cluster, work, layers, params, _shared(x, 4), _shared(y, 4))
    for rank, (loss, grads) in enumerate(got):
        _near(f"early, on machine {rank}: my loss", loss, parts[rank].loss)
        _near(f"early, on machine {rank}: the gradients", grads, want)
    took = cluster.now
    _paid("early", cluster, sum(_layer_work(layers, params, x[r::4], y[r::4]) for r in range(4)))

    async def late(me, layers, params, x, y):
        inner = _truth(layers, params, x, y)
        await me.do(lambda: model.WORK.__setitem__(0, model.WORK[0] + work_done))
        return await average(me, inner.grads)
    before = model.WORK[0]
    _truth(layers, params, x[::4], y[::4])
    work_done = model.WORK[0] - before
    cluster.run(late, layers, params, _shared(x, 4), _shared(y, 4))
    assert took < cluster.now - 50, f"early took {took:.0f}, and first computing and then sending takes {cluster.now:.0f}. Tell the reducer as soon as each layer is ready"


# --- shards ----------------------------------------------------------------------------------

def s27():
    from shards import share_update
    flat, grads = _random(50), [_random(50, seed=s) for s in range(3)]
    want = _adam_truth([{"a": flat}], grads, 0.1)
    for size in (1, 3, 4):
        async def work(me, flat):
            adam = Adam(len(_piece(flat, me.rank, me.size)))
            for grad in grads:
                flat = await share_update(me, flat, grad, adam, 0.1)
            return flat, adam.t
        cluster = Cluster(size)
        for rank, (got, t) in enumerate(_run("share_update", cluster, work, flat)):
            _near(f"share_update three times with {size} machines, on machine {rank}", got, want)
            _same("steps of my Adam", t, 3)


def s28():
    from shards import share_gradient
    for size in (1, 3, 5):
        x = _random(size, 31)
        cluster = Cluster(size)
        got = _run("share_gradient", cluster, share_gradient, Each(x))
        for rank in range(size):
            _near(f"share_gradient with {size} machines, on machine {rank}", got[rank], _piece(x.mean(0), rank, size))
        assert max(cluster.sent) <= 31, "you only need your own piece, so nobody has to send everything"


def s29():
    from shards import clip
    whole = _random(40) * 3
    length = float(np.sqrt((whole ** 2).sum()))
    for size in (1, 4):
        pieces = [_piece(whole, r, size) for r in range(size)]
        for limit in (1.0, length * 0.9, length * 2):
            got = np.concatenate(_run("clip", Cluster(size), clip, Each(pieces), limit))
            want = whole * min(1, limit / length)
            assert got.shape == want.shape and np.allclose(got, want, rtol=1e-4), f"clip with limit {limit:.3g}: the whole gradient has the length {length:.3g}, and should have {min(limit, length):.3g}; got {np.sqrt((got ** 2).sum()):.3g}. The length of a piece is not the length of the whole"
    got = _run("clip", Cluster(2), clip, np.zeros(3), 1.0)
    _near("clip of zeros", got, [np.zeros(3)] * 2)


def s30():
    from shards import cut
    params = small()[1]
    for size in (1, 3, 7):
        for rank in range(size):
            got = _ask("cut", cut, params, rank, size)
            _near(f"cut for machine {rank} of {size}", got, [_piece(_flat([w]), rank, size) for w in params], "A piece of each layer, not a piece of the whole model")
            assert all(piece.base is None for piece in got), "cut should copy each piece: a slice keeps the whole flat layer alive"


def s31():
    from shards import open_layer
    params = small()[1]
    for size in (1, 4):
        for i in (1, 2, 5):
            pieces = [_piece(_flat([params[i]]), r, size) for r in range(size)]
            got = _run("open_layer", Cluster(size), open_layer, Each(pieces), shapes(params)[i])
            for rank in range(size):
                _near(f"open_layer for layer {i} on machine {rank} of {size}", got[rank], params[i])


def s32():
    from shards import close_layer
    layers, params, x, y, parts = _split_truth(4)
    want = _truth(layers, params, x, y).grads
    for i in (0, 2):
        cluster = Cluster(4)
        got = _run("close_layer", cluster, close_layer, Each([p.grads[i] for p in parts]))
        for rank in range(4):
            _near(f"close_layer for layer {i}, on machine {rank}", got[rank], _piece(_flat([want[i]]), rank, 4))


def _pieces(params, size):
    return Each([[_piece(_flat([w]), rank, size).copy() for w in params] for rank in range(size)])


def _watch(layers):
    """How many opened layers are alive at the same time?"""
    seen, most = [], [0]

    def wrap(layer):
        def look(w):
            gc.collect()
            if not any(ref() is next(iter(w.values())).base for ref in seen):
                base = next(iter(w.values())).base
                if base is not None:
                    seen.append(weakref.ref(base))
            most[0] = max(most[0], sum(1 for ref in seen if ref() is not None))

        def forward(w, x):
            look(w)
            return layer.forward(w, x)

        def backward(w, keep, g):
            look(w)
            return layer.backward(w, keep, g)
        return SimpleNamespace(forward=forward, backward=backward)
    return [wrap(layer) for layer in layers], most


def _forward_with_pieces(name, work, most_open):
    layers, params, x, y, parts = _split_truth(3)
    cluster = Cluster(3)
    got = _run(name, cluster, work, layers, _pieces(params, 3), shapes(params), _shared(x, 3))
    for rank, (scores, saved) in enumerate(got):
        _near(f"{name}, on machine {rank}: the scores", scores, parts[rank].scores)
        _same(f"{name}: how many things were saved", len(saved), len(layers))
    time = cluster.now
    alone = Cluster(1)
    _run(name, alone, work, layers, _pieces(params, 1), shapes(params), x)
    _paid(name, alone, _layer_work(layers, params, x, y, back=False))
    layers, most = _watch(layers)
    _run(name, Cluster(1), work, layers, _pieces(params, 1), shapes(params), x)
    assert most[0] <= most_open, f"{name} had {most[0]} layers open at the same time; at most {most_open} should be. Open a layer just before it works, and do not keep it"
    return time


def s33():
    from shards import forward
    _forward_with_pieces("forward", forward, 2)


def s34():
    from shards import backward
    layers, params, x, y, parts = _split_truth(3)
    want = _truth(layers, params, x, y).grads
    saved = Each([_saved(layers, params, p) for p in parts])
    got = _run("backward", Cluster(3), backward, layers, _pieces(params, 3), shapes(params), saved, Each([p.backs[-1] for p in parts]))
    for rank, out in enumerate(got):
        assert isinstance(out, tuple) and len(out) == 2, "backward should return (g, the list of my pieces)"
        _near(f"backward, on machine {rank}: my pieces of the gradients", out[1], [_piece(_flat([w]), rank, 3) for w in want], "From the first layer on")
    g, _ = _run("backward", Cluster(1), backward, layers[2:4], [_flat([w]) for w in params[2:4]], shapes(params)[2:4], _saved(layers, params, parts[0])[2:4], parts[0].backs[3])[0]
    _near("backward through layers 2 and 3: the gradient of the input", g, parts[0].backs[1])
    watched, most = _watch(layers)
    truth = _truth(layers, params, x, y)
    _run("backward", Cluster(1), backward, watched, _pieces(params, 1), shapes(params), _saved(layers, params, truth), truth.backs[-1])
    assert most[0] <= 2, f"backward had {most[0]} layers open at the same time. Open a layer just before it works"


def s35():
    from shards import ahead, forward
    took = _forward_with_pieces("ahead", ahead, 3)
    layers, params, x, y, parts = _split_truth(3)
    cluster = Cluster(3)
    cluster.run(forward, layers, _pieces(params, 3), shapes(params), _shared(x, 3))
    assert took < cluster.now - 8, f"ahead took {took:.1f}, and forward takes {cluster.now:.1f}. The next layer should travel while this one works: use me.start before me.do"


def s36():
    from shards import train_step
    layers, params, x, y = _town(12)
    size, limit = 3, 0.7
    adam, flat, current = Adam(_flat(params).size), _flat(params), params
    first = None
    for step in range(3):
        grad = _flat(_truth(layers, current, x, y).grads)
        first = first or [_truth(layers, params, x[r::size], y[r::size]).loss for r in range(size)]
        flat = adam.step(flat, grad * min(1, limit / np.sqrt((grad ** 2).sum())), 0.02)
        current, at = [], 0
        for w in params:
            current.append({})
            for name, a in w.items():
                current[-1][name] = flat[at:at + a.size].reshape(a.shape)
                at += a.size

    async def work(me, layers, pieces, x, y):
        adam, losses = Adam(sum(map(len, pieces))), []
        for _ in range(3):
            loss, pieces = await train_step(me, layers, pieces, shapes(params), adam, x, y, 0.02, limit)
            losses.append(loss)
        return losses, pieces
    got = _run("train_step", Cluster(size), work, layers, _pieces(params, size), _shared(x, size), _shared(y, size))
    for rank, (losses, pieces) in enumerate(got):
        _near(f"train_step, on machine {rank}: my first loss", losses[0], first[rank])
        _near(f"train_step three times, on machine {rank}: my pieces", list(pieces), [_piece(_flat([w]), rank, size) for w in current], "Clip the whole gradient once, after all layers", rtol=1e-6)


# --- wide ------------------------------------------------------------------------------------

def s37():
    from wide import cut
    params = small()[1]
    for size in (1, 2, 4):
        for rank in range(size):
            for i in (0, 1, 2, 5):
                _near(f"cut of layer {i} for machine {rank} of {size}", _ask("cut", cut, params[i], rank, size), _cut(params[i], rank, size))


def s38():
    from wide import forward
    layers, params, x, y = _town()
    truth = _truth(layers, params, x, y)
    for size in (1, 2, 4):
        for i in (1, 2):
            cluster = Cluster(size)
            got = _run("forward", cluster, forward, layers[i], Each([_cut(params[i], r, size) for r in range(size)]), truth.inputs[i])
            for rank in range(size):
                _near(f"forward through layer {i} on machine {rank} of {size}", got[rank][0], truth.inputs[i + 1], "x + the sum of all parts. x itself counts once")
                _near("forward: what was saved", got[rank][1][0][0], truth.inputs[i])
            assert cluster.worked[0] > 0, "call layer.part with `await me.do(...)`"


def s39():
    from wide import share_gain
    grads = [{"gain": np.array([1.0, r]), "up": np.array([[float(r)]])} for r in range(3)]

    async def work(me, grads):
        old = grads["gain"].copy()
        out = await share_gain(me, grads)
        return out, np.array_equal(old, grads["gain"])
    for rank, (got, clean) in enumerate(_run("share_gain", Cluster(3), work, Each(grads))):
        _near(f"share_gain, on machine {rank}", got, {"gain": np.array([3.0, 3.0]), "up": np.array([[float(rank)]])}, "Only gain is shared. The other arrays belong to one machine")
        assert clean, "share_gain changed the dict that it got. Return a new one"


def s40():
    from wide import backward
    layers, params, x, y = _town()
    truth = _truth(layers, params, x, y)
    for size in (1, 2, 4):
        for i in (1, 4):
            parts = [_cut(params[i], r, size) for r in range(size)]
            saved = Each([layers[i].part(w, truth.inputs[i])[1] for w in parts])
            got = _run("backward", Cluster(size), backward, layers[i], Each(parts), saved, truth.backs[i])
            for rank in range(size):
                _near(f"backward through layer {i} on machine {rank} of {size}: the gradient of x", got[rank][0], truth.backs[i - 1], "The same form as forward: g itself counts once")
                _near(f"backward through layer {i} on machine {rank} of {size}: my gradients", got[rank][1], _cut(truth.grads[i], rank, size))


def s41():
    from wide import look_up
    layers, params, x, y = _town()
    table = params[0]["table"]
    for size in (1, 3, 4):
        got = _run("look_up", Cluster(size), look_up, Each([_piece(table, r, size) for r in range(size)]), x)
        for rank in range(size):
            _near(f"look_up on machine {rank} of {size}", got[rank], table[x])
    got = _run("look_up", Cluster(3), look_up, Each([_piece(table, r, 3) for r in range(3)]), np.arange(len(LETTERS)))
    _near("look_up of all letters", got[0], table)


def s42():
    from wide import look_up_back
    layers, params, x, y = _town()
    table = params[0]["table"]
    g = _random(*x.shape, 8)
    want = np.zeros_like(table)
    np.add.at(want, x, g)
    for size in (1, 3, 4):
        for rank in range(size):
            piece = _piece(table, rank, size)
            before = piece.copy()
            got = _ask("look_up_back", look_up_back, SimpleNamespace(rank=rank, size=size), piece, x, g)
            _near(f"look_up_back on machine {rank} of {size}", got, _piece(want, rank, size), "A letter that comes twice gets both gradients: np.add.at does that")
            assert np.array_equal(before, piece), "look_up_back changed the table. Return a new array with the gradient"


def s43():
    from wide import log_sum
    scores = _random(2, 5, 13) * 4
    for add in (0.0, 900.0, -900.0):
        whole = scores + add
        top = whole.max(-1)
        want = top + np.log(np.exp(whole - top[..., None]).sum(-1))
        for size in (1, 3, 4):
            cluster = Cluster(size)
            with np.errstate(all="ignore"):
                got = _run("log_sum", cluster, log_sum, Each(np.array_split(whole, size, -1)))
            for rank in range(size):
                _near(f"log_sum of scores near {add:.0f}, on machine {rank} of {size}", got[rank], want, "exp(900) is too large for a computer, and exp(-900) is 0. Take the best score out first")
            assert max(cluster.sent) <= 60, f"a machine sent {max(cluster.sent)} numbers. One number for each token is enough"


def s44():
    from wide import loss
    layers, params, x, y = _town()
    scores = _truth(layers, params, x, y).scores * 3
    want, g = cross_entropy(scores, y)
    for size in (1, 3, 4):
        cluster = Cluster(size)
        got = _run("loss", cluster, loss, Each(np.array_split(scores, size, -1)), y)
        for rank in range(size):
            _near(f"loss on machine {rank} of {size}", got[rank][0], want)
            _near(f"loss on machine {rank} of {size}: the gradient of my scores", got[rank][1], np.array_split(g, size, -1)[rank])


def s45():
    from wide import forward_all
    layers, params, x, y = _town()
    truth = _truth(layers, params, x, y)
    for size in (1, 2, 4):
        got = _run("forward_all", Cluster(size), forward_all, layers, Each([[_cut(w, r, size) for w in params] for r in range(size)]), x)
        for rank, (scores, saved) in enumerate(got):
            _near(f"forward_all on machine {rank} of {size}: my columns of the scores", scores, np.array_split(truth.scores, size, -1)[rank])
            _same("forward_all: how many things were saved", len(saved), len(layers), "One for each layer")
            _near("forward_all: what was saved for the table", saved[0], x, "look_up_back will need the ids")
            _near("forward_all: what layer 1 saved", saved[1][0][0], truth.inputs[1])


def s46():
    from wide import backward_all
    layers, params, x, y = _town()
    truth = _truth(layers, params, x, y)
    for size in (1, 2, 4):
        parts = [[_cut(w, r, size) for w in params] for r in range(size)]
        saved = [[x] + [layers[i].part(p[i], truth.inputs[i])[1] for i in range(1, 5)] + [layers[5].forward(p[5], truth.inputs[5])[1]] for p in parts]
        got = _run("backward_all", Cluster(size), backward_all, layers, Each(parts), Each(saved), Each(np.array_split(truth.backs[-1], size, -1)))
        for rank in range(size):
            _near(f"backward_all on machine {rank} of {size}", got[rank], [_cut(w, rank, size) for w in truth.grads], "From the first layer on")


# --- line ------------------------------------------------------------------------------------

def _line(size, rows=12):
    layers, params, x, y = _town(rows)
    cuts = _cuts(len(layers), size)
    return Each([layers[s] for s in cuts]), Each([params[s] for s in cuts]), x, y, _truth(layers, params, x, y), cuts


def s47():
    from line import feed
    for size in (1, 2, 3):
        layers, params, x, y, truth, cuts = _line(size)
        got = _run("feed", Cluster(size), feed, layers, params, Each([x] + [None] * (size - 1)))
        for rank, (out, saved) in enumerate(got):
            _near(f"feed on machine {rank} of {size}: the output", out, (truth.inputs + [truth.scores])[cuts[rank].stop])
            _same("feed: how many things were saved", len(saved), len(layers[rank]))


def s48():
    from line import back
    for size in (1, 2, 3):
        layers, params, x, y, truth, cuts = _line(size)
        saved = _saved(sum(layers, []), sum(params, []), truth)
        got = _run("back", Cluster(size), back, layers, params, Each([saved[s] for s in cuts]), Each([None] * (size - 1) + [truth.backs[-1]]))
        for rank in range(size):
            _near(f"back on machine {rank} of {size}", got[rank], truth.grads[cuts[rank]])


def s49():
    from line import plan
    for size, parts in ((1, 3), (3, 4), (4, 2), (2, 1), (4, 6)):
        plans = [_ask("plan", plan, rank, size, parts) for rank in range(size)]
        for rank, jobs in enumerate(plans):
            name = f"plan({rank}, {size}, {parts})"
            assert isinstance(jobs, list), f"{name} should be a list; got {_short(jobs)}"
            for what in ("feed", "back"):
                _same(f"{name}: the numbers of the batches for {what!r}", [i for job, i in jobs if job == what], list(range(parts)))
            kept = most = 0
            for job, i in jobs:
                kept += 1 if job == "feed" else -1
                most = max(most, kept)
                assert kept >= 0, f"{name} goes back with a batch that was not fed yet: {jobs}"
            want = min(size - rank, parts)
            _same(f"{name}: batches in memory at the same time", most, want, "Begin to go back as soon as the first gradient can be here")
    _same("plan(0, 3, 4)", plan(0, 3, 4), [("feed", 0), ("feed", 1), ("feed", 2), ("back", 0), ("feed", 3), ("back", 1), ("back", 2), ("back", 3)])


def s50():
    from line import gradients
    for size, parts in ((1, 2), (3, 1), (3, 4), (2, 5)):
        layers, params, x, y, truth, cuts = _line(size)
        got = _run("gradients", Cluster(size), gradients, layers, params, x, y, parts)
        for rank, (loss, grads) in enumerate(got):
            _near(f"gradients on machine {rank} of {size}, with {parts} batches", grads, truth.grads[cuts[rank]], "Each batch counts with its share of the rows")
        _near(f"gradients on the last of {size} machines, with {parts} batches: the loss", got[-1][0], truth.loss)
    times = []
    for parts in (1, 6):
        layers, params, x, y, truth, cuts = _line(3, 24)
        cluster = Cluster(3)
        cluster.run(gradients, layers, params, x, y, parts)
        times.append(cluster.now)
    assert times[1] < times[0] * 0.65, f"with 1 batch it takes {times[0]:.0f}, and with 6 small ones {times[1]:.0f}. That should be much faster: follow plan()"


# --- grid ------------------------------------------------------------------------------------

def s51():
    from grid import teams

    async def work(me, columns):
        row, column = teams(me, columns)
        return row.ranks, row.rank, column.ranks, column.rank
    for size, columns in ((6, 3), (6, 2), (4, 1), (4, 4), (8, 2)):
        for rank, got in enumerate(_run("teams", Cluster(size), work, columns)):
            r, c = rank // columns, rank % columns
            want = ([r * columns + i for i in range(columns)], c, list(range(c, size, columns)), r)
            _same(f"teams for machine {rank} of {size} with {columns} columns: (row, my number in it, column, my number in it)", got, want)


def s52():
    from grid import gradients
    layers, params, x, y = _town()
    truth = _truth(layers, params, x, y)
    for size, columns in ((4, 2), (6, 2), (3, 1), (4, 4)):
        lines = size // columns
        parts = Each([[_cut(w, r % columns, columns) for w in params] for r in range(size)])
        got = _run("gradients", Cluster(size), gradients, layers, parts, Each([x[r // columns::lines] for r in range(size)]), Each([y[r // columns::lines] for r in range(size)]), columns)
        for rank, (loss, grads) in enumerate(got):
            name = f"gradients on machine {rank} of {size} with {columns} columns"
            _near(f"{name}: the loss of all rows", loss, truth.loss)
            _near(name, grads, [_cut(w, rank % columns, columns) for w in truth.grads])


# --- experts, ring, short ----------------------------------------------------------------------

def s53():
    from experts import all_to_all
    for size in (1, 2, 5):
        parts = [[np.full(to + 1, 10.0 * rank + to) for to in range(size)] for rank in range(size)]
        cluster = Cluster(size)
        got = _run("all_to_all", cluster, all_to_all, Each(parts))
        for rank in range(size):
            _near(f"all_to_all on machine {rank} of {size}", got[rank], [parts[other][rank] for other in range(size)], "Part i comes from machine i")
        _same("messages of each machine", set(cluster.messages), {size - 1}, "Nobody sends to itself")
    cluster = Cluster(8)
    cluster.run(all_to_all, [np.ones(100)] * 8)
    assert cluster.now < 9, f"if everybody sends to another machine at each moment, it takes 8; it took {cluster.now:g}. Begin with your right neighbour, not all with machine 0"


def s54():
    from experts import route
    scores = np.array([[9.0, 1], [8, 2], [7, 3], [1, 5], [0, 6], [4, 0]])
    for limit, want in ((2, [0, 0, -1, 1, 1, -1]), (9, [0, 0, 0, 1, 1, 0]), (1, [0, -1, -1, 1, -1, -1]), (0, [-1] * 6)):
        got = _ask("route", route, scores, limit)
        assert isinstance(got, np.ndarray), f"route should return an array; got {_short(got)}"
        _same(f"route of 6 tokens, at most {limit} for each expert", got.tolist(), want, "First come, first served. Whoever finds it full gets -1, and not the second best")


def s55():
    from experts import visit
    x = _random(4, 9, 3)
    chosen = np.random.default_rng(3).integers(-1, 4, (4, 9))
    seen = {}

    async def work(me, x, chosen):
        def expert(part):
            seen.setdefault(me.rank, []).append([p.shape for p in [part]])
            return part * (me.rank + 2)
        return await visit(me, expert, x, chosen)
    got = _run("visit", Cluster(4), work, Each(x), Each(chosen))
    for rank in range(4):
        want = np.where(chosen[rank][:, None] < 0, 0, x[rank] * (chosen[rank][:, None] + 2))
        _near(f"visit on machine {rank}", got[rank], want, "Each answer goes back to the place where its token was. A token with -1 gets zeros")


def s56():
    from ring import take_in
    q, k, v = _random(4, 3) * 3, _random(10, 3) * 3, _random(10, 2)
    for shift in (0.0, 1000.0):
        scores = q @ k.T + shift
        state = (-np.inf, 0.0, 0.0)
        with np.errstate(all="ignore"):
            for a, b in ((0, 2), (2, 3), (3, 10)):
                state = _ask("take_in", take_in, state, scores[:, a:b], v[a:b])
                top, weight, mix = state
                part = scores[:, :b]
                best = part.max(1, keepdims=True)
                p = np.exp(part - best)
                name = f"take_in, after {b} of 10 keys, with scores near {shift:.0f}"
                _near(f"{name}: top", top, best)
                _near(f"{name}: weight", weight, p.sum(1, keepdims=True), "If there is a new best score, the old sums must shrink")
                _near(f"{name}: mix", mix, p @ v[:b])


def s57():
    from ring import attend
    q, k, v = _random(12, 4) * 2, _random(12, 4) * 2, _random(12, 5)
    p = np.exp(q @ k.T - (q @ k.T).max(1, keepdims=True))
    want = p / p.sum(1, keepdims=True) @ v
    for size in (1, 3, 4):
        cluster = Cluster(size)
        got = _run("attend", cluster, attend, *(Each(np.array_split(a, size)) for a in (q, k, v)))
        _near(f"attend with {size} machines, all together", np.concatenate(got), want)
        block = -(-12 // size) * (4 + 5)
        assert max(cluster.sent) <= (size - 1) * block, f"attend with {size} machines: one machine sent {max(cluster.sent)} numbers, but {size - 1} blocks of keys and values are {(size - 1) * block}. After the last block, nobody needs to send any more"


def s58():
    from short import bf16
    x = np.concatenate([_random(200) * 10.0 ** np.random.default_rng(0).integers(-8, 8, 200), [0.0, 1.0, -1.0, 0.1, 3.0, 1 + 1 / 256, 1 - 1 / 512, 255.5, 1.999]])
    want = []
    for value in x:
        if value == 0:
            want.append(0.0)
            continue
        power = int(np.floor(np.log2(abs(value)))) - 7
        want.append(float(np.round(value / 2.0 ** power) * 2.0 ** power))
    got = _ask("bf16", bf16, x)
    for value, a, b in zip(x, np.asarray(got), want):
        assert a == b, f"bf16({value:.10g}) should be {b:.10g}; got {a:.10g}. Keep 8 binary digits, wherever they begin"


def s59():
    from short import Master, bf16
    start = np.array([1.0, -2.0, 0.5])
    adam, flat = Adam(3), start.copy()
    master = Master(start.copy(), Adam(3))
    for step in range(20):
        grad = np.array([1.0, -1.0, 0.5])
        flat = adam.step(flat, grad, 0.0004)
        got = _ask("step", master.step, grad, 0.0004)
        _near(f"step {step + 1}: what it returns", got, bf16(flat), "The steps are small, but they must add up")
    _near("the exact weights after 20 steps", master.exact, flat)


# --- survive -----------------------------------------------------------------------------------

def _folder():
    return tempfile.TemporaryDirectory()


def s60():
    import os
    from survive import write
    with _folder() as folder:
        path = Path(folder) / "5" / "0.npz"
        _ask("write", write, path, {"a": np.arange(3), "b": np.ones(2)})
        assert path.exists(), f"write should make {path.name}, and the folder too if it is missing"
        got = np.load(path)
        _near("the file", {k: got[k] for k in sorted(got.files)}, {"a": np.arange(3), "b": np.ones(2)})
        _same("files in the folder", sorted(p.name for p in path.parent.iterdir()), ["0.npz"], "Do not leave the temporary file behind")
        real, states, temporary = os.replace, [], []

        def replace(a, b):
            temporary.append(Path(a).name)
            assert Path(a).parent == path.parent, "the temporary file should be in the same folder. From another disk it would be copied, and that can be cut"
            states.append((np.load(path)["a"].tolist(), np.load(a)["a"].tolist() if Path(a).exists() else None))
            real(a, b)
        os.replace, names = replace, (os.rename, Path.replace, Path.rename)
        os.rename = replace
        Path.replace = Path.rename = lambda self, to: replace(self, to)
        try:
            _ask("write", write, path, {"a": np.arange(4)})
            _ask("write", write, path.parent / "1.npz", {"a": np.arange(4)})
        finally:
            os.replace, (os.rename, Path.replace, Path.rename) = real, names
        assert len(set(temporary)) == len(temporary), f"0.npz and 1.npz were both written through {temporary[0]!r}. Machines write into the same folder at the same time: give each file its own temporary name"
        assert states, "write wrote straight into the file. If the machine breaks now, half of a file is there. Write another file first, then os.replace"
        _same("just before os.replace: (what the old file has, what the new one has)", states[0], ([0, 1, 2], [0, 1, 2, 3]))
        _near("the file, written again", np.load(path)["a"], np.arange(4))


def s61():
    import survive
    from survive import save
    for slow in (1, 2):
        with _folder() as folder:
            async def work(me, piece):
                await me.do(lambda: model.WORK.__setitem__(0, model.WORK[0] + 5000 * (me.rank == slow)))
                if me.rank == slow:
                    assert not (Path(folder) / "7" / "done.npz").exists(), f"machine 0 wrote `done`, but machine {slow} has not written its piece yet. If it breaks now, the checkpoint is not complete. Wait for all"
                await save(me, folder, 7, {"weights": np.ones(1)})
            _run("save", Cluster(3), work, None)
    with _folder() as folder:
        async def work(me, piece):
            await me.do(lambda: model.WORK.__setitem__(0, model.WORK[0] + 5000 * me.rank))
            await save(me, folder, 7, piece)
        pieces = [{"weights": np.full(2, float(r))} for r in range(3)]
        real, order = survive.write, []
        survive.write = lambda path, arrays: (order.append(Path(path).name), real(path, arrays))[1]
        try:
            _run("save", Cluster(3), work, Each(pieces))
        finally:
            survive.write = real
        assert not order or order[-1] == "done.npz", f"the files were written in the order {order}. `done` has to be the last one: first write, then wait"
        names = sorted(p.name for p in (Path(folder) / "7").iterdir())
        _same("the files of step 7", names, ["0.npz", "1.npz", "2.npz", "done.npz"])
        for rank in range(3):
            _near(f"the file of machine {rank}", np.load(Path(folder) / "7" / f"{rank}.npz")["weights"], pieces[rank]["weights"])
        _same("`size` in done.npz", int(np.load(Path(folder) / "7" / "done.npz")["size"]), 3)
    with _folder() as folder:
        try:
            Cluster(3, dies={1: 0.5}).run(save, folder, 7, {"weights": np.ones(1)})
        except Died:
            pass
        assert not (Path(folder) / "7" / "done.npz").exists(), "machine 1 died before all were ready, but `done` is there"


def _checkpoint(folder, step, whole, size, done=True):
    place = Path(folder) / str(step)
    place.mkdir(parents=True)
    for rank in range(size):
        np.savez(place / f"{rank}.npz", **{name: _piece(a, rank, size) for name, a in whole.items()})
    if done:
        np.savez(place / "done.npz", size=np.array(size))


def s62():
    from survive import newest
    with _folder() as folder:
        _same("newest of an empty folder", _ask("newest", newest, folder), None)
        _same("newest of a folder that does not exist", _ask("newest", newest, Path(folder) / "no"), None)
        for step, done in ((5, True), (90, True), (100, True), (120, False)):
            _checkpoint(folder, step, {"a": np.ones(3)}, 2, done)
        _same("newest, if 5, 90 and 100 are done, and 120 is not", _ask("newest", newest, folder), 100)


def s63():
    from survive import load
    whole = {"weights": _random(23), "m": _random(23, seed=5)}
    with _folder() as folder:
        for step, before in ((1, 4), (2, 12), (3, 1)):
            _checkpoint(folder, step, whole, before)
            (Path(folder) / str(step) / f"{before}.npz").write_bytes(b"from an older run")
            for size in (1, 3, 4):
                for rank in range(size):
                    got = _ask("load", load, folder, step, rank, size)
                    _near(f"load for machine {rank} of {size}, written by {before}", dict(got), {k: _piece(a, rank, size) for k, a in whole.items()}, "Read the pieces in the order of their numbers: 2 comes before 10")


def s64():
    from survive import resume
    params = small()[1]
    flat = _flat(params)
    whole = {"weights": _random(len(flat)), "m": _random(len(flat), seed=2), "v": _random(len(flat), seed=3) ** 2}
    with _folder() as folder:
        got = _run("resume", Cluster(3), resume, folder, params)
        for rank, (step, weights, adam) in enumerate(got):
            _same("resume without a checkpoint: the step", step, 0)
            _near("resume without a checkpoint: the weights", weights, flat)
            _near(f"resume without a checkpoint: adam.m on machine {rank}", adam.m, np.zeros(len(_piece(flat, rank, 3))))
        _checkpoint(folder, 40, whole, 4)
        got = _run("resume", Cluster(3), resume, folder, params)
        for rank, (step, weights, adam) in enumerate(got):
            _same("resume: the step", step, 40)
            _near(f"resume: the weights on machine {rank}", weights, whole["weights"], "All weights, not only my piece")
            _near(f"resume: adam.m on machine {rank}", adam.m, _piece(whole["m"], rank, 3))
            _near(f"resume: adam.v on machine {rank}", adam.v, _piece(whole["v"], rank, 3))
            _same("resume: adam.t", adam.t, 40, "Adam counts its steps, and needs the number")


def _long_run(steps, rows=64, batch=12, lr=0.01):
    from random import Random
    layers, params = small()
    x, y = examples()
    adam, flat, spent = Adam(_flat(params).size), _flat(params), {}
    for step in range(steps):
        epoch, at = divmod(step, rows // batch)
        order = list(range(rows))
        Random(epoch).shuffle(order)
        some = order[at * batch:(at + 1) * batch]
        current, i = [], 0
        for w in params:
            current.append({})
            for name, a in w.items():
                current[-1][name] = flat[i:i + a.size].reshape(a.shape)
                i += a.size
        flat = adam.step(flat, _flat(_truth(layers, current, x[some], y[some]).grads), lr)
        spent[step + 1] = flat, adam.m, adam.v
    return layers, params, x, y, spent


def s65():
    from survive import train
    layers, params, x, y, spent = _long_run(17)
    with _folder() as folder:
        got = _run("train", Cluster(4), train, layers, params, x, y, folder, 12)
        _near("train for 12 steps with 4 machines", got[3], spent[12][0], "The same as one machine with all rows")
        _same("the checkpoints", sorted((int(p.name) for p in Path(folder).iterdir()), key=int), [5, 10])
        for name, want in zip(("weights", "m", "v"), spent[10]):
            _near(f"`{name}` in the checkpoint of step 10, all pieces", np.concatenate([np.load(Path(folder) / "10" / f"{r}.npz")[name] for r in range(4)]), want)
        steps = []
        first = layers[0].forward
        layers[0].forward = lambda w, ids: (steps.append(len(ids)), first(w, ids))[1]
        got = _run("train", Cluster(3), train, layers, params, x, y, folder, 17)
        layers[0].forward = first
        _near("train up to step 17, continued with 3 machines", got[0], spent[17][0], "It should begin at step 10, with the rows of step 10")
        _same("steps of each of the 3 machines after the checkpoint", len(steps) / 3, 7.0)
    with _folder() as folder:
        got = _run("train", Cluster(5), train, layers, params, x, y, folder, 3)
        _near("train for 3 steps with 5 machines", got[0], spent[3][0], "12 rows on 5 machines: some have 3, some 2. The mean of the means is not the mean of all")


def s66():
    from survive import keep_going
    log = []

    class Fake:
        def __init__(self, size):
            self.size = size

        def run(self, work, *args):
            log.append((self.size, args))
            if self.size > 5:
                raise Died(1, 3)
            return work(*args)
    _same("keep_going with 8 machines, if 3 die one after the other", _ask("keep_going", keep_going, Fake, 8, lambda a, b: a + b, 1, 2), 3)
    _same("the runs: (machines, arguments)", log, [(size, (1, 2)) for size in (8, 7, 6, 5)])

    def wrong(size):
        def run(*args):
            raise KeyError("a mistake in the program")
        return SimpleNamespace(run=run)
    try:
        keep_going(wrong, 3, None)
    except KeyError:
        pass
    except Exception as error:
        raise AssertionError(f"a KeyError is a mistake in the program, and should go through; got {type(error).__name__}") from None
    from survive import train
    layers, params, x, y, spent = _long_run(17)
    with _folder() as folder:
        make = lambda size: Cluster(size, dies={4: {2: 700}, 3: {0: 600}}.get(size))
        got = _ask("keep_going", keep_going, make, 4, train, layers, params, x, y, folder, 17)
        _same("machines at the end", len(got), 2)
        _near("the weights after 17 steps and two deaths", got[0], spent[17][0], "Nothing is lost: the same as without any death")


def s67():
    from survive import odd_ones
    flat = _random(100)
    for size, bad in ((3, []), (5, [2]), (5, [0, 4]), (1, [])):
        copies = [flat.copy() for _ in range(size)]
        for i, rank in enumerate(bad):
            copies[rank][7 + i] += 1e-13
        cluster = Cluster(size)
        got = _run("odd_ones", cluster, odd_ones, Each(copies))
        for rank in range(size):
            _same(f"odd_ones on machine {rank} of {size}, if one number is wrong on {bad}", list(got[rank]), bad)
        assert max(cluster.sent) <= 2 * size, f"a machine sent {max(cluster.sent)} numbers. Do not send the weights: a short mark of them is enough"


def s68():
    from survive import slow_ones
    for seconds, want in (([10, 10, 11, 30], [3]), ([1.0, 1.0, 1.4], []), ([20, 9, 10, 10, 16], [0, 4]), ([5], []), ([10, 10, 15], []), ([1, 1, 1, 1, 500, 1.6], [4, 5])):
        _same(f"slow_ones({seconds})", list(_ask("slow_ones", slow_ones, seconds)), want)


def s69():
    from survive import pause
    for save, between in ((2, 100), (1, 5000), (10, 720)):
        got = _ask("pause", pause, save, between)
        lost = lambda t: save / t + t / 2 / between
        best = min((lost(t / 20), t / 20) for t in range(1, 20 * between))
        assert isinstance(got, (int, float)) and abs(got - best[1]) < 0.1, f"pause({save}, {between}): the least time is lost with {best[1]:.1f}; got {_short(got)}"


# --- budget -----------------------------------------------------------------------------------

def s70():
    from budget import memory
    sizes = [10, 40, 50]
    for machines, want in ((1, (400, 400, 400, 500)), (4, (400, 250, 175, 200)), (3, (400, 268, 202, 236))):
        for way, numbers in zip(("copies", "share_update", "share_gradient", "shards"), want):
            _same(f"memory({sizes}, {machines}, {way!r})", _ask("memory", memory, sizes, machines, way), numbers)


def s71():
    from budget import choose
    sizes = [10, 40, 50]
    for room, want in ((400, "copies"), (399, "share_update"), (250, "share_update"), (249, "share_gradient"), (175, "share_gradient"), (174, None)):
        _same(f"choose({sizes}, 4, {room})", _ask("choose", choose, sizes, 4, room), want)
    _same("choose([10] * 20, 4, 300)", choose([10] * 20, 4, 300), "shards")
    _same(f"choose({sizes}, 1, 449)", choose(sizes, 1, 449), "copies")
    _same(f"choose({sizes}, 1, 100)", choose(sizes, 1, 100), None)


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 72)]
