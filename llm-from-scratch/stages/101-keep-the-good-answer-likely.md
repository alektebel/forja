# Stage 101: Keep the good answer likely

**Edit:** `prefer.py` → `with_nll`

## Context

DPO only asks for a margin. It can grow it by pushing both answers down, and everything else with them. RPO (Pang et al., 2024) adds the SFT loss of the chosen answers.

## Your task

Return loss + alpha * (-chosen.sum() / tokens): the mean -log p per token of the chosen answers, weighed by alpha.

## Example

```python
>>> float(with_nll(Tensor(1.0), Tensor([-2.0, -4.0]), 3, 0.5).data)
2.0
```

## Predict

> With alpha very large, what does this become?

## Check

```bash
forja test llm-from-scratch --stage 101
```

Next: `forja stage llm-from-scratch 102`
