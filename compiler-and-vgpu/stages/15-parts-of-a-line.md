# Stage 15: Parts of a line

**Edit:** `assembler.py` → `split_line`

## Context

Nobody wants to write 75497477. An assembler lets you write LI r2, 5 instead. It begins with the text of one line.

## Your task

Return the parts of the line as a list. Commas only separate, and # begins a comment. An empty line gives an empty list.

## Example

```python
>>> split_line("  ADD r1, r2,r3   # sum")
['ADD', 'r1', 'r2', 'r3']
```

## Predict

> What should happen with a line that holds only a comment?

## Check

```bash
forja test compiler-and-vgpu --stage 15
```

Next: `forja stage compiler-and-vgpu 16`
