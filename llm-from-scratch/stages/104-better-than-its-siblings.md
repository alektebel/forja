# Stage 104: Better than its siblings

**Edit:** `reinforce.py` → `advantages`

## Context

GRPO (Shao et al., 2024) has no value model. It samples a group of answers to one prompt, and an answer is good if its reward is above the group's mean.

## Your task

Return (r - mean) / std for each reward, with std of the whole group (divide by n). If all rewards are equal, return all 0.

## Not in this stage

- Dr. GRPO (2025) drops the std: it gives more weight to prompts that are almost always right or wrong.

## Example

```python
>>> advantages([2.0, 4.0]), advantages([1.0, 1.0])
([-1.0, 1.0], [0.0, 0.0])
```

## Predict

> All 8 answers are right. What does the model learn from this group?

## Check

```bash
forja test llm-from-scratch --stage 104
```

Next: `forja stage llm-from-scratch 105`
