# Stage 68: How good is the judge?

**Edit:** `judge.py` → `f1`

## Context

FineWeb-Edu's judge agrees with its teacher with an F1 of 0.82. Accuracy would hide a judge that says 'bad' to everything when most pages are bad.

## Your task

truth and guess are lists of 0 and 1. Return 2 * hits / (good ones + ones called good), where a hit is a 1 in both. If both sums are 0, return 0.

## Example

```python
>>> f1([1, 1, 1, 0, 0], [1, 1, 0, 1, 0])
0.6666666666666666
```

## Predict

> 9 pages of 10 are bad, and the judge says bad to all. What are its accuracy and its F1?

## Check

```bash
forja test llm-from-scratch --stage 68
```

Next: `forja stage llm-from-scratch 69`
