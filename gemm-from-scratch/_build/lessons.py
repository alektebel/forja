"""Writes ../lessons.json. The `example` of a C stage is a line of C and what it gives."""

import json
import pathlib

L = []


def a(target, title, context, task, example, predict, h1, h2):
    L.append({"id": len(L) + 1, "file": "gemm.c", "title": title, "target": target, "optional": False,
              "tags": ["gemm"], "context": context, "task": task, "example": example.strip("\n"),
              "predict": predict, "hints": [h1, h2]})


a("at", "Where a number lives",
  "A matrix in memory is one long row of numbers. Row-major: row 0 first, then row 1. Every function here uses this.",
  "Return the position of element (i, j) in a row-major matrix with `cols` columns: i * cols + j.",
  "at(2, 3, 5)   // 13: two rows of 5, then 3 more",
  "In a 1000 x 1000 matrix, how far apart in memory are (0, 0) and (1, 0)?",
  "Rows come one after the other.", "One line.")
a("zero", "Start from nothing",
  "Every gemm_* sets C, it does not add to it. The faster ones add up pieces, so first C must be all zero.",
  "Set x[0] to x[n - 1] to 0.0f. Nothing past n.",
  "float x[3] = {1, 2, 3}; zero(x, 2);   // {0, 0, 3}",
  "Why not rely on C being zero already?",
  "A for loop.", "memset(x, 0, n * sizeof(float)) also works for floats: 0.0f is all zero bits.")
a("gemm_naive", "Three loops",
  "C[i][j] is the sum over k of A[i][k] * B[k][j]: 2 M N K operations. This is the baseline every faster version must agree with.",
  "For each i and j: sum A[at(i, k, K)] * B[at(k, j, N)] over k, then store the sum in C[at(i, j, N)].",
  "gemm_naive(1, 1, 2, (float[]){1, 2}, (float[]){3, 4}, C);   // C[0] = 1*3 + 2*4 = 11",
  "The inner loop reads B down a column: each number N floats after the last. What does the cache think of that?",
  "The sum is a local float, set to 0 for each (i, j).", "A has K columns, B has N, C has N.")
a("gemm_ikj", "Change the order",
  "The same additions in the order i, k, j: now the inner loop walks along a row of B and a row of C, one float after the other. The compiler can use vector instructions on it.",
  "zero(C, M * N). For i, then k: a = A[at(i, k, K)], and for every j: C[at(i, j, N)] += a * B[at(k, j, N)].",
  "// same C as gemm_naive, about 10 times faster at 512 x 512",
  "Not one multiplication fewer. Where does the speed come from?",
  "Take a out of the inner loop.", "C is added to: it must start at zero.")
a("tile", "One tile",
  "At 1024 x 1024, a row of B no longer stays in cache until it is used again. Work in tiles small enough to stay there.",
  "For i from i0, k from k0, j from j0, each for at most `size` and not past M, K, N: C[i][j] += A[i][k] * B[k][j], in the order i, k, j.",
  "tile(M, N, K, A, B, C, 0, 0, 0, 64);   // adds the top-left 64 x 64 x 64 piece",
  "A tile at the last rows of the matrix is shorter. What breaks if you forget that?",
  "iend = the smaller of i0 + size and M; the same for j and k.", "The loops of gemm_ikj, between bounds.")
a("gemm_tiled", "All the tiles",
  "The result is the sum of every tile. The order i0, k0, j0 reuses a tile of A across a row of tiles of B.",
  "zero(C, M * N), then for i0, k0, j0 in steps of size: tile(M, N, K, A, B, C, i0, j0, k0, size).",
  "gemm_tiled(M, N, K, A, B, C, 64);",
  "Which size should you try first, and why not 1000?",
  "Three loops, steps of size.", "The tile function already stops at the edges.")
a("block_4x8", "Keep the sums in registers",
  "Each number of C loaded and stored once per k costs memory traffic. Compute a 4 x 8 block in 32 local sums across all of k, and store it once. lda, ldb, ldc say how far apart rows are.",
  "float acc[4][8] = {{0}}. For each k, row r, column c: acc[r][c] += A[r * lda + k] * B[k * ldb + c]. Then copy each acc[r] to C[r * ldc].",
  "block_4x8(K, &A[at(i, 0, K)], K, &B[j], N, &C[at(i, j, N)], N);",
  "32 sums fit in the registers of an AVX2 CPU as 4 vectors of 8. Will the compiler see that?",
  "memcpy(&C[r * ldc], acc[r], sizeof acc[r])", "A points at row i, B at column j: the block starts at 0 in both.")
