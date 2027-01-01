# GEMM From Scratch

One matrix multiplication, `C = A @ B`, in C. You start with three loops and make it faster
one change at a time, each change one function, each measured. The last version is a few times
slower than OpenBLAS; the README says where the rest of the gap is.

```
python3 check.py          # compiles your gemm.c and runs the first stage not passing
python3 check.py 9        # one stage
python3 bench.py          # every version you have written, in GFLOP/s, next to OpenBLAS
```

Needs Linux, gcc with OpenMP, NumPy, and an x86-64 CPU with AVX2 and FMA (Intel since 2013,
AMD since 2015). Stages 1 to 8 run on any CPU gcc compiles for; 9 to 16 need AVX2.

## The stages

| Stage | Function | One change |
|---|---|---|
| 1 | `at` | Row-major: element (i, j) is at `i * cols + j` |
| 2 | `zero` | C starts at zero |
| 3 | `gemm_naive` | Three loops: the baseline every other version must agree with |
| 4 | `gemm_ikj` | The loop order i, k, j: the inner loop walks along rows, the compiler vectorizes it |
| 5 | `tile` | One tile of the product, stopping at the edges |
| 6 | `gemm_tiled` | All the tiles: work that stays in cache |
| 7 | `block_4x8` | A 4 x 8 block of C kept in 32 local sums across all of k |
| 8 | `gemm_blocks` | C by blocks |
| 9 | `block_avx` | The same block, said in AVX2: 4 registers of 8, fused multiply-add |
| 10 | `gemm_avx` | C by AVX blocks |
| 11 | `pack` | Copy 8 columns of B into a panel where they sit side by side |
| 12 | `gemm_packed` | Pack all of B once, read the panels |
| 13 | `gemm_threads` | OpenMP: the panels shared out among the cores |
| 14 | `block_6x16` | A 6 x 16 block: 12 sums and 2 loads of B per k, each load serving 6 rows |
| 15 | `pack16` | Panels 16 wide |
| 16 | `gemm_fast` | Everything together |

## How the checks work

`check.py` compiles your `gemm.c` with `harness.c` into a library (`build.py`) and calls each
function from Python with ctypes, comparing to NumPy in float64. A function you have not written
still calls `not_written(n)`, and the check says so. Things the checks look for besides the
numbers: C set and not added to; nothing written past the last row of C (C has guard rows);
`lda`, `ldb`, `ldc` honoured (the block test uses an A wider than the block reads); the panels
really holding all of B; and, at stage 13, more than one thread doing work, read from
`/proc/self/task/*/schedstat` rather than timed, so a busy machine does not fail it.

`validate_course.py` checks the course: the solution passes, the template stops at stage 1,
and 32 planted bugs are each caught at their own stage while 3 other correct versions pass.

## Design decisions

- **Set C, do not add.** Every `gemm_*` overwrites C, so any leftover in C is a bug the
  checks can see: C starts full of 7.5.
- **Dimensions that divide.** From stage 8 on, M and N must be multiples of the block (4 x 8,
  then 6 x 16). Edges are more code, not a new idea; a real library handles them with a slower
  path or padding.
- **Pack all of B at once.** Simpler than packing one panel at a time, and it lets one OpenMP
  region share the panels out. It costs K x N more floats; OpenBLAS packs pieces sized to the
  caches instead.
- **Panels shared among threads, not rows.** A first version opened a parallel region for each
  panel; with 120 regions for one product, the cost of starting and joining them, and of
  threads the OS did not schedule in time, dominated on a busy machine.
- **`-fno-semantic-interposition`.** In a shared library gcc may not inline `at()` into the
  loops that call it, because another library could replace it. Without this flag `gemm_ikj`
  was 17 times slower, and the lesson of stage 4 disappeared.

## Measured

On the machine the course was written on (4 cores of a Xeon at 2.3 GHz with AVX-512; gcc 13),
960 x 960 x 960, best of 3. Single-threaded versions were measured while other jobs shared the
machine, so they are a little low; the threaded ones come from a quieter moment, and are the
numbers most likely to differ on yours.

| version | GFLOP/s | what changed |
|---|---|---|
| `gemm_naive` | 1.7 | baseline |
| `gemm_ikj` | 14.3 | loop order: 8 times faster, not one multiplication fewer |
| `gemm_tiled` (64) | 25.3 | stays in cache at this size |
| `gemm_blocks` | 4.3 | **slower**: the compiler kept the 32 sums in memory, not registers |
| `gemm_avx` | 20.2 | the same block in AVX2 by hand; 55 at 480, where B's rows fit the cache |
| `gemm_packed` | 52.9 | panels: the block reads B 8 floats apart, not N |
| `gemm_threads` | 224 | 4 cores |
| `gemm_fast` | 374 | 6 x 16 blocks |
| OpenBLAS | 682 | AVX-512, assembly kernels, blocking for every cache |

Two results worth a second look. Stage 8 makes the program slower, because writing the sums in a
local array did not put them in registers: that is what stage 9 is for. And `gemm_avx` is fast at
480 and slow at 960 with the same code, because its reads of B jump N floats each time; packing
(stage 12) is what makes the speed stop depending on N.

## What this does not do

- **No K blocking.** The panel and the rows of A are read for all of K at once. For large K
  they fall out of L1 and L2; OpenBLAS cuts K into pieces that fit.
- **No AVX-512.** Many CPUs lack it, and the point is made with AVX2. OpenBLAS uses it where it
  exists, with twice the width.
- **No hand-scheduled kernel.** OpenBLAS's kernels are in assembly, with prefetches and the
  order of instructions chosen for each CPU.
- **Edges.** See above.

## Next: the GPU

The same ladder in CUDA on your own cards, from one thread per element to shared-memory tiles,
register blocking, vector loads and tensor cores, against cuBLAS. It cannot be checked in a
container without a GPU, so its checks will run on your machine.
