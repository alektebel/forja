"""What a search costs: work counted, time on the clock, and bytes in memory.

DESIGN DECISION — count the work, or time it?
  Time is what a user feels, but it depends on the machine, the load and, in pure Python,
  on the interpreter: each visited graph node costs a Python loop turn, while NumPy scores
  a whole matrix in one BLAS call. So HNSW can look slower than brute force on the clock
  while doing 20x less work. CHOSEN: both. The work counter (calls to the score function)
  is the honest measure of the algorithm, and the checks assert it; the clock is reported
  next to it by bench.py, never asserted.

DESIGN DECISION — mean or median latency?
  One query that waits for the garbage collector moves the mean. CHOSEN: the median.

DESIGN DECISION — bytes of what?
  Vectors are counted as float32 (4 bytes a number), ids and links as 4-byte integers, as
  an index written in C would store them. Python's own objects are far bigger and say
  nothing about the index.
"""

from statistics import median

FLOAT_BYTES = 4      # a float32
ID_BYTES = 4         # an int32 id or link


def work_per_query(search, queries, k, counted):
    """Mean calls of the counted score function per search(query, k)."""
    counted.calls = 0
    for query in queries:
        search(query, k)
    return counted.calls / len(queries)


def timed(fn, clock):
    """Call fn() once; return (its result, the seconds it took by clock())."""
    start = clock()
    result = fn()
    return result, clock() - start


def median_latency(search, queries, k, clock):
    """The median seconds of one search(query, k), over the queries."""
    return median(timed(lambda: search(q, k), clock)[1] for q in queries)


if __name__ == "__main__":
    import time
    import world
    from exact import dot, scan
    vectors = world.corpus(1000, 16, 10, seed=1)
    qs = world.queries(20, 16, 10, seed=1)
    counted = world.Counted(dot)
    search = lambda q, k: scan(q, vectors, k, counted)
    print("exact scan: work per query", work_per_query(search, qs, 10, counted),
          "median latency %.2f ms" % (1e3 * median_latency(search, qs, 10, time.perf_counter)))
