/*
 * GEMM from scratch, on the CPU: C = A @ B, from three loops to a few percent of OpenBLAS.
 *
 * All matrices are float, row-major: A is M x K, B is K x N, C is M x N. Element (i, j) of a
 * matrix with `cols` columns is at [i * cols + j]. Every gemm_* sets C, it does not add to it.
 */

#include <immintrin.h>
#include <string.h>
#include "gemm.h"

/* 1. Where element (i, j) lives. */
int at(int i, int j, int cols) {
    not_written(1);
    return 0;
}

/* 2. Set all n numbers to 0. */
void zero(float *x, int n) {
    not_written(2);
}

/* 3. Three loops: i, j, then the sum over k. */
void gemm_naive(int M, int N, int K, const float *A, const float *B, float *C) {
    not_written(3);
}

/* 4. The same sums, loops in the order i, k, j: the inner loop walks along a row of B and of C. */
void gemm_ikj(int M, int N, int K, const float *A, const float *B, float *C) {
    not_written(4);
}

/* 5. C[i0.., j0..] += A[i0.., k0..] @ B[k0.., j0..] for one tile of at most `size` in each
 *    direction; the tile stops at the edge of the matrix. */
void tile(int M, int N, int K, const float *A, const float *B, float *C, int i0, int j0, int k0, int size) {
    not_written(5);
}

/* 6. Zero C, then every tile of size x size x size, in the order i0, k0, j0. */
void gemm_tiled(int M, int N, int K, const float *A, const float *B, float *C, int size) {
    not_written(6);
}

/* 7. One 4 x 8 block of C, kept in 32 local sums for the whole loop over k.
 *    A points at the block's first row (lda numbers per row), B at its first column (ldb per row),
 *    C at its first element (ldc per row). */
void block_4x8(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc) {
    not_written(7);
}

/* 8. C by 4 x 8 blocks. M must be a multiple of 4 and N of 8. */
void gemm_blocks(int M, int N, int K, const float *A, const float *B, float *C) {
    not_written(8);
}

/* 9. The same block with AVX2: one 8-wide register per row of the block, fused multiply-add. */
void block_avx(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc) {
    not_written(9);
}

/* 10. gemm_blocks with block_avx. */
void gemm_avx(int M, int N, int K, const float *A, const float *B, float *C) {
    not_written(10);
}

/* 11. Copy columns j .. j + 7 of B into a K x 8 panel, row after row. */
void pack(int N, int K, const float *B, float *panel, int j) {
    not_written(11);
}

/* 12. Pack all of B first: the panel of columns j .. j + 7 goes to panels[j * K]. Then, for each
 *     panel, block_avx down all the rows, reading B from the panel. panels: K * N floats. */
void gemm_packed(int M, int N, int K, const float *A, const float *B, float *C, float *panels) {
    not_written(12);
}

/* 13. gemm_packed, with the panels shared out among threads: each writes its own columns of C. */
void gemm_threads(int M, int N, int K, const float *A, const float *B, float *C, float *panels) {
    not_written(13);
}

/* 14. A 6 x 16 block with AVX2: two registers per row, 12 sums, so each load of B serves 6 rows. */
void block_6x16(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc) {
    not_written(14);
}

/* 15. Copy columns j .. j + 15 of B into a K x 16 panel. */
void pack16(int N, int K, const float *B, float *panel, int j) {
    not_written(15);
}

/* 16. gemm_threads with 16-wide panels and 6 x 16 blocks. M a multiple of 6, N of 16. */
void gemm_fast(int M, int N, int K, const float *A, const float *B, float *C, float *panels) {
    not_written(16);
}
