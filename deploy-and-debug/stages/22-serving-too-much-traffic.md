# Stage 22: Serving: too much traffic

**Edit:** `diagnose.py` → `diagnose_serving`

## Context

The same preemption with a normal number of sequences per replica means the budget is fine and the load is too high. Mixing these two up costs a pointless scale-up or a config change that does nothing.

## Your task

In diagnose_serving, inside the preemption rule: when max_concurrent_seqs is normal, return OVERLOADED with evidence and an action.

## Example edit

```python
return Diagnosis(OVERLOADED, [...], "add replicas, or shed load at the gateway")
```

## Predict

> Two fleets show preemption and timeouts. One fits 1 sequence per replica, the other 10. What is the fix for each?

## Check

```bash
forja test deploy-and-debug --stage 22
```

Next: `forja stage deploy-and-debug 23`
