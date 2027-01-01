# Stage 105: Try something

**Edit:** `reinforce.py` → `sample_answer`

## Context

To learn what works, the model must try different answers: draw each token with sample(), not the best one.

## Your task

As reply, but each token is sample(next_logits(params, cfg, prompt + ids), rng, temperature). Up to `stop` or `most` tokens.

## Example

```python
>>> from random import Random
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> len(sample_answer(init_params(cfg), cfg, [1], 99, Random(0), most=3))
3
```

## Predict

> With temperature 0.1, how often do the 8 answers of a group differ?

## Check

```bash
forja test llm-from-scratch --stage 105
```

Next: `forja stage llm-from-scratch 106`
