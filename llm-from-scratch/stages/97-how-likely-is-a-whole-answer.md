# Stage 97: How likely is a whole answer?

**Edit:** `prefer.py` → `seq_logprob`

## Context

To compare two answers, you need one number for each: the sum of the log probabilities of its tokens, given the prompt.

## Your task

pairs is a list of (prompt ids, answer ids). Make batch_of(pairs), run forward, take token_logprobs, multiply by the mask, and sum over each row. Return a (B,) Tensor.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> seq_logprob(init_params(cfg), cfg, [([1], [2, 3]), ([4], [5])]).shape
(2,)
```

## Predict

> A long answer and a short one: which has the lower sum, all else equal?

## Check

```bash
forja test llm-from-scratch --stage 97
```

Next: `forja stage llm-from-scratch 98`
