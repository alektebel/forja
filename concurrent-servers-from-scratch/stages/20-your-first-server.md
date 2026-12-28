# Stage 20: Your first server

**Edit:** `blocking.py` → `serve`

## Context

listener.accept() waits for the next client, and returns its socket and its address. After this stage you have a real server: `python3 real.py blocking`, and in another window redis-cli -p 7000, or telnet.

## Your task

For each client that accept() gives you: talk to it. When accept() raises OSError, the door is closed, and you return.

## Example

```python
>>> world = World(); door = Listener(world)
>>> ann = Client(world, door, "ann", [b"PING\r\n", 30])
>>> bob = Client(world, door, "bob", [b"PING\r\n"], start=1)
>>> world.at(60, door.close); serve(door, Store(lambda: 0))
>>> round(ann.log[0][0]), round(bob.log[0][0])
(0, 30)
```

## Predict

> bob asked after 1 second and waited until 30. What did ann do wrong?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 20
```

Next: `forja stage concurrent-servers-from-scratch 21`
