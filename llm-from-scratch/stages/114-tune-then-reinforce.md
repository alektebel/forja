# Stage 114: Tune, then reinforce

**Edit:** `whole.py` → `post_train`

## Context

SFT first, on the sums and the replayed text. Then GRPO on the sums alone, with ref a copy of the model after SFT.

## Your task

tuned = copy.deepcopy(params). sft(tuned, cfg, sums + old, sft_steps). score(p, a) = reward(decode(p, merges), decode(a, merges)). grpo(tuned, a copy of tuned, cfg, the prompts of sums, score, rl_steps, stop). Return tuned.

## Example

```python
>>> callable(post_train)
True
```

## Predict

> Why is ref the model after SFT, and not the pretrained one?

## Check

```bash
forja test llm-from-scratch --stage 114
```

Next: `forja stage llm-from-scratch 115`
