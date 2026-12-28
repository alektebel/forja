# Stage 3: A word with its length

**Edit:** `messages.py` → `take_word`

## Context

How do you send a word that contains spaces, or the end of a line? Redis says first how long it is: $5, then exactly 5 bytes. So a word can hold everything, also a picture.

## Your task

data begins with `$`, the length, \r\n, then so many bytes, and \r\n again. Return the word and the rest, or None if it is not complete. Raise ValueError if the first byte is not `$`, if the length is below 0 or above WORD, or if \r\n is missing after the word.

## Example

```python
>>> take_word(b"$5\r\na\r\nbc\r\n$1")
(b'a\r\nbc', b'$1')
>>> take_word(b"$5\r\na\r\nb") is None
True
```

## Predict

> Why must a wrong first byte raise an error at once, and not return None?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 3
```

Next: `forja stage concurrent-servers-from-scratch 4`
