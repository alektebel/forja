# Stage 171: A reward for an answer

**Edit:** `rlhf.py` → `reward_of`

## Context

A reward model reads the prompt and the whole answer, and says one number: its head at the last token. InstructGPT started it from the SFT model.

## Your task

Return a (B,) Tensor: for each (prompt, answer), the ids prompt + answer padded with 0 to the longest, and head_scores at the last real token of each row.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); m = with_head(init_params(cfg))
>>> reward_of(m, cfg, [([1], [2]), ([3], [4, 5])]).shape
(2,)
```

## Predict

> Why the last real token, and not the last column?

## Check

```bash
forja test llm-from-scratch --stage 171
```

Next: `forja stage llm-from-scratch 172`
