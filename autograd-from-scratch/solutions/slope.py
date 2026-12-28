"""
Slopes: if this number grows a little, how much does the result change?

You find them here by trying. It is slow and not exact, but hard to get wrong. So it will
check everything that comes later.
"""


def slope(f, x, step=1e-5):
    """How steep f is at x, seen from a step to each side."""
    return (f(x + step) - f(x - step)) / (2 * step)


def slopes(f, xs):
    """The slope of f(xs) for each number in the list xs, while the others stay as they are."""
    return [slope(lambda x: f(xs[:i] + [x] + xs[i + 1:]), xs[i]) for i in range(len(xs))]
