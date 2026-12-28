# Stage 34: Harder or easier

**Edit:** `chain.py` → `Chain.target_after`

## Context

Nobody announces a new target. Each computer works it out from the blocks that it has, and all get the same.

## Your task

Usually, return the target of `parent`. But if the height of the parent is WINDOW, 2 * WINDOW and so on, return next_target for the seconds between the block WINDOW places before it and the parent.

## Not in this stage

- Bitcoin looks at 2016 blocks, but only at the 2015 waiting times between them. It is a mistake from 2009, and changing it would break the agreement.

## Example

```python
>>> WINDOW, chain.entries[tenth].height, chain.entries[tenth].block.header.time
(10, 10, 300)
>>> chain.target_after(tenth) == next_target(old, 300)
True
```

## Predict

> Between the block at height 10 and the one at 20, how many times did somebody wait for a block?

## Check

```bash
forja test blockchain-from-scratch --stage 34
```

Next: `forja stage blockchain-from-scratch 35`
