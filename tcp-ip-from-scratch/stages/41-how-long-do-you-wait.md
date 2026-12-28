# Stage 41: How long do you wait?

**Edit:** `connection.py` → `Connection.wait_longer`

## Context

No answer comes. Is it lost, or only slow? You cannot know. So you wait for a while, repeat, and then wait twice as long. If the network is too full, this helps it. And a slow answer has time to come.

## Your task

Double self.timeout, but never make it longer than 60 seconds.

## Not in this stage

- Before timeout can become short again, something must be answered that was sent only once. The function measure does that.

## Example

```python
>>> c = Connection(50000, 80, 1000, print, lambda: 0.0)
>>> c.wait_longer(); c.timeout
2.0
>>> for _ in range(9): c.wait_longer()
>>> c.timeout
60.0
```

## Predict

> A thousand computers send into a full network, and all repeat after exactly one second. What happens?

## Check

```bash
forja test tcp-ip-from-scratch --stage 41
```

Next: `forja stage tcp-ip-from-scratch 42`
