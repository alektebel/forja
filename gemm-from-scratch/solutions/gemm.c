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
    return i * cols + j;
}

/* 2. Set all n numbers to 0. */
void zero(float *x, int n) {
    for (int i = 0; i < n; i++)
        x[i] = 0.0f;
}

/* 3. Three loops: i, j, then the sum over k. */
void gemm_naive(int M, int N, int K, const float *A, const float *B, float *C) {
    for (int i = 0; i < M; i++)
        for (int j = 0; j < N; j++) {
            float sum = 0.0f;
            for (int k = 0; k < K; k++)
                sum += A[at(i, k, K)] * B[at(k, j, N)];
            C[at(i, j, N)] = sum;
        }
}

/* 4. The same sums, loops in the order i, k, j: the inner loop walks along a row of B and of C. */
void gemm_ikj(int M, int N, int K, const float *A, const float *B, float *C) {
    zero(C, M * N);
    for (int i = 0; i < M; i++)
        for (int k = 0; k < K; k++) {
            float a = A[at(i, k, K)];
            for (int j = 0; j < N; j++)
                C[at(i, j, N)] += a * B[at(k, j, N)];
        }
}

/* 5. C[i0.., j0..] += A[i0.., k0..] @ B[k0.., j0..] for one tile of at most `size` in each
 *    direction; the tile stops at the edge of the matrix. */
void tile(int M, int N, int K, const float *A, const float *B, float *C, int i0, int j0, int k0, int size) {
    int iend = i0 + size < M ? i0 + size : M, jend = j0 + size < N ? j0 + size : N;
    int kend = k0 + size < K ? k0 + size : K;
    for (int i = i0; i < iend; i++)
        for (int k = k0; k < kend; k++) {
            float a = A[at(i, k, K)];
            for (int j = j0; j < jend; j++)
                C[at(i, j, N)] += a * B[at(k, j, N)];
        }
}

/* 6. Zero C, then every tile of size x size x size, in the order i0, k0, j0. */
void gemm_tiled(int M, int N, int K, const float *A, const float *B, float *C, int size) {
    zero(C, M * N);
    for (int i0 = 0; i0 < M; i0 += size)
        for (int k0 = 0; k0 < K; k0 += size)
            for (int j0 = 0; j0 < N; j0 += size)
                tile(M, N, K, A, B, C, i0, j0, k0, size);
}

/* 7. One 4 x 8 block of C, kept in 32 local sums for the whole loop over k.
 *    A points at the block's first row (lda numbers per row), B at its first column (ldb per row),
 *    C at its first element (ldc per row). */
void block_4x8(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc) {
    float acc[4][8] = {{0}};
    for (int k = 0; k < K; k++)
        for (int r = 0; r < 4; r++) {
            float a = A[r * lda + k];
            for (int c = 0; c < 8; c++)
                acc[r][c] += a * B[k * ldb + c];
        }
    for (int r = 0; r < 4; r++)
        memcpy(&C[r * ldc], acc[r], sizeof acc[r]);
}

/* 8. C by 4 x 8 blocks. M must be a multiple of 4 and N of 8. */
void gemm_blocks(int M, int N, int K, const float *A, const float *B, float *C) {
    for (int i = 0; i < M; i += 4)
        for (int j = 0; j < N; j += 8)
            block_4x8(K, &A[at(i, 0, K)], K, &B[j], N, &C[at(i, j, N)], N);
}

/* 9. The same block with AVX2: one 8-wide register per row of the block, fused multiply-add. */
void block_avx(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc) {
    __m256 acc[4] = {_mm256_setzero_ps(), _mm256_setzero_ps(), _mm256_setzero_ps(), _mm256_setzero_ps()};
    for (int k = 0; k < K; k++) {
        __m256 b = _mm256_loadu_ps(&B[k * ldb]);
        for (int r = 0; r < 4; r++)
            acc[r] = _mm256_fmadd_ps(_mm256_set1_ps(A[r * lda + k]), b, acc[r]);
    }
    for (int r = 0; r < 4; r++)
        _mm256_storeu_ps(&C[r * ldc], acc[r]);
}

