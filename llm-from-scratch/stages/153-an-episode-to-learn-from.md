# Stage 153: An episode to learn from

**Edit:** `decision.py` → `example`

## Context

One episode is its steps in turn. The model learns only the actions: given what is still to come and where it is, what was done.

## Your task

ids: step_tokens of each (return to go, state, action), one after another. mask: [0, 0, 1] per step. Return (ids, mask).

## Example

```python
>>> example([0], [1], [-1])
([1, 13, 20], [0, 0, 1])
```

## Predict

> Why not learn the states too?

## Check

```bash
forja test llm-from-scratch --stage 153
```

Next: `forja stage llm-from-scratch 154`
