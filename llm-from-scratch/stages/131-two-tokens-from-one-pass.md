# Stage 131: Two tokens from one pass

**Edit:** `ahead.py` → `two_guesses`

## Context

After training, the MTP block can draft the second token: a = the best next token, then look_ahead with a guesses the one after. A draft to check, not an answer.

## Your task

x = np.array([ids]). h = hidden. a = argmax of scores at the last position. Then the best of scores(look_ahead(params, cfg, h[:, -1:], [[a]])). Return [a, b] as ints.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> len(two_guesses(weights(cfg), cfg, [1, 2]))
2
```

## Predict

> How would you check b without trusting it?

## Check

```bash
forja test llm-from-scratch --stage 131
```

Next: `forja stage llm-from-scratch 132`
