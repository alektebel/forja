# Stage 1: Where a number lives

**Edit:** `gemm.c` → `at`

## Context

A matrix in memory is one long row of numbers. Row-major: row 0 first, then row 1. Every function here uses this.

## Your task

Return the position of element (i, j) in a row-major matrix with `cols` columns: i * cols + j.

## Example edit

```c
at(2, 3, 5)   // 13: two rows of 5, then 3 more
```

## Predict

> In a 1000 x 1000 matrix, how far apart in memory are (0, 0) and (1, 0)?

## Check

```bash
forja test gemm-from-scratch --stage 1
```

Next: `forja stage gemm-from-scratch 2`
