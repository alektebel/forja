# Stage 21: Who can go on?

**Edit:** `threads.py` → `Threads.ready`

## Context

One slow client must not stop the others. So each one gets a thread. Here a thread is a generator: it runs until `yield`, and says there what it waits for.

## Your task

self.threads is a list of entries [generator, wait]. Return the entries that can go on now, in the same order: those with wait None, and those whose wait() is true.

## Example

```python
>>> threads = Threads(World())
>>> threads.threads = [["a", None], ["b", lambda: False], ["c", lambda: True]]
>>> [name for name, wait in threads.ready()]
['a', 'c']
```

## Predict

> With 10000 clients, how much work is one call of ready?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 21
```

Next: `forja stage concurrent-servers-from-scratch 22`
