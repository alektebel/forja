# Stage 2: Only digits

**Edit:** `messages.py` → `read_number`

## Context

Python's int() is friendly: it also takes spaces, +5 and 1_000. In a language between machines, being friendly causes trouble, because another program understands something else.

## Your task

Return the number in these bytes, as an int. Only 1 to DIGITS digits are fine, perhaps with one minus before them. For everything else raise ValueError.

## Example

```python
>>> read_number(b"-12")
-12
>>> read_number(b"1_000")
Traceback (most recent call last):
ValueError: not a number
```

## Predict

> Python can count as far as you like. Why is there a limit of DIGITS?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 2
```

Next: `forja stage concurrent-servers-from-scratch 3`
