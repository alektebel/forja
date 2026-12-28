# Stage 3: Create a link

**Edit:** `links.py` → `Shortener.create`

## Context

Now store something. Printed codes live for years, so a code that was used once must never point to another place, even after it expires.

## Your task

Store Link(url, expires) in self.links and return its code. Use `code` if given, but raise ValueError if it was ever used. Otherwise take the next free code. The link expires `seconds` after `now`, or never if seconds is None.

## Example

```python
>>> s.create('https://x.example', now=0, code='sale', seconds=60)
'sale'
```

## Predict

> What should happen with a link that is made to live for 0 seconds?

## Check

```bash
forja test infrastructure-from-scratch --stage 3
```

Next: `forja stage infrastructure-from-scratch 4`
