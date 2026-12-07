HINTS = {
    "static.py": {
        "run_static": "Form batches of batch_size; pad prefill to max prompt; charge B decode slots every step until max_out",
    },
    "dynamic.py": {
        "form_dynamic_batches": "Flush when full or when next arrival is more than window after the first in the buffer",
        "run_dynamic": "form_dynamic_batches then run_static per sealed batch with batch_size=len(batch)",
    },
    "continuous.py": {
        "run_continuous": "Decode-first ragged loop; refuse prompt_len > budget; swap finished; no padding",
    },
    "chunked.py": {
        "run_chunked": "Decode-first; prefill at most max_chunk tokens per request per tick; TTFT after full prompt",
    },
    "fairness.py": {
        "run_policy": "Same loop as chunked with prefer=prefill_first|decode_first ordering",
        "starvation_curve": "Return (policy, useful_per_tick_bp, max_ITL) for decode_first then prefill_first",
    },
    "metrics.py": {
        "mean_ttft": "Floor mean of (first_token_at - arrive)",
        "mean_itl": "Floor mean of all ITL gaps; 0 if none",
        "max_itl": "Max ITL gap or 0",
        "summarise": "Flat int dict: ticks, useful/processed/waste, bp ratios, mean/max TTFT/ITL, n_requests",
    },
}
