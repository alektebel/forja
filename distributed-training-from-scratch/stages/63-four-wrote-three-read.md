# Stage 63: Four wrote, three read

**Edit:** `survive.py` → `load`

## Context

One machine is gone, and nobody will bring a new one at night. So three machines must read what four have written.

## Your task

done.npz says how many files there are. Read all of them, and join the pieces of each array in the order of the ranks. Return a dict with the piece of machine `rank` of `size`.

## Example

```python
>>> folder = tempfile.mkdtemp()
>>> _ = Cluster(4).run(save, folder, 1, Each([{"m": np.array([r])} for r in range(4)]))
>>> [load(folder, 1, rank, 3)["m"].tolist() for rank in range(3)]
[[0, 1], [2], [3]]
```

## Predict

> Here everybody reads everything. What would you change for a model of 1000 GB?

## Check

```bash
forja test distributed-training-from-scratch --stage 63
```

Next: `forja stage distributed-training-from-scratch 64`
