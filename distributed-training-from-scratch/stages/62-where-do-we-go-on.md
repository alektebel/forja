# Stage 62: Where do we go on?

**Edit:** `survive.py` → `newest`

## Context

The program starts again and looks into the folder. A checkpoint without `done` does not count, however new it is.

## Your task

Return the highest step that has a done.npz, as an int. If there is none, return None.

## Example

```python
>>> folder = Path(tempfile.mkdtemp())
>>> newest(folder) is None
True
>>> for step in (90, 100): write(folder / str(step) / "done.npz", {})
>>> newest(folder)
100
```

## Predict

> Names of files are texts. Which is the larger text, "90" or "100"?

## Check

```bash
forja test distributed-training-from-scratch --stage 62
```

Next: `forja stage distributed-training-from-scratch 63`
