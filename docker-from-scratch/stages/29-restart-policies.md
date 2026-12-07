# Stage 29: Restart policies

**Edit:** `runtime.py` → `should_restart`

## Context

The runtime decides whether an exited container comes back. A container you stopped by hand must stay stopped, whatever the policy says.

## Your task

In runtime.py, write should_restart(policy, exit_code, restarts, stopped_by_user) for "no", "always", "unless-stopped", "on-failure" and "on-failure:N". Unknown policy: ValueError.

## Example edit

```python
return not limit or restarts < int(limit)
```

## Predict

> on-failure and the process exits with code 0. Restart?

## Check

```bash
forja test docker-from-scratch --stage 29
```

Next: `forja stage docker-from-scratch 30`
