# Stage 25: Who the OOM killer picks

**Edit:** `cgroups.py` → `oom_victim`

## Context

The kernel scores each process by its share of the limit and kills the highest. oom_score_adj shifts the score, and -1000 exempts a process.

## Your task

In cgroups.py, write oom_victim(processes, limit): the pid with the highest rss * 1000 // limit + oom_score_adj, skipping -1000, lowest pid on a tie, or None.

## Example edit

```python
score = item["rss"] * 1000 // limit + item["oom_score_adj"]
```

## Predict

> Your sidecar uses little memory but has oom_score_adj 500. Who dies first?

## Check

```bash
forja test docker-from-scratch --stage 25
```

Next: `forja stage docker-from-scratch 26`
