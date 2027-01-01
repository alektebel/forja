# Stage 142: One model, five ways

**Edit:** `positions.py` → `forward_as`

## Context

The model of forward(), with positions of one kind: none, learned, sinusoid, rope or alibi.

## Your task

x = placed(params, embed, kind). turn = rope for "rope", else nothing. bias = alibi(heads, T) for "alibi", else 0.0. Each block with attention_with. Then the last norm and @ embed.T.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> forward_as(weights(cfg), cfg, np.array([[1, 2, 3]]), "alibi").shape
(1, 3, 11)
```

## Predict

> With none, can the model still tell the first token from the third?

## Check

```bash
forja test llm-from-scratch --stage 142
```

Next: `forja stage llm-from-scratch 143`
