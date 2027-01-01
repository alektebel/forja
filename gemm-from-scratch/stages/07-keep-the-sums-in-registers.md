# Stage 7: Keep the sums in registers

**Edit:** `gemm.c` → `block_4x8`

## Context

Each number of C loaded and stored once per k costs memory traffic. Compute a 4 x 8 block in 32 local sums across all of k, and store it once. lda, ldb, ldc say how far apart rows are.

## Your task

float acc[4][8] = {{0}}. For each k, row r, column c: acc[r][c] += A[r * lda + k] * B[k * ldb + c]. Then copy each acc[r] to C[r * ldc].

## Example edit

```c
block_4x8(K, &A[at(i, 0, K)], K, &B[j], N, &C[at(i, j, N)], N);
```

## Predict

> 32 sums fit in the registers of an AVX2 CPU as 4 vectors of 8. Will the compiler see that?

## Check

```bash
forja test gemm-from-scratch --stage 7
```

Next: `forja stage gemm-from-scratch 8`
