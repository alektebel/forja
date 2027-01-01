# GEMM From Scratch

One matrix multiplication, made fast one change at a time, in C: the loop order, tiles, a block of sums in registers, AVX2 by hand, packed panels, threads, then a bigger block, measured against OpenBLAS. Needs gcc and an x86 CPU with AVX2.

**16 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke gemm-from-scratch
```

## Your first stage

A matrix in memory is one long row of numbers. Row-major: row 0 first, then row 1. Every function here uses this.

Return the position of element (i, j) in a row-major matrix with `cols` columns: i * cols + j.

```c
at(2, 3, 5)   // 13: two rows of 5, then 3 more
```

Predict: In a 1000 x 1000 matrix, how far apart in memory are (0, 0) and (1, 0)?

```bash
forja guide gemm-from-scratch 1
forja test gemm-from-scratch --stage 1
```
