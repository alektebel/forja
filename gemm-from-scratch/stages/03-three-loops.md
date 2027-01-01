# Stage 3: Three loops

**Edit:** `gemm.c` → `gemm_naive`

## Context

C[i][j] is the sum over k of A[i][k] * B[k][j]: 2 M N K operations. This is the baseline every faster version must agree with.

## Your task

For each i and j: sum A[at(i, k, K)] * B[at(k, j, N)] over k, then store the sum in C[at(i, j, N)].

## Example edit

```c
gemm_naive(1, 1, 2, (float[]){1, 2}, (float[]){3, 4}, C);   // C[0] = 1*3 + 2*4 = 11
```

## Predict

> The inner loop reads B down a column: each number N floats after the last. What does the cache think of that?

## Check

```bash
forja test gemm-from-scratch --stage 3
```

Next: `forja stage gemm-from-scratch 4`
