# Stage 39: One instruction less

**Edit:** `codegen.py` → `drop_moves`

## Context

x = y + 1 gives an ADD into %2 and a MOV from %2 to x. Nobody else ever reads %2. So why not add right into x?

## Your task

If a MOV reads a % name, the instruction before it wrote that name. Return code where that earlier instruction writes to the target of the MOV, and the MOV is gone. Do not change `code`.

## Example

```python
>>> drop_moves([("ADD", "%2", "y", "%1"), ("MOV", "x", "%2")])
[('ADD', 'x', 'y', '%1')]
```

## Predict

> MOV x, y has no % in it. Why must it stay?

## Check

```bash
forja test compiler-and-vgpu --stage 39
```

Next: `forja stage compiler-and-vgpu 40`
