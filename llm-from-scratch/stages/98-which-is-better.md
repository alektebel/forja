# Stage 98: Which is better?

**Edit:** `prefer.py` → `bradley_terry`

## Context

People say which of two answers is better. Bradley-Terry turns scores into a probability: P(good beats bad) = sigmoid(r_good - r_bad). A reward model is trained to make that probability high.

## Your task

Return the mean of -log_sigmoid(good - bad), where good and bad are (B,) Tensors. log_sigmoid is in engine.py.

## Example

```python
>>> round(float(bradley_terry(Tensor([2.0]), Tensor([2.0])).data), 4)
0.6931
```

## Predict

> Two scores are equal. What is the loss, and why ln 2?

## Check

```bash
forja test llm-from-scratch --stage 98
```

Next: `forja stage llm-from-scratch 99`
