# DYLAN solutions — expected demos

Run any file as `__main__` from this directory (imports are sibling-local).

```bash
cd dylan-from-scratch/solutions
python3 foils.py
python3 maintenance.py
python3 capstone.py
```

### `foils.py`

```
gold: ['o1', 'o2', 'o5', 'o6']
pre recall/work: 1.0 5
post recall/work: 1.0 12
in  recall/work: 0.5 2 ids ['o1', 'o2']
```

In-filter from `o1` stays on the near side of the `o11` bridge.

### `maintenance.py`

```
{'eager_rebuilds': 5, 'threshold_rebuilds': 2, 'tau': 4.0}
```

### `capstone.py`

```
graphs: 15 o5 in 3
root 2-approx: True
q_and recall 1.0 got ['o5', 'o3', 'o4'] gold ['o5', 'o3', 'o4']
q_cont_12 recall 1.0 got ['o1', 'o2', 'o5'] gold ['o1', 'o2', 'o5']
q_over_45 recall 1.0 got ['o6', 'o5', 'o10'] gold ['o6', 'o5', 'o10']
all_recall_one: True
```

`python3 ../check.py` against a copy of these files: **11/11 PASS**.
Mutations: **10/10 CAUGHT**.
