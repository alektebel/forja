# Stage 95: Answer, then stop

**Edit:** `tune.py` → `reply`

## Context

To grade the model, let it answer: take the best next token again and again. The full stop ends the answer, and `most` tokens end it too.

## Your task

Start with no ids. While fewer than `most`, and the last one is not `stop`: next_logits(params, cfg, prompt + ids), and append the position of its largest score. Return the ids.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1)
>>> len(reply(init_params(cfg), cfg, [1, 2], stop=99, most=3))
3
```

## Predict

> Why does greedy decoding grade the model more fairly than sampling here?

## Check

```bash
forja test llm-from-scratch --stage 95
```

Next: `forja stage llm-from-scratch 96`
