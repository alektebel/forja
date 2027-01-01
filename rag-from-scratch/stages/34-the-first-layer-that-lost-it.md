# Stage 34: The first layer that lost it

**Edit:** `diagnose.py` → `diagnose`

## Context

A wrong answer invites a new prompt. But if the answer never reached the context, no prompt fixes it. Check the layers in order.

## Your task

Return 'not in collection' if no chunk holds item's gold; else 'not retrieved' if first_hit of retrieved is None; else 'dropped by reranker' if first_hit of shown is None; else 'not used by the model' if the answer does not match item['answer']; else 'ok'.

## Example

```python
>>> chunks = {'x': {'doc': 'd', 'start': 0, 'end': 9}}
>>> diagnose({'gold': {'doc': 'd', 'start': 1, 'end': 4}, 'answer': 'yes'}, chunks, [], [], 'yes')
'not retrieved'
```

## Predict

> The answer is right, but no retrieved chunk holds it. Which layer do you blame?

## Check

```bash
forja test rag-from-scratch --stage 34
```

Next: `forja stage rag-from-scratch 35`
