# Stage 48: Your turn

**Edit:** `node.py` → `Node.found`

## Context

Your computer won the lottery. Nobody has to give you permission for your block. After this stage, `python3 run.py` starts the network, cuts it in two, and a thief uses the cut.

## Your task

Make a block after the tip: its height is one more, its time is `time`, but at least one second after the tip. Take the target from self.next_target() and up to MOST payments from the pool. The reward is for self.owner. Then give it to self.on_block, with your own name as the sender.

## Example

```python
>>> node.found(time=60)
>>> tip = node.chain.entries[node.chain.tip]
>>> tip.height, tip.block.header.time
(1, 60)
```

## Predict

> Why do you check your own block like that of a stranger?

## Check

```bash
forja test blockchain-from-scratch --stage 48
```

Next: `forja stage blockchain-from-scratch 49`
