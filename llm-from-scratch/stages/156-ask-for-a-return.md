# Stage 156: Ask for a return

**Edit:** `decision.py` → `rollout`

## Context

Start at 0 asking for `target`. Each step: tell the model what is still wanted and where it is, take its action, and take the reward off what is wanted.

## Your task

pos, to_go, ids, total = 0, target, [], 0. Up to 12 steps: ids += return and state tokens; choose; append the action token; step; to_go -= reward, total += reward; stop at the door. Return total.

## Example

```python
>>> cfg = Config(vocab=21, width=8, heads=2, layers=1)
>>> -12 <= rollout(init_params(cfg), cfg, -5) <= -5
True
```

## Predict

> Ask for -9, worse than it can do. Will it dawdle on purpose?

## Check

```bash
forja test llm-from-scratch --stage 156
```

Next: `forja stage llm-from-scratch 157`
