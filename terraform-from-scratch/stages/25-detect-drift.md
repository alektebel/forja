# Stage 25: Detect drift

**Edit:** `statefile.py` → `drift`

## Context

Someone changes a setting in the console at 3am. The state still says the old value. Drift is the difference between the record and the world.

## Your task

In statefile.py, write drift(cloud, state): {address: "deleted"} for a resource the cloud no longer has, or {attribute: (recorded, actual)} for each differing attribute. Leave out addresses with no drift.

## Example edit

```python
actual = cloud.read(entry["id"])
```

## Predict

> A bucket was deleted by hand. What does the state believe until refresh?

## Check

```bash
forja test terraform-from-scratch --stage 25
```

Next: `forja stage terraform-from-scratch 26`
