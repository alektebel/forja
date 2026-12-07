# Stage 20: Publish a port

**Edit:** `namespaces.py` → `parse_publish`

## Context

-p 8080:80 is host first, container second, and half the world types it backwards. The container has its own network namespace; publishing is the only door.

## Your task

In namespaces.py, write parse_publish(spec): {"host_ip", "host_port", "container_port", "proto"} for "8080:80", "127.0.0.1:8080:80", "80" and an optional /tcp or /udp. ValueError for bad ports or protocols.

## Example edit

```python
body, _, proto = spec.partition("/")
```

## Predict

> In -p 8080:80, which port does the application listen on?

## Check

```bash
forja test docker-from-scratch --stage 20
```

Next: `forja stage docker-from-scratch 21`
