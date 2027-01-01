# Stage 102: Preference tuning

**Edit:** `prefer.py` → `dpo`

## Context

Now the loop. ref is the model before, and never changes. Each step reads triples, not samples: DPO never asks the model to answer while it trains.

## Your task

rng, state as in sft. Each step: `size` triples by rng.choice. chosen = seq_logprob of (prompt, right); rejected of (prompt, its answer); ref's as .data. dpo_loss, then with_nll(loss, chosen, tokens of the chosen answers, alpha), apply. Return the losses.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg)
>>> import copy; len(dpo(p, copy.deepcopy(p), cfg, [([1], [2], [3])], 2, size=1))
2
```

## Predict

> DPO's loss falls close to 0. Will the accuracy rise with it?

## Check

```bash
forja test llm-from-scratch --stage 102
```

Next: `forja stage llm-from-scratch 103`
