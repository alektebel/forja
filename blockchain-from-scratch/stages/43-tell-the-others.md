# Stage 43: Tell the others

**Edit:** `node.py` → `Node.tell`

## Context

There is no centre in this network. Each computer tells its neighbours what it knows, and they tell theirs.

## Your task

Send (kind, data) to each name in self.network.neighbours(self.name), but not to `but`. self.network.send(sender, receiver, kind, data) sends one message.

## Example

```python
>>> node.name, node.network.neighbours("ann")
('ann', ['bob', 'eve'])
>>> node.tell("tx", "...", but="bob")
>>> node.network.sent
[('ann', 'eve', 'tx', '...')]
```

## Predict

> Why not tell the one who told you?

## Check

```bash
forja test blockchain-from-scratch --stage 43
```

Next: `forja stage blockchain-from-scratch 44`
