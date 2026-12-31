# Stage 41: A table in pieces

**Edit:** `wide.py` → `look_up`

## Context

The first layer is a table with a row for each letter. Large models have 200 000 rows, so it is cut too. Now you may be asked for a row that you do not have.

## Your task

ids has the numbers of letters, and table only your rows. Your first row is the first number of your slice of len(LETTERS). Make zeros, fill in the rows that you have, and add everybody's arrays.

## Example

```python
>>> table = np.arange(len(LETTERS) * 2.0).reshape(-1, 2)
>>> pieces = Each(np.array_split(table, 3))
>>> Cluster(3).run(look_up, pieces, np.array([[0, 19]]))[1]
array([[[ 0.,  1.],
        [38., 39.]]])
```

## Predict

> What do you get if you forget that your table does not begin with letter 0?

## Check

```bash
forja test distributed-training-from-scratch --stage 41
```

Next: `forja stage distributed-training-from-scratch 42`
