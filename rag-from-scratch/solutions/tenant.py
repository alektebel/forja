"""Tenant isolation: one service, two customers, and no way to mix them.

A store is a dict {tenant: {chunk_id: vector}}.

DESIGN DECISION — a filter, or a wall?
  A shared index with a `where tenant = ...` filter works until one call forgets the filter,
  and then customer A reads customer B's contract. An embedding is the document, lightly
  encoded, so whatever holds for documents holds for vectors. CHOSEN: the tenant is a
  required argument of every call, each tenant has its own table, and no function searches
  across tenants: the leak cannot be written.
"""

from text import sparse_dot


def tenant_add(store, tenant, chunk_id, vector):
    """Store a copy of the vector under tenant and chunk_id. An empty tenant: ValueError."""
    if not tenant:
        raise ValueError("every vector belongs to a tenant")
    store.setdefault(tenant, {})[chunk_id] = dict(vector)


def tenant_search(store, tenant, query, k):
    """The k best (chunk_id, sparse_dot) rows among this tenant's vectors only; ties in insertion order."""
    if not tenant:
        raise ValueError("a search names its tenant")
    rows = [(cid, sparse_dot(query, v)) for cid, v in store.get(tenant, {}).items()]
    rows.sort(key=lambda row: -row[1])
    return rows[:k]
