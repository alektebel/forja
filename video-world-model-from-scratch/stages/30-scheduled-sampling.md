# Stage 30: Scheduled sampling

**Edit:** `forcing.py` → `scheduled_inputs`

## Context

Teacher forcing only shows the model real past frames, then generation feeds it its own. Scheduled sampling closes that gap by feeding it some of its own predictions during training.

## Your task

In forcing.py, write scheduled_inputs(): predicted[i] if rng.random() < p_model else real[i], one draw per frame.

## Example edit

```python
return [predicted[i] if rng.random() < p_model else real[i] for i in range(len(real))]
```

## Predict

> What are p_model = 0 and p_model = 1 called?

## Check

```bash
forja test video-world-model-from-scratch --stage 30
```

Next: `forja stage video-world-model-from-scratch 31`
