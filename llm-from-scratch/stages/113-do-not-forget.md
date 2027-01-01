# Stage 113: Do not forget

**Edit:** `whole.py` → `replay`

## Context

Fine-tuning on sums only makes the model forget the language: its loss on stories goes from 0.6 to 17. Mix pieces of the pretraining text into the fine-tuning data.

## Your task

rng = Random(seed). `count` times: start = rng.randrange(len(ids) - length - 1); add the pair ([ids[start]], ids[start + 1:start + 1 + length]). Return the pairs.

## Example

```python
>>> replay(list(range(50)), 2, 3, seed=0)
[([24], [25, 26, 27]), ([26], [27, 28, 29])]
```

## Predict

> The answer of a replayed pair is the text itself. What does the mask grade in it?

## Check

```bash
forja test llm-from-scratch --stage 113
```

Next: `forja stage llm-from-scratch 114`
