# Stage 31: A prompt with source ids

**Edit:** `generate.py` → `build_prompt`

## Context

The model can cite only what it can name. Each source goes into the prompt with its chunk id, so the answer can point back, and a wrong answer can be traced.

## Your task

Return one string of lines joined by newlines: INSTRUCTION (given), then '[id] text' for each source in order, then 'Question: ' followed by the question.

## Example

```python
>>> print(build_prompt('Why?', [('a#0', 'Because.')]).split(chr(10))[1])
[a#0] Because.
```

## Predict

> What can the model not do if the ids are left out?

## Check

```bash
forja test rag-from-scratch --stage 31
```

Next: `forja stage rag-from-scratch 32`
