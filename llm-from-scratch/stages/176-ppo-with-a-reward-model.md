# Stage 176: PPO with a reward model

**Edit:** `rlhf.py` → `ppo`

## Context

The loop of GRPO (stage 110), with two changes: the scores come from the reward model, and the advantages from the critic, by GAE.

## Your task

As grpo, per step: prompt, `group` answers, score = reward_of(rm, ...).data, group_batch once, values = head_scores(model, cfg, x).data * m, adv = gae(token_rewards(...)). `inner` times: apply ppo_loss with returns adv + values. Return the mean scores.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); m = with_head(init_params(cfg))
>>> len(ppo(m, init_params(cfg), with_head(init_params(cfg)), cfg, [[1]], 2, 2, group=2))
2
```

## Predict

> The reward model's scores go up while the checker's accuracy goes down. What is the policy doing?

## Check

```bash
forja test llm-from-scratch --stage 176
```

Next: `forja stage llm-from-scratch 177`
