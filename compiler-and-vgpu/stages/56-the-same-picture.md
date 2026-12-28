# Stage 56: The same picture

**Edit:** `kernel.py` → `launch`

## Context

The last stage. The picture has 1536 points and the GPU has 8 lanes, so the threads come in groups. Run `python3 run.py` and compare.

## Your task

Run the threads 0 to threads - 1 in groups of `size`, each group on a new GPU. The last group may be smaller. Return the sums of issued and of worked over all groups.

## Not in this stage

- This counts instructions, not seconds. And if one thread reads what another one writes, the two machines can give other results: their order is different.

## Example

```python
>>> memory = [0] * 10
>>> launch(compile_text("mem[tid] = tid;", GpuGenerator), memory, threads=10)
(8, 40)
```

## Predict

> The GPU has 8 lanes. Why is the picture not 8 times faster?

## Check

```bash
forja test compiler-and-vgpu --stage 56
```

You finished the course.
