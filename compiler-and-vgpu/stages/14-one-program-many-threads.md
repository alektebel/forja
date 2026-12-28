# Stage 14: One program, many threads

**Edit:** `cpu.py` → `run_threads`

## Context

To draw a picture, you write a program for one point and run it once for each point. Its tid says which point it is. GPUs are made for this, but a CPU can do it one by one.

## Your task

Run the program once for each tid from 0 to threads - 1, each with a new CPU. All share `memory`. Return the steps of all runs together.

## Example

```python
>>> memory = [0, 0, 0]
>>> run_threads(words, memory, threads=3)     # memory[tid] = tid
9
>>> memory
[0, 1, 2]
```

## Predict

> Why a new CPU for each thread, and not the same one again?

## Check

```bash
forja test compiler-and-vgpu --stage 14
```

Next: `forja stage compiler-and-vgpu 15`
