# Stage 14: A bigger block

**Edit:** `gemm.c` → `block_6x16`

## Context

AVX2 has 16 registers. A 6 x 16 block uses 12 for sums and 2 for B: each load of B now serves 6 rows, and each broadcast of A 2 vectors.

## Your task

acc[6][2] of __m256, zero. For each k: b0, b1 = the 16 floats at B[k * ldb]; each row r: a = set1(A[r * lda + k]); acc[r][0] += a * b0, acc[r][1] += a * b1. Store all.

## Example edit

```c
// the same numbers as two block_avx side by side, for 6 rows
```

## Predict

> Why 6 x 16 and not 8 x 16?

## Check

```bash
forja test gemm-from-scratch --stage 14
```

Next: `forja stage gemm-from-scratch 15`
