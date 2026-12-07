# Stage 21: Kill switch, deny, allow, percent

**Edit:** `flags.py` → `enabled`

## Context

A flag has an order of rules. The kill switch has to win over everything, or it is not a kill switch.

## Your task

In flags.py, write enabled(flag, user): off when the flag is not on; off for denied users; on for allowed users; otherwise in_rollout salted with the flag's key.

## Example edit

```python
return in_rollout(user, flag["key"], flag["percent"])
```

## Predict

> A user is on the allow list and the flag is switched off. Do they see the feature?

## Check

```bash
forja test cicd-from-scratch --stage 21
```

Next: `forja stage cicd-from-scratch 22`
