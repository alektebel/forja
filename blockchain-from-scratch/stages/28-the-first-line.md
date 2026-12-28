# Stage 28: The first line

**Edit:** `blocks.py` → `first_tx`

## Context

The first transaction in each block is special. It makes money out of nothing. In 2010 two blocks in Bitcoin repeated an older one: same name, same place, so the new coin replaced the old one. That is why the height is in it.

## Your task

Return a Tx without spends and with one coin: `amount` for `owner`. The note is "block 7" for height 7.

## Example

```python
>>> first_tx(7, "ann", 5000)
Tx(spends=(), coins=(Coin(amount=5000, owner='ann'),), note='block 7')
```

## Predict

> Without the note, what would two blocks of the same miner have in common?

## Check

```bash
forja test blockchain-from-scratch --stage 28
```

Next: `forja stage blockchain-from-scratch 29`
