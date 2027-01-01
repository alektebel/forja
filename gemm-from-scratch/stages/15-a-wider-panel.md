# Stage 15: A wider panel

**Edit:** `gemm.c` → `pack16`

## Context

The bigger block reads 16 columns at a time.

## Your task

As pack, with 16 columns: columns j to j + 15 of B into a K x 16 panel.

## Example edit

```c
pack16(N, K, B, panel, 0);
```

## Predict

> The panel is K * 16 * 4 bytes. At K = 1024, does it fit in L1 (48 KB)? In L2?

## Check

```bash
forja test gemm-from-scratch --stage 15
```

Next: `forja stage gemm-from-scratch 16`
