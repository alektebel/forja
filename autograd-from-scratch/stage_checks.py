"""One check per stage. Reading this file gives the answers away: try the stage first."""

import math
from random import Random


# --- helpers, written without your code -------------------------------------------

def _short(x):
    text = repr(x).replace("\n", "")
    return text if len(text) < 260 else text[:257] + "..."


def _ask(name, work, *args):
    """work(*args). If it stops with an error, that is explained with the input."""
    try:
        return work(*args)
    except (ArithmeticError, LookupError, TypeError, ValueError, AttributeError, RecursionError, UnboundLocalError) as error:
        raise AssertionError(f"{name} stopped with {type(error).__name__}: {error}") from None


def _count(n, thing):
    return f"{n} {thing}" + ("" if n == 1 else "s")


def _chain(count, first, following, work):
    """work(start, end) for a chain of `count` steps, and take it apart afterwards.

    Without that, Python forgets one step inside the other, and in the browser this goes too deep.
    """
    nodes = [first]
    for _ in range(count):
        nodes.append(following(nodes[-1]))
    try:
        work(first, nodes[-1])
    finally:
        for node in nodes:
            node.inputs = ()


def _near(name, got, want, gap=1e-6, why=""):
    assert isinstance(got, (int, float)) and not isinstance(got, bool), f"{name} should be a plain number; got {_short(got)}"
    assert abs(got - want) <= gap * max(1, abs(want)), f"{name} should be {want:.7g}; got {got:.7g}" + (f". {why}" if why else "")


def _all_near(name, got, want, gap=1e-6, why=""):
    assert isinstance(got, (list, tuple)) and len(got) == len(want), f"{name} should be {len(want)} numbers; got {_short(got)}"
    for i, (a, b) in enumerate(zip(got, want)):
        _near(f"Number {i} of {name}", a, b, gap, why)


# --- slope.py --------------------------------------------------------------------

def s01():
    from slope import slope
    for name, f, x, want in (("x * x at 3", lambda x: x * x, 3, 6), ("x * x at -1", lambda x: x * x, -1, -2), ("x ** 3 at 2", lambda x: x ** 3, 2, 12),
                             ("sin at 0", math.sin, 0, 1), ("7 at 5", lambda x: 7, 5, 0), ("10 - 4 * x at 1", lambda x: 10 - 4 * x, 1, -4)):
        _near(f"The slope of {name}", _ask("slope", slope, f, x), want, 1e-8)
    _near("The slope of abs at 0", slope(abs, 0), 0, 1e-8, "Look on both sides of x")
    tiny = slope(lambda x: 1e-8 * x, 1)
    assert abs(tiny - 1e-8) < 1e-12, f"The slope of 0.00000001 * x is 1e-08. Do not round; got {tiny!r}"
    for step in (0.5, 0.1):
        _near(f"The slope of x ** 3 at 2 with step {step}", slope(lambda x: x ** 3, 2, step), 12 + step ** 2, 1e-9, "Use the step that you get")


def s02():
    from slope import slopes
    xs = [2.0, 5.0, -3.0]
    for name, f, want in (("a * b + c", lambda p: p[0] * p[1] + p[2], [5, 2, 1]), ("a * b * c", lambda p: p[0] * p[1] * p[2], [-15, -6, 10]),
                          ("c * c", lambda p: p[2] ** 2, [0, 0, -6]), ("max", max, [0, 1, 0]), ("a - b / c", lambda p: p[0] - p[1] / p[2], [1, 1 / 3, 5 / 9])):
        got = _ask("slopes", slopes, f, xs)
        assert xs == [2.0, 5.0, -3.0], f"slopes must not change the list xs. Now it is {xs}"
        _all_near(f"the slopes of {name} at {xs}", got, want, 1e-6)
    _all_near("the slopes of 3 * a + b, where a and b are both 2,", slopes(lambda p: 3 * p[0] + p[1], [2.0, 2.0]), [3, 1], 1e-6)
    _all_near("the slopes of abs(a) + b at [0, 1]", slopes(lambda p: abs(p[0]) + p[1], [0.0, 1.0]), [0, 1], 1e-6, "Look on both sides, as slope does")
    _all_near("slopes for one number", slopes(lambda p: p[0] ** 2, [4.0]), [8], 1e-6)
    lengths = set()
    slopes(lambda p: lengths.add((type(p), len(p))) or 0.0, xs)
    assert lengths == {(list, 3)}, "f always needs a list with all 3 numbers."


# --- value.py --------------------------------------------------------------------

def _result(name, got, data, inputs):
    """got should be a Value with this number and these (Value or number, slope) pairs."""
    from value import Value
    assert isinstance(got, Value), f"{name} should be a Value; got {_short(got)}"
    _near(f"The number in {name}", got.data, data, 1e-9)
    assert len(got.inputs) == len(inputs), f"{name} should have {_count(len(inputs), "input")}, in a list or tuple of pairs; got {_short(got.inputs)}"
    for i, (pair, (node, slope)) in enumerate(zip(got.inputs, inputs)):
        assert isinstance(pair, tuple) and len(pair) == 2 and isinstance(pair[0], Value), f"Input {i} of {name} should be a pair (Value, slope); got {_short(pair)}"
        assert pair[0] is node or (not isinstance(node, Value) and pair[0].data == node), f"Input {i} of {name} should be the Value that went in, {node}, not a new one, and self comes first; got {pair[0]}"
        _near(f"Slope {i} of {name}", pair[1], slope, 1e-9)


