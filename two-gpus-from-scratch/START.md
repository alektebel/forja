# Two GPUs From Scratch

Two real GPUs that differ, on PCIe: measure the link and each card, then share the work by speed and by memory. The checks need no GPU; bench.py runs your functions on your cards.

**10 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke two-gpus-from-scratch
```

## Your first stage

A GPU call returns at once: the work waits in a queue. A clock around the call measures the queue, not the work. devices.FakeGPU behaves like that, so you can try it here.

Return the seconds that work() takes: sync(), read clock(), call work(), sync() again, and return the difference of the two clock readings.

```python
>>> gpu = FakeGPU()
>>> elapsed(gpu.job(3.0), gpu.sync, gpu.clock)
3.0
```

Predict: Without the first sync(), what does elapsed measure if work was still waiting from before?

```bash
forja guide two-gpus-from-scratch 1
forja test two-gpus-from-scratch --stage 1
```
