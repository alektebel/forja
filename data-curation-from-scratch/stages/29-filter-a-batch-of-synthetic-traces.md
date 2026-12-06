# Stage 29: Filter a batch of synthetic traces

**Edit:** `verifier.py` → `run_batch`

## Context

The batch report is what you watch per generation run: what was accepted, why the rest was rejected, and the rejection rate. Contaminated questions go first.

## Your task

In verifier.py, write run_batch(traces, eval_questions): reject normalized eval questions as contaminated, verify the rest, and report the rejected fraction.

## Example edit

```python
rejected[trace["id"]] = "contaminated"
```

## Predict

> Why check contamination before verifying the steps?

## Check

```bash
forja test data-curation-from-scratch --stage 29
```

You finished the course.
