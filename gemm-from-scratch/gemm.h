/* Provided, not an exercise: every function of gemm.c, so that they can call each other in any order. */
#ifndef GEMM_H
#define GEMM_H

void not_written(int stage);         /* what an unwritten function calls: check.py sees it */

int at(int i, int j, int cols);
void zero(float *x, int n);
void gemm_naive(int M, int N, int K, const float *A, const float *B, float *C);
void gemm_ikj(int M, int N, int K, const float *A, const float *B, float *C);
void tile(int M, int N, int K, const float *A, const float *B, float *C, int i0, int j0, int k0, int size);
void gemm_tiled(int M, int N, int K, const float *A, const float *B, float *C, int size);
void block_4x8(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc);
void gemm_blocks(int M, int N, int K, const float *A, const float *B, float *C);
void block_avx(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc);
void gemm_avx(int M, int N, int K, const float *A, const float *B, float *C);
void pack(int N, int K, const float *B, float *panel, int j);
void gemm_packed(int M, int N, int K, const float *A, const float *B, float *C, float *panel);
void gemm_threads(int M, int N, int K, const float *A, const float *B, float *C, float *panel);
void block_6x16(int K, const float *A, int lda, const float *B, int ldb, float *C, int ldc);
void pack16(int N, int K, const float *B, float *panel, int j);
void gemm_fast(int M, int N, int K, const float *A, const float *B, float *C, float *panel);

#endif
