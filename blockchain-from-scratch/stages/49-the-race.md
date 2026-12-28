# Stage 49: The race

**Edit:** `attack.py` → `catch_up`

## Context

In the network the thief needed luck: a cut. But he can also build his own branch in secret. The others are some blocks ahead. Can he make up for it?

## Your task

`share` is his part of all computing power, so each new block is his with this chance. Return the chance that he ever makes up for `behind` blocks: 1.0 if he has half or more, or if he is not behind. Otherwise (share / rest) ** behind, where rest is 1 - share.

## Example

```python
>>> catch_up(0.25, 1)
0.3333333333333333
>>> catch_up(0.5, 100)
1.0
```

## Predict

> He has a third of the power and is 3 blocks behind. Is his chance 1/8 or 1/27?

## Check

```bash
forja test blockchain-from-scratch --stage 49
```

Next: `forja stage blockchain-from-scratch 50`
