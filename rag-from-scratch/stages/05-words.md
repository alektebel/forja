# Stage 5: Words

**Edit:** `text.py` → `tokenize`

## Context

Before text can be weighted it is split into words. The same rule must be used for chunks and questions, or 'Chain?' never meets 'chain'.

## Your task

Return the lowercase runs of letters and digits of text, in order.

## Example

```python
>>> tokenize('Brakes: 2 years!')
['brakes', '2', 'years']
```

## Predict

> What does tokenize('e-bike') give?

## Check

```bash
forja test rag-from-scratch --stage 5
```

Next: `forja stage rag-from-scratch 6`
