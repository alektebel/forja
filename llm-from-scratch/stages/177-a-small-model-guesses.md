# Stage 177: A small model guesses

**Edit:** `speculate.py` → `draft`

## Context

Each token of the big model waits for the one before. A small model is fast: let it guess the next k tokens, and the big model check them.

## Your task

Return k tokens: each the greedy choice of next_logits(params, cfg, ...) after ids and the guesses so far. Return only the new tokens; do not change ids.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> len(draft(init_params(cfg), cfg, [1, 2], 3))
3
```

## Predict

> Why greedy guesses, and not samples?

## Check

```bash
forja test llm-from-scratch --stage 177
```

Next: `forja stage llm-from-scratch 178`
