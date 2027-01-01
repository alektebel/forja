# Stage 29: Search one tenant

**Edit:** `tenant.py` → `tenant_search`

## Context

With a shared index and a tenant filter, one forgotten filter leaks. Here the tenant is a required argument, and the search can only read that tenant's table: the leak cannot be written.

## Your task

Empty or missing tenant: ValueError. Return the k best (id, sparse_dot(query, vector)) over store's table for tenant only (none: []), best first, ties in insertion order.

## Example

```python
>>> tenant_search({'a': {'x': {'t': 1.0}}, 'b': {'y': {'t': 2.0}}}, 'a', {'t': 1.0}, 5)
[('x', 1.0)]
```

## Predict

> Which function would you have to write to let one tenant read another's vectors?

## Check

```bash
forja test rag-from-scratch --stage 29
```

Next: `forja stage rag-from-scratch 30`
