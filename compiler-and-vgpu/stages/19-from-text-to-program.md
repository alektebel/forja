# Stage 19: From text to program

**Edit:** `assembler.py` → `assemble`

## Context

All parts are there. After this stage you can write a program by hand, and `python3 run.py` shows one.

## Your task

Return the program as a list of words: split all lines, find the labels, and encode each line that is an instruction. For the messages, count all lines from 1, also the empty ones and the labels.

## Example

```python
>>> assemble("start:\n    LI r2, 5\n    JMP start")
[75497477, 1006632960]
```

## Predict

> A mistake is in line 9, but line 3 is empty. Which number should the message show?

## Check

```bash
forja test compiler-and-vgpu --stage 19
```

Next: `forja stage compiler-and-vgpu 20`
