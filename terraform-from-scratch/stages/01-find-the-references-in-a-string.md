# Stage 1: Find the references in a string

**Edit:** `refs.py` → `find_refs`

## Context

A resource points at another one with ${type.name.attribute} written inside a string. Finding those is how the tool learns what depends on what.

## Your task

In refs.py, write find_refs(text): the content of every ${...} in order. $${ is an escape for a literal ${ and is not a reference. _REF is provided.

## Example edit

```python
return _REF.findall(text.replace("$${", ""))
```

## Predict

> How many references are in "a-${var.env}-${bucket.logs.arn}"?

## Check

```bash
forja test terraform-from-scratch --stage 1
```

Next: `forja stage terraform-from-scratch 2`
