# Stage 2: Warm up, then the median

**Edit:** `timing.py` → `timed`

## Context

The first calls are slow: kernels are chosen, memory is found. And one call in many is slow because something else ran. So skip a few, and take the median of the rest.

## Your task

Call work() `warmup` times without timing it. Then time it `repeats` times with elapsed, and return the median (with an even count, the mean of the two in the middle).

## Example

```python
>>> gpu = FakeGPU(); costs = iter([9.0, 9.0, 1.0, 2.0, 8.0, 1.0, 2.0])
>>> timed(lambda: gpu.job(next(costs))(), gpu.sync, gpu.clock)
2.0
```

## Predict

> nccl-tests and many papers show the fastest run instead. Which number will you see more often in training?

## Check

```bash
forja test two-gpus-from-scratch --stage 2
```

Next: `forja stage two-gpus-from-scratch 3`