def s03():
    from value import Value
    for x, y in ((2, 5), (-3, 0.5), (0, 0)):
        a, b = Value(x), Value(y)
        _result(f"{x} + {y}", _ask(f"{x} + {y}", lambda: a + b), x + y, [(a, 1), (b, 1)])
        assert a.grad == b.grad == 0, "A sum only remembers. The grads come later, with the walk back."
        assert (a.data, b.data) == (x, y), "The sum is a new Value. The old ones must stay."
    a = Value(2)
    _result("Value(2) + 3", _ask("Value(2) + 3, with a plain number,", lambda: a + 3), 5, [(a, 1), (3, 1)])
    _result("Value(2) + 0.5", _ask("Value(2) + 0.5, with a plain number,", lambda: a + 0.5), 2.5, [(a, 1), (0.5, 1)])
    _result("a + a", a + a, 4, [(a, 1), (a, 1)])


def s04():
    from value import Value
    for x, y in ((2, 5), (-3, 0.5), (0, 4), (3, 0), (0, 0)):
        a, b = Value(x), Value(y)
        _result(f"{x} * {y}", _ask(f"{x} * {y}", lambda: a * b), x * y, [(a, y), (b, x)])
    a = Value(3)
    _result("Value(3) * 7", _ask("Value(3) * 7, with a plain number,", lambda: a * 7), 21, [(a, 7), (7, 3)])
    _result("Value(3) * 0.5", _ask("Value(3) * 0.5, with a plain number,", lambda: a * 0.5), 1.5, [(a, 0.5), (0.5, 3)])
    _result("a * a", a * a, 9, [(a, 3), (a, 3)])


def s05():
    from value import Value
    for x, n in ((3, 2), (2, 3), (4, -1), (4, 0.5), (-2, 3), (5, 1), (3, 0), (2, -2), (0, 2), (-3, 2)):
        a = Value(x)
        _result(f"{x} ** {n}", _ask(f"{x} ** {n}", lambda: a ** n), x ** n, [(a, n * x ** (n - 1))])


def s06():
    from value import Value
    for x in (0, 0.5, -1, 2, 30, 1000, -1000):
        a = Value(x)
        _result(f"tanh of {x}", _ask(f"tanh of {x}", a.tanh), math.tanh(x), [(a, 1 - math.tanh(x) ** 2)])


def _node(data, *inputs):
    from value import Value
    return Value(data, inputs)


def _check_order(what, end, count):
    from value import order
    got = _ask(f"order for {what}", order, end)
    assert isinstance(got, list), f"order should return a list; got {_short(got)}"
    places = {}
    for i, node in enumerate(got):
        assert id(node) not in places, f"{what}: {node} is in the list twice"
        places[id(node)] = i
    assert len(got) == count, f"{what}: there are {count} Values; the list has {len(got)}: {_short(got)}"
    for node in got:
        for other, _ in node.inputs:
            assert places.get(id(other), 1e9) < places[id(node)], f"{what}: {node} was made from {other}, so {other} must come first; got {_short(got)}"
    assert got[-1] is end, f"{what}: the last one should be {end}; got {got[-1]}"


def s07():
    _check_order("one Value", _node(1), 1)
    a, b = _node(2), _node(2)
    _check_order("a + b with two different Values that are both 2", _node(4, (a, 1), (b, 1)), 3)
    _check_order("a * a", _node(4, (a, 2), (a, 2)), 2)
    square = _node(4, (a, 2), (a, 2))
    for inputs in ([(square, 1), (a, 1)], [(a, 1), (square, 1)]):
        _check_order("a * a + a (or a + a * a)", _node(6, *inputs), 3)
    _check_order("a * 0 + b, where a has the slope 0,", _node(5, (_node(0, (a, 0), (_node(0), 2)), 1), (b, 1)), 5)
    x = _node(1)
    left = _node(2, (x, 1))
    far = _node(3, (_node(2.5, (left, 1)), 1))
    for inputs in ([(left, 1), (far, 1)], [(far, 1), (left, 1)]):
        _check_order("a way of 1 step and one of 3 steps to the same Value", _node(5, *inputs), 5)
    random = Random(3)
    nodes = [_node(i) for i in range(5)]
    for i in range(5, 60):
        nodes.append(_node(i, *[(random.choice(nodes[-9:]), 1) for _ in range(2)]))
    used, stack = {}, [nodes[-1]]
    while stack:
        node = stack.pop()
        if id(node) not in used:
            used[id(node)] = node
            stack += [other for other, _ in node.inputs]
    _check_order("60 Values made at random", nodes[-1], len(used))
    _chain(30000, _node(0), lambda node: _node(1, (node, 1)), lambda start, end: _check_order("a chain of 30000 steps", end, 30001))
    node = _node(1)
    for i in range(60):
        node = _node(i, (node, 1), (node, 1))
    _check_order("60 steps where each uses the one before twice. If you look at each more than once, this takes for ever. It", node, 61)


def _grads(what, end, nodes, want):
    from value import backward
    _ask(f"backward for {what}", backward, end)
    _all_near(f"the grads for {what}", [n.grad for n in nodes], want, 1e-9)


