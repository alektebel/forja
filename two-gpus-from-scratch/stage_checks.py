"""One check per stage. Reading this file gives the answers away: try the stage first.

No torch and no GPU here: a pretend GPU and a pretend peer, written without your code.
"""

import inspect
import math


# --- helpers, written without your code -------------------------------------------

class _GPU:
    """Work waits until sync(); the clock moves only then."""

    def __init__(self, costs=()):
        self.now, self.waiting, self.costs, self.calls = 0.0, 0.0, list(costs), 0

    def work(self):
        self.calls += 1
        self.waiting += self.costs.pop(0) if self.costs else 1.0

    def sync(self):
        self.now, self.waiting = self.now + self.waiting, 0.0

    def clock(self):
        return self.now


class _Peer:
    """Records what you do. The other side sends back `answer` when you receive."""

    def __init__(self, answer):
        self.answer, self.done, self.sent = answer, [], []

    def send(self, x):
        self.done.append("send")
        self.sent.append(list(x))

    def recv(self, x):
        self.done.append("recv")
        x[:] = self.answer
        return x


def _near(got, want, what, tol=1e-9):
    assert isinstance(got, (int, float)) and not isinstance(got, bool), f"{what}: return a number; got {got!r}"
    assert math.isclose(got, want, rel_tol=tol, abs_tol=tol), f"{what} should be {want:.6g}; got {got:.6g}"


# --- timing.py ----------------------------------------------------------------------

def s01():
    from timing import elapsed
    gpu = _GPU([3.0])
    got = elapsed(gpu.work, gpu.sync, gpu.clock)
    assert got != 0, "0 seconds: the clock stopped before the GPU did the work. sync() after work()."
    _near(got, 3.0, "Work of 3 seconds")
    gpu = _GPU([5.0, 2.0])
    gpu.work()                                 # someone else's work, still in the queue
    got = elapsed(gpu.work, gpu.sync, gpu.clock)
    assert got != 7.0, "7 seconds: 5 of them were work that was there before. sync() before you start the clock."
    _near(got, 2.0, "Work of 2 seconds, after 5 seconds of older work")
    assert gpu.calls == 2, f"Call work() once; it was called {gpu.calls - 1} times."


def s02():
    from timing import timed
    gpu = _GPU([50.0, 40.0, 3.0, 9.0, 4.0, 5.0, 4.0])
    got = timed(gpu.work, gpu.sync, gpu.clock)
    assert gpu.calls == 7, f"2 warm-up calls and 5 that count: 7 calls of work(); got {gpu.calls}"
    assert got not in (22.0, 50.0), "The first two calls are the warm-up: they do not count."
    assert got != 5.0, "5.0 is the mean of the five. Take the median: one slow call must not move it."
    _near(got, 4.0, "The median of 3, 9, 4, 5 and 4")
    gpu = _GPU([1.0, 6.0, 2.0, 8.0])
    _near(timed(gpu.work, gpu.sync, gpu.clock, repeats=4, warmup=0), 4.0,
          "No warm-up, 4 repeats of 1, 6, 2, 8: the median of an even count is the mean of the two in the middle")


# --- link.py ------------------------------------------------------------------------

def s03():
    from link import echo
    peer = _Peer([7, 8])
    x = [1, 2]
    got = echo(peer, x, True)
    assert peer.done == ["send", "recv"], f"The first one sends, then receives; you did {peer.done}"
    assert peer.sent == [[1, 2]] and got == [7, 8], f"It sends x and returns what came back; returned {got!r}"
    peer = _Peer([7, 8])
    got = echo(peer, [0, 0], False)
    assert peer.done == ["recv", "send"], (
        f"The second one receives first, or both send at once and nobody listens; you did {peer.done}")
    assert peer.sent == [[7, 8]] and got == [7, 8], (
        f"The second one sends back what it received, and returns it; it sent {peer.sent}")


