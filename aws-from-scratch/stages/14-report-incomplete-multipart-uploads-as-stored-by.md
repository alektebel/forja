# Stage 14: Report incomplete multipart uploads as stored bytes

**Edit:** `s3.py` → `S3.abandoned_uploads`

## Context

An upload that is never completed or aborted keeps its parts. They are invisible to listings but still stored and still billed, which is why buckets that take large uploads need a lifecycle rule to abort them.

## Your task

Implement abandoned_uploads(bucket): map each still-open upload id to the total bytes of its parts. Completed uploads no longer appear.

## Predict

> One upload has a 4-byte and a 6-byte part and was never completed. What does abandoned_uploads report? Does list_objects show it?

## Check

```bash
forja test aws-from-scratch --stage 14
```

Next: `forja stage aws-from-scratch 15`