def s08():
    a, b = _node(3), _node(4)
    product = _node(12, (a, 4), (b, 3))
    end = _node(36, (product, 3))
    _grads("(a * b) * 3 at a = 3, b = 4, for [a, b, a * b, the end]", end, [a, b, product, end], [12, 9, 3, 1])
    _grads("the same walk a second time. Begin with 0 again", end, [a, b, product, end], [12, 9, 3, 1])
    a = _node(3)
    square = _node(9, (a, 3), (a, 3))
    for inputs in ([(square, 1), (a, 1)], [(a, 1), (square, 1)]):
        _grads("a * a + a at 3, for [a, a * a]. a was used three times, and all three parts count,", _node(12, *inputs), [a, square], [7, 1])
    x = _node(1)
    left = _node(2, (x, 2))
    far = _node(3, (_node(2.5, (left, 5)), 7))
    for inputs in ([(left, 10), (far, 100)], [(far, 100), (left, 10)]):
        _grads("two ways to the same Value, one with 3 steps (100 * 7 * 5) and one with 1 step (10), for [the Value, the one before it]", _node(5, *inputs), [left, x], [3510, 7020])
    a = _node(3)
    down = _node(-9, (a, -3))
    _grads("(a * -3) * 2, for [a, a * -3]. Slopes can be negative, and grads too", _node(-18, (down, 2)), [a, down], [-6, 2])
    down = _node(-9, (a, -3))
    _grads("(a * -3) * -0.0000001 at a = 3, for [a * -3]", _node(9e-7, (down, -1e-7)), [down], [-1e-7])
    assert abs(a.grad - 3e-7) < 1e-12, f"Small grads count too: for (a * -3) * -0.0000001 the grad of a is 3e-07; got {a.grad!r}"
    start = node = _node(1)
    for i in range(30):
        node = _node(2.0 ** i, (node, 1), (node, 1))
    _grads("30 steps where each uses the one before twice. There are 2 ** 30 ways, so do not walk each of them. It", node, [start], [2 ** 30])
    _chain(20000, _node(1), lambda node: _node(1, (node, 1)), lambda start, end: _grads("a chain of 20000 steps", end, [start], [1]))
    a, other = _node(1), _node(1)
    other.grad = 5.0
    _grads("a Value that has nothing to do with the end", _node(1, (a, 0)), [a, other], [0, 5])


def s09():
    from value import Value, largest_gap
    good = lambda v: (v[0] * v[1] + v[2] ** 3).tanh() * v[0]
    xs = [0.3, 0.8, -0.9]
    gap = _ask("largest_gap", largest_gap, good, xs)
    assert isinstance(gap, float) and 0 <= gap < 1e-7, f"All slopes of this function are right, so the largest gap should be almost 0; got {gap!r}"
    assert xs == [0.3, 0.8, -0.9], "largest_gap must not change xs."

    def wrong(number, slope):
        return lambda v: Value(sum(x.data for x in v), [(x, slope if i == number else 1.0) for i, x in enumerate(v)])
    for number, slope, want in ((0, 1.5, 0.5), (1, 0.75, 0.25), (2, -2.0, 3.0), (2, 1.0, 0.0)):
        _near(f"The slopes are all 1, but number {number} says {slope}. largest_gap", _ask("largest_gap", largest_gap, wrong(number, slope), xs), want, 1e-7)
    two = lambda v: Value(sum(x.data for x in v), [(v[0], 1.5), (v[1], 0.8), (v[2], 1.25)])
    _near("The slopes are wrong by 0.5, 0.2 and 0.25. largest_gap", largest_gap(two, xs), 0.5, 1e-7)
    turned = lambda v: Value(v[0].data + 2 * v[1].data, [(v[0], 2.0), (v[1], 1.0)])
    _near("The slopes are 1 and 2, but the function says 2 and 1. largest_gap", largest_gap(turned, [1.0, 1.0]), 1, 1e-7)
    large = lambda v: Value(100 * v[0].data, [(v[0], 110.0)])
    _near("The slope is 100, but the function says 110. largest_gap", largest_gap(large, [1.0]), 10, 1e-7)
    small = lambda v: Value(v[0].data, [(v[0], 1.00004)])
    _near("The slope is 1, but the function says 1.00004. 100000 * largest_gap", 1e5 * largest_gap(small, [1.0]), 4, 1e-3)
    _near("One input is never used, and that is no mistake. largest_gap", largest_gap(lambda v: v[0] * v[2], xs), 0, 1e-7)


# --- net.py ----------------------------------------------------------------------

def _values(numbers):
    from value import Value
    return [_values(x) if isinstance(x, list) else Value(x) for x in numbers]


def _neuron(weights, xs):
    return math.tanh(sum(w * x for w, x in zip(weights, xs)) + weights[-1])


def _network(layers, xs):
    for layer in layers:
        xs = [_neuron(weights, xs) for weights in layer]
    return xs


NET = [[[0.5, -1.0, 0.25], [1.5, 0.5, -0.5], [-0.3, 0.8, 0.1]], [[1.0, -2.0, 0.7, 0.2], [0.4, 0.1, 0.9, -0.6]]]


def s10():
    from net import neuron
    from value import Value, backward
    for weights, xs in (([2.0, -1.0, 0.5], [1.0, 2.0]), ([0.3, 0.4], [-1.5]), ([0.7], []), ([0.1, 0.2, 0.3, -0.4], [1.0, 0.5, -2.0])):
        given = _values(weights)
        got = _ask("neuron", neuron, given, xs)
        assert [w.data for w in given] == weights and len(xs) == len(weights) - 1, "neuron must not change its weights or its inputs."
        assert isinstance(got, Value), f"neuron should return a Value; got {_short(got)}"
        want = _neuron(weights, xs)
        _near(f"neuron with weights {weights} and inputs {xs}", got.data, want, 1e-9, "It is tanh of the sum of weight * input, plus the last weight")
        backward(got)
        _all_near("the grads of the weights", [w.grad for w in given], [(1 - want ** 2) * x for x in [*xs, 1]], 1e-9, "Calculate with the Values, not with their data")
    x = Value(0.5)
    got = _ask("neuron with a Value as input", neuron, _values([2.0, 1.0]), [x])
    _near("neuron with a Value as input", got.data, math.tanh(2), 1e-9)
    backward(got)
    _near("The grad of an input that is a Value", x.grad, 2 * (1 - math.tanh(2) ** 2), 1e-9, "Use x itself, not x.data")


