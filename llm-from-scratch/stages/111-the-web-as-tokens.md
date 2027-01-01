# Stage 111: The web, as tokens

**Edit:** `whole.py` → `web_ids`

## Context

Until now each part had its own small model. Now one chain: the web, cleaned as in stage 70, becomes the pretraining text of the model that is then tuned.

## Your task

Return encode(refine(web.pages(), study(web.GRADED), share, test), merges).

## Example

```python
>>> callable(web_ids)
True
```

## Predict

> The story model learned from corpus.py. This one learns from the web. Which will have the lower loss on corpus.VAL_TEXT?

## Check

```bash
forja test llm-from-scratch --stage 111
```

Next: `forja stage llm-from-scratch 112`
