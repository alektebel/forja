# CI/CD From Scratch

The path from a commit to production: the pipeline as a graph, content-addressed build caching, artifacts promoted by digest, feature flags, canary analysis with automatic rollback, error-budget burn alerts, and safe migrations.

**32 short stages.** Build one behavior at a time in your editor.

## Check the setup

```bash
forja smoke cicd-from-scratch
```

## Your first stage

A pipeline file is a graph written by hand. The first thing a CI system does is refuse a job that waits on a job nobody defined.

In pipeline.py, write unknown_needs(jobs): the sorted list of (job, need) pairs where the need is not a job.

```python
for need in spec["needs"] if need not in jobs
```

Predict: What happens to a job whose need is misspelled if nobody checks?

```bash
forja guide cicd-from-scratch 1
forja test cicd-from-scratch --stage 1
```
