# Stage 6: All the tiles

**Edit:** `gemm.c` → `gemm_tiled`

## Context

The result is the sum of every tile. The order i0, k0, j0 reuses a tile of A across a row of tiles of B.

## Your task

zero(C, M * N), then for i0, k0, j0 in steps of size: tile(M, N, K, A, B, C, i0, j0, k0, size).

## Example edit

```c
gemm_tiled(M, N, K, A, B, C, 64);
```

## Predict

> Which size should you try first, and why not 1000?

## Check

```bash
forja test gemm-from-scratch --stage 6
```

Next: `forja stage gemm-from-scratch 7`
