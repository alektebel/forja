# Stage 13: Assemble multipart parts in part-number order

**Edit:** `s3.py` → `S3.complete_multipart_upload`

## Context

Large objects upload as numbered parts, possibly out of order and in parallel. Nothing exists under the key until the upload is completed; completion joins the parts by part number, not by arrival order, and stamps the multipart ETag from stage 12.

## Your task

Implement create_multipart_upload (returns a new upload id), upload_part (stores the body under its part number; unknown upload id raises S3Error NoSuchUpload) and complete_multipart_upload (joins parts sorted by number, stores the object, removes the upload, returns the ETag).

## Predict

> Parts 2 then 1 are uploaded; what body does get_object return after completion?

## Check

```bash
forja test aws-from-scratch --stage 13
```

Next: `forja stage aws-from-scratch 14`
