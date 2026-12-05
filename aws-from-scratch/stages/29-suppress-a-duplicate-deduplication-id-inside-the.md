# Stage 29: Suppress a duplicate deduplication ID inside the toy window

**Edit:** `sqs.py` → `Queue._is_duplicate`

## Context

A FIFO queue drops a message whose deduplication ID it accepted less than 300 seconds ago, so producer retries do not create duplicates. send() already calls _is_duplicate(); you write it.

## Your task

In sqs.py, implement Queue._is_duplicate(dedup_id, now): return True if dedup_window holds that id from less than 300 seconds ago; otherwise record now for the id and return False.

## Predict

> What happens to a repeated dedup ID at t=10 and t=400?

## Check

```bash
forja test aws-from-scratch --stage 29
```

Next: `forja stage aws-from-scratch 30`
