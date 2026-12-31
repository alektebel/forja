"""
Timing work on a GPU, without lying to yourself.

A GPU call returns before the GPU has done the work. A timer around it measures how long it took
to put the work in the queue: often a thousand times too little. And the first calls are slow
for other reasons (kernels are chosen and compiled, memory is found).

DESIGN DECISION — the mean or the median?
  The mean, of all calls: the first, slow ones, and a hiccup of the system, move it.
  CHOSEN: throw away a few warm-up calls, then the median of the rest. The median does not
  care about one slow call. (The minimum is what nccl-tests and many papers would show you
  instead: the best the hardware can do, not what you will usually get.)
"""

from statistics import median


def elapsed(work, sync, clock):
    """Seconds that work() takes on the GPU: wait for the queue, start the clock, work, wait."""
    sync()
    start = clock()
    work()
    sync()
    return clock() - start


def timed(work, sync, clock, repeats=5, warmup=2):
    """The median of `repeats` times of work(), after `warmup` calls that do not count."""
    for _ in range(warmup):
        work()
    return median(elapsed(work, sync, clock) for _ in range(repeats))


if __name__ == "__main__":
    from devices import FakeGPU
    gpu = FakeGPU()
    costs = iter([9.0, 9.0, 1.0, 1.2, 7.0, 1.1, 1.0])
    work = lambda: gpu.job(next(costs))()
    print("median of 5, after 2 slow first calls:", timed(work, gpu.sync, gpu.clock))
