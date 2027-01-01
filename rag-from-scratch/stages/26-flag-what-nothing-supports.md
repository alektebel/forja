# Stage 26: Flag what nothing supports

**Edit:** `cite.py` → `unsupported`

## Context

An unsupported sentence reads exactly like a supported one. Each claim, each sentence, is checked on its own.

## Your task

Return the sentences of answer (sentences() is given) that no source of the context supports.

## Example

```python
>>> unsupported('It costs 15 euros. It is blue.', [('a', 'It costs 15 euros.')])
['It is blue.']
```

## Predict

> An answer of three sentences, two supported. Is the answer supported?

## Check

```bash
forja test rag-from-scratch --stage 26
```

Next: `forja stage rag-from-scratch 27`
