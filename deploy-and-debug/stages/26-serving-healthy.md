# Stage 26: Serving: healthy

**Edit:** `diagnose.py` → `diagnose_serving`

## Context

A diagnosis tool that always finds a fault is useless. When no rule fires the answer is healthy, with the numbers that show it.

## Your task

Finish diagnose_serving: replace the final raise with a Diagnosis of cause HEALTHY, evidence and the action "none". All six serving faults must now be identified.

## Example edit

```python
return Diagnosis(HEALTHY, [f"ttft_p99 {ttft:.0f}ms, ..."], "none")
```

## Predict

> Replicas at 11, 12, 13 and 14 ms per token. Slow replica?

## Check

```bash
forja test deploy-and-debug --stage 26
```

Next: `forja stage deploy-and-debug 27`