/* 10. gemm_blocks with block_avx. */
void gemm_avx(int M, int N, int K, const float *A, const float *B, float *C) {
    for (int i = 0; i < M; i += 4)
        for (int j = 0; j < N; j += 8)
            block_avx(K, &A[at(i, 0, K)], K, &B[j], N, &C[at(i, j, N)], N);
}

/* 11. Copy columns j .. j + 7 of B into a K x 8 panel, row after row. */
void pack(int N, int K, const float *B, float *panel, int j) {
    for (int k = 0; k < K; k++)
        memcpy(&panel[k * 8], &B[at(k, j, N)], 8 * sizeof(float));
}

/* 12. Pack all of B first: the panel of columns j .. j + 7 goes to panels[j * K]. Then, for each
 *     panel, block_avx down all the rows, reading B from the panel. panels: K * N floats. */
void gemm_packed(int M, int N, int K, const float *A, const float *B, float *C, float *panels) {
    for (int j = 0; j < N; j += 8)
        pack(N, K, B, &panels[j * K], j);
    for (int j = 0; j < N; j += 8)
        for (int i = 0; i < M; i += 4)
            block_avx(K, &A[at(i, 0, K)], K, &panels[j * K], 8, &C[at(i, j, N)], N);
}

/* 13. gemm_packed, with the panels shared out among threads: each writes its own columns of C. */
void gemm_threads(int M, int N, int K, const float *A, const float *B, float *C, float *panels) {
    #pragma omp parallel for
    for (int j = 0; j < N; j += 8)
        pack(N, K, B, &panels[j * K], j);
    #pragma omp parallel for
    for (int j = 0; j < N; j += 8)
        for (int i = 0; i < M; i += 4)
            block_avx(K, &A[at(i, 0, K)], K, &panels[j * K], 8, &C[at(i, j, N)], N);
}

/* 14. A 6 x 16 block with AVX2: two registers per row, 12 sums, so each load of B serves 6 rows. */
void block_6x16(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc) {
    __m256 acc[6][2];
    for (int r = 0; r < 6; r++)
        acc[r][0] = acc[r][1] = _mm256_setzero_ps();
    for (int k = 0; k < K; k++) {
        __m256 b0 = _mm256_loadu_ps(&B[k * ldb]), b1 = _mm256_loadu_ps(&B[k * ldb + 8]);
        for (int r = 0; r < 6; r++) {
            __m256 a = _mm256_set1_ps(A[r * lda + k]);
            acc[r][0] = _mm256_fmadd_ps(a, b0, acc[r][0]);
            acc[r][1] = _mm256_fmadd_ps(a, b1, acc[r][1]);
        }
    }
    for (int r = 0; r < 6; r++) {
        _mm256_storeu_ps(&C[r * ldc], acc[r][0]);
        _mm256_storeu_ps(&C[r * ldc + 8], acc[r][1]);
    }
}

/* 15. Copy columns j .. j + 15 of B into a K x 16 panel. */
void pack16(int N, int K, const float *B, float *panel, int j) {
    for (int k = 0; k < K; k++)
        memcpy(&panel[k * 16], &B[at(k, j, N)], 16 * sizeof(float));
}

/* 16. gemm_threads with 16-wide panels and 6 x 16 blocks. M a multiple of 6, N of 16. */
void gemm_fast(int M, int N, int K, const float *A, const float *B, float *C, float *panels) {
    #pragma omp parallel for
    for (int j = 0; j < N; j += 16)
        pack16(N, K, B, &panels[j * K], j);
    #pragma omp parallel for
    for (int j = 0; j < N; j += 16)
        for (int i = 0; i < M; i += 6)
            block_6x16(K, &A[at(i, 0, K)], K, &panels[j * K], 16, &C[at(i, j, N)], N);
}
