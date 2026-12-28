# Stage 1: Text becomes numbers

**Edit:** `tokenizer.py` → `text_to_ids`

## Context

A language model only handles numbers. Every string is already a row of bytes, each from 0 to 255.

## Your task

Return the UTF-8 bytes of the text as a list of ints.

## Example

```python
>>> text_to_ids('hi')
[104, 105]
```

## Predict

> How many ids does 'é' give?

## Check

```bash
forja test llm-from-scratch --stage 1
```

Next: `forja stage llm-from-scratch 2`
