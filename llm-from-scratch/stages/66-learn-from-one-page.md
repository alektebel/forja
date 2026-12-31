# Stage 66: Learn from one page

**Edit:** `judge.py` → `nudge`

## Context

If the judge said 0.3 and the page is good (1), the miss is 0.7. Each feature of the page moves its weight a little in that direction. This is one step of logistic regression.

## Your task

Compute miss = good - grade(weights, found). Add lr * miss / len(found) to the weight of each feature in found, once for each time it is there. Change `weights` itself.

## Example

```python
>>> weights = {}; nudge(weights, ["a", "a", "b"], 1, 3.0); weights
{'a': 1.0, 'b': 0.5}
```

## Predict

> Why divide by the number of features?

## Check

```bash
forja test llm-from-scratch --stage 66
```

Next: `forja stage llm-from-scratch 67`
