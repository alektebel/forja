# Stage 109: Freeze the old policy

**Edit:** `reinforce.py` → `group_batch`

## Context

Before the updates, remember how likely each token was under the model that sampled it (old), and under ref. Both stay fixed while the model changes.

## Your task

x, y, m = batch_of of (prompt, answer) for each answer. old = token_logprobs(forward(params, cfg, x), y).data, and the same with ref. Return (x, y, m, old, ref's).

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg)
>>> [np.shape(a) for a in group_batch(p, p, cfg, [1], [[2, 3], [4]])]
[(2, 2), (2, 2), (2, 2), (2, 2), (2, 2)]
```

## Predict

> If old were computed again before each update, what would the ratio always be?

## Check

```bash
forja test llm-from-scratch --stage 109
```

Next: `forja stage llm-from-scratch 110`
