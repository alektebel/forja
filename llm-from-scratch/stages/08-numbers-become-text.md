# Stage 8: Numbers become text

**Edit:** `tokenizer.py` → `decode`

## Context

A model may stop in the middle of a character, because one character can be several bytes.

## Your task

Return the text of a list of ids. Bytes that are not valid UTF-8 show up as the replacement character U+FFFD.

## Example

```python
>>> decode([256, 99], {(97, 98): 256})
'abc'
```

## Predict

> The ids [195, 169] are the two bytes of 'é'. What goes wrong if you decode them one at a time?

## Check

```bash
forja test llm-from-scratch --stage 8
```

Next: `forja stage llm-from-scratch 9`
