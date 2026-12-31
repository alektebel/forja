# Stage 17: The same dice

**Edit:** `data.py` → `order`

## Context

Every machine must know which rows it takes. A boss who hands them out would be slow. Better: all throw the same dice.

## Your task

Return the numbers 0 to count - 1 in a mixed order. Use shuffle of Random(epoch). So every machine gets the same order, and each epoch has its own.

## Example

```python
>>> order(6, 0) == order(6, 0), order(6, 0) == order(6, 1), sorted(order(6, 1))
(True, False, [0, 1, 2, 3, 4, 5])
```

## Predict

> What would happen if each machine used Random() without a number?

## Check

```bash
forja test distributed-training-from-scratch --stage 17
```

Next: `forja stage distributed-training-from-scratch 18`
