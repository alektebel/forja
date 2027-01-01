# Stage 13: Every core

**Edit:** `gemm.c` → `gemm_threads`

## Context

Blocks in different rows never touch the same C. Share the loop over i among threads with OpenMP: one line.

## Your task

gemm_packed, with #pragma omp parallel for on the line above the loop over i. Pack before it, by one thread.

## Example edit

```c
// 4 cores: about 3 times gemm_packed
```

## Predict

> Why put the pragma on the loop over i, not over j?

## Check

```bash
forja test gemm-from-scratch --stage 13
```

Next: `forja stage gemm-from-scratch 14`
