# Stage 9: Add two points

**Edit:** `keys.py` → `add`

## Context

The line through two points meets the curve in a third one. Its mirror image is the sum. It sounds odd, but it follows the rules of addition: the order does not matter.

## Your task

None is the zero: a + None is a. If a and b have the same x and another y, the sum is None. Otherwise, with s as the slope: x = s*s - x1 - x2 and y = s * (x1 - x) - y1, modulo P.

## Example

```python
>>> add(G, None) == G
True
>>> on_curve(add(G, G))
True
```

## Predict

> The points (5, y) and (5, P - y) are mirror images. What is their sum?

## Check

```bash
forja test blockchain-from-scratch --stage 9
```

Next: `forja stage blockchain-from-scratch 10`
