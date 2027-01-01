# Stage 11: Copy once, read many times

**Edit:** `gemm.c` → `pack`

## Context

The block reads 8 columns of B, far apart. Copy them once into a small panel where they are side by side, and every block down the rows reads it from cache.

## Your task

For each k: copy B[at(k, j, N)] .. the next 7 into panel[k * 8] .. the next 7.

## Example edit

```c
pack(N, K, B, panel, 16);   // panel = columns 16 to 23 of B, row after row
```

## Predict

> The copy costs K * 8 loads and stores. How many times is the panel then read?

## Check

```bash
forja test gemm-from-scratch --stage 11
```

Next: `forja stage gemm-from-scratch 12`