def s11():
    from net import network
    from value import Value
    for layers, xs in ((NET[:1], [1.0, 2.0]), (NET, [0.3, -0.7]), (NET + [[[1.0, 1.0, 0.0]]], [0.0, 1.0])):
        given, kept = _values(layers), list(xs)
        got = _ask("network", network, given, xs)
        assert xs == kept and [[len(w) for w in layer] for layer in given] == [[len(w) for w in layer] for layer in layers], "network must not change `layers` or `xs`. Make new lists."
        assert isinstance(got, list) and all(isinstance(x, Value) for x in got), f"network should return a list of Values; got {_short(got)}"
        _all_near(f"the answers of a network with layers of {[len(x) for x in layers]} neurons for {xs}", [x.data for x in got], _network(layers, xs), 1e-9)
    from value import backward
    for i in (0, 1):
        given = _values(NET)
        backward(network(given, [0.3, -0.7])[i])
        assert all(w.grad for weights in given[0] for w in weights), "After backward the weights of the first layer should have grads. Give the next layer the Values, not their data."


def s12():
    from net import error
    from value import Value, backward
    layers = [NET[0], [NET[1][0]]]
    points = [((0.3, -0.7), 1.0), ((1.0, 0.5), -1.0), ((0.0, 0.2), 0.5)]
    for some in (points, points[:1], points[1:]):
        want = sum((_network(layers, xs)[0] - wanted) ** 2 for xs, wanted in some) / len(some)
        got = _ask("error", error, _values(layers), some)
        assert isinstance(got, Value), f"error should return a Value, because we want its slopes; got {_short(got)}"
        _near(f"error for {len(some)} points", got.data, want, 1e-9)
    from slope import slopes
    given = _values(layers)
    backward(error(given, points))

    def plain(numbers):
        numbers = iter(numbers)
        moved = [[[next(numbers) for _ in weights] for weights in layer] for layer in layers]
        return sum((_network(moved, xs)[0] - wanted) ** 2 for xs, wanted in points) / len(points)
    _all_near("the grads of all weights after backward(error(...))", [w.grad for layer in given for weights in layer for w in weights],
              slopes(plain, [w for layer in layers for weights in layer for w in weights]), 1e-6, "Calculate with the Values, not with their data")


def s13():
    from net import error, step
    from slope import slopes
    layers = [NET[0], NET[1], [[2.0, -1.5, 0.3]]]
    points = [((0.3, -0.7), 9.0), ((1.0, 0.5), 9.0), ((0.0, 0.2), 4.5)]
    flat = [w for layer in layers for weights in layer for w in weights]

    def build(numbers):
        numbers = list(numbers)
        return [[[numbers.pop(0) for _ in weights] for weights in layer] for layer in layers]

    def wrong(numbers):
        return sum((_network(build(numbers), xs)[0] - wanted) ** 2 for xs, wanted in points) / 3
    for rate in (0.1, 0.5):
        given = _values(layers)
        ids = [id(w) for layer in given for weights in layer for w in weights]
        got = _ask("step", step, given, points, rate)
        _near("step returns the error before the weights move, and it", got, wrong(flat), 1e-9)
        now = [w for layer in given for weights in layer for w in weights]
        assert [id(w) for w in now] == ids, "Change weight.data. The Values themselves should stay the same ones."
        _all_near(f"the weights after a step with rate {rate}", [w.data for w in now], [w - rate * s for w, s in zip(flat, slopes(wrong, flat))], 1e-6, "Each weight moves by rate * grad, against its slope")
    points = [((0.3, -0.7), 1.0), ((1.0, 0.5), -1.0), ((0.0, 0.2), 0.5)]
    given = _values(layers)
    first = step(given, points, 0.2)
    for _ in range(60):
        last = step(given, points, 0.2)
    assert last < first / 4, f"After 60 steps the error should be much smaller. It was {first:.3f}, and is {last:.3f}"


# --- tensor.py -------------------------------------------------------------------

def _np():
    try:
        import numpy
    except ImportError:
        raise AssertionError("From here on you need NumPy: pip install numpy") from None
    return numpy


def _array(name, got, want, gap=1e-9, why=""):
    np = _np()
    want = np.asarray(want, dtype=float)
    assert isinstance(got, (np.ndarray, np.floating)), f"{name} should be a NumPy array; got {_short(got)}"
    assert got.shape == want.shape, f"{name} should have the shape {want.shape}; got {got.shape}" + (f". {why}" if why else "")
    assert np.allclose(got, want, rtol=gap, atol=gap), f"{name} should be {_short(want)}; got {_short(got)}" + (f". {why}" if why else "")


def _some(*shape, seed=0):
    return _np().random.default_rng(seed).normal(size=shape).round(2)


def _op(name, work, arrays, want, gap=1e-6):
    """Check a result, its inputs and its way back, against `want`, a function of plain arrays."""
    np = _np()
    from tensor import Tensor
    arrays = [np.asarray(a, dtype=float) for a in arrays]
    given = [Tensor(a.copy()) for a in arrays]
    got = _ask(name, work, *given)
    assert isinstance(got, Tensor), f"{name} should be a Tensor; got {_short(got)}"
    result = np.asarray(want(*arrays), dtype=float)
    _array(f"The data of {name}", got.data, result)
    assert len(got.inputs) == len(given) and all(a is b for a, b in zip(got.inputs, given)), f"The inputs of {name} should be what went in, {_count(len(given), "Tensor")}; got {_short(got.inputs)}"
    assert callable(got.back), f"{name} needs a function `back`."
    for seed in (1, 2):
        grad = _some(*result.shape, seed=seed)
        grad = np.asarray(grad)
        kept = grad.copy()
        parts = _ask(f"back of {name}", got.back, grad)
        assert isinstance(parts, (tuple, list)) and len(parts) == len(given), f"back of {name} should return a tuple with {_count(len(given), "grad")}; got {_short(parts)}"
        assert np.array_equal(grad, kept), f"back of {name} must not change the grad that it gets."
        for i, (part, array) in enumerate(zip(parts, arrays)):
            slow = np.zeros(array.shape)
            for place in np.ndindex(array.shape):
                moved = [a.copy() for a in arrays]
                moved[i][place] += 1e-6
                up = (want(*moved) * grad).sum()
                moved[i][place] -= 2e-6
                slow[place] = (up - (want(*moved) * grad).sum()) / 2e-6
            _array(f"back of {name}, for input {i} with shape {array.shape},", part, slow, 1e-5)
        for a, b in zip(given, arrays):
            assert np.array_equal(a.data, b), f"{name} must not change its inputs."


