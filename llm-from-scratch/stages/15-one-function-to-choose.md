# Stage 15: One function to choose

**Edit:** `sampling.py` → `sample`

## Context

Tools for running LLMs offer several of these settings at once. The order changes the result, so we fix one.

## Your task

Apply temperature, then top_k, then top_p, then softmax, and draw with rng.random(). Skip k or p if it is None. Temperature 0 means greedy.

## Example

```python
>>> sample([1.0, 9.0], rng, temperature=0)
1
```

## Predict

> Four tokens have equal scores and k is 2. The random number is 0.9. Which token comes out?

## Check

```bash
forja test llm-from-scratch --stage 15
```

Next: `forja stage llm-from-scratch 16`
