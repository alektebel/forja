# Stage 10: All the AVX blocks

**Edit:** `gemm.c` → `gemm_avx`

## Context

gemm_blocks with the new block. At 512 it flies. At 1024, reading 8 floats from rows N floats apart touches a new page each k.

## Your task

As gemm_blocks, calling block_avx.

## Example edit

```c
// the same C; bench.py: compare 512 and 1024
```

## Predict

> Why would the same code be 5 times slower per operation at 1024 than at 512?

## Check

```bash
forja test gemm-from-scratch --stage 10
```

Next: `forja stage gemm-from-scratch 11`
