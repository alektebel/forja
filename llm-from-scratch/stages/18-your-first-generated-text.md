# Stage 18: Your first generated text

**Edit:** `bigram.py` → `generate`

## Context

A language model writes one token at a time. Each new token becomes part of the input for the next. Run `python3 llm.py` after this stage and it will write.

## Your task

Add n tokens to a copy of ids. For each one, call next_logits with everything so far and give the scores to pick.

## Example

```python
>>> generate(lambda ids: [0.0, 1.0], [5, 6], 3, greedy)
[5, 6, 1, 1, 1]
```

## Predict

> To add 3 tokens, how many times do you call the model?

## Check

```bash
forja test llm-from-scratch --stage 18
```

Next: `forja stage llm-from-scratch 19`
