# Stage 1: A clock that waits

**Edit:** `timing.py` → `elapsed`

## Context

A GPU call returns at once: the work waits in a queue. A clock around the call measures the queue, not the work. devices.FakeGPU behaves like that, so you can try it here.

## Your task

Return the seconds that work() takes: sync(), read clock(), call work(), sync() again, and return the difference of the two clock readings.

## Example

```python
>>> gpu = FakeGPU()
>>> elapsed(gpu.job(3.0), gpu.sync, gpu.clock)
3.0
```

## Predict

> Without the first sync(), what does elapsed measure if work was still waiting from before?

## Check

```bash
forja test two-gpus-from-scratch --stage 1
```

Next: `forja stage two-gpus-from-scratch 2`
