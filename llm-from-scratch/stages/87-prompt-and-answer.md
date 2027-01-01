# Stage 87: Prompt and answer

**Edit:** `tune.py` → `join`

## Context

Your model continues stories. To make it answer, show it (prompt, answer) pairs: supervised fine-tuning (SFT). tasks.py gives 100 sums, like '3+4=' and '7.'. The prompt is given; only the answer must be learned.

## Your task

Return (ids, mask): the prompt ids followed by the answer ids, and a list with 0 for each prompt token and 1 for each answer token. Make new lists.

## Example

```python
>>> join([4, 5], [6, 7])
([4, 5, 6, 7], [0, 0, 1, 1])
```

## Predict

> Why not learn the prompt tokens too?

## Check

```bash
forja test llm-from-scratch --stage 87
```

Next: `forja stage llm-from-scratch 88`
