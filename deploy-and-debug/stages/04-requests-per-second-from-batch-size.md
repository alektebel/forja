# Stage 4: Requests per second from batch size

**Edit:** `capacity.py` → `throughput_estimate`

## Context

A rough throughput number from per-token costs. It only has to tell you whether you are within 2x of the target.

## Your task

In capacity.py, write throughput_estimate: service_ms = prefill tokens x prefill cost + output tokens x decode cost; requests_per_s = concurrent x 1000 / service_ms; output_tokens_per_s = requests_per_s x output tokens.

## Example edit

```python
requests_per_s = concurrent * 1000.0 / service_ms
```

## Predict

> 1800 prompt tokens at 0.09 ms and 200 output tokens at 7.5 ms: which part dominates?

## Check

```bash
forja test deploy-and-debug --stage 4
```

Next: `forja stage deploy-and-debug 5`
