# Stage 5: One tile

**Edit:** `gemm.c` → `tile`

## Context

At 1024 x 1024, a row of B no longer stays in cache until it is used again. Work in tiles small enough to stay there.

## Your task

For i from i0, k from k0, j from j0, each for at most `size` and not past M, K, N: C[i][j] += A[i][k] * B[k][j], in the order i, k, j.

## Example edit

```c
tile(M, N, K, A, B, C, 0, 0, 0, 64);   // adds the top-left 64 x 64 x 64 piece
```

## Predict

> A tile at the last rows of the matrix is shorter. What breaks if you forget that?

## Check

```bash
forja test gemm-from-scratch --stage 5
```

Next: `forja stage gemm-from-scratch 6`
