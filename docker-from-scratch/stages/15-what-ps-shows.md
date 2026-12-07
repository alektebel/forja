# Stage 15: What ps shows

**Edit:** `namespaces.py` → `ps`

## Context

A PID namespace gives a process its own numbering starting at 1 and hides everything outside. The host still sees every process, with its real pid.

## Your task

In namespaces.py, write ps(processes, ns): sorted (pid, cmd) pairs. From "host", every process by host pid; from another namespace, only its own processes by nspid.

## Example edit

```python
return sorted((item["nspid"], item["cmd"]) for item in processes if item["ns"] == ns)
```

## Predict

> Can a process in a container see the host's sshd?

## Check

```bash
forja test docker-from-scratch --stage 15
```

Next: `forja stage docker-from-scratch 16`
