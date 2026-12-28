# Stage 9: Which way?

**Edit:** `packets.py` → `best_route`

## Context

No computer knows the whole way. Each has a small table: for this block of addresses, go there next. Usually one line fits everything, 0.0.0.0/0, and leads to your router at home.

## Your task

`routes` is a list of Route(net, via, card). Return the one whose net the ip is inside. If there are several, take the one with the largest number after the /. If there is none, return None.

## Example

```python
>>> routes = [Route("0.0.0.0/0", "10.0.1.1", None), Route("10.0.1.0/24", None, None)]
>>> best_route(routes, "10.0.1.77").net, best_route(routes, "8.8.8.8").net
('10.0.1.0/24', '0.0.0.0/0')
```

## Predict

> Why does the line with more bits win, and not the first one that fits?

## Check

```bash
forja test tcp-ip-from-scratch --stage 9
```

Next: `forja stage tcp-ip-from-scratch 10`
