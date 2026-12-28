# Stage 5: Learn a vocabulary

**Edit:** `tokenizer.py` → `train_bpe`

## Context

Count, choose, merge, repeat. Each round can build on tokens made in the rounds before it.

## Your task

Learn up to num_merges merges and return {pair: new_id}. New ids start at 256. Stop early if no pairs are left.

## Example

```python
>>> train_bpe('ababab', 1)
{(97, 98): 256}
```

## Predict

> What is the second merge learned from 'ababab'?

## Check

```bash
forja test llm-from-scratch --stage 5
```

Next: `forja stage llm-from-scratch 6`