def s14():
    np = _np()
    from tensor import shrink
    for full, shape, want in (((3, 2), (2,), lambda g: g.sum(0)), ((3, 2), (3, 1), lambda g: g.sum(1, keepdims=True)), ((3, 2), (1, 2), lambda g: g.sum(0, keepdims=True)),
                              ((3, 2), (3, 2), lambda g: g), ((3, 2), (), lambda g: g.sum()), ((4, 3, 2), (3, 1), lambda g: g.sum((0, 2)).reshape(3, 1)),
                              ((4, 3, 2), (1, 3, 1), lambda g: g.sum((0, 2)).reshape(1, 3, 1)), ((4, 3, 2), (2,), lambda g: g.sum((0, 1))), ((2, 2, 2, 3), (3,), lambda g: g.sum((0, 1, 2))), ((1, 2), (1, 2), lambda g: g), ((3, 3), (3,), lambda g: g.sum(0)), ((2, 1, 3), (1, 1), lambda g: g.sum().reshape(1, 1))):
        grad = _some(*full)
        kept = grad.copy()
        _array(f"A grad of shape {full} for an input of shape {shape}: shrink", _ask("shrink", shrink, grad, shape), want(grad))
        assert np.array_equal(grad, kept), "shrink must not change the grad that it gets."


def s15():
    from tensor import Tensor
    for x, y in (((3, 2), (3, 2)), ((3, 2), (2,)), ((3, 1), (1, 4)), ((), (2, 2)), ((2, 3, 2), (3, 1))):
        _op(f"a + b with shapes {x} and {y}", lambda a, b: a + b, [_some(*x), _some(*y, seed=5)], lambda a, b: a + b)
    a = Tensor([1, 2])
    for other in (3, 0.5, _np().array([10.0, 20.0])):
        got = _ask(f"Tensor + {type(other).__name__}", lambda: a + other)
        _array(f"Tensor([1, 2]) + {other}", got.data, [1, 2] + _np().asarray(other))
        assert isinstance(got.inputs[1], Tensor), "The second input should be a Tensor too: tensor(other)."


def s16():
    np = _np()
    from tensor import Tensor

    def made(data, inputs, *factors):
        return Tensor(data, inputs, lambda grad: tuple(grad * f for f in factors))

    def ask(what, end, nodes, want):
        _ask(f"backward for {what}", end.backward)
        for i, (node, w) in enumerate(zip(nodes, want)):
            _array(f"{what}: grad {i}", node.grad, w)
    a, b = Tensor([1, 2]), Tensor([3, 4])
    middle = made([0, 0], [a, b], 2, 3)
    end = made([0, 0], [middle], 5)
    for _ in range(2):
        ask("a and b with slopes 2 and 3, then a slope of 5, for [a, b, middle, end]. Each walk begins with 0", end, [a, b, middle, end], [[10, 10], [15, 15], [5, 5], [1, 1]])
    a = Tensor([1, 2])
    square = made([1, 4], [a, a], 3, 4)
    for inputs, factors in (([square, a], (10, 100)), ([a, square], (100, 10))):
        ask("a is used three times (slopes 3 * 10, 4 * 10 and 100), so its parts add up", made([0, 0], inputs, *factors), [a, square], [[170, 170], [10, 10]])
    a, b = Tensor([1, 2]), Tensor([3, 4])
    same = Tensor([4, 6], [a, b], lambda grad: (grad, grad))
    again = Tensor([5, 8], [same, a], lambda grad: (grad, grad))
    ask("back returns the same array for two inputs. A change in one must not change the other. Grads of [a, b, a + b, end]", again, [a, b, same, again], [[2, 2], [1, 1], [1, 1], [1, 1]])
    small, row = Tensor(3), Tensor([1, 2])
    wide = Tensor([3, 6], [small, row], lambda grad: ((grad * row.data).sum(), grad * 3))
    ask("3 * [1, 2], where each has its own shape. Grads of [the 3, the row, the end]", wide, [small, row, wide], [3, [3, 3], [1, 1]])
    total = Tensor(3, [row], lambda grad: (np.ones(2) * grad,))
    ask("the sum of a row, for [the row, the sum]", total, [row, total], [[1, 1], 1])
    start = node = Tensor(1)
    for _ in range(30):
        node = Tensor(1, [node, node], lambda grad: (grad, grad))
    ask("30 steps where each uses the one before twice. There are 2 ** 30 ways, so do not walk each of them. The first one", node, [start], [2.0 ** 30])
    _chain(20000, Tensor(1), lambda node: Tensor(1, [node], lambda grad: (grad,)), lambda start, end: ask("a chain of 20000 steps", end, [start], [1]))
    one = Tensor(5)
    ask("a single Tensor without inputs", one, [one], [1])
    assert np.array_equal(a.data, [1, 2]), "backward must not change the data."


