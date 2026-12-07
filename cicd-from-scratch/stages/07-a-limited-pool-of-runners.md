# Stage 7: A limited pool of runners

**Edit:** `pipeline.py` → `schedule`

## Context

Real pipelines queue for runners. Simulating the queue tells you whether a slow pipeline needs faster jobs or just one more runner.

## Your task

In pipeline.py, write schedule(jobs, runners): {job: (start, end)}. When a runner is free give it the ready job that sorts first, then jump to the next second at which a job ends.

## Example edit

```python
now = min(end for _, end in times.values() if end > now)
```

## Predict

> The critical path is 10s. Can two runners finish in 10s?

## Check

```bash
forja test cicd-from-scratch --stage 7
```

Next: `forja stage cicd-from-scratch 8`
