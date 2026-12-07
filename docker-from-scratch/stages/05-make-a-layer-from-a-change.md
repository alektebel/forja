# Stage 5: Make a layer from a change

**Edit:** `layers.py` → `diff_layer`

## Context

A build step runs, and the layer it produces is the difference: files that are new or changed, and whiteouts for files that disappeared.

## Your task

In layers.py, write diff_layer(lower, upper): the changed and new files of upper, plus an empty whiteout entry for each path of lower missing from upper.

## Example edit

```python
layer[(head + "/" if head else "") + WH + name] = b""
```

## Predict

> A step changes one file in a 1 GB filesystem. How big is its layer?

## Check

```bash
forja test docker-from-scratch --stage 5
```

Next: `forja stage docker-from-scratch 6`
