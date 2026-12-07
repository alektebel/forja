# Stage 27: Store: the ring is split

**Edit:** `diagnose.py` → `diagnose_store`

## Context

In a partition both halves keep serving and neither knows about the other. Writes on both sides produce siblings. Check it first: its quorum errors are a consequence.

## Your task

In diagnose.py, start diagnose_store: when gossip_disagreement > 0 or sibling_rate is above about 0.15, return NETWORK_PARTITION. Leave the raise at the end.

## Example edit

```python
if snapshot["gossip_disagreement"] > 0 or snapshot["sibling_rate"] > 0.15:
```

## Predict

> Every node is up and the sibling rate jumped to 22%. Nodes or network?

## Check

```bash
forja test deploy-and-debug --stage 27
```

Next: `forja stage deploy-and-debug 28`
