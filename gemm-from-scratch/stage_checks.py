"""The checks of each stage: s01() ... s16(). check.py runs them. They import your gemm.c, compiled."""

import os
import pathlib

import numpy as np

os.environ.setdefault("OMP_WAIT_POLICY", "PASSIVE")     # idle threads sleep: only working ones use CPU

from build import BuildError, library, ptr

GARBAGE = 7.5        # C starts full of this, so a function that adds to C instead of setting it is seen


class NotWritten(NotImplementedError):
    pass


def _lib():
    try:
        return library()
    except BuildError as error:
        raise AssertionError(str(error)) from None


def _call(name, *args):
    lib = _lib()
    out = getattr(lib, name)(*args)
    stage = lib.which_missing()
    if stage:
        raise NotWritten(f"stage {stage} is not written yet: {name}() still calls not_written()")
    return out


def _mats(M, N, K, seed):
    """A, B, and C inside a bigger buffer: 2 more rows after it, to see writes past the end."""
    rng = np.random.default_rng(seed)
    A = np.ones((M + 2, K), np.float32)          # rows past the end are 1, so reading them shows
    B = np.ones((K + 2, N), np.float32)
    A[:M], B[:K] = rng.standard_normal((M, K)), rng.standard_normal((K, N))
    return A[:M], B[:K], np.full((M + 2, N), GARBAGE, np.float32)[:M]


def _past_end(name, C):
    after = np.frombuffer((C.base if C.base is not None else C), np.float32)[C.size:]
    assert (after == GARBAGE).all(), f"{name} wrote past the last row of C: stop at row M - 1."


def _close(got, want):
    return np.allclose(got, want, rtol=1e-5, atol=1e-4)


def _where(got, want):
    bad = np.argwhere(~np.isclose(got, want, rtol=1e-5, atol=1e-4))
    if not len(bad):
        return ""
    i, j = bad[0]
    return f" First wrong element: C[{i}][{j}] is {got[i, j]:.4f}, should be {want[i, j]:.4f}."


def _gemm(name, M, N, K, *extra, seed=0):
    A, B, C = _mats(M, N, K, seed)
    _call(name, M, N, K, ptr(A), ptr(B), ptr(C), *extra)
    want = A.astype(np.float64) @ B
    _past_end(name, C)
    if np.allclose(C, want + GARBAGE, rtol=1e-5, atol=1e-3):
        raise AssertionError(f"{name}: C is A @ B plus what was in C before. Set C, do not add to it.")
    assert _close(C, want), f"{name} with M={M}, N={N}, K={K}: wrong numbers.{_where(C, want)}"
    return C


def _block(name, rows, cols):
    """A block at (2, 8) of a bigger C, with lda, ldb, ldc larger than the block."""
    M, N, K, lda = rows + 4, cols + 16, 5, 9
    A, B, C = _mats(M, N, lda, 3)
    want = C.copy()
    want[2:2 + rows, 8:8 + cols] = A[2:2 + rows, :K].astype(np.float64) @ B[:K, 8:8 + cols]
    _call(name, K, _offset(A, 2, 0), lda, _offset(B, 0, 8), N, _offset(C, 2, 8), N)
    assert _close(C[2:2 + rows, 8:8 + cols], want[2:2 + rows, 8:8 + cols]), (
        f"{name}: the {rows} x {cols} block is wrong. Row r of A is at A[r * lda], row k of B at "
        f"B[k * ldb], row r of C at C[r * ldc].{_where(C, want)}")
    outside = np.ones(C.shape, bool)
    outside[2:2 + rows, 8:8 + cols] = False
    assert (C[outside] == GARBAGE).all(), (
        f"{name} wrote outside its {rows} x {cols} block: keep to {rows} rows and {cols} columns.")


def _offset(X, i, j):
    """A pointer to X[i, j] inside X."""
    import ctypes
    from build import F
    return ctypes.cast(X.ctypes.data + (i * X.shape[1] + j) * 4, F)


def _panel(name, width):
    K, N, j = 5, 3 * width, width
    B = np.arange(K * N, dtype=np.float32).reshape(K, N)
    panel = np.full(K * width + 4, -1.0, np.float32)
    _call(name, N, K, ptr(B), ptr(panel), j)
    want = B[:, j:j + width].reshape(-1)
    assert np.array_equal(panel[:K * width], want), (
        f"{name}: the panel should be columns {j} to {j + width - 1} of B, row after row: starts "
        f"{want[:6].tolist()}..., got {panel[:6].tolist()}...")
    assert (panel[K * width:] == -1).all(), f"{name} wrote past K * {width} numbers."


