# Stage 37: Query a global secondary index by a non-key attribute

**Edit:** `dynamodb.py` → `Table.add_gsi`

## Context

A table can only be queried by its partition key. A global secondary index is a second copy of the items, keyed by another attribute, so you can ask a different question without a scan.

## Your task

Implement Table.add_gsi (create the index, register it in self.indexes, build it) and GlobalSecondaryIndex.reindex and query: index every item that has the index's partition attribute, and return copies of the items under one value.

## Predict

> Orders are keyed by customer. Through an index on status, which orders does a query for 'pending' return?

## Check

```bash
forja test aws-from-scratch --stage 37
```

Next: `forja stage aws-from-scratch 38`
