# Stage 28: One table per tenant

**Edit:** `tenant.py` → `tenant_add`

## Context

Two customers share the service. An embedding is the document, lightly encoded: a vector of one tenant must never come back to the other. The store is {tenant: {chunk_id: vector}}.

## Your task

Store a copy of vector at store[tenant][chunk_id], creating the tenant's table if needed. An empty or missing tenant: ValueError.

## Example

```python
>>> store = {}; tenant_add(store, 'alder', 'a#0', {'x': 1.0}); store
{'alder': {'a#0': {'x': 1.0}}}
```

## Predict

> Both tenants have a chunk called 'faq#0'. How many entries?

## Check

```bash
forja test rag-from-scratch --stage 28
```

Next: `forja stage rag-from-scratch 29`
