# Stage 5: When does size pay?

**Edit:** `link.py` → `half_size`

## Context

A small message is all latency; a large one, all bandwidth. Between them is the size where both take as long. There the link gives half of its best bandwidth.

## Your task

Return alpha / beta: the size in bytes where starting takes as long as sending.

## Example

```python
>>> half_size(20e-6, 1 / 10e9)
200000.0
```

## Predict

> Gradients of 1,000 small layers, sent one by one at alpha 20 us: what does that cost, and what fixes it?

## Check

```bash
forja test two-gpus-from-scratch --stage 5
```

Next: `forja stage two-gpus-from-scratch 6`
