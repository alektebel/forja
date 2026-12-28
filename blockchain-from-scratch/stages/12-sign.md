# Stage 12: Sign

**Edit:** `keys.py` → `sign`

## Context

Now you can sign a payment. Everybody can check it, and nobody learns the secret. It needs a second secret, k, and another one for each message. In stage 14 you will see what happens if somebody uses k twice.

## Your task

k is the digest of [secret, message] as a number, modulo N. Return (point, s): point is k * G, and s is k + challenge * secret, modulo N. The challenge is for this point, your public key and the message.

## Example

```python
>>> point, s = sign(11, "pay 10")
>>> on_curve(point), 0 <= s < N
(True, True)
```

## Predict

> Why is it not enough to make k from the message alone?

## Check

```bash
forja test blockchain-from-scratch --stage 12
```

Next: `forja stage blockchain-from-scratch 13`
