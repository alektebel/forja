# Stage 31: Only two comparisons

**Edit:** `tree.py` → `lower`

## Context

Your language has six comparisons, but the machine only knows < and ==. The other four can be said with these. The compiler does that, so the machine stays small.

## Your task

Return the same tree without >, <=, >= and !=. a > b is b < a. The others are the opposite of something: write "not c" as ("==", c, ("num", 0)). Do it in all parts of the tree.

## Example

```python
>>> lower((">", ("var", "x"), ("num", 5)))
('<', ('num', 5), ('var', 'x'))
```

## Predict

> a <= b is the opposite of which comparison?

## Check

```bash
forja test compiler-and-vgpu --stage 31
```

Next: `forja stage compiler-and-vgpu 32`
