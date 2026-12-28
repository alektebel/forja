# Stage 47: A piece is missing

**Edit:** `node.py` → `Node.on_block`

## Context

Your computer was cut off for an hour. Then a block arrives, and you do not know its parent. It would be wrong to throw it away.

## Your task

If the block is in self.chain.entries, do nothing. If its parent is not, append it to the list self.waiting[parent], and send ("want", parent) to the sender. Otherwise accept it. If that worked, take the blocks from the waiting list for this one, and call self.on_block for each, with the same sender.

## Not in this stage

- With a thousand missing blocks, a function that calls itself goes too deep for Python. A real computer also limits how many blocks can wait, or a stranger could fill its memory.

## Example

```python
>>> node.on_block("bob", second)              # the parent `first` is missing
>>> node.network.sent == [("ann", "bob", "want", second.header.parent)]
True
```

## Predict

> You missed nine blocks, and the tenth arrives. How many questions do you ask?

## Check

```bash
forja test blockchain-from-scratch --stage 47
```

Next: `forja stage blockchain-from-scratch 48`
