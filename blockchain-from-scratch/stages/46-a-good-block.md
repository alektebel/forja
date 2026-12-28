# Stage 46: A good block

**Edit:** `node.py` → `Node.accept`

## Context

A block arrives and you know its parent. Now all that you built works together.

## Your task

Try to add it to self.chain. If it raises Invalid, return False. If the tip changed, call self.refresh with the old tip. Then tell all but the sender: the kind is "block". Return True.

## Example

```python
>>> node.accept("bob", block)
True
>>> node.accept("bob", wrong)
False
```

## Predict

> A good block does not change the tip, because its branch has less work. Why tell the others anyway?

## Check

```bash
forja test blockchain-from-scratch --stage 46
```

Next: `forja stage blockchain-from-scratch 47`
