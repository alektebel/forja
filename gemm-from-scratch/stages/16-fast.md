# Stage 16: Fast

**Edit:** `gemm.c` → `gemm_fast`

## Context

Put it all together: 16-wide panels, 6 x 16 blocks, threads. M a multiple of 6, N of 16.

## Your task

As gemm_threads, with pack16, steps of 16 for j, steps of 6 for i, block_6x16 and ldb 16.

## Example edit

```c
gemm_fast(M, N, K, A, B, C, panel);   // panel: K * 16 floats
```

## Predict

> bench.py shows OpenBLAS still faster. What does it do that you do not?

## Check

```bash
forja test gemm-from-scratch --stage 16
```

You finished the course.
