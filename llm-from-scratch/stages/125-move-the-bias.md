# Stage 125: Move the bias

**Edit:** `experts.py` → `nudge`

## Context

After each step, an expert that got more than its share loses a little bias, and one that got less gains it.

## Your task

Return bias + rate * sign(1 / E - share). E is len(share).

## Example

```python
>>> nudge(np.zeros(2), np.array([0.75, 0.25]), 0.1).tolist()
[-0.1, 0.1]
```

## Predict

> No gradient and no extra loss. What can still go wrong with a rate too large?

## Check

```bash
forja test llm-from-scratch --stage 125
```

Next: `forja stage llm-from-scratch 126`
