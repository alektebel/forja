# Stage 16: Where is the label?

**Edit:** `assembler.py` → `find_labels`

## Context

To jump you need the number of an instruction. Counting by hand goes wrong with every new line. So you give the place a name: a label.

## Your task

`lines` are lists of parts. A label is a line with one part that ends in ":" (is_label says so). Return a dict from each name, without the ":", to the number of the instruction after it. Labels and empty lines are no instructions.

## Example

```python
>>> find_labels([["top:"], ["TID", "r1"], [], ["end:"], ["HALT"]])
{'top': 0, 'end': 1}
```

## Predict

> A jump goes to a label further down. Why must you read all lines before you translate the first?

## Check

```bash
forja test compiler-and-vgpu --stage 16
```

Next: `forja stage compiler-and-vgpu 17`
