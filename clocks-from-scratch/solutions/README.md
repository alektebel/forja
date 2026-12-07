# Solutions — expected demos

Run from this directory (or any copy that also has `world.py`):

```bash
python3 wall_order.py
python3 lamport.py
python3 vector_clock.py
python3 happen_before.py
python3 total_order.py
python3 capstone.py
```

## `capstone.py` (authoritative)

```
wall violations: [('Sb', 'Rc')]
lamport edge violations: []
graph concurrent: [('La', 'Lc'), ('Lb', 'Lc'), ('Lc', 'Rb'), ('Lc', 'Sa'), ('Lc', 'Sb')]
vc concurrent: [('La', 'Lc'), ('Lb', 'Lc'), ('Lc', 'Rb'), ('Lc', 'Sa'), ('Lc', 'Sb')]
vc vs graph: []
refused wall winners: [('La', 'Lc', 'La'), ('Lb', 'Lc', 'Lc'), ('Lc', 'Rb', 'Lc'), ('Lc', 'Sa', 'Lc'), ('Lc', 'Sb', 'Lc')]
  La: L=1 V={'a': 1} wall=1
  Sa: L=2 V={'a': 2} wall=2
  Rb: L=3 V={'a': 2, 'b': 1} wall=8
  Lb: L=4 V={'a': 2, 'b': 2} wall=9
  Sb: L=5 V={'a': 2, 'b': 3} wall=10
  Lc: L=1 V={'c': 1} wall=2
  Rc: L=6 V={'c': 2, 'a': 2, 'b': 3} wall=4
```

Vector dict key order may vary; values must match. Concurrent pair sets must match.
