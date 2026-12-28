# Stage 7: Open one token

**Edit:** `tokenizer.py` → `expand`

## Context

To read what a model writes you must go back from tokens to bytes. A merged token is two tokens, and those may be merged too.

## Your task

Return the bytes one token stands for. An id below 256 is that single byte. Any other id came from a pair in merges.

## Example

```python
>>> expand(256, {(97, 98): 256})
b'ab'
```

## Predict

> 256 is 'ab' and 257 is (256, 'c'). How many bytes does 257 hold?

## Check

```bash
forja test llm-from-scratch --stage 7
```

Next: `forja stage llm-from-scratch 8`
