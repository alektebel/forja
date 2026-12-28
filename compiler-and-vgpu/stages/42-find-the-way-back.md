# Stage 42: Find the way back

**Edit:** `registers.py` → `find_loops`

## Context

From top to bottom, a name seems finished after its last line. But a loop goes back up, and then the line comes again. So first find the loops.

## Your task

Return a list of (start, end) for each JMP that goes back: the place of its label, and its own place. The order is the order of the JMPs.

## Example

```python
>>> find_loops([("label", "L1"), ("JZ", "x", "L2"), ("JMP", "L1"), ("label", "L2")])
[(0, 2)]
```

## Predict

> The JMP of an if goes forward. How can you see that when you meet it?

## Check

```bash
forja test compiler-and-vgpu --stage 42
```

Next: `forja stage compiler-and-vgpu 43`
