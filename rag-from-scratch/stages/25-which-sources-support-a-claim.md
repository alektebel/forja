# Stage 25: Which sources support a claim

**Edit:** `cite.py` → `supporting`

## Context

A model's answer cites sources. Check it: a claim is supported by a source that holds enough of the claim's content words. A lexical test: it catches an invented number, not a subtle misreading.

## Your task

context is [(id, text)]. Return the ids whose coverage of the claim (tokens of the claim, tokens of the text) is at least threshold.

## Example

```python
>>> supporting('Costs 15 euros.', [('a', 'It costs 15 euros.'), ('b', 'Free.')])
['a']
```

## Predict

> The claim says 20 euros, the source 15. With 4 of 5 words shared, is it supported at 0.6?

## Check

```bash
forja test rag-from-scratch --stage 25
```

Next: `forja stage rag-from-scratch 26`
