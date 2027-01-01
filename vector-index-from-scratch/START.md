# Vector Index From Scratch

Exact search first, then IVF, HNSW, int8 and metadata filters, each measured in recall, work, time, bytes per vector and build time.

**44 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke vector-index-from-scratch
```

## Your first stage

A vector search compares a query with stored vectors thousands of times. The comparison is the dot product: multiply the numbers pairwise and add them up.

Return the dot product of a and b. If they have different lengths, raise ValueError.

```python
>>> dot((1.0, 2.0), (3.0, 4.0))
11.0
```

Predict: zip((1, 0), (1, 0, 5)) gives how many pairs?

```bash
forja guide vector-index-from-scratch 1
forja test vector-index-from-scratch --stage 1
```
