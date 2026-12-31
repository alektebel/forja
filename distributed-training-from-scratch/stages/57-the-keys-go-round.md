# Stage 57: The keys go round

**Edit:** `ring.py` → `attend`

## Context

Every machine keeps its queries, and the blocks of keys and values travel round the ring. At the end each query has seen every key, and nobody ever had more than one block.

## Your task

Take in your own block with q @ k.T. Then shift k and v, take in the next ones, and so on for all blocks. After the last one, do not send any more. Return mix / weight.

## Not in this stage

- A GPT must not look at later tokens. Then blocks that come later in the text get no weight.

## Example

```python
>>> q, k, v = np.eye(4), np.eye(4), np.arange(4.0)[:, None]
>>> p = np.exp(q @ k.T); right = p @ v / p.sum(1, keepdims=True)
>>> parts = Cluster(2).run(attend, *(Each(np.split(a, 2)) for a in (q, k, v)))
>>> np.allclose(np.concatenate(parts), right)
True
```

## Predict

> Which way sends less: the blocks go round, or everybody collects all of them with all_gather?

## Check

```bash
forja test distributed-training-from-scratch --stage 57
```

Next: `forja stage distributed-training-from-scratch 58`
