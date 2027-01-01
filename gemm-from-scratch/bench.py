"""Provided, not an exercise: how fast is each gemm you have written, next to OpenBLAS?

    python3 bench.py            sizes 480 and 960
    python3 bench.py 1920       one size (a multiple of 48, so every version can run it)

Each version runs 3 times after a first call; the best time counts. GFLOP/s = 2 M N K / seconds.
OpenBLAS (through NumPy) runs last: its threads keep spinning for a while after a call, and
would steal the CPU from yours.
"""

import sys
import time

import numpy as np

from build import library, ptr

VERSIONS = [("gemm_naive", 3), ("gemm_ikj", 4), ("gemm_tiled", 6), ("gemm_blocks", 8), ("gemm_avx", 10),
            ("gemm_packed", 12), ("gemm_threads", 13), ("gemm_fast", 16)]


def best(call, times=3):
    call()
    spent = []
    for _ in range(times):
        start = time.perf_counter()
        call()
        spent.append(time.perf_counter() - start)
    return min(spent)


def main(sizes):
    lib = library()
    for n in sizes:
        rng = np.random.default_rng(0)
        A, B = (rng.standard_normal((n, n)).astype(np.float32) for _ in range(2))
        C, panels = np.zeros((n, n), np.float32), np.zeros(n * n, np.float32)
        want = A.astype(np.float64) @ B
        flops = 2.0 * n ** 3
        print(f"\n  {n} x {n} x {n}")
        for name, stage in VERSIONS:
            if name == "gemm_naive" and n > 1000:
                print(f"    {name:<13} skipped: minutes at this size")
                continue
            extra = {"gemm_tiled": [64]}.get(name, [ptr(panels)] if stage >= 12 else [])
            f = getattr(lib, name)
            f(n, n, n, ptr(A), ptr(B), ptr(C), *extra)
            if lib.which_missing():
                print(f"    {name:<13} not written yet")
                continue
            ok = "" if np.allclose(C, want, rtol=1e-4, atol=1e-2) else "   WRONG NUMBERS"
            seconds = best(lambda: f(n, n, n, ptr(A), ptr(B), ptr(C), *extra), 1 if n > 1000 and stage < 9 else 3)
            print(f"    {name:<13} {flops / seconds / 1e9:8.1f} GFLOP/s{ok}")
        seconds = best(lambda: A @ B)
        print(f"    {'OpenBLAS':<13} {flops / seconds / 1e9:8.1f} GFLOP/s   ({lib.threads()} threads)")


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [480, 960])
