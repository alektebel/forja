# Solutions — expected demo shape

Run from `solutions/` (or copy beside `world.py`):

```bash
python3 static.py
# static ticks=… useful=… processed=… waste_bp=…   (waste_bp > 0)
# ok

python3 continuous.py
# static  useful/tick_bp=… waste_bp=3000
# contin  useful/tick_bp=… waste_bp=0
# ok

python3 fairness.py
# policy              useful_bp  max_ITL
# decode_first          …              1
# prefill_first         …              3   (max_ITL >= decode_first)
# ok
```

Exact tick counts depend on the demo workloads; the invariants the checker
enforces are waste, admission boundaries, ragged accounting, TTFT-after-prefill,
`max_chunk`, and the starvation column order.
