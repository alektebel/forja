# Stage 3: There and back

**Edit:** `link.py` → `echo`

## Context

Two processes have two clocks, so rank 0 cannot time a message that rank 1 receives. Ping-pong: rank 0 sends, rank 1 sends it back, and rank 0 times the round trip.

## Your task

If first: peer.send(x), then peer.recv(x), and return what recv gives. Else: peer.recv(x), then peer.send(x), and return x. recv fills x with what came.

## Example

```python
>>> class Mirror:
...     def send(self, x): self.x = list(x)
...     def recv(self, x): x[:] = self.x; return x
>>> echo(Mirror(), [1, 2], True)
[1, 2]
```

## Predict

> If both ranks sent first, who would be listening?

## Check

```bash
forja test two-gpus-from-scratch --stage 3
```

Next: `forja stage two-gpus-from-scratch 4`
