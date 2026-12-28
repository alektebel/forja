# Stage 26: Say it, and store it

**Edit:** `parse.py` → `Parser.assignment`

## Context

An expression has a value. A statement does something. The simplest one puts a value somewhere: in a variable, or in the memory.

## Your task

Read name = expression; and return ("set", name, expression). Or read mem[address] = expression; and return ("store", address, expression).

## Example

```python
>>> Parser("x = 1;").assignment()
('set', 'x', ('num', 1))
>>> Parser("mem[0] = x;").assignment()
('store', ('num', 0), ('var', 'x'))
```

## Predict

> x = 1 has no ; and the next line is y = 2; Which line will the error message name?

## Check

```bash
forja test compiler-and-vgpu --stage 26
```

Next: `forja stage compiler-and-vgpu 27`
