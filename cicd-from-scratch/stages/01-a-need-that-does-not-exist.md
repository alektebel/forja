# Stage 1: A need that does not exist

**Edit:** `pipeline.py` → `unknown_needs`

## Context

A pipeline file is a graph written by hand. The first thing a CI system does is refuse a job that waits on a job nobody defined.

## Your task

In pipeline.py, write unknown_needs(jobs): the sorted list of (job, need) pairs where the need is not a job.

## Example edit

```python
for need in spec["needs"] if need not in jobs
```

## Predict

> What happens to a job whose need is misspelled if nobody checks?

## Check

```bash
forja test cicd-from-scratch --stage 1
```

Next: `forja stage cicd-from-scratch 2`