def s17():
    from tensor import Tensor
    for x, y in (((3, 2), (3, 2)), ((3, 2), (2,)), ((3, 1), (1, 4)), ((), (2, 2)), ((2, 3, 2), (3, 1))):
        _op(f"a * b with shapes {x} and {y}", lambda a, b: a * b, [_some(*x), _some(*y, seed=5)], lambda a, b: a * b)
    _op("[0, 2] * [3, 0]", lambda a, b: a * b, [[0, 2], [3, 0]], lambda a, b: a * b)
    _array("Tensor([1, 2]) * 0.5", _ask("Tensor * 0.5", lambda: Tensor([1, 2]) * 0.5).data, [0.5, 1])
    _array("Tensor([1, 2]) * 3", _ask("Tensor * 3", lambda: Tensor([1, 2]) * 3).data, [3, 6])


def s18():
    np = _np()
    for n in (2, 3, -1, 0.5, 1):
        _op(f"x ** {n}", lambda x: x ** n, [np.abs(_some(2, 3)) + 0.5], lambda x: x ** n)
    for n in (2, 3):
        _op(f"[-1.5, 0, 2, -0.5] ** {n}", lambda x: x ** n, [[-1.5, 0, 2, -0.5]], lambda x: x ** n)


def s19():
    np = _np()
    _op("x.exp()", lambda x: x.exp(), [_some(2, 3)], np.exp)
    _op("x.exp() for one number", lambda x: x.exp(), [1.5], np.exp)
    from tensor import Tensor
    big = _ask("exp", Tensor([-1e9, -20, 60]).exp).data
    _array("exp of [-1e9, -20, 60], divided by [1, e ** -20, e ** 60],", big / np.exp([0, -20, 60]), [0, 1, 1])


def s20():
    from tensor import Tensor
    _op("x.relu()", lambda x: x.relu(), [[[-2, 0.5, 3], [4, -0.1, -7], [9, 200, -90]]], lambda x: x * (x > 0))
    got = Tensor([0.0, 0.0, 2.0]).relu()
    _array("The way back of relu for [0, 0, 2] and a grad of 7", got.back(_np().array([7.0, 7.0, 7.0]))[0], [0, 0, 7], why="At exactly 0 the grad should be 0")


def s21():
    np = _np()
    for shape in ((2, 3), (4,), (2, 3, 2)):
        _op(f"x.sum() of shape {shape}", lambda x: x.sum(), [_some(*shape)], lambda x: x.sum())
        for axis in (0, -1, len(shape) - 1):
            _op(f"x.sum({axis}) of shape {shape}", lambda x: x.sum(axis), [_some(*shape)], lambda x: x.sum(axis, keepdims=True))
    _op("x.sum(1) of shape (3, 3)", lambda x: x.sum(1), [_some(3, 3)], lambda x: np.sum(x, 1, keepdims=True))


def s22():
    for x, y in (((2, 3), (3, 4)), ((3, 3), (3, 3)), ((1, 3), (3, 1)), ((2, 2, 3), (2, 3, 2)), ((2, 2, 3), (3, 2)), ((2, 3), (4, 3, 2)), ((2, 1, 2, 3), (3, 3, 1)), ((2, 3, 2), (1, 2, 3)), ((1, 3, 2), (2, 2, 3))):
        _op(f"a @ b with shapes {x} and {y}", lambda a, b: a @ b, [_some(*x), _some(*y, seed=5)], lambda a, b: a @ b)


    from tensor import Tensor
    got = _ask("Tensor @ array", lambda: Tensor(_some(2, 3)) @ _some(3, 2))
    assert isinstance(got.inputs[1], Tensor), "The second input should be a Tensor too: tensor(other)."


def s23():
    for old, new in (((6,), (2, 3)), ((2, 3), (3, 2)), ((2, 3, 2), (-1, 2)), ((4,), (4,)), ((2, 2), (1, 4, 1))):
        _op(f"shape {old}, reshape{new}", lambda x: x.reshape(*new), [_some(*old)], lambda x: x.reshape(new))


def s24():
    for shape, axes in (((2, 3), (1, 0)), ((2, 3, 4), (1, 2, 0)), ((2, 3, 4), (2, 0, 1)), ((2, 3, 4), (0, 2, 1)), ((2, 2, 2), (1, 2, 0)), ((2, 1, 3, 2), (3, 0, 1, 2))):
        _op(f"shape {shape}, transpose{axes}", lambda x: x.transpose(*axes), [_some(*shape)], lambda x: x.transpose(axes))


def s25():
    np = _np()
    for name, shape, index in (("[1]", (3, 2), 1), ("[:, 1:]", (3, 4), (slice(None), slice(1, None))), ("[[0, 0, 2]]", (3, 2), [0, 0, 2]), ("[[1, 1, 1]]", (3,), [1, 1, 1]),
                               ("[[0, 1, 0], [2, 1, 2]]", (2, 3), ([0, 1, 0], [2, 1, 2])), ("[a table of 2 x 3 numbers]", (4, 2), np.array([[0, 1, 1], [3, 1, 0]])), ("[:, -1]", (2, 3), (slice(None), -1)), ("[:, [0, 0, 1]]", (2, 3), (slice(None), [0, 0, 1]))):
        _op(f"x{name} of shape {shape}", lambda x: x[index], [_some(*shape)], lambda x: x[index])


