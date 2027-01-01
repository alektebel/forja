# Stage 27: Citations that do not hold

**Edit:** `cite.py` → `bad_citations`

## Context

A citation can be wrong even when the claim is true: it points at a source that does not say it, or at one the model was never shown.

## Your task

Return the ids in cites that are not among supporting(claim, context, threshold), in the order cited.

## Example

```python
>>> bad_citations('Costs 15 euros.', ['a', 'b'], [('a', 'It costs 15 euros.'), ('b', 'Free.')])
['b']
```

## Predict

> The model cites 'x#4', which is not in the context. Good or bad?

## Check

```bash
forja test rag-from-scratch --stage 27
```

Next: `forja stage rag-from-scratch 28`
