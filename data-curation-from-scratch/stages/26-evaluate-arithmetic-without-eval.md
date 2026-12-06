# Stage 26: Evaluate arithmetic without eval()

**Edit:** `verifier.py` → `evaluate`

## Context

Synthetic reasoning traces are model output: untrusted text. Calling eval() on them runs arbitrary code. Parse arithmetic yourself.

## Your task

In verifier.py, write evaluate(expr) with recursive descent over the provided _tokens(): + - * / with precedence, unary minus, parentheses, exact Fractions. ValueError for anything else.

## Example edit

```python
while peek() in ('*', '/'):
```

## Predict

> What is 10 - 4 - 3, and what does a right-associative parser get?

## Check

```bash
forja test data-curation-from-scratch --stage 26
```

Next: `forja stage data-curation-from-scratch 27`
