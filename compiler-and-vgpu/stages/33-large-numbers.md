# Stage 33: Large numbers

**Edit:** `codegen.py` → `Generator.constant`

## Context

Now the tree becomes instructions. A number seems easy, LI does it. But LI has only 14 bits for it, so 4000000 does not fit.

## Your task

Put `number` into a new register and return its name. From SMALLEST to LARGEST, LI is enough. Otherwise make number // 4096 and 4096, multiply them, and add number % 4096. Each of these can be too large for LI as well. self.emit(...) adds an instruction to self.code, and self.new() gives a name.

## Example

```python
>>> g = Generator()
>>> g.constant(5), g.code
('%1', [('LI', '%1', 5)])
```

## Predict

> How many instructions does 4000000 need?

## Check

```bash
forja test compiler-and-vgpu --stage 33
```

Next: `forja stage compiler-and-vgpu 34`
