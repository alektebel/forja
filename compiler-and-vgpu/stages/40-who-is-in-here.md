# Stage 40: Who is in here?

**Edit:** `registers.py` → `names_in`

## Context

Your code uses 40 names, but the machine has 8 registers. Many names are only needed for a moment, so they can share. First find out who is used where.

## Your task

Return the names of the registers in one instruction, in their order. Labels and numbers are not registers: FIELDS says which part is what. A line that sets a label has none, so return [].

## Example

```python
>>> names_in(("JZ", "x", "L2"))
['x']
>>> names_in(("LI", "%1", 5))
['%1']
```

## Predict

> A program has a variable with the name L2. Is that a problem?

## Check

```bash
forja test compiler-and-vgpu --stage 40
```

Next: `forja stage compiler-and-vgpu 41`
