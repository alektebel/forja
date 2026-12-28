# Stage 48: The whole compiler

**Edit:** `compiler.py` → `compile_text`

## Context

The parts are all there. Join them, and a picture appears: run `python3 run.py`. The program for it is in run.py, and it runs once for each point.

## Your task

Get the code from translate(text, make()). Find the ranges, stretch them over the loops, and allocate. Rewrite every instruction, make text with to_text, and assemble it.

## Example

```python
>>> memory = [0] * 4
>>> steps = run_threads(compile_text("mem[tid] = tid * tid;"), memory, 4)
>>> memory
[0, 1, 4, 9]
```

## Predict

> Some names were put into slots. What is different now, the result or the number of steps?

## Check

```bash
forja test compiler-and-vgpu --stage 48
```

Next: `forja stage compiler-and-vgpu 49`
