# Stage 30: Why docker stop takes ten seconds

**Edit:** `runtime.py` → `stop_exit_code`

## Context

stop sends SIGTERM, waits, then SIGKILL. PID 1 ignores any signal it has no handler for, so an app started directly as the container's command never hears the SIGTERM.

## Your task

In runtime.py, write stop_exit_code(is_pid1, handles_sigterm, shutdown_seconds, grace=10): 0 or 137 with a handler depending on the grace period; without one, 143 for an ordinary process and 137 for PID 1.

## Example edit

```python
return 137 if is_pid1 else 143
```

## Predict

> Your app has no signal handler and is PID 1. What exit code does docker stop give?

## Check

```bash
forja test docker-from-scratch --stage 30
```

Next: `forja stage docker-from-scratch 31`
