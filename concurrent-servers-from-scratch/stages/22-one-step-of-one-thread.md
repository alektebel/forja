# Stage 22: One step of one thread

**Edit:** `threads.py` → `Threads.step`

## Context

The system decides which thread goes on, and you never know which. Here `choose` decides. So a mistake that needs a special order can be repeated.

## Your task

If no entry is ready, return False. Otherwise choose(ready) gives you one. Let its generator go on with next(), and store what it yields as its new wait. If it raises StopIteration, remove the entry. Return True.

## Example

```python
>>> def count(name):
...     for i in range(2): print(name, i); yield
>>> threads = Threads(World())
>>> threads.start(count("a")); threads.start(count("b"))
>>> while threads.step(lambda ready: ready[-1]): pass
b 0
b 1
a 0
a 1
```

## Predict

> What happens to the others if a thread never yields?

## Check

```bash
forja test concurrent-servers-from-scratch --stage 22
```

Next: `forja stage concurrent-servers-from-scratch 23`