a("gemm_blocks", "All the blocks",
  "C is made of 4 x 8 blocks when M is a multiple of 4 and N of 8. (Edges are left out on purpose: they are more code, not a new idea.)",
  "For i in steps of 4 and j in steps of 8: block_4x8(K, &A[at(i, 0, K)], K, &B[j], N, &C[at(i, j, N)], N).",
  "// the same C as gemm_naive",
  "Measure it with bench.py. Faster or slower than gemm_ikj, and why?",
  "Two loops.", "lda is K, ldb and ldc are N.")
a("block_avx", "Say it yourself: AVX2",
  "The compiler did not turn the 32 sums into 4 registers. Write them: __m256 holds 8 floats, _mm256_fmadd_ps(a, b, c) is a * b + c on all 8 in one instruction.",
  "acc[4] of __m256, zero. For each k: b = _mm256_loadu_ps(&B[k * ldb]); each row r: acc[r] = fmadd(_mm256_set1_ps(A[r * lda + k]), b, acc[r]). Store each acc[r] at C[r * ldc].",
  "// the same block as block_4x8",
  "Per k: one load of B, four broadcasts of A, four fmadds. What limits it now?",
  "_mm256_setzero_ps() for the zeros.", "_mm256_storeu_ps(&C[r * ldc], acc[r])")
a("gemm_avx", "All the AVX blocks",
  "gemm_blocks with the new block. At 512 it flies. At 1024, reading 8 floats from rows N floats apart touches a new page each k.",
  "As gemm_blocks, calling block_avx.",
  "// the same C; bench.py: compare 512 and 1024",
  "Why would the same code be 5 times slower per operation at 1024 than at 512?",
  "Copy gemm_blocks.", "Change one name.")
a("pack", "Copy once, read many times",
  "The block reads 8 columns of B, far apart. Copy them once into a small panel where they are side by side, and every block down the rows reads it from cache.",
  "For each k: copy B[at(k, j, N)] .. the next 7 into panel[k * 8] .. the next 7.",
  "pack(N, K, B, panel, 16);   // panel = columns 16 to 23 of B, row after row",
  "The copy costs K * 8 loads and stores. How many times is the panel then read?",
  "memcpy of 8 floats per row.", "The panel has 8 numbers per row.")
a("gemm_packed", "Use the panel",
  "For each 8 columns: pack, then go down all the rows with block_avx reading the panel. Its rows are 8 apart, not N.",
  "For j in steps of 8: pack(N, K, B, panel, j); for i in steps of 4: block_avx(K, &A[at(i, 0, K)], K, panel, 8, &C[at(i, j, N)], N).",
  "gemm_packed(M, N, K, A, B, C, panel);   // panel: K * 8 floats",
  "At 512 it is hardly faster than gemm_avx. At 1024?",
  "ldb is 8 now.", "Pack before the loop over i.")
a("gemm_threads", "Every core",
  "Blocks in different rows never touch the same C. Share the loop over i among threads with OpenMP: one line.",
  "gemm_packed, with #pragma omp parallel for on the line above the loop over i. Pack before it, by one thread.",
  "// 4 cores: about 3 times gemm_packed",
  "Why put the pragma on the loop over i, not over j?",
  "The pragma goes on the line just above a for.", "The panel is shared: every thread only reads it.")
a("block_6x16", "A bigger block",
  "AVX2 has 16 registers. A 6 x 16 block uses 12 for sums and 2 for B: each load of B now serves 6 rows, and each broadcast of A 2 vectors.",
  "acc[6][2] of __m256, zero. For each k: b0, b1 = the 16 floats at B[k * ldb]; each row r: a = set1(A[r * lda + k]); acc[r][0] += a * b0, acc[r][1] += a * b1. Store all.",
  "// the same numbers as two block_avx side by side, for 6 rows",
  "Why 6 x 16 and not 8 x 16?",
  "b1 is _mm256_loadu_ps(&B[k * ldb + 8]).", "Store acc[r][1] at C[r * ldc + 8].")
a("pack16", "A wider panel",
  "The bigger block reads 16 columns at a time.",
  "As pack, with 16 columns: columns j to j + 15 of B into a K x 16 panel.",
  "pack16(N, K, B, panel, 0);",
  "The panel is K * 16 * 4 bytes. At K = 1024, does it fit in L1 (48 KB)? In L2?",
  "Change 8 to 16.", "memcpy of 16 floats.")
a("gemm_fast", "Fast",
  "Put it all together: 16-wide panels, 6 x 16 blocks, threads. M a multiple of 6, N of 16.",
  "As gemm_threads, with pack16, steps of 16 for j, steps of 6 for i, block_6x16 and ldb 16.",
  "gemm_fast(M, N, K, A, B, C, panel);   // panel: K * 16 floats",
  "bench.py shows OpenBLAS still faster. What does it do that you do not?",
  "Copy gemm_threads.", "Three numbers change: 8, 4 and the names.")

(pathlib.Path(__file__).parent.parent / "lessons.json").write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(len(L))
