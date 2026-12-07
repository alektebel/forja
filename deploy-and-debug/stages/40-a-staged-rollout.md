# Stage 40: A staged rollout

**Edit:** `rollout.py` → `Rollout.run`

## Context

Stages exist so that the blast radius grows only after evidence. A regression that shows up at 25% of traffic never reaches 100%.

## Your task

In rollout.py, write Rollout.run(observe): for each stage call observe(fraction), take a verdict with the rollout's tolerances and append {fraction, verdict, reason, comparison} to self.history. On rollback return outcome "rolled_back" with failed_at; on hold return "held" with at; after every stage return "promoted". Each result carries reason (not for promoted) and history.

## Example edit

```python
if verdict == "rollback":
    return {"outcome": "rolled_back", "failed_at": fraction, ...}
```

## Predict

> The build is fine at 1% and 5% and breaks at 25%. How many stages are in the history?

## Check

```bash
forja test deploy-and-debug --stage 40
```

Next: `forja stage deploy-and-debug 41`
