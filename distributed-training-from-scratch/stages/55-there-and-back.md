# Stage 55: There and back

**Edit:** `experts.py` → `visit`

## Context

Expert i lives on machine i. The tokens must travel to it, and the answers must come back to the right places.

## Your task

x is (tokens, width), and chosen has the expert of each token. Send each machine the tokens for its expert. Call expert(tokens) for what you got from each machine. Send the answers back. Return an array like x, with 0 for tokens with -1.

## Example

```python
>>> async def work(me, x, chosen):
...     return await visit(me, lambda part: part + 100 * me.rank, x, chosen)
>>> x = np.array([[1.0], [2.0], [3.0]])
>>> Cluster(2).run(work, x, np.array([1, 0, -1]))[0].tolist()
[[101.0], [2.0], [0.0]]
```

## Predict

> How does the answer find its way back, though no token carries its number?

## Check

```bash
forja test distributed-training-from-scratch --stage 55
```

Next: `forja stage distributed-training-from-scratch 56`
