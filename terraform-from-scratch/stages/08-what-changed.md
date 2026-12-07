# Stage 8: What changed?

**Edit:** `plan.py` → `changed`

## Context

A plan starts by comparing what the state recorded with what the configuration now says. Attributes the cloud computed, like an id, are not something you changed.

## Your task

In plan.py, write changed(schema, prior, desired): the sorted attribute names that differ, over the keys of desired and the non-computed keys of prior. An UNKNOWN desired value always counts.

## Example edit

```python
keys = set(desired) | (set(prior) - set(schema["computed"]))
```

## Predict

> You delete an attribute from the block. Is that a change?

## Check

```bash
forja test terraform-from-scratch --stage 8
```

Next: `forja stage terraform-from-scratch 9`
