# Solutions

Finished versions of the nine files you write. Read them *after* attempting a stage.

| File | Stages |
|---|---|
| `exact.py` | 1-6: dot, unit vectors, the exact scan, recall@k, the gold |
| `measure.py` | 7-9: work per query, one timed call, median latency |
| `kmeans.py` | 10-15: k-means with a k-means++ start |
| `ivf.py` | 16-19: the inverted-file index and its bytes |
| `tune.py` | 20-22: the frontier, tuning on one set, reporting on another |
| `hnsw.py` | 23-35: the HNSW graph, its search, its bytes, tombstones |
| `quant.py` | 36-39: int8 codes and the asymmetric search |
| `filters.py` | 40-43: pre-filter, post-filter, over-fetch |
| `compare.py` | 44: choose at equal recall |

Later files import earlier ones (`ivf.py` uses `kmeans.py` and `exact.py`), so to try one,
copy it together with the ones before it:

```bash
cp solutions/exact.py solutions/measure.py solutions/kmeans.py solutions/ivf.py .
python3 check.py 19
```

Each file with a `__main__` block prints a measurement, for example `python3 ivf.py`:

```
nprobe  1: recall@10 0.737
nprobe  2: recall@10 0.890
nprobe  4: recall@10 0.957
nprobe  8: recall@10 1.000
nprobe 16: recall@10 1.000
bytes per vector: 69.024
```

With every file in place, `python3 bench.py` prints the table in the course README.
