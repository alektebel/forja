# Stage 80: Read only the best

**Edit:** `heads.py` → `sparse_attention`

## Context

Now the attention itself: every head of a token looks at the same k keys. No gradient goes through the choice. In DeepSeek V3.2 the indexer learns on its own.

## Your task

Make the mask with keep_best(index_scores(x.data, arrays of w), k). Then as self_attention: rope on queries and keys, scores / sqrt(S), fill where masked, softmax, @ v, merge, @ w["out"].

## Example

```python
>>> w = weights(Config(vocab=11), "dsa")["blocks"][0]
>>> sparse_attention(Tensor(np.ones((1, 3, 32))), w, 4, 2).shape
(1, 3, 32)
```

## Predict

> With 1,000,000 tokens and k = 2048, what fraction of the scores is computed?

## Check

```bash
forja test llm-from-scratch --stage 80
```

Next: `forja stage llm-from-scratch 81`
