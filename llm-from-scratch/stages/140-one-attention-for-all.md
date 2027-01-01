# Stage 140: One attention for all

**Edit:** `positions.py` → `attention_with`

## Context

So that each way can be tried in the same model: self_attention, with the turn of queries and keys given (rope, or nothing), and a bias added to the scores.

## Your task

As self_attention, but scores = turn(q) @ turn(k).swap() / sqrt(size) + bias, then the causal mask and softmax as before.

## Example

```python
>>> from engine import rope
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); w = init_params(cfg)["blocks"][0]
>>> x = Tensor(np.ones((1, 3, 8)))
>>> np.allclose(attention_with(x, w, 2, rope, 0.0).data, self_attention(x, w, 2).data)
True
```

## Predict

> With no turn and no bias, what tells a token where it is?

## Check

```bash
forja test llm-from-scratch --stage 140
```

Next: `forja stage llm-from-scratch 141`
