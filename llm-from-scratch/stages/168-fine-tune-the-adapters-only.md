# Stage 168: Fine-tune the adapters only

**Edit:** `lora.py` → `lora_sft`

## Context

sft() with two changes: the loss comes from lora_forward, and only the adapters are given to apply(). The engine still computes gradients for the base; nothing moves it.

## Your task

As sft(): Random(seed), one new_state of lora, `size` pairs by rng.choice, batch_of, masked_loss. The scores come from lora_forward with scale; apply() gets lora. Return the losses.

## Example

```python
>>> cfg = Config(vocab=11, width=8, heads=2, layers=1); p = init_params(cfg)
>>> len(lora_sft(p, adapters(p, ["query"], 2), cfg, [([1], [2, 3])], 2, 1.0, size=1))
2
```

## Predict

> With rank 4 on all seven matrices, LoRA trains 4,352 numbers, full SFT 30,880. Which gets more sums right? Which forgets more stories?

## Check

```bash
forja test llm-from-scratch --stage 168
```

Next: `forja stage llm-from-scratch 169`
