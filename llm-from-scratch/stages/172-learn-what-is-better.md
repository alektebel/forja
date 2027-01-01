# Stage 172: Learn what is better

**Edit:** `rlhf.py` → `train_reward`

## Context

People pick the better of two answers; the reward model learns to agree, with your Bradley-Terry loss of stage 98. Here the checker picks: right answer against the model's wrong one.

## Your task

As sft: Random(seed), new_state(model). Each step: `size` (prompt, better, worse) by rng.choice; reward_of the better pairs and of the worse ones; bradley_terry(better, worse); apply. Return the losses.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); m = with_head(init_params(cfg))
>>> len(train_reward(m, cfg, [([1], [2], [3])], 2, size=1))
2
```

## Predict

> The reward model is right on 90% of new pairs. Is that good enough to train against?

## Check

```bash
forja test llm-from-scratch --stage 172
```

Next: `forja stage llm-from-scratch 173`