def s26():
    np = _np()
    from tensor import Tensor, worst_gap
    arrays = [_some(2, 3), _some(3, 2, seed=4), _some(1, 2, seed=5)]
    kept = [a.copy() for a in arrays]
    gap = _ask("worst_gap", worst_gap, lambda t: ((t[0] @ t[1]).exp() * t[2]).sum(), arrays)
    assert isinstance(gap, (float, np.floating)) and 0 <= gap < 1e-5, f"All grads of this function are right, so the gap should be almost 0; got {gap!r}"
    assert all(np.array_equal(a, b) for a, b in zip(arrays, kept)), "worst_gap must not change the arrays."

    def wrong(number, place, amount):
        """The sum of everything, but one grad is wrong by this amount."""
        def f(tensors):
            def back(grad):
                parts = [np.ones(t.shape) * grad for t in tensors]
                parts[number][place] += amount
                return parts
            return Tensor(sum(t.data.sum() for t in tensors), tensors, back)
        return f
    for number, place, amount in ((0, (0, 0), 0.5), (0, (1, 2), -0.25), (1, (2, 1), 3.0), (2, (0, 1), -2.0)):
        got = _ask("worst_gap", worst_gap, wrong(number, place, amount), arrays)
        _near(f"Only the grad at place {place} of array {number} is wrong, by {amount}. worst_gap", float(got), abs(amount), 1e-6)
    steep = lambda t: Tensor(100 * t[0].data.sum(), [t[0]], lambda grad: (110 * np.ones(t[0].shape),))
    _near("The slopes are 100, but the way back says 110. worst_gap", float(worst_gap(steep, [np.ones(2)])), 10, 1e-6)
    _near("For an array that was turned, np.arange(6.0).reshape(2, 3).T, all grads are right. worst_gap",
          float(worst_gap(lambda t: (t[0] * t[0]).sum(), [np.arange(6.0).reshape(2, 3).T])), 0, 1e-6)
    broken = lambda t: Tensor(t[0].data.sum(), [t[0]], lambda grad: (np.array([1.0, np.nan, 1.0]),))
    got = float(worst_gap(broken, [np.ones(3)]))
    assert math.isnan(got), f"One grad is nan, so the gap should be nan too; got {got}. max(1.0, nan) is 1.0, and np.maximum(1.0, nan) is nan"
    _near("One array is never used, and that is no mistake. worst_gap", float(_ask("worst_gap with an array that f does not use", worst_gap, lambda t: t[0].sum(), arrays)), 0, 1e-6)
    seen = []
    worst_gap(lambda t: seen.append(t[0].data.copy()) or t[0].sum(), [np.array([1.0, 2.0])], step=0.25)
    moved = {tuple(x) for x in seen}
    assert moved == {(1, 2), (1.25, 2), (0.75, 2), (1, 2.25), (1, 1.75)}, f"With [1, 2] and step 0.25, f should see each number moved to both sides, and the others in their old place; it saw {sorted(tuple(map(float, m)) for m in moved)}"
    whole = float(worst_gap(lambda t: (t[0] * t[0]).sum(), [np.array([3, 4])]))
    assert whole < 1e-6, f"With whole numbers in the array, [3, 4], the gap should be almost 0 too; got {whole:.7g}. A copy with dtype=float can take a small step, one with whole numbers cannot"


# --- layers.py -------------------------------------------------------------------

def _logs(x):
    np = _np()
    x = x - x.max(-1, keepdims=True)
    return x - np.log(np.exp(x).sum(-1, keepdims=True))


def s27():
    np = _np()
    from layers import log_softmax
    from tensor import Tensor
    for shape in ((4,), (2, 3), (2, 2, 3), (3, 3)):
        _op(f"log_softmax for shape {shape}", log_softmax, [_some(*shape) * 2], _logs)
    with np.errstate(all="ignore"):
        for row, want in (([1000, 0], [0, -1000]), ([-1000, -1000], [-np.log(2)] * 2), ([5000, 5000, 0], [-np.log(2), -np.log(2), -5000 - np.log(2)])):
            got = log_softmax(Tensor([row, [0] * len(row)]))
            _array(f"log_softmax of {row}", got.data[0], want, why="Subtract the largest number of each row first")
            assert np.isfinite(got.back(np.ones(got.shape))[0]).all(), f"The way back for {row} gives numbers that are not finite."


def s28():
    np = _np()
    from layers import fill
    from tensor import Tensor
    mask = np.array([[True, False, False], [False, True, True]])
    for number in (-9, 0, 40):
        _op(f"fill with {number}", lambda x: fill(x, mask, number), [_some(2, 3)], lambda x: np.where(mask, number, x))
    x = Tensor([[1.0, 5.0, 2.0], [5.0, 5.0, 3.0]])
    got = fill(x, mask, 5.0)
    _array("The way back of fill, if x already has the number that you fill in,", got.back(np.ones((2, 3)))[0], ~mask, why="Only the mask decides")
    _array("fill with minus infinity", fill(x, mask, -np.inf).data, np.where(mask, -np.inf, x.data))
    _op("fill, where the same mask is used for each part of a batch,", lambda x: fill(x, mask, -5), [_some(4, 2, 3)], lambda x: np.where(mask, -5, x))


def s29():
    np = _np()
    from layers import surprise
    from tensor import Tensor
    for rows, targets in ((2, [0, 1]), (3, [2, 2, 0]), (1, [3]), (4, [1, 0, 3, 1])):
        numbers = _some(rows, 4, seed=rows)
        for chosen in (targets, np.array(targets)):
            scores = Tensor(numbers.copy())
            got = _ask("surprise", surprise, scores, chosen)
            assert isinstance(got, Tensor), f"surprise should return a Tensor; got {_short(got)}"
            _array(f"surprise for {rows} rows with targets {targets}", got.data, -np.mean([_logs(numbers)[i, t] for i, t in enumerate(targets)]), why="It is one number, so the shape is ()")
            got.backward()
            right = np.eye(4)[targets]
            _array("The grad of the scores after surprise(...).backward()", scores.grad, (np.exp(_logs(numbers)) - right) / rows)


    scores = Tensor([[1000.0, 0.0], [0.0, 0.0]])
    got = _ask("surprise", surprise, scores, [1, 0])
    _array("surprise for the scores [1000, 0] and [0, 0] with targets [1, 0]", got.data, (1000 + np.log(2)) / 2, why="log_softmax can do this")
    (got * 3).backward()
    _array("The grad of the scores after (surprise(...) * 3).backward()", scores.grad, [[1.5, -1.5], [-0.75, 0.75]])


