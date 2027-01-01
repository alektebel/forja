"""Provided, not an exercise: compile gemm.c with harness.c into a library and load it.

    FLAGS are the flags of every build: -O3 -march=native for your CPU's vector units, -fopenmp
    for threads, and -fno-semantic-interposition so that small functions like at() are inlined
    into the loops that call them (without it, a shared library may not inline them).
"""

import ctypes
import hashlib
import pathlib
import subprocess
import tempfile

HERE = pathlib.Path(__file__).parent
FLAGS = ["-O3", "-march=native", "-fopenmp", "-fno-semantic-interposition", "-shared", "-fPIC", "-std=c11"]
F = ctypes.POINTER(ctypes.c_float)
_cache = {}


class BuildError(Exception):
    pass


def library(folder=HERE):
    """The compiled gemm.c of `folder`, built again only when a source changed."""
    import sys
    if sys.platform == "emscripten":
        raise BuildError("This course compiles C with gcc, which a browser cannot run. Work on your "
                         "computer: git clone https://github.com/alektebel/forja, then "
                         "cd forja/gemm-from-scratch and python3 check.py")
    folder = pathlib.Path(folder)
    sources = [folder / "gemm.c", HERE / "harness.c"]
    key = hashlib.sha1(b"".join(p.read_bytes() for p in sources + [HERE / "gemm.h"])).hexdigest()[:16]
    if key not in _cache:
        out = pathlib.Path(tempfile.gettempdir()) / f"forja-gemm-{key}.so"
        if not out.exists():
            done = subprocess.run(["gcc", *FLAGS, f"-I{HERE}", "-o", str(out), *map(str, sources)],
                                  capture_output=True, text=True)
            if done.returncode:
                raise BuildError("gemm.c does not compile:\n" + done.stderr.strip()[-1500:])
        _cache[key] = _typed(ctypes.CDLL(str(out)))
    return _cache[key]


def _typed(lib):
    i, p = ctypes.c_int, F
    three = [i, i, i, p, p, p]
    block = [i, p, i, p, i, p, i]
    for name, args, res in (("at", [i, i, i], i), ("zero", [p, i], None), ("gemm_naive", three, None),
                            ("gemm_ikj", three, None), ("tile", three + [i, i, i, i], None),
                            ("gemm_tiled", three + [i], None), ("block_4x8", block, None),
                            ("gemm_blocks", three, None), ("block_avx", block, None), ("gemm_avx", three, None),
                            ("pack", [i, i, p, p, i], None), ("gemm_packed", three + [p], None),
                            ("gemm_threads", three + [p], None), ("block_6x16", block, None),
                            ("pack16", [i, i, p, p, i], None), ("gemm_fast", three + [p], None),
                            ("which_missing", [], i), ("has_avx2", [], i), ("threads", [], i)):
        f = getattr(lib, name)
        f.argtypes, f.restype = args, res
    return lib


def ptr(array):
    """A float32 C-contiguous NumPy array as a float *."""
    assert array.dtype.name == "float32" and array.flags["C_CONTIGUOUS"]
    return array.ctypes.data_as(F)