def s04():
    from link import fit_link
    got = fit_link([0, 10, 20], [5.0, 7.0, 9.0])
    assert isinstance(got, tuple) and len(got) == 2, f"Return (alpha, beta); got {got!r}"
    _near(got[0], 5.0, "On the line 5 + 0.2 n, alpha")
    _near(got[1], 0.2, "On the line 5 + 0.2 n, beta")
    alpha, beta = fit_link([0, 10, 20, 30], [1.0, 2.0, 4.0, 4.0])
    _near(beta, 0.11, "For the points (0, 1) (10, 2) (20, 4) (30, 4), beta")
    _near(alpha, 1.1, "For the same points, alpha: the line goes through the mean point (15, 2.75)")
    try:
        fit_link([8, 8], [1.0, 2.0])
    except ValueError:
        pass
    except ZeroDivisionError:
        raise AssertionError("Two messages of the same size: raise ValueError, with a reason, not ZeroDivisionError")
    else:
        raise AssertionError("Messages all of one size give no slope: raise ValueError")


def s05():
    from link import half_size
    _near(half_size(20e-6, 1 / 10e9), 200e3, "alpha 20 us and 10 GB/s")
    alpha, beta = 3.0, 0.5
    n = half_size(alpha, beta)
    _near(n / (alpha + beta * n), 1 / beta / 2, "At that size, the bandwidth n / time is half of 1 / beta")


# --- collective.py --------------------------------------------------------------------

def s06():
    from collective import ring_time
    _near(ring_time(1000, 2, 1.0, 0.01), 2 * (1.0 + 5.0), "Two ranks, 1000 bytes: 2 steps of 500 bytes each")
    _near(ring_time(1200, 4, 1.0, 0.01), 6 * (1.0 + 3.0), "Four ranks: 6 steps, each with 1200 / 4 bytes")
    _near(ring_time(1200, 1, 1.0, 0.01), 0.0, "One rank has nobody to talk to: 0 seconds")


def s07():
    from collective import bus_bandwidth
    _near(bus_bandwidth(8e9, 1.0, 2), 8e9, "Two ranks: 2 (p - 1) / p is 1, so busbw is bytes / seconds")
    _near(bus_bandwidth(8e9, 2.0, 4), 6e9, "Four ranks, 8 GB in 2 s: 4 GB/s times 2 * 3 / 4")
    _near(bus_bandwidth(1e6, 0.5, 8), 1e6 / 0.5 * 14 / 8, "Eight ranks: times 14 / 8")


def s08():
    from collective import through_host
    _near(through_host(100, 10, 20, 1), 10 + 5, "One chunk: first all the way down, then all the way up")
    _near(through_host(100, 10, 20, 4), 2.5 + 1.25 + 3 * 2.5, (
        "Four chunks of 25 bytes: the first goes down (2.5) and up (1.25). Each other one adds the "
        "slower copy, 2.5, because both copies run at once"))
    _near(through_host(100, 20, 10, 4), 1.25 + 2.5 + 3 * 2.5, "The same when the way up is the slow one")


# --- speed.py -------------------------------------------------------------------------

def s09():
    from speed import matmul_rate
    _near(matmul_rate(1000, 2.0), 1e9, "1000 x 1000 by 1000 x 1000 has 2e9 operations: a multiply and an add")
    _near(matmul_rate(4096, 0.01), 2 * 4096 ** 3 / 0.01, "4096 in 10 ms")


def s10():
    from speed import shares
    got = shares([16, 8], 24)
    assert list(got) == [16, 8], f"16 GB and 8 GB, 24 layers: [16, 8]; got {got!r}"
    got = shares([1.2, 1.0], 10)
    assert list(got) == [5, 5], (
        f"Exactly 5.45 and 4.55: both get 5 and 4 first, and the one left goes to the larger "
        f"remainder, 0.55. Got {got!r}")
    got = shares([1, 1, 1], 10)
    assert list(got) == [4, 3, 3], f"10 into three equal parts: the one left goes to the first; got {got!r}"
    for weights, total in (([3, 3, 1], 5), ([1, 2], 0), ([5], 7)):
        got = shares(weights, total)
        assert sum(got) == total and all(isinstance(g, int) for g in got), (
            f"shares({weights}, {total}) must be whole pieces that add up to {total}; got {got!r}")


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 11)]
assert all(not inspect.iscoroutinefunction(c) for c in CHECKS)
