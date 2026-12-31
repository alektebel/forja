# Stage 8: No bridge between the cards

**Edit:** `collective.py` → `through_host`

## Context

GeForce cards usually cannot copy to each other directly (no P2P). Then a message goes down to host memory and up again. Cut in chunks, the way up of one chunk runs while the next goes down.

## Your task

Each chunk is nbytes / chunks. first = chunk / down, second = chunk / up. Return first + second + (chunks - 1) * max(first, second).

## Example

```python
>>> through_host(100, 10, 20, 4)
11.25
```

## Predict

> With very many chunks, what does the time get close to? And what goes wrong with too many?

## Check

```bash
forja test two-gpus-from-scratch --stage 8
```

Next: `forja stage two-gpus-from-scratch 9`
