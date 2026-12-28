# Stage 34: Questions and answers

**Edit:** `train.py` → `batch`

## Context

The text is its own answer key: for each token, the right answer is the next one.

## Your task

For each start, take length ids for x, and the length ids that begin one place later for y. Return two int arrays.

## Example

```python
>>> batch([5, 6, 7, 8], [0], 2)
([[5, 6]], [[6, 7]])
```

## Predict

> A window has 48 tokens. How many predictions does the model practise on?

## Check

```bash
forja test llm-from-scratch --stage 34
```

Next: `forja stage llm-from-scratch 35`
