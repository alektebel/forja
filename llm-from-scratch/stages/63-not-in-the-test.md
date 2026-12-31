# Stage 63: Not in the test

**Edit:** `copies.py` → `clean_split`

## Context

Lee and others found that 4.6% of C4's test pages had a near copy in its training data. When a copy is in both, the one in the training data goes.

## Your task

Return the training lines that are not nearly the same as any test line. Compare words: alike is 1 - edits / (words of the longer one). Nearly the same means alike is more than `limit`.

## Example

```python
>>> clean_split(["mia has the red kite.", "leo is in the park."], ["mia has the blue kite."], 0.7)
['leo is in the park.']
```

## Predict

> After this, the test loss goes up. Did the model get worse?

## Check

```bash
forja test llm-from-scratch --stage 63
```

Next: `forja stage llm-from-scratch 64`
