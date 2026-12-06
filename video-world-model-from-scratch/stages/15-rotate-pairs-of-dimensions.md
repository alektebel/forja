# Stage 15: Rotate pairs of dimensions

**Edit:** `rope.py` → `rotate`

## Context

Each pair (x, y) turns by its own angle. A rotation keeps the vector's length, so position never changes how strongly a token can attend.

## Your task

In rope.py, write rotate(): (x cos a - y sin a, x sin a + y cos a) for each pair. Raise ValueError if the lengths do not match.

## Example edit

```python
x, y = vec[2 * i], vec[2 * i + 1]
out += [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)]
```

## Predict

> Rotate (1, 0) by pi/2. Where does it go?

## Check

```bash
forja test video-world-model-from-scratch --stage 15
```

Next: `forja stage video-world-model-from-scratch 16`
