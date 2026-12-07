# Stage 16: Orphans go to init

**Edit:** `namespaces.py` → `reparent`

## Context

When a process exits its children need a new parent to collect them when they die. That parent is PID 1 of the namespace, which is your application unless you gave the container an init.

## Your task

In namespaces.py, write reparent(processes, pid): a new list without that process, where its children have as ppid the host pid of the nspid-1 process of the exiting process's namespace.

## Example edit

```python
reaper = next(item["pid"] for item in processes
              if item["ns"] == gone["ns"] and item["nspid"] == 1)
```

## Predict

> Your app is PID 1 and never calls wait(). What happens to its grandchildren when they exit?

## Check

```bash
forja test docker-from-scratch --stage 16
```

Next: `forja stage docker-from-scratch 17`
