# Stage 149: A line in log-log

**Edit:** `scaling.py` → `power_law`

## Context

The best size grows with the budget as a power: N = k C^p. In logs that is a line.

## Your task

p, log k = np.polyfit(np.log(xs), np.log(ys), 1). Return (exp(log k), p).

## Example

```python
>>> k, p = power_law([1, 10, 100], [2, 20, 200]); round(k, 6), round(p, 6)
(2.0, 1.0)
```

## Predict

> Chinchilla found p about 0.5. What would p = 1 mean?

## Check

```bash
forja test llm-from-scratch --stage 149
```

Next: `forja stage llm-from-scratch 150`
