# Stage 59: Sort the pieces

**Edit:** `copies.py` → `sort_pieces`

## Context

A copied paragraph can sit inside two different pages, and the line filter does not see it if the lines are cut differently. The suffix array finds every repeated piece of tokens: sort them, and equal ones stand side by side.

## Your task

Return the starts of all pieces of k ids, sorted by the piece (lists compare like words in a dictionary). Equal pieces keep the order of their starts.

## Not in this stage

- A real suffix array, built in a smarter way than sorting.

## Example

```python
>>> sort_pieces([3, 1, 3, 1, 2], 2)
[3, 1, 0, 2]
```

## Predict

> Real suffix arrays sort the whole rest of the text, not k ids. Why is that better for a billion tokens?

## Check

```bash
forja test llm-from-scratch --stage 59
```

Next: `forja stage llm-from-scratch 60`