def s30():
    from layers import detach
    from tensor import Tensor
    half = Tensor([0.5, 1.5])
    half.grad = _np().array([7.0, 8.0])
    _array("The data after detach", detach(half).data, [0.5, 1.5])
    _array("The grad of the old one after detach", half.grad, [7, 8], why="Leave the old one as it is")
    a = Tensor([1, 2])
    b = a * 3
    got = _ask("detach", detach, b)
    assert isinstance(got, Tensor) and got is not b, "detach should return a new Tensor."
    _array("The data after detach", got.data, [3, 6])
    assert not got.inputs and got.back is None, f"The new one should have no inputs and no back; got {got.inputs}, {got.back}"
    assert b.inputs and b.back, "The old one must stay as it is."
    (got * a).sum().backward()
    _array("The grad of a, for detach(a * 3) * a at [1, 2]", a.grad, [3, 6], why="Only the second a counts")


def s31():
    np = _np()
    from layers import memory
    from tensor import Tensor
    x, y = Tensor(np.ones((2, 3))), Tensor(np.ones((3, 5)))
    double = x * Tensor(2)
    for name, end, want in (("(x * 2).sum(), with x of 6 numbers,", (x * Tensor(2)).sum(), 7), ("x @ y with 2 x 5 results", x @ y, 10), ("a Tensor without inputs", x, 0), ("x * 2 for 4 numbers in a row", Tensor(np.ones(4)) * Tensor(2), 4),
                            ("d * d, where d = x * 2 was used twice,", double * double, 12), ("((x @ y) + 1).sum()", ((x @ y) + Tensor(1)).sum(), 21)):
        got = _ask("memory", memory, end)
        assert got == want, f"The memory of {name} should be {want}; got {got}"

    def long(start, end):
        got = _ask("memory for a chain of 3000 steps", memory, end)
        assert got == 3000, f"The memory of a chain of 3000 single numbers should be 3000; got {got}"
    _chain(3000, Tensor(0), lambda node: Tensor(0, [node], lambda grad: (grad,)), long)


def s32():
    np = _np()
    from layers import checkpoint, memory
    from tensor import Tensor, order

    def one(t):
        return (t * t).exp() * t

    def two(t, w):
        return ((t @ w).relu() + w[0]).exp()

    def twice(t):
        return (t + t) * t
    for name, f, arrays in (("(t * t).exp() * t", one, [_some(2, 3)]), ("((t @ w).relu() + w[0]).exp()", two, [_some(2, 3), _some(3, 3, seed=8)]), ("(t + t) * t", twice, [_some(4)])):
        grad, given = _some(*f(*map(Tensor, arrays)).shape, seed=9), [Tensor(a.copy()) for a in arrays]
        got = _ask("checkpoint", checkpoint, f, *given)
        plain = [Tensor(a.copy()) for a in arrays]
        full = f(*plain)
        assert isinstance(got, Tensor), f"checkpoint should return a Tensor; got {_short(got)}"
        _array(f"checkpoint of {name}: the data", got.data, full.data)
        assert len(got.inputs) == len(given) and all(a is b for a, b in zip(got.inputs, given)), f"The inputs should be what went in, {_count(len(given), "Tensor")}, so that the walk goes on behind them; got {_short(got.inputs)}"
        assert memory(got) == full.data.size and len(order(got)) == 1 + len(given), f"Only the result should be remembered, {full.data.size} numbers; memory(...) is {memory(got)}"
        (full * grad).sum().backward()
        parts = _ask("back of the checkpoint", got.back, grad)
        assert isinstance(parts, (list, tuple)) and len(parts) == len(given), f"back should return a list with {_count(len(given), "grad")}; got {_short(parts)}"
        for i, (part, x) in enumerate(zip(parts, plain)):
            _array(f"checkpoint of {name}: the grad for input {i}", part, x.grad)
    a, b = Tensor([1, 2]), Tensor([3, 4])
    _ask("backward through a checkpoint that does not use its second input", checkpoint(lambda t, w: t * 2, a, b).sum().backward)
    _array("The grad of an input that f does not use", b.grad, [0, 0])
    calls = []

    def counted(t):
        calls.append(1)
        return t * 2
    x = Tensor([1, 2])
    y = checkpoint(counted, x * 5)
    assert len(calls) == 1, f"Going forward, f should be calculated once; it was {len(calls)} times"
    y.sum().backward()
    assert len(calls) == 2, f"On the way back, f should be calculated once more, so 2 times in all; it was {len(calls)} times. Do not keep the first result with its inputs"
    _array("The grad of x for checkpoint(t * 2) of x * 5", x.grad, [10, 10])
    x = Tensor([1, 2])
    x.grad = np.array([7.0, 7.0])
    checkpoint(one, x).back(np.ones(2))
    _array("back should only return the grads. The grad of the input itself", x.grad, [7, 7], why="Use copies: detach(x)")
    y = checkpoint(one, Tensor([1.0, 2.0]))
    first, second = y.back(np.ones(2))[0], y.back(np.array([2.0, 2.0]))[0]
    _array("back, called again with a grad that is twice as large,", second, 2 * first, why="Calculate it again each time")
    import gc
    import weakref
    inside = []

    def watched(t):
        middle = t * 2
        inside.append(weakref.ref(middle))
        return middle * 3
    y = checkpoint(watched, Tensor([1.0, 2.0]))
    gc.collect()
    assert inside[0]() is None, "What was calculated inside f is still in memory after checkpoint. Keep only the data of the result, not the result itself: back would hold on to it."
    held = []
    checkpoint(lambda t: held.append(t) or t * 2, x * 3)
    assert held[0].inputs == (), "Give f detached inputs, also going forward. Otherwise its inside is remembered."


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 33)]
