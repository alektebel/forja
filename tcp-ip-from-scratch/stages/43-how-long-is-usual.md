# Stage 43: How long is usual?

**Edit:** `connection.py` → `Connection.measure`

## Context

One second is too long for the next room, and too short for a bad line to the other side of the world. So measure how long answers take, and how much that changes.

## Your task

The first time, self.usual is None: set it to `seconds`, and self.spread to half of it. Later, move spread a quarter of the way to the difference between seconds and usual (never negative). After that, move usual an eighth of the way to seconds. Set self.timeout to usual + 4 * spread, but at least 0.2.

## Not in this stage

- on_segment does not measure anything that was sent twice, because nobody knows which one was answered.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.measure(0.1); round(c.timeout, 4)
0.3
>>> c.measure(0.1); round(c.timeout, 4)
0.25
>>> c.measure(0.5); round(c.timeout, 4)
0.6625
```

## Predict

> Something was sent twice, and one answer comes. Which of the two do you measure?

## Check

```bash
forja test tcp-ip-from-scratch --stage 43
```

Next: `forja stage tcp-ip-from-scratch 44`
