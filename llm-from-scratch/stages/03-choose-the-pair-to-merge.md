# Stage 3: Choose the pair to merge

**Edit:** `tokenizer.py` → `best_pair`

## Context

The most frequent pair is the best candidate. When two are equally frequent, your tokenizer still has to choose the same one every time.

## Your task

Return the pair with the highest count. On a tie return the smallest pair. For an empty dict return None.

## Example

```python
>>> best_pair({(9, 9): 5, (1, 1): 2})
(9, 9)
```

## Predict

> (4, 1) and (2, 8) both appear 3 times. Which one wins?

## Check

```bash
forja test llm-from-scratch --stage 3
```

Next: `forja stage llm-from-scratch 4`
