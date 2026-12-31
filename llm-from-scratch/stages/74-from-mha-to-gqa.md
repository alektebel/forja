# Stage 74: From MHA to GQA

**Edit:** `heads.py` → `mean_pool`

## Context

Training a large model again costs too much. Ainslie and others turned MHA into GQA: the new key head of a group is the mean of its old heads. Then they trained 5% more.

## Your task

w holds arrays. Return a new dict, where key and value have one head of size C / heads for each group: the mean of the heads of that group. All else stays.

## Example

```python
>>> w = {"key": np.arange(8.0).reshape(2, 4), "value": np.zeros((2, 4))}
>>> mean_pool(w, 4, 2)["key"]
array([[0.5, 2.5],
       [4.5, 6.5]])
```

## Predict

> Why the mean, and not just the first head of each group?

## Check

```bash
forja test llm-from-scratch --stage 74
```

Next: `forja stage llm-from-scratch 75`