def s01():
    got = _call("at", 2, 3, 5)
    assert got == 13, f"at(2, 3, 5): row 2 starts after 2 rows of 5, so 10, plus column 3: 13. Got {got}."
    assert _call("at", 0, 0, 9) == 0 and _call("at", 4, 0, 1) == 4, "at(0, 0, 9) is 0; at(4, 0, 1) is 4."


def s02():
    x = np.ones(7, np.float32)
    _call("zero", ptr(x), 5)
    assert x[:5].tolist() == [0.0] * 5, f"zero(x, 5): the first 5 must be 0; got {x[:5].tolist()}."
    assert x[5:].tolist() == [1.0, 1.0], "zero(x, 5) changed x[5] or x[6]: only n numbers."


def s03():
    _gemm("gemm_naive", 5, 7, 3)
    _gemm("gemm_naive", 1, 1, 9, seed=1)


def s04():
    _gemm("gemm_ikj", 5, 7, 3)
    _gemm("gemm_ikj", 6, 2, 11, seed=1)


def s05():
    M, N, K = 7, 8, 5
    A, B, C = _mats(M, N, K, 2)
    want = C.astype(np.float64)
    want[5:7, 3:6] += A[5:7, 1:4].astype(np.float64) @ B[1:4, 3:6]
    _call("tile", M, N, K, ptr(A), ptr(B), ptr(C), 5, 3, 1, 3)
    _past_end("tile", C)
    assert _close(C, want), (
        "tile(i0=5, j0=3, k0=1, size=3) on a 7 x 8 result: rows 5 and 6 only (the matrix ends), "
        f"columns 3 to 5, k from 1 to 3, ADDED to what is in C.{_where(C, want)}")


def s06():
    _gemm("gemm_tiled", 10, 13, 9, 4)
    _gemm("gemm_tiled", 8, 8, 8, 8, seed=1)
    _gemm("gemm_tiled", 3, 5, 2, 16, seed=2)


def s07():
    _block("block_4x8", 4, 8)


def s08():
    _gemm("gemm_blocks", 8, 16, 5)
    _gemm("gemm_blocks", 4, 24, 1, seed=1)


def _avx():
    assert _lib().has_avx2(), "This CPU has no AVX2 and FMA: stages 9 to 16 need them."


def s09():
    _avx()
    _block("block_avx", 4, 8)


def s10():
    _avx()
    _gemm("gemm_avx", 8, 16, 5)
    _gemm("gemm_avx", 12, 8, 3, seed=1)


def s11():
    _panel("pack", 8)


def _packed(name, M, N, K, width, seed=0):
    panels = np.zeros(K * N, np.float32)
    C = _gemm(name, M, N, K, ptr(panels), seed=seed)
    B = _mats(M, N, K, seed)[1]
    want = np.concatenate([B[:, j:j + width].reshape(-1) for j in range(0, N, width)])
    assert np.array_equal(panels, want), (
        f"{name} gave the right numbers, but panels is not all of B packed: the panel of columns j to "
        f"j + {width - 1} goes to panels[j * K]. Pack every panel first, then read B from them.")
    return C


def s12():
    _avx()
    _packed("gemm_packed", 8, 24, 7, 8)
    _packed("gemm_packed", 4, 8, 2, 8, seed=1)


def s13():
    _avx()
    _packed("gemm_threads", 8, 24, 7, 8)
    lib = _lib()
    if lib.threads() < 2 or not pathlib.Path("/proc/self/task").exists():
        return
    n = 768
    A, B, C = _mats(n, n, n, 4)
    panels = np.zeros(n * n, np.float32)
    before = _cpu_by_thread()
    for _ in range(2):
        _call("gemm_threads", n, n, n, ptr(A), ptr(B), ptr(C), ptr(panels))
    after = _cpu_by_thread()
    busy = sum(after[t] - before.get(t, 0) > 2e6 for t in after)
    assert busy >= 2, (
        f"gemm_threads worked in {busy} thread, with {lib.threads()} available: the blocks are not "
        "shared out. #pragma omp parallel for on the line above the loop over j.")


def _cpu_by_thread():
    """Nanoseconds of CPU each thread of this process has used (Linux)."""
    out = {}
    for task in pathlib.Path("/proc/self/task").iterdir():
        try:
            out[task.name] = int((task / "schedstat").read_text().split()[0])
        except (OSError, ValueError):
            pass
    return out


def s14():
    _avx()
    _block("block_6x16", 6, 16)


def s15():
    _panel("pack16", 16)


def s16():
    _avx()
    _packed("gemm_fast", 12, 32, 9, 16)
    _packed("gemm_fast", 6, 16, 1, 16, seed=1)


CHECKS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16]
