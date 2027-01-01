# Stage 2: Start from nothing

**Edit:** `gemm.c` → `zero`

## Context

Every gemm_* sets C, it does not add to it. The faster ones add up pieces, so first C must be all zero.

## Your task

Set x[0] to x[n - 1] to 0.0f. Nothing past n.

## Example edit

```c
float x[3] = {1, 2, 3}; zero(x, 2);   // {0, 0, 3}
```

## Predict

> Why not rely on C being zero already?

## Check

```bash
forja test gemm-from-scratch --stage 2
```

Next: `forja stage gemm-from-scratch 3`
