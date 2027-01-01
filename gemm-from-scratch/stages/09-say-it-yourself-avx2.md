# Stage 9: Say it yourself: AVX2

**Edit:** `gemm.c` → `block_avx`

## Context

The compiler did not turn the 32 sums into 4 registers. Write them: __m256 holds 8 floats, _mm256_fmadd_ps(a, b, c) is a * b + c on all 8 in one instruction.

## Your task

acc[4] of __m256, zero. For each k: b = _mm256_loadu_ps(&B[k * ldb]); each row r: acc[r] = fmadd(_mm256_set1_ps(A[r * lda + k]), b, acc[r]). Store each acc[r] at C[r * ldc].

## Example edit

```c
// the same block as block_4x8
```

## Predict

> Per k: one load of B, four broadcasts of A, four fmadds. What limits it now?

## Check

```bash
forja test gemm-from-scratch --stage 9
```

Next: `forja stage gemm-from-scratch 10`
