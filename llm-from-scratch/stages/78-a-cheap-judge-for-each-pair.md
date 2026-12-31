# Stage 78: A cheap judge for each pair

**Edit:** `heads.py` → `index_scores`

## Context

DSA (DeepSeek V3.2) keeps every key, but a token reads only k of them. A small indexer chooses: a few heads with ReLU, and one key per token for all heads. It costs O(T^2) too, but very little.

## Your task

On arrays. k = x @ w["index_key"] (B, T, D). q = x @ w["index_query"], as (B, T, J, D). For each query t, key s: the sum over heads j of (x @ w["index_weight"])[t, j] * relu(q[t, j] . k[s]).

## Not in this stage

- How the indexer learns: from the main model's attention, with a KL loss.

## Example

```python
>>> w = {"index_key": np.ones((2, 1)), "index_query": np.ones((2, 2)), "index_weight": np.ones((2, 2))}
>>> index_scores(np.ones((1, 2, 2)), w)
array([[[16., 16.],
        [16., 16.]]])
```

## Predict

> Why ReLU, and not softmax?

## Check

```bash
forja test llm-from-scratch --stage 78
```

Next: `forja stage llm-from-scratch 79`
