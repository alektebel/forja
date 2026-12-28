# Stage 5: A word as an answer

**Edit:** `messages.py` → `write_word`

## Context

Now the other direction. An answer can be a word, and it can be: there is nothing. An empty word is something else, so nothing needs its own sign.

## Your task

Return the bytes for a word: `$`, the length, \r\n, the word, \r\n. For None return b"$-1\r\n".

## Example

```python
>>> write_word(b"hello")
b'$5\r\nhello\r\n'
>>> write_word(None)
b'$-1\r\n'
```

## Predict

> What would a client see if you sent an empty word for a key that does not exist?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 5
```

Next: `forja stage concurrent-servers-from-scratch 6`
