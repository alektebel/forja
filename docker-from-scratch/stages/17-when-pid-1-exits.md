# Stage 17: When PID 1 exits

**Edit:** `namespaces.py` → `exit_process`

## Context

A container lives exactly as long as its PID 1. When that process exits the kernel kills everything else in the namespace.

## Your task

In namespaces.py, write exit_process(processes, pid): if the process is nspid 1 of a namespace other than "host", remove every process of that namespace; otherwise reparent.

## Example edit

```python
return [item for item in processes if item["ns"] != gone["ns"]]
```

## Predict

> The shell script that started your server exits. What happens to the server?

## Check

```bash
forja test docker-from-scratch --stage 17
```

Next: `forja stage docker-from-scratch 18`
