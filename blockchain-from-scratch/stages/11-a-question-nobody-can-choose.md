# Stage 11: A question nobody can choose

**Edit:** `keys.py` → `challenge`

## Context

To prove that you know a secret, somebody asks you a random question that only the secret can answer. But nobody is there to ask. So a fingerprint asks.

## Your task

Return the digest of [point, owner, message] as a number, modulo N. int(text, 16) reads hexadecimal digits.

## Example

```python
>>> 0 <= challenge(G, G, "hi") < N
True
>>> challenge(G, G, "hi") == challenge(G, G, "ho")
False
```

## Predict

> What could go wrong if the message were not in the question?

## Check

```bash
forja test blockchain-from-scratch --stage 11
```

Next: `forja stage blockchain-from-scratch 12`
