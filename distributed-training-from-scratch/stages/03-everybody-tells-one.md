# Stage 3: Everybody tells one

**Edit:** `talk.py` → `reduce`

## Context

Now the other way. Each machine has a part of a sum, and machine 0 needs the whole. Run the film of broadcast backwards.

## Your task

Return the sum of all x on machine 0, and None on the others. In the first round, machine 1 sends to 0, 3 to 2, 5 to 4. In the next one, 2 sends to 0, and 6 to 4. The distance doubles. Do not change x itself.

## Example

```python
>>> Cluster(5).run(reduce, Each([1, 10, 100, 1000, 10000]))
[11111, None, None, None, None]
```

## Predict

> Machine 0 could also receive from all others, one after the other. When is that slow?

## Check

```bash
forja test distributed-training-from-scratch --stage 3
```

Next: `forja stage distributed-training-from-scratch 4`
