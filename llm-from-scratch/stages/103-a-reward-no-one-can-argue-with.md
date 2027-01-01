# Stage 103: A reward no one can argue with

**Edit:** `reinforce.py` → `reward`

## Context

RLVR: reinforcement learning with verifiable rewards. For sums, a program can say if an answer is right. It must check the exact text, or the model learns to please the check instead.

## Your task

prompt is text like '3+4='. Return 1.0 if answer is exactly the sum followed by a full stop, like '7.', else 0.0.

## Example

```python
>>> reward("3+4=", "7."), reward("3+4=", "7"), reward("3+4=", "07.")
(1.0, 0.0, 0.0)
```

## Predict

> The check accepts any answer that contains the right digits. What does the model learn?

## Check

```bash
forja test llm-from-scratch --stage 103
```

Next: `forja stage llm-from-scratch 104`
