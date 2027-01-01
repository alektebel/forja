# Stage 127: Stop before the words

**Edit:** `ahead.py` → `hidden`

## Context

For MTP, the last hidden state is needed, not only the scores.

## Your task

Return model.forward without its last line: embed, then every block with self_attention. (B, T, C).

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> hidden(init_params(cfg), cfg, np.array([[1, 2, 3]])).shape
(1, 3, 8)
```

## Predict

> What is the one line of forward left out?

## Check

```bash
forja test llm-from-scratch --stage 127
```

Next: `forja stage llm-from-scratch 128`
