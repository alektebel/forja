# Stage 110: Learn from trying

**Edit:** `reinforce.py` → `grpo`

## Context

The loop: a prompt, a group of tries, their rewards, their advantages, and `inner` updates on the same group. It only needs score(): no right answer to copy.

## Your task

rng = Random(seed), state = new_state. Each step: prompt = rng.choice. `group` answers by sample_answer(..., rng). Rewards by score(prompt, answer). group_batch once, advantages as a (G, 1) array, then `inner` times apply(grpo_loss(...)). Return each step's mean reward.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg); import copy
>>> len(grpo(p, copy.deepcopy(p), cfg, [[1]], lambda q, a: 1.0, 2, 99, group=2))
2
```

## Predict

> Compare in llm.py: GRPO, DPO, and 100 more steps of SFT. Which needs the right answers?

## Check

```bash
forja test llm-from-scratch --stage 110
```

Next: `forja stage llm-from-scratch 111`
