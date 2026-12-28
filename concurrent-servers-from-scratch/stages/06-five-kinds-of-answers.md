# Stage 6: Five kinds of answers

**Edit:** `messages.py` → `write_reply`

## Context

Redis marks each answer with its first byte: + for a short text, : for a number, - for an error, $ for a word, and $-1 for nothing. So the client knows what it gets before it reads it.

## Your task

Return the bytes for value. A str: `+` and the text. An int: `:` and the number. An Exception: `-ERR `, and its text. Each ends with \r\n. Bytes and None: use write_word.

## Example

```python
>>> write_reply("OK"), write_reply(42), write_reply(b"42")
(b'+OK\r\n', b':42\r\n', b'$2\r\n42\r\n')
>>> write_reply(ValueError("not a number"))
b'-ERR not a number\r\n'
```

## Predict

> Why are 42 and b"42" different answers?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 6
```

Next: `forja stage concurrent-servers-from-scratch 7`
