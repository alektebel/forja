# Stage 28: Accept a trace only if every step holds

**Edit:** `verifier.py` → `verify_trace`

## Context

A trace can reach the right answer through a wrong step. Training on it teaches the error, so every step must hold.

## Your task

In verifier.py, write verify_trace(trace) returning (True, None) or (False, reason) with reasons no-steps, malformed, wrong-step, wrong-answer, checked in that order.

## Example edit

```python
return False, "wrong-step"
```

## Predict

> Should a trace with a wrong step but the right final answer be kept?

## Check

```bash
forja test data-curation-from-scratch --stage 28
```

Next: `forja stage data-curation-from-scratch 29`
