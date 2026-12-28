# Stage 14: Steal a key

**Edit:** `keys.py` → `steal`

## Context

In 2010 a group showed how they had found a key with which Sony signed programs for its console. Sony had used the same k each time. You will now do the same.

## Your task

`first` and `second` are (message, signature), and both signatures have the same point. Return the secret: (s1 - s2) / (challenge1 - challenge2), modulo N.

## Not in this stage

- Sony used another kind of signature, ECDSA. The mistake and the idea are the same.

## Example

```python
>>> k = 5; point = public(k)      # bob uses the same k twice
>>> two = [(m, (point, (k + challenge(point, public(12), m) * 12) % N)) for m in ("a", "b")]
>>> steal(public(12), *two)
12
```

## Predict

> How can you see, from outside, that somebody used the same k twice?

## Check

```bash
forja test blockchain-from-scratch --stage 14
```

Next: `forja stage blockchain-from-scratch 15`
