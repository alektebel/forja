# Distributed Training From Scratch

Train one small GPT on many machines: all-reduce, DDP, ZeRO and FSDP, tensor and pipeline parallel. Every way must give the same numbers as one machine, also when a machine dies.

**71 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke distributed-training-from-scratch
```

## Your first stage

A large model is trained by thousands of machines. Each has its own memory, and sees nothing of the others. They can only send messages. All of them run your function at the same time, each with its own `me`.

Send x to the machine on your right, rank + 1. The right neighbour of the last machine is machine 0. Return what your left neighbour sent. `me.send(to, x)` sends; `await me.recv(rank)` waits for a message. The top of cluster.py tells more.

```python
>>> Cluster(4).run(shift, Each([10, 11, 12, 13]))
[13, 10, 11, 12]
```

Predict: All machines first wait, and send after that. What happens?

```bash
forja guide distributed-training-from-scratch 1
forja test distributed-training-from-scratch --stage 1
```
