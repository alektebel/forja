# Stage 1: Windows over a text

**Edit:** `chunks.py` → `spans`

## Context

A document is cut into chunks before it is indexed: a whole document is too long to match one question. First the windows: where each chunk starts and ends.

## Your task

Return (start, end) pairs over n characters: windows of size, each starting size - overlap after the last, the last cut at n, none after the window that reaches n. size <= 0, or overlap not in 0..size-1: ValueError.

## Example

```python
>>> spans(7, 3, 1)
[(0, 3), (2, 5), (4, 7)]
```

## Predict

> spans(10, 4, 2): how many windows, and which is the last?

## Check

```bash
forja test rag-from-scratch --stage 1
```

Next: `forja stage rag-from-scratch 2`
