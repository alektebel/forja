# Stage 152: A step as three tokens

**Edit:** `decision.py` → `step_tokens`

## Context

So your model can read it: the return, the state and the action each become a token. Returns 0 to -12 are tokens 0 to 12, states start at 13, actions at 19.

## Your task

Return [RETURN + min(12, max(0, -to_go)), STATE + state, ACTION + action].

## Example

```python
>>> step_tokens(-5, 2, 1)
[5, 15, 20]
```

## Predict

> The model is asked for return -3, below any seen. What token does it get?

## Check

```bash
forja test llm-from-scratch --stage 152
```

Next: `forja stage llm-from-scratch 153`
