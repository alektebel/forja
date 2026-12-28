# Stage 44: Your GPT speaks

**Edit:** `generate.py` → `next_logits`

## Context

Your generate loop needs a function from ids to scores. Give it one that uses the transformer, and run `python3 llm.py` to read what it writes.

## Your task

Give forward the newest cfg.context ids, as an array with one row, and return the scores at the last position as a list of floats.

## Example

```python
>>> len(next_logits(params, cfg, [1, 2, 3]))
320
```

## Predict

> The context is 48 and the text has 60 tokens. Which tokens can the model not see?

## Check

```bash
forja test llm-from-scratch --stage 44
```

Next: `forja stage llm-from-scratch 45`
