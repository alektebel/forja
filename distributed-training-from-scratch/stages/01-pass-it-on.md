# Stage 1: Pass it on

**Edit:** `talk.py` → `shift`

## Context

A large model is trained by thousands of machines. Each has its own memory, and sees nothing of the others. They can only send messages. All of them run your function at the same time, each with its own `me`.

## Your task

Send x to the machine on your right, rank + 1. The right neighbour of the last machine is machine 0. Return what your left neighbour sent. `me.send(to, x)` sends; `await me.recv(rank)` waits for a message. The top of cluster.py tells more.

## Example

```python
>>> Cluster(4).run(shift, Each([10, 11, 12, 13]))
[13, 10, 11, 12]
```

## Predict

> All machines first wait, and send after that. What happens?

## Check

```bash
forja test distributed-training-from-scratch --stage 1
```

Next: `forja stage distributed-training-from-scratch 2`
