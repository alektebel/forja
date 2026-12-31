# Stage 60: All or nothing

**Edit:** `survive.py` → `write`

## Context

A cluster with thousands of machines loses one every few hours. So the weights must be saved. But the machine can also break while it writes, and then half of a file is there.

## Your task

Write the dict of arrays to `path` with np.savez. First write another file in the same folder, with a name of its own for each path, and then os.replace it to `path`: that happens in one moment. Make the folder if it is missing.

## Not in this stage

- Only the file is synced. A real system syncs the folder too, so that the new name survives a power cut.

## Example

```python
>>> folder = Path(tempfile.mkdtemp())
>>> write(folder / "5" / "0.npz", {"a": np.arange(3)})
>>> np.load(folder / "5" / "0.npz")["a"]
array([0, 1, 2])
```

## Predict

> The power fails between the two steps. What is in the folder?

## Check

```bash
forja test distributed-training-from-scratch --stage 60
```

Next: `forja stage distributed-training-from-scratch 61`
