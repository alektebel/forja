# Stage 24: Memory is charged all the way up

**Edit:** `cgroups.py` → `charge`

## Context

Memory cannot be throttled. A charge either fits in the cgroup and every cgroup above it, or the OOM killer runs.

## Your task

In cgroups.py, write charge(groups, name, amount): walk from the group to the root; raise OutOfMemory naming the first group that would exceed its limit and change nothing; otherwise add the amount to each.

## Example edit

```python
if group["limit"] is not None and group["usage"] + amount > group["limit"]:
```

## Predict

> A container with no memory limit sits under a parent that is full. Can it allocate?

## Check

```bash
forja test docker-from-scratch --stage 24
```

Next: `forja stage docker-from-scratch 25`
