# Stage 4: A whole command

**Edit:** `messages.py` → `take_command`

## Context

`GET a` is sent as *2 and two words. A person with telnet does not want to count, so Redis also takes a plain line with spaces.

## Your task

Return the list of words and the rest, or None if it is not complete. If the first line does not begin with `*`, its words are line.split(). Otherwise the number after `*` says how many words follow, at most WORDS. With more, raise ValueError. 0 or less means an empty list.

## Example

```python
>>> take_command(b"*2\r\n$3\r\nGET\r\n$1\r\na\r\nPI")
([b'GET', b'a'], b'PI')
>>> take_command(b"GET a\r\nPI")
([b'GET', b'a'], b'PI')
>>> take_command(b"*2\r\n$3\r\nGET\r\n") is None
True
```

## Predict

> When the second word is missing, you forget the first one again. When would that be too slow?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 4
```

Next: `forja stage concurrent-servers-from-scratch 5`
