# Stage 61: When is it complete?

**Edit:** `survive.py` → `save`

## Context

Each machine writes its own piece. If one breaks before it has written, the other files are worth nothing. How will a later run know?

## Your task

Write your dict to folder/step/rank.npz. Wait until everybody has written: a `total` of anything does that. Then machine 0 writes done.npz, with `size`: how many machines there are.

## Example

```python
>>> folder = tempfile.mkdtemp()
>>> _ = Cluster(2).run(save, folder, 30, {"weights": np.ones(2)})
>>> sorted(path.name for path in Path(folder, "30").iterdir())
['0.npz', '1.npz', 'done.npz']
```

## Predict

> Why must machine 0 not write `done` right after its own piece?

## Check

```bash
forja test distributed-training-from-scratch --stage 61
```

Next: `forja stage distributed-training-from-scratch 62`
