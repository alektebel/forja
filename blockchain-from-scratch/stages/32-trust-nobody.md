# Stage 32: Trust nobody

**Edit:** `blocks.py` → `check_body`

## Context

Somebody sends you a block. He did the work, but that does not make him honest. In July 2015 many Bitcoin miners did not look into the blocks of others, and built several blocks on a wrong one.

## Your task

Raise Invalid if there are no transactions or the root is wrong. Then run all but the first, starting with `coins`. Check the first one: it may take the reward for this height and the fees. Apply it after the others, and return the coins.

## Example

```python
>>> block = make_block("p", 3, 60, 2**255, (), {}, "ann")
>>> list(check_body(block, 3, {}).values())
[Coin(amount=5000, owner='ann')]

```

## Predict

> Why can no payment in this block use the coin of the first transaction?

## Check

```bash
forja test blockchain-from-scratch --stage 32
```

Next: `forja stage blockchain-from-scratch 33`
