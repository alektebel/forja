# Stage 122: Who gets the work?

**Edit:** `experts.py` → `load`

## Context

Left alone, the router sends most tokens to one or two experts: they learn, the others starve. First measure it.

## Your task

chosen is bool (B, T, E). Return the share of all choices that went to each expert: (E,), summing to 1.

## Example

```python
>>> load(np.array([[[True, False], [True, False], [False, True], [True, False]]])).tolist()
[0.75, 0.25]
```

## Predict

> With 4 experts, which share means perfectly even?

## Check

```bash
forja test llm-from-scratch --stage 122
```

Next: `forja stage llm-from-scratch 123`
