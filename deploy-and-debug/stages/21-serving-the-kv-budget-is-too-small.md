# Stage 21: Serving: the KV budget is too small

**Edit:** `diagnose.py` → `diagnose_serving`

## Context

Preemption means the KV cache cannot hold the working set. When only a few sequences fit at all, the budget is wrong and the traffic is not the problem.

## Your task

In diagnose_serving, after the slow-replica rule: when preempt_per_s > 1 and max_concurrent_seqs <= 4, return UNDERSIZED_KV with evidence and an action.

## Example edit

```python
if preempt > 1.0:
    if concurrent <= 4:
        return Diagnosis(UNDERSIZED_KV, ...)
```

## Predict

> Preemption at 8 per second with normal traffic. Which metric tells you the budget is wrong?

## Check

```bash
forja test deploy-and-debug --stage 21
```

Next: `forja stage deploy-and-debug 22`
