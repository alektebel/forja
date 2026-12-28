# Stage 23: A lottery

**Edit:** `blocks.py` → `enough_work`

## Context

Two payments use the same coin. Which was first? One computer has to decide, and a lottery says which. The fingerprint of its block is a number, and it wins if it is small enough. The limit is called the target.

## Your task

Return whether the fingerprint of this block, as a number, is below header.target. block_id(header) gives the fingerprint, as text with hexadecimal digits.

## Example

```python
>>> enough_work(Header("p", "r", time=0, target=2**256))
True
>>> enough_work(Header("p", "r", time=0, target=1))
False
```

## Predict

> The target is half as large. How many more tries do you need?

## Check

```bash
forja test blockchain-from-scratch --stage 23
```

Next: `forja stage blockchain-from-scratch 24`
