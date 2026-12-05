# Stage 17: Page a listing with max_keys and a continuation token

**Edit:** `s3.py` → `S3.list_objects`

## Context

S3 never returns an unbounded listing. A response holds at most max_keys entries, sets is_truncated when more remain, and hands back next_continuation_token: the last key it returned.

## Your task

Extend S3.list_objects: stop once max_keys keys (plus common prefixes) are collected, report is_truncated only if live keys remain beyond them, and when continuation_token is given, start strictly after that key.

## Predict

> Listing a/1, a/2, top with max_keys=2: what comes back, and what does the second call with the token return?

## Check

```bash
forja test aws-from-scratch --stage 17
```

Next: `forja stage aws-from-scratch 18`
