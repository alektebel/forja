# Stage 52: The same words again

**Edit:** `clean.py` → `repeated_words`

## Context

Spam repeats a sentence inside one long line, where repeated_lines sees nothing. So look at groups of n words.

## Your task

Go along the words. If the group of n words starting here was seen before, count its n words and jump behind it. Otherwise remember it and go one word on. Return counted words / all words, or 0 if there are none.

## Example

```python
>>> round(repeated_words("a b c a b c a b c", 3), 3)
0.667
```

## Predict

> Why jump behind a group that was seen, instead of going one word on?

## Check

```bash
forja test llm-from-scratch --stage 52
```

Next: `forja stage llm-from-scratch 53`
