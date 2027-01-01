# Stage 8: All the blocks

**Edit:** `gemm.c` → `gemm_blocks`

## Context

C is made of 4 x 8 blocks when M is a multiple of 4 and N of 8. (Edges are left out on purpose: they are more code, not a new idea.)

## Your task

For i in steps of 4 and j in steps of 8: block_4x8(K, &A[at(i, 0, K)], K, &B[j], N, &C[at(i, j, N)], N).

## Example edit

```c
// the same C as gemm_naive
```

## Predict

> Measure it with bench.py. Faster or slower than gemm_ikj, and why?

## Check

```bash
forja test gemm-from-scratch --stage 8
```

Next: `forja stage gemm-from-scratch 9`
