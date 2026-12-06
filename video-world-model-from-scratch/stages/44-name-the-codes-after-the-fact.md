# Stage 44: Name the codes after the fact

**Edit:** `latent_action.py` → `purity`

## Context

A latent code has no name until you compare it with real actions. Purity measures how well the codes line up, and shows what labels cannot recover: a blocked move looks like standing still.

## Your task

In latent_action.py, write purity(): for each code, count its most common true action; sum over codes, divide by transitions, as a Fraction. Fraction(1) for none.

## Example edit

```python
return Fraction(sum(max(row.values()) for row in by_code.values()), len(latent_ids))
```

## Predict

> Walking into a wall three times then standing still: how many codes does that use?

## Check

```bash
forja test video-world-model-from-scratch --stage 44
```

You finished the course.
