# Stage 29: While

**Edit:** `parse.py` → `Parser.while_`

## Context

The last kind of statement. With it your language can calculate everything that a computer can.

## Your task

Read while (condition) { } and return ("while", condition, body).

## Example

```python
>>> Parser("while (x) { x = 0; }").while_()
('while', ('var', 'x'), [('set', 'x', ('num', 0))])
```

## Predict

> What is the difference to an if, in the tree?

## Check

```bash
forja test compiler-and-vgpu --stage 29
```

Next: `forja stage compiler-and-vgpu 30`
