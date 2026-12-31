# Stage 50: A list is not a text

**Edit:** `clean.py` → `is_list`

## Context

Menus, tables and lists of links have short lines that do not end a sentence. FineWeb found these two rules by comparing pages that it removed with pages that it kept.

## Your task

Return True if at most 0.12 of the lines end with . ! or ? (spaces at the end do not count), or if at least 0.67 of them are shorter than 30 characters (as the line is, spaces included).

## Example

```python
>>> is_list("Home\nAbout\nHome\nThis is a sentence that is long enough to count.")
True
```

## Predict

> A poem has short lines. What do these rules do with it?

## Check

```bash
forja test llm-from-scratch --stage 50
```

Next: `forja stage llm-from-scratch 51`
