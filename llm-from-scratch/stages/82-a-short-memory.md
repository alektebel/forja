# Stage 82: A short memory

**Edit:** `heads.py` → `window_attention`

## Context

Each token now sees only the last `width` tokens. The cache never grows beyond width tokens, whatever the length of the text.

## Your task

Like self_attention, with window_mask in place of the causal mask: rope on queries and keys, scores / sqrt(S), fill, softmax, @ v, merge, @ w["out"].

## Example

```python
>>> x = Tensor(np.ones((1, 4, 32))); w = weights(Config(vocab=11), "mha")["blocks"][0]
>>> window_attention(x, w, 4, 2).shape
(1, 4, 32)
```

## Predict

> A scene in corpus.py is about 13 tokens long. What happens with a window of 8?

## Check

```bash
forja test llm-from-scratch --stage 82
```

Next: `forja stage llm-from-scratch 83`
