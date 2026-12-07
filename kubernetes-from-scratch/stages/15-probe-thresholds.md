# Stage 15: Probe thresholds

**Edit:** `probes.py` → `probe_state`

## Context

One failed health check is noise. The kubelet changes its mind only after failureThreshold failures in a row, or successThreshold successes in a row.

## Your task

In probes.py, write probe_state(results, initial, success_threshold=1, failure_threshold=3): fold the results into the final True/False state. A result of the other kind resets the run.

## Example edit

```python
failures, successes = failures + 1, 0
```

## Predict

> Results fail, fail, pass, fail, fail with threshold 3: is the container still healthy?

## Check

```bash
forja test kubernetes-from-scratch --stage 15
```

Next: `forja stage kubernetes-from-scratch 16`
