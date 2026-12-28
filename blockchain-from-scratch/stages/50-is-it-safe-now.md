# Stage 50: Is it safe now?

**Edit:** `attack.py` → `risk`

## Context

You wait for some confirmations before you send the goods. In that time the thief works too, and he may already be ahead. The Bitcoin paper ends with a calculation like this one.

## Your task

While the others find z blocks, he finds k. The chance of k = 0 is rest ** z. For the next k, multiply by share * (z + k) / (k + 1). For each k up to z, multiply its chance by that of never catching up from z + 1 - k behind. Return 1 less the sum.

## Not in this stage

- He must get ahead, because of two equal branches the older one stays, and he begins when he pays. The paper gives him one block before that. Then the risk is larger: 1.7% in place of 0.3% for 10% and 3 blocks.

## Example

```python
>>> round(risk(0.1, 1), 4)
0.0311
>>> round(risk(0.1, 6), 4)
0.0001
```

## Predict

> Is waiting for 6 confirmations twice as safe as waiting for 3?

## Check

```bash
forja test blockchain-from-scratch --stage 50
```

Next: `forja stage blockchain-from-scratch 51`
