# Stage 4: Change the order

**Edit:** `gemm.c` → `gemm_ikj`

## Context

The same additions in the order i, k, j: now the inner loop walks along a row of B and a row of C, one float after the other. The compiler can use vector instructions on it.

## Your task

zero(C, M * N). For i, then k: a = A[at(i, k, K)], and for every j: C[at(i, j, N)] += a * B[at(k, j, N)].

## Example edit

```c
// same C as gemm_naive, about 10 times faster at 512 x 512
```

## Predict

> Not one multiplication fewer. Where does the speed come from?

## Check

```bash
forja test gemm-from-scratch --stage 4
```

Next: `forja stage gemm-from-scratch 5`
