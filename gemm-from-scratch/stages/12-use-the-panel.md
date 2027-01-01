# Stage 12: Use the panel

**Edit:** `gemm.c` → `gemm_packed`

## Context

For each 8 columns: pack, then go down all the rows with block_avx reading the panel. Its rows are 8 apart, not N.

## Your task

For j in steps of 8: pack(N, K, B, panel, j); for i in steps of 4: block_avx(K, &A[at(i, 0, K)], K, panel, 8, &C[at(i, j, N)], N).

## Example edit

```c
gemm_packed(M, N, K, A, B, C, panel);   // panel: K * 8 floats
```

## Predict

> At 512 it is hardly faster than gemm_avx. At 1024?

## Check

```bash
forja test gemm-from-scratch --stage 12
```

Next: `forja stage gemm-from-scratch 13`
