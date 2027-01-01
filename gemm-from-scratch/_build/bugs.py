"""Planted bugs: validate_course.py checks each is caught, and at its own stage.

(stage, about, old text in solutions/gemm.c, new text). The old text must occur once.
"""

BUGS = [
    (1, "column-major", "return i * cols + j;", "return j * cols + i;"),
    (1, "rows times rows", "return i * cols + j;", "return i * (cols + 1) + j;"),
    (2, "one too many", "for (int i = 0; i < n; i++)\n        x[i] = 0.0f;", "for (int i = 0; i <= n; i++)\n        x[i] = 0.0f;"),
    (3, "adds to C", "C[at(i, j, N)] = sum;", "C[at(i, j, N)] += sum;"),
    (3, "B by the wrong width", "sum += A[at(i, k, K)] * B[at(k, j, N)];", "sum += A[at(i, k, K)] * B[at(k, j, K)];"),
    (3, "the sum not reset", "        for (int j = 0; j < N; j++) {\n            float sum = 0.0f;", "        for (int j = 0; j < N; j++) {\n            static float sum = 0.0f;"),
    (4, "no zero", "void gemm_ikj(int M, int N, int K, const float *A, const float *B, float *C) {\n    zero(C, M * N);\n", "void gemm_ikj(int M, int N, int K, const float *A, const float *B, float *C) {\n"),
    (4, "A by the wrong index", "            float a = A[at(i, k, K)];\n            for (int j = 0; j < N; j++)\n                C[at(i, j, N)] += a * B[at(k, j, N)];\n        }\n}\n\n/* 5.", "            float a = A[at(k, i, K)];\n            for (int j = 0; j < N; j++)\n                C[at(i, j, N)] += a * B[at(k, j, N)];\n        }\n}\n\n/* 5."),
    (5, "no edge", "int iend = i0 + size < M ? i0 + size : M,", "int iend = i0 + size,"),
    (5, "k from 0", "    for (int i = i0; i < iend; i++)\n        for (int k = k0; k < kend; k++) {", "    for (int i = i0; i < iend; i++)\n        for (int k = 0; k < kend; k++) {"),
    (5, "sets instead of adds", "                C[at(i, j, N)] += a * B[at(k, j, N)];\n        }\n}\n\n/* 6.", "                C[at(i, j, N)] = a * B[at(k, j, N)];\n        }\n}\n\n/* 6."),
    (6, "no zero", "void gemm_tiled(int M, int N, int K, const float *A, const float *B, float *C, int size) {\n    zero(C, M * N);\n", "void gemm_tiled(int M, int N, int K, const float *A, const float *B, float *C, int size) {\n"),
    (6, "i0 and j0 swapped", "tile(M, N, K, A, B, C, i0, j0, k0, size);", "tile(M, N, K, A, B, C, j0, i0, k0, size);"),
    (7, "lda ignored", "float a = A[r * lda + k];", "float a = A[r * K + k];"),
    (7, "ldc ignored", "memcpy(&C[r * ldc], acc[r], sizeof acc[r]);", "memcpy(&C[r * 8], acc[r], sizeof acc[r]);"),
    (7, "three rows", "    for (int r = 0; r < 4; r++)\n        memcpy(", "    for (int r = 0; r < 3; r++)\n        memcpy("),
    (8, "steps of 8 for i", "    for (int i = 0; i < M; i += 4)\n        for (int j = 0; j < N; j += 8)\n            block_4x8(", "    for (int i = 0; i < M; i += 8)\n        for (int j = 0; j < N; j += 8)\n            block_4x8("),
    (8, "B from the wrong column", "block_4x8(K, &A[at(i, 0, K)], K, &B[j], N,", "block_4x8(K, &A[at(i, 0, K)], K, &B[i], N,"),
    (9, "one register for all rows", "acc[r] = _mm256_fmadd_ps(_mm256_set1_ps(A[r * lda + k]), b, acc[r]);", "acc[0] = _mm256_fmadd_ps(_mm256_set1_ps(A[r * lda + k]), b, acc[0]);"),
    (9, "B by row r", "__m256 b = _mm256_loadu_ps(&B[k * ldb]);", "__m256 b = _mm256_loadu_ps(&B[k]);"),
    (10, "the old block", "            block_avx(K, &A[at(i, 0, K)], K, &B[j], N, &C[at(i, j, N)], N);", "            block_avx(K, &A[at(i, 0, K)], K, &B[j], K, &C[at(i, j, N)], N);"),
    (11, "the first columns", "memcpy(&panel[k * 8], &B[at(k, j, N)], 8 * sizeof(float));", "memcpy(&panel[k * 8], &B[at(k, 0, N)], 8 * sizeof(float));"),
    (11, "rows N apart", "memcpy(&panel[k * 8], &B[at(k, j, N)], 8 * sizeof(float));", "memcpy(&panel[k * N % 64], &B[at(k, j, N)], 8 * sizeof(float));"),
    (12, "the panel with ldb N", "            block_avx(K, &A[at(i, 0, K)], K, &panels[j * K], 8, &C[at(i, j, N)], N);\n}\n\n/* 13.", "            block_avx(K, &A[at(i, 0, K)], K, &panels[j * K], N, &C[at(i, j, N)], N);\n}\n\n/* 13."),
    (12, "all panels in one place", "        pack(N, K, B, &panels[j * K], j);\n    for (int j = 0; j < N; j += 8)\n        for (int i = 0; i < M; i += 4)\n            block_avx(K, &A[at(i, 0, K)], K, &panels[j * K], 8, &C[at(i, j, N)], N);\n}\n\n/* 13.", "        pack(N, K, B, &panels[0], j);\n    for (int j = 0; j < N; j += 8)\n        for (int i = 0; i < M; i += 4)\n            block_avx(K, &A[at(i, 0, K)], K, &panels[j * K], 8, &C[at(i, j, N)], N);\n}\n\n/* 13."),
    (13, "one thread", "    #pragma omp parallel for\n    for (int j = 0; j < N; j += 8)\n        for (int i", "    for (int j = 0; j < N; j += 8)\n        for (int i"),
    (14, "b1 = b0", "__m256 b0 = _mm256_loadu_ps(&B[k * ldb]), b1 = _mm256_loadu_ps(&B[k * ldb + 8]);", "__m256 b0 = _mm256_loadu_ps(&B[k * ldb]), b1 = b0;"),
    (14, "five rows", "    for (int r = 0; r < 6; r++) {\n        _mm256_storeu_ps", "    for (int r = 0; r < 5; r++) {\n        _mm256_storeu_ps"),
    (14, "the right half at ldc", "_mm256_storeu_ps(&C[r * ldc + 8], acc[r][1]);", "_mm256_storeu_ps(&C[r * ldc + ldc / 2], acc[r][1]);"),
    (15, "8 wide", "memcpy(&panel[k * 16], &B[at(k, j, N)], 16 * sizeof(float));", "memcpy(&panel[k * 16], &B[at(k, j, N)], 8 * sizeof(float));"),
    (16, "steps of 4", "        for (int i = 0; i < M; i += 6)\n            block_6x16", "        for (int i = 0; i < M; i += 4)\n            block_6x16"),
    (16, "panels 8 wide", "            block_6x16(K, &A[at(i, 0, K)], K, &panels[j * K], 16, &C[at(i, j, N)], N);", "            block_6x16(K, &A[at(i, 0, K)], K, &panels[j * K], 8, &C[at(i, j, N)], N);"),
]

ACCEPTED = [
    (2, "memset", "    for (int i = 0; i < n; i++)\n        x[i] = 0.0f;\n}", "    memset(x, 0, n * sizeof(float));\n}"),
    (3, "a double sum", "            float sum = 0.0f;", "            double sum = 0.0;"),
    (13, "threads on i", "    #pragma omp parallel for\n    for (int j = 0; j < N; j += 8)\n        for (int i = 0; i < M; i += 4)", "    for (int j = 0; j < N; j += 8)\n        #pragma omp parallel for\n        for (int i = 0; i < M; i += 4)"),
]
