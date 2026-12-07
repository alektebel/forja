"""One focused acceptance check per Deploy & Debug stage.

Setup may use behaviour from earlier stages. Each assertion introduces only the
behaviour named by its stage. Nothing here imports solutions/.
"""

import random

from deployment import (BAD_ROUTING, HEALTHY, HOT_PARTITION, NETWORK_PARTITION, NODE_DOWN,
                        OVERLOADED, PREFIX_CACHE_OFF, QUORUM_TOO_STRICT, SLOW_REPLICA,
                        UNDERSIZED_KV, MetricSnapshot, ServingDeployment, StoreDeployment)


def _raises(kind, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except kind:
        return True
    return False


# --- capacity.py --------------------------------------------------------------

def s01():
    from capacity import MODELS, kv_bytes_per_token
    layers, kv_heads, head_dim, _ = MODELS["Llama-3-8B"]
    per_token = kv_bytes_per_token(layers, kv_heads, head_dim)
    assert per_token == 131072, (
        f"Llama-3-8B should be 131,072 bytes/token (128 KiB), got {per_token:,}. "
        "Formula: 2 x layers x KV_heads x head_dim x dtype_bytes. If you got "
        "524,288 you used the 32 query heads instead of the 8 KV heads — that "
        "sizes your fleet 4x too large.")
    assert kv_bytes_per_token(32, 8, 128, dtype_bytes=1) == per_token // 2, \
        "fp8 should halve the per-token cost"
    assert kv_bytes_per_token(80, 8, 128) == 327680, "Llama-3-70B: 80 layers"
    assert kv_bytes_per_token(1, 1, 1, dtype_bytes=1) == 2, "K and V: two tensors per layer"


def s02():
    from capacity import kv_cache_capacity
    kv = kv_cache_capacity(80.0, 16.0, 0.90, activation_gib=2.0)
    assert abs(kv - 54.0) < 0.01, f"80 x 0.90 - 16 - 2 = 54.0 GiB, got {kv}"
    assert kv_cache_capacity(20.0, 140.0, 0.90) == 0.0, \
        "weights larger than the card must floor at 0, not go negative"
    assert abs(kv_cache_capacity(80.0, 16.0) - 54.0) < 0.01, \
        "the defaults are 0.90 utilisation and 2 GiB of activations"
    assert abs(kv_cache_capacity(80.0, 16.0, 1.0, activation_gib=0.0) - 64.0) < 1e-9
    assert abs(kv_cache_capacity(40.0, 16.0, 0.5, activation_gib=2.0) - 2.0) < 1e-9, \
        "the utilisation fraction applies to the whole card, before subtracting"


def s03():
    from capacity import max_concurrent_sequences
    seqs_2k = max_concurrent_sequences(54.0, 131072, 2048)
    seqs_32k = max_concurrent_sequences(54.0, 131072, 32768)
    assert seqs_2k == 216, f"expected 216 sequences at 2k context, got {seqs_2k}"
    assert seqs_32k == 13, f"expected 13 at 32k context, got {seqs_32k}"
    assert seqs_2k == seqs_32k * 16 + 8, (
        "2k vs 32k should differ by ~16x — that ratio is why max_model_len is "
        "a capacity decision")
    assert isinstance(seqs_2k, int), "a count of sequences is an int"
    assert max_concurrent_sequences(1.0, 1024 ** 3, 1) == 1, "exactly one fits"
    assert max_concurrent_sequences(1.0, 1024 ** 3, 2) == 0, "half a sequence is none: floor"
    for bad in (0, -5):
        assert _raises(ValueError, max_concurrent_sequences, 54.0, 131072, bad), \
            "a non-positive context length must raise ValueError"


def s04():
    from capacity import throughput_estimate
    estimate = throughput_estimate(concurrent=216, output_tokens=200, prefill_tokens=1800)
    assert abs(estimate["service_ms"] - 1662.0) < 1.0, \
        f"1800*0.09 + 200*7.5 = 1662ms, got {estimate['service_ms']}"
    assert abs(estimate["requests_per_s"] - 130.0) < 1.0, \
        f"216 * 1000 / 1662 = 130 req/s, got {estimate['requests_per_s']}"
    assert abs(estimate["output_tokens_per_s"] - estimate["requests_per_s"] * 200) < 1e-6, \
        "output tokens/s is requests/s times the tokens each request generates"
    custom = throughput_estimate(10, 100, 1000, prefill_ms_per_token=0.5,
                                 decode_ms_per_token=5.0)
    assert abs(custom["service_ms"] - 1000.0) < 1e-9 and abs(custom["requests_per_s"] - 10.0) < 1e-9


def s05():
    from capacity import replicas_needed
    assert replicas_needed(400, 130.0, headroom=0.7) == 5, \
        "400 req/s at 130/replica with 0.7 headroom needs 5 replicas"
    assert replicas_needed(400, 130.0, headroom=1.0) == 4, \
        "at 1.0 headroom, 4 — and 77% utilisation, which is already too hot"
    assert replicas_needed(1, 1000.0) == 1, "never return 0 replicas"
    assert replicas_needed(0, 1000.0) == 1, "never return 0 replicas, even with no traffic"
    assert replicas_needed(200, 100.0, headroom=1.0) == 2 and \
        replicas_needed(201, 100.0, headroom=1.0) == 3, "round up, never down"
    assert replicas_needed(400, 130.0) == 5, "the default headroom is 0.7"
    for bad in (0.0, 1.5, -1):
        assert _raises(ValueError, replicas_needed, 10, 5, headroom=bad), \
            f"headroom={bad} must raise ValueError"


def s06():
    from capacity import quorum_is_strict
    assert quorum_is_strict(3, 2, 2) and not quorum_is_strict(3, 1, 1)
    assert not quorum_is_strict(3, 1, 2), \
        "R + W = N is not strict: a read set can miss the write set entirely"
    assert quorum_is_strict(3, 1, 3) and quorum_is_strict(5, 3, 3)


def s07():
    from capacity import tolerable_failures
    assert tolerable_failures(3, 2, 2)["either"] == 1, (
        "N=3 R=2 W=2 survives exactly ONE node loss. If you computed 2, "
        "re-read the formula — this is the number that ends up in an "
        "availability review.")
    assert tolerable_failures(5, 3, 3)["either"] == 2
    assert tolerable_failures(3, 3, 3)["either"] == 0, "R=W=N tolerates nothing"
    assert tolerable_failures(3, 1, 3)["reads"] == 2, \
        "R=1 tolerates 2 read failures even though writes tolerate none"
    assert tolerable_failures(3, 1, 3) == {"reads": 2, "writes": 0, "either": 0}
    assert tolerable_failures(3, 3, 1) == {"reads": 0, "writes": 2, "either": 0}, \
        "'either' is the smaller of the two, whichever side it is"
    assert tolerable_failures(3, 4, 5) == {"reads": 0, "writes": 0, "either": 0}, \
        "a quorum larger than N tolerates nothing: floor at 0, never negative"


def s08():
    from capacity import storage_per_node
    gib = storage_per_node(500_000_000, 1024, n=3, num_nodes=6)
    assert 350 < gib < 380, (
        f"500M keys x 1KiB x 3 replicas x 1.5 compaction / 6 nodes should be "
        f"~357 GiB, got {gib:.0f}")
    assert abs(storage_per_node(1024 ** 3, 1, n=1, num_nodes=1, compaction_overhead=1.0)
               - 1.0) < 1e-9, "the answer is in GiB"
    assert abs(storage_per_node(1024 ** 3, 4, n=3, num_nodes=6, compaction_overhead=2.0)
               - 4.0) < 1e-9, "keys x bytes x N x overhead / nodes"


def s09():
    from capacity import rebalance_cost
    cost = rebalance_cost(1_000_000, 4, adding=1)
    assert abs(cost["fraction_moved"] - 0.2) < 1e-9, \
        f"adding the 5th node moves 1/5, got {cost['fraction_moved']}"
    assert abs(cost["keys_moved"] - 200_000) < 1e-6
    assert abs(cost["keys_per_node_before"] - 250_000) < 1e-6
    assert abs(cost["keys_per_node_after"] - 200_000) < 1e-6
    double = rebalance_cost(1_000_000, 4, adding=4)
    assert abs(double["fraction_moved"] - 0.5) < 1e-9 and \
        abs(double["keys_per_node_after"] - 125_000) < 1e-6, "doubling the ring moves half"
    assert abs(rebalance_cost(100, 9)["fraction_moved"] - 0.1) < 1e-9, "adding defaults to 1"


# --- metrics.py ---------------------------------------------------------------

def s10():
    from metrics import percentile
    values = list(range(1, 101))
    assert percentile(values, 0.0) == 1
    assert percentile(values, 1.0) == 100
    assert percentile(values, 0.5) in (50, 51), \
        f"median of 1..100 should be ~50, got {percentile(values, 0.5)}"
    assert percentile([], 0.99) == 0.0, "empty input must not crash"
    assert percentile([7.0], 0.99) == 7.0
    shuffled = [30, 10, 50, 20, 40]
    assert percentile(shuffled, 0.5) == 30, "sort first: the input arrives in any order"
    assert shuffled == [30, 10, 50, 20, 40], "do not sort the caller's list in place"
    assert percentile(shuffled, 0.25) == 20 and percentile(shuffled, 0.75) == 40
    assert percentile([10.0] * 99 + [1000.0], 0.99) in (10.0, 1000.0)
    assert percentile([10.0] * 99 + [1000.0], 0.999) == 1000.0, \
        "nearest rank: 0.999 of 100 samples rounds to the last one"


def s11():
    from metrics import summarize
    values = list(range(1, 101))
    stats = summarize(values)
    assert stats["count"] == 100 and stats["max"] == 100
    assert abs(stats["mean"] - 50.5) < 1e-9
    assert summarize([])["count"] == 0, "empty input must not crash"
    assert set(stats) == {"count", "mean", "p50", "p90", "p99", "p999", "max"}, sorted(stats)
    assert set(summarize([])) == set(stats), "the empty summary has the same keys"
    assert all(value == 0 for value in summarize([]).values())
    assert stats["p50"] in (50, 51) and stats["p90"] in (90, 91)
    assert stats["p99"] in (99, 100) and stats["p999"] == 100
    assert stats["p50"] < stats["p90"] < stats["p99"] <= stats["p999"] <= stats["max"]


def s12():
    from metrics import why_not_the_mean
    skewed = [10.0] * 99 + [1000.0]
    hidden = why_not_the_mean(skewed)
    assert hidden["p99"] >= 1000.0 or hidden["p99"] >= 10.0
    assert hidden["fraction_above_mean"] < 0.05, (
        "with one huge outlier, almost nothing is above the mean — that is "
        "exactly how an average hides a tail")
    assert abs(hidden["mean"] - 19.9) < 1e-9
    assert abs(hidden["fraction_above_mean"] - 0.01) < 1e-9, "1 sample of 100 is above 19.9"
    assert abs(hidden["p99_over_mean"] - hidden["p99"] / hidden["mean"]) < 1e-9
    even = why_not_the_mean([1.0, 2.0, 3.0, 4.0])
    assert abs(even["fraction_above_mean"] - 0.5) < 1e-9, "3 and 4 are above 2.5"
    assert abs(why_not_the_mean([5.0, 5.0])["fraction_above_mean"]) < 1e-9, \
        "equal to the mean is not above it"


def s13():
    from metrics import queueing_delay
    assert abs(queueing_delay(0.5, 100) - 100.0) < 1e-9, \
        "at 50% utilisation you wait 1x the service time"
    assert abs(queueing_delay(0.9, 100) - 900.0) < 1e-6, \
        "at 90%, 9x — this is the number capacity plans forget"
    assert queueing_delay(1.0, 100) == float("inf")
    assert queueing_delay(0.0, 100) == 0.0
    assert queueing_delay(1.3, 100) == float("inf"), "past 100% the queue never drains"
    assert abs(queueing_delay(0.8, 50) - 200.0) < 1e-6


def s14():
    from metrics import fanout_tail
    one = fanout_tail(900, 120, 1)
    hundred = fanout_tail(900, 120, 100)
    assert one < hundred, "more fan-out must mean a worse effective tail"
    assert hundred > 500, (
        f"at fanout 100 the effective tail should approach p99, got {hundred:.0f}")
    assert abs(fanout_tail(900, 120, 0) - 120.0) < 1e-9, "zero fan-out is just the median"
    assert abs(one - (120 + 780 * 0.01)) < 1e-6, "one call: a 1% chance of the slow path"
    assert abs(fanout_tail(900, 120, 3) - (120 + 780 * (1 - 0.99 ** 3))) < 1e-6
    assert hundred < 900, "it approaches p99 and never passes it"


def s15():
    from metrics import SLO
    slo = SLO("api", threshold_ms=500, target=0.999, window_days=30)
    assert (slo.name, slo.threshold_ms, slo.target, slo.window_days) == ("api", 500, 0.999, 30)
    default = SLO("x", 100)
    assert default.target == 0.99 and default.window_days == 30
    for bad in (0.0, 1.0, 1.5, -0.1):
        assert _raises(ValueError, SLO, "x", 100, target=bad), \
            f"target={bad} must raise ValueError"


def s16():
    from metrics import SLO
    assert abs(SLO("api", 500, target=0.999).allowed_failure_fraction - 0.001) < 1e-12
    assert abs(SLO("api", 500, target=0.9).allowed_failure_fraction - 0.1) < 1e-12
    assert not callable(SLO("api", 500).allowed_failure_fraction), \
        "it is a property: read it without parentheses"


def s17():
    from metrics import SLO
    slo = SLO("api", threshold_ms=500, target=0.999, window_days=30)
    assert abs(slo.budget_minutes - 43.2) < 0.1, (
        f"99.9% over 30 days is 43.2 minutes, got {slo.budget_minutes:.1f}. "
        "Say that number out loud next time someone proposes 99.99%.")
    assert abs(SLO("api", 500, target=0.99, window_days=7).budget_minutes - 100.8) < 1e-6, \
        "the window is the SLO's own, not always 30 days"
    assert abs(SLO("api", 500, target=0.9999).budget_minutes - 4.32) < 1e-6


def s18():
    from metrics import SLO
    slo = SLO("api", threshold_ms=500, target=0.999, window_days=30)
    clean = slo.evaluate([100.0] * 1000, errors=0)
    assert clean["met"] and clean["budget_used"] == 0.0
    result = slo.evaluate([100.0] * 999 + [900.0], errors=0)
    assert result["bad_events"] == 1
    assert abs(result["budget_used"] - 1.0) < 0.01, (
        "1 bad event in 1000 at a 99.9% target is exactly 100% of the budget, "
        f"got {result['budget_used']:.2f}")
    assert slo.evaluate([], errors=0)["met"], "no traffic is not a violation"
    assert abs(result["compliance"] - 0.999) < 1e-9
    assert result["met"], "exactly on target is met"
    assert slo.evaluate([900.0] * 2)["bad_events"] == 2, "errors defaults to 0"
    edge = slo.evaluate([500.0] * 10, errors=0)
    assert edge["bad_events"] == 0, "exactly at the threshold is still good"
    failed = slo.evaluate([100.0] * 996 + [900.0] * 2, errors=2)
    assert failed["bad_events"] == 4, "errors are bad events too, on top of the slow ones"
    assert abs(failed["budget_used"] - 4.0) < 0.01 and not failed["met"], \
        "errors count in the total as well: 4 bad in 1000"
    assert not slo.evaluate([], errors=3)["met"], "only errors is all bad"


def s19():
    from metrics import burn_rate
    assert abs(burn_rate(1.0, 30 * 24) - 1.0) < 1e-9, \
        "using the whole budget over the whole window is burn rate 1.0"
    assert abs(burn_rate(0.05, 1.0) - 36.0) < 0.1, \
        f"5% of budget in 1 hour is 36x, got {burn_rate(0.05, 1.0):.1f}"
    assert burn_rate(0.002, 1.0) < 14.4, "0.2% in an hour is 1.4x — below the page threshold"
    assert abs(burn_rate(0.5, 84.0, slo_window_days=7) - 1.0) < 1e-9, \
        "half the budget in half of a 7-day window is exactly sustainable"
    assert abs(burn_rate(0.1, 24.0) - 3.0) < 1e-9
    assert burn_rate(0.5, 0.0) == 0.0, "a window of no time has no rate: do not divide by zero"


# --- diagnose.py: serving -----------------------------------------------------

def _serving(fault, seed=7):
    return ServingDeployment.with_fault(fault, seed=seed).observe()


def _fake_serving(**fleet):
    base = {"ttft_p50_ms": 80.0, "ttft_p99_ms": 150.0, "itl_p99_ms": 12.0,
            "output_tokens_per_s": 1440.0, "prefix_cache_hit_rate": 0.9, "kv_util_pct": 40.0,
            "preempt_per_s": 0.0, "max_concurrent_seqs": 10.0, "error_rate": 0.0,
            "requests_per_s": 12.0}
    itl = fleet.pop("itl", [12.0, 12.0, 12.0, 12.0])
    base.update(fleet)
    replicas = [{"ttft_p99_ms": 150.0, "itl_p99_ms": value, "running_seqs": 3.0,
                 "kv_util_pct": 40.0, "preempt_per_s": 0.0, "rps": 3.0} for value in itl]
    return MetricSnapshot("serving", base, replicas)


def _checked(result, fault, why=""):
    from diagnose import Diagnosis
    assert isinstance(result, Diagnosis), \
        f"return a Diagnosis, got {type(result).__name__}"
    assert result.cause == fault, (
        f"expected {fault}, diagnosed as {result.cause}" + (". " + why if why else ""))
    assert result.evidence, (
        f"the {fault} diagnosis has no evidence. A diagnosis nobody else "
        "can check is not much use at 3am.")
    assert result.action, f"the {fault} diagnosis has no action"
    return result


def s20():
    from diagnose import diagnose_serving
    result = _checked(diagnose_serving(_serving(SLOW_REPLICA)), SLOW_REPLICA)
    assert any("2" in line for line in result.evidence), (
        "name the offending replica in the evidence: it is replica 2. The person "
        "draining the host needs the index.")
    other = _checked(diagnose_serving(_fake_serving(itl=[12.0, 12.0, 12.0, 70.0])), SLOW_REPLICA)
    assert any("3" in line for line in other.evidence), "here the slow one is replica 3"
    both = _fake_serving(itl=[12.0, 60.0, 12.0, 12.0], preempt_per_s=9.0,
                         prefix_cache_hit_rate=0.0, ttft_p99_ms=9000.0)
    _checked(diagnose_serving(both), SLOW_REPLICA,
             why=(
                 'check the slow replica FIRST: one bad host drags every fleet number with it'))


def s21():
    from diagnose import diagnose_serving
    starved = _serving(UNDERSIZED_KV)
    assert starved["preempt_per_s"] > 1, "setup: the fault shows preemption"
    _checked(diagnose_serving(starved), UNDERSIZED_KV)
    _checked(diagnose_serving(_fake_serving(preempt_per_s=6.0, max_concurrent_seqs=2.0,
                                            ttft_p99_ms=40000.0)), UNDERSIZED_KV)
    _checked(diagnose_serving(_fake_serving(preempt_per_s=6.0, max_concurrent_seqs=1.0,
                                            prefix_cache_hit_rate=0.5)), UNDERSIZED_KV,
             why=(
                 'preemption comes before the cache rules: a starved cache also has a poor hit '
                 'rate'))


def s22():
    from diagnose import diagnose_serving
    starved, flooded = _serving(UNDERSIZED_KV), _serving(OVERLOADED)
    assert starved["preempt_per_s"] > 1 and flooded["preempt_per_s"] > 1, \
        "setup: both faults should show preemption"
    assert diagnose_serving(starved).cause == UNDERSIZED_KV
    assert diagnose_serving(flooded).cause == OVERLOADED, (
        "overload was diagnosed as undersized KV. Both show preemption and "
        "timeouts; the separator is max_concurrent_seqs — 1 sequence means the "
        "budget is wrong, a normal number means the traffic is too high. "
        "Fixing the wrong one wastes a scale-up or ships a no-op config change.")
    _checked(diagnose_serving(flooded), OVERLOADED)
    assert diagnose_serving(_fake_serving(preempt_per_s=6.0, max_concurrent_seqs=4.0)).cause \
        == UNDERSIZED_KV, "4 sequences per replica is still a starved budget"
    assert diagnose_serving(_fake_serving(preempt_per_s=6.0, max_concurrent_seqs=5.0)).cause \
        == OVERLOADED, "5 fit: the budget holds a batch, so it is the traffic"
    _checked(diagnose_serving(_fake_serving(preempt_per_s=6.0, max_concurrent_seqs=10.0,
                                            requests_per_s=55.0)), OVERLOADED)


def s23():
    from diagnose import diagnose_serving
    off = _serving(PREFIX_CACHE_OFF)
    assert off["preempt_per_s"] <= 1, "setup: no preemption — this is config, not capacity"
    _checked(diagnose_serving(off), PREFIX_CACHE_OFF)
    _checked(diagnose_serving(_fake_serving(prefix_cache_hit_rate=0.0)), PREFIX_CACHE_OFF)
    _checked(diagnose_serving(_fake_serving(prefix_cache_hit_rate=0.01, ttft_p99_ms=5000.0)),
             PREFIX_CACHE_OFF,
             why=(
                 'a dead cache explains the slow first token: name the cache'))


def s24():
    from diagnose import diagnose_serving
    _checked(diagnose_serving(_serving(BAD_ROUTING)), BAD_ROUTING)
    _checked(diagnose_serving(_fake_serving(prefix_cache_hit_rate=0.4)), BAD_ROUTING)
    assert diagnose_serving(_fake_serving(prefix_cache_hit_rate=0.0)).cause == PREFIX_CACHE_OFF, (
        "a hit rate of zero is caching switched off, not bad routing: keep that rule first")
    _checked(diagnose_serving(_fake_serving(prefix_cache_hit_rate=0.5, ttft_p99_ms=5000.0)),
             BAD_ROUTING)


def s25():
    from diagnose import diagnose_serving
    queued = _fake_serving(ttft_p99_ms=6000.0)
    result = _checked(diagnose_serving(queued), OVERLOADED)
    assert result.confidence == "medium", (
        "slow first tokens with no preemption and a healthy cache point at queueing, "
        "but nothing here proves it: say so with confidence='medium'")
    assert diagnose_serving(_serving(OVERLOADED)).confidence == "high", \
        "with preemption as evidence the same cause is a confident call"


def s26():
    from diagnose import diagnose_serving
    for seed in (7, 21, 99):
        healthy = _serving(HEALTHY, seed=seed)
        assert diagnose_serving(healthy).cause == HEALTHY, \
            f"a healthy fleet at seed {seed} was diagnosed as " \
            f"{diagnose_serving(healthy).cause}"
    _checked(diagnose_serving(_serving(HEALTHY)), HEALTHY)
    _checked(diagnose_serving(_fake_serving()), HEALTHY)
    _checked(diagnose_serving(_fake_serving(prefix_cache_hit_rate=0.8, ttft_p99_ms=900.0,
                                            preempt_per_s=0.2,
                                            itl=[12.0, 13.0, 11.0, 14.0])), HEALTHY,
             why=(
                 'ordinary variation between replicas is not a fault'))
    wrong = []
    for fault in (HEALTHY, UNDERSIZED_KV, PREFIX_CACHE_OFF, BAD_ROUTING, SLOW_REPLICA,
                  OVERLOADED):
        result = diagnose_serving(_serving(fault))
        if result.cause != fault:
            wrong.append(f"{fault} -> diagnosed as {result.cause}")
    assert not wrong, "misdiagnosed:\n      " + "\n      ".join(wrong)


# --- diagnose.py: store -------------------------------------------------------

def _store(fault, seed=11):
    return StoreDeployment.with_fault(fault, seed=seed).observe()


def s27():
    from diagnose import diagnose_store
    _checked(diagnose_store(_store(NETWORK_PARTITION)), NETWORK_PARTITION)
    split = _store(NETWORK_PARTITION)
    assert split["nodes_up"] == split["nodes_total"], \
        "setup: every node is up — this is the network, not the nodes"
    quiet = _store(HEALTHY)
    quiet.fleet["sibling_rate"] = 0.3
    _checked(diagnose_store(quiet), NETWORK_PARTITION,
             why=(
                 'a burst of siblings alone is a partition, even before gossip notices'))
    gossip = _store(HEALTHY)
    gossip.fleet["gossip_disagreement"] = 1.0
    _checked(diagnose_store(gossip), NETWORK_PARTITION)
    both = StoreDeployment(r=3, w=3, partitioned=True).observe()
    assert both["read_error_rate"] > 0.05, "setup: the split also breaks the quorum"
    _checked(diagnose_store(both), NETWORK_PARTITION,
             why=(
                 'check the partition FIRST: its quorum errors are a consequence, not the '
                 'cause'))


def s28():
    from diagnose import diagnose_store
    down, strict = _store(NODE_DOWN), _store(QUORUM_TOO_STRICT)
    assert down["nodes_up"] == strict["nodes_up"], \
        "setup: identical topology, one node down in both"
    assert down["hint_queue_total"] == strict["hint_queue_total"], \
        "setup: identical hint backlog"
    result = diagnose_store(strict)
    assert result.cause == QUORUM_TOO_STRICT, (
        "these two have IDENTICAL node counts and hint queues. The only "
        "difference is R and W. Your rule has to read the configuration, not "
        "just the symptoms — the fix is a config change in one case and "
        "hardware replacement in the other.")
    _checked(result, QUORUM_TOO_STRICT)
    reads = StoreDeployment(r=3, w=2, dead_nodes=[3]).observe()
    assert reads["read_error_rate"] > 0.05 and reads["write_error_rate"] == 0
    _checked(diagnose_store(reads), QUORUM_TOO_STRICT,
             why="R=3 on N=3 cannot lose a single node: R + W = 5 is more than N + 1")
    two = StoreDeployment(r=3, w=3, dead_nodes=[2, 3]).observe()
    _checked(diagnose_store(two), QUORUM_TOO_STRICT,
             why="two nodes down (N - 1) is still few: the quorum is what fails here")


def s29():
    from diagnose import diagnose_store
    lost = StoreDeployment(dead_nodes=[1, 2, 3]).observe()
    assert lost["read_error_rate"] > 0.05 and lost["r"] == 2 and lost["w"] == 2, \
        "setup: a sane R=2 W=2 quorum, failing because half the ring is gone"
    _checked(diagnose_store(lost), NODE_DOWN,
             why=(
                 'R=2 W=2 on N=3 is a reasonable quorum. It fails because three nodes are '
                 'down: that is hardware, not configuration.'))
    assert diagnose_store(_store(QUORUM_TOO_STRICT)).cause == QUORUM_TOO_STRICT, \
        "and the strict quorum is still a configuration fault"
    fewer = StoreDeployment(dead_nodes=[1, 2, 3]).observe()
    fewer.fleet["nodes_up"] = 4.0
    _checked(diagnose_store(fewer), NODE_DOWN,
             why="R + W = N + 1 is the ordinary strict quorum, not a too-strict one: only "
                 "MORE than N + 1 leaves no tolerance")
    three = StoreDeployment(r=3, w=3, dead_nodes=[1, 2, 3]).observe()
    _checked(diagnose_store(three), NODE_DOWN,
             why="with N nodes down (more than N - 1) no quorum could be met")
    many = StoreDeployment(r=3, w=3, dead_nodes=[0, 1, 2, 3, 4]).observe()
    _checked(diagnose_store(many), NODE_DOWN,
             why=(
                 'R=W=3 is too strict, but with five of six nodes gone no quorum would '
                 'survive: replace the hardware first'))


def s30():
    from diagnose import diagnose_store
    hot = _store(HOT_PARTITION)
    assert hot["nodes_up"] == hot["nodes_total"], "setup: every node is up"
    result = _checked(diagnose_store(hot), HOT_PARTITION)
    assert "not" in result.action.lower(), (
        "say in the action that adding nodes will NOT help: the hot key still lands on "
        "one of them")
    assert any("1" in line for line in result.evidence), "name the hot node: it is node 1"


def s31():
    from diagnose import diagnose_store
    down, strict = _store(NODE_DOWN), _store(QUORUM_TOO_STRICT)
    assert down["read_error_rate"] == 0 and down["write_error_rate"] == 0, \
        "setup: the quorum is still met, nothing is failing yet"
    assert down["hint_queue_total"] > 100 and down["nodes_up"] < down["nodes_total"]
    _checked(diagnose_store(down), NODE_DOWN)
    assert diagnose_store(strict).cause == QUORUM_TOO_STRICT, \
        "same topology and hint queue, different R and W: still a different cause"


def s32():
    from diagnose import diagnose_store
    for seed in (11, 3, 42):
        _checked(diagnose_store(_store(HEALTHY, seed=seed)), HEALTHY)
    backlog = _store(HEALTHY)
    backlog.fleet["hint_queue_total"] = 500.0
    _checked(diagnose_store(backlog), HEALTHY,
             why="hints with every node up are a peer that came back and is being caught "
                 "up, not a node that is down")
    wrong = []
    for fault in (HEALTHY, NODE_DOWN, QUORUM_TOO_STRICT, HOT_PARTITION, NETWORK_PARTITION):
        result = diagnose_store(_store(fault))
        if result.cause != fault:
            wrong.append(f"{fault} -> diagnosed as {result.cause}")
        assert result.action, f"the {fault} diagnosis has no action"
    assert not wrong, "misdiagnosed:\n      " + "\n      ".join(wrong)


def s33():
    from deployment import SERVING_FAULTS, STORE_FAULTS
    from diagnose import Diagnosis, diagnose
    wrong = []
    for fault in SERVING_FAULTS:
        result = diagnose(_serving(fault))
        assert isinstance(result, Diagnosis), \
            f"diagnose must return a Diagnosis, got {type(result).__name__}"
        if result.cause != fault:
            wrong.append(f"{fault} -> diagnosed as {result.cause}")
    for fault in STORE_FAULTS:
        result = diagnose(_store(fault))
        if result.cause != fault:
            wrong.append(f"{fault} -> diagnosed as {result.cause}")
    assert not wrong, "misdiagnosed:\n      " + "\n      ".join(wrong)
    assert _raises(ValueError, diagnose, MetricSnapshot("database", {}, [])), \
        "an unknown kind of deployment must raise ValueError, not guess"


# --- rollout.py ---------------------------------------------------------------

def s34():
    from rollout import HealthCheck
    check = HealthCheck("kv", "liveness", 10, failure_threshold=5)
    assert (check.name, check.kind, check.timeout_s, check.failure_threshold) == (
        "kv", "liveness", 10, 5)
    assert check.consecutive_failures == 0, "a new probe has seen no failures"
    assert HealthCheck("kv", "readiness", 3).failure_threshold == 3, "the default threshold is 3"
    HealthCheck("kv", "startup", 5)
    assert _raises(ValueError, HealthCheck, "x", "nonsense", 3), \
        "an unknown probe kind must raise ValueError"


def s35():
    from rollout import HealthCheck
    liveness = HealthCheck("x", "liveness", 10, failure_threshold=3)
    assert liveness.record(False) == "none", "one failure is not enough"
    assert liveness.record(False) == "none"
    assert liveness.record(False) == "restart", \
        "at the threshold, liveness restarts the container"
    assert liveness.record(False) == "restart", "and it keeps failing past the threshold"

    reset = HealthCheck("x", "liveness", 10, failure_threshold=3)
    reset.record(False)
    reset.record(False)
    assert reset.record(True) == "none"
    assert reset.record(False) == "none", (
        "a healthy probe must RESET the counter. Without that, a flaky network "
        "eventually restarts every replica you have.")
    assert reset.consecutive_failures == 1, "reset to zero, then this one failure"
    assert reset.record(False) == "none" and reset.record(False) == "restart", \
        "after a reset it takes the full threshold of failures again"

    readiness = HealthCheck("x", "readiness", 3, failure_threshold=2)
    readiness.record(False)
    assert readiness.record(False) == "remove_from_lb", (
        "readiness drains traffic; it must NOT restart. A replica with a full "
        "KV cache is busy, not broken.")
    startup = HealthCheck("x", "startup", 3, failure_threshold=1)
    assert startup.record(False) == "remove_from_lb", "only liveness restarts"
    assert startup.record(True) == "none"


def s36():
    from rollout import probe_plan
    plan = probe_plan(100.0)
    assert set(plan) == {"startup", "readiness", "liveness"}
    startup_budget = plan["startup"]["period_s"] * plan["startup"]["failure_threshold"]
    assert startup_budget > 100, (
        f"the startup probe tolerates only {startup_budget:.0f}s but the model "
        "takes 100s to load. It will be killed mid-load, forever, and the crash "
        "loop will look exactly like a bad image.")
    readiness_budget = (plan["readiness"]["period_s"]
                        * plan["readiness"]["failure_threshold"])
    assert readiness_budget < 30, \
        "readiness should drain fast — a broken replica must leave the LB quickly"
    slow = probe_plan(900.0)
    assert slow["startup"]["period_s"] * slow["startup"]["failure_threshold"] > 900, (
        "a 15-minute model load needs a 15-minute startup budget: derive it from the "
        "argument, do not hard-code it")
    for name in ("startup", "readiness", "liveness"):
        assert {"period_s", "failure_threshold", "timeout_s"} <= set(plan[name]), name


def _baseline():
    rng = random.Random(3)
    return rng, [rng.gauss(120, 25) for _ in range(20000)]


def s37():
    from rollout import compare_versions
    got = compare_versions([100.0] * 99 + [200.0], [100.0] * 99 + [400.0], 0, 0)
    assert got["baseline_p99"] in (100.0, 200.0) and got["canary_p99"] in (100.0, 400.0)
    flat = compare_versions([100.0] * 980, [150.0] * 950, baseline_errors=20, canary_errors=50)
    assert abs(flat["p99_ratio"] - 1.5) < 1e-9, "canary p99 over baseline p99"
    assert abs(flat["baseline_error_rate"] - 0.02) < 1e-9, \
        "errors over ALL requests: 20 of 1000, not 20 of 980"
    assert abs(flat["canary_error_rate"] - 0.05) < 1e-9
    assert abs(flat["error_rate_delta"] - 0.03) < 1e-9, "canary minus baseline"
    assert flat["canary_samples"] == 1000, "samples are latencies plus errors"
    plain = compare_versions([100.0] * 10, [100.0] * 10)
    assert plain["baseline_error_rate"] == 0.0 and plain["canary_error_rate"] == 0.0 and \
        plain["canary_samples"] == 10, "both error counts default to 0"
    assert compare_versions([], [], 1, 1)["canary_error_rate"] == 1.0, "one request, one error"
    assert compare_versions([], [], 1, 0)["baseline_error_rate"] == 1.0
    empty = compare_versions([], [], 0, 0)
    assert empty["p99_ratio"] == 0.0 and empty["canary_error_rate"] == 0.0 and \
        empty["canary_samples"] == 0, "no traffic must not divide by zero"
    better = compare_versions([100.0] * 990, [100.0] * 1000, baseline_errors=10)
    assert better["error_rate_delta"] < 0, "a canary with fewer errors has a negative delta"


def s38():
    from rollout import enough_samples
    assert not enough_samples(90, 0.001), \
        "90 requests cannot detect a change in a 0.1% error rate"
    assert enough_samples(20000, 0.001), "20k requests can"
    assert enough_samples(100, 0.5), "at a 50% baseline rate, 100 is plenty"
    assert enough_samples(5000, 0.001) and not enough_samples(4999, 0.001), \
        "10 / 0.001 / 2 = 5000 samples, and exactly that many is enough"
    assert enough_samples(2000, 0.001, detectable_increase=5.0), \
        "a bigger change is visible sooner"
    assert not enough_samples(4999, 0.0) and enough_samples(5000, 0.0), \
        "a baseline with no errors at all is treated as 0.1%, not as a division by zero"


def s39():
    from rollout import canary_verdict, compare_versions
    rng, baseline = _baseline()
    same = compare_versions(baseline, [rng.gauss(120, 25) for _ in range(20000)], 20, 20)
    verdict, reason = canary_verdict(same)
    assert verdict == "promote", f"an identical build should promote, got {verdict}"
    assert isinstance(reason, str) and reason, "give the reason with the verdict"

    slow = compare_versions(baseline, [rng.gauss(120, 45) for _ in range(20000)], 20, 20)
    assert canary_verdict(slow)[0] == "rollback", "a 27% p99 regression must roll back"

    errors = compare_versions(baseline, [rng.gauss(121, 25) for _ in range(20000)], 20, 220)
    assert canary_verdict(errors)[0] == "rollback", "a 1% error delta must roll back"

    tiny = compare_versions(baseline, [rng.gauss(500, 25) for _ in range(90)], 20, 0)
    assert tiny["p99_ratio"] > 2.0, "setup: this canary is far slower"
    assert canary_verdict(tiny)[0] == "hold", (
        "this canary is 3x slower but has only seen 90 requests — the verdict "
        "must be 'hold', not 'rollback'. Deciding on 90 samples is guessing, "
        "whichever way it goes.")

    def made(ratio, delta, samples=20000):
        return {"baseline_p99": 100.0, "canary_p99": 100.0 * ratio, "p99_ratio": ratio,
                "baseline_error_rate": 0.001, "canary_error_rate": 0.001 + delta,
                "error_rate_delta": delta, "canary_samples": samples}

    assert canary_verdict(made(1.1, 0.001))[0] == "promote"
    assert canary_verdict(made(1.3, 0.0))[0] == "rollback"
    assert canary_verdict(made(1.3, 0.0), p99_tolerance=1.5)[0] == "promote", \
        "the tolerances are arguments: use them"
    assert canary_verdict(made(1.0, 0.01), error_tolerance=0.02)[0] == "promote"
    assert canary_verdict(made(0.9, -0.001))[0] == "promote", "a better canary promotes"
    assert canary_verdict(made(1.2, 0.005))[0] == "promote", \
        "exactly at a tolerance is within it: only ABOVE rolls back"
    assert canary_verdict(made(1.0, 0.0, samples=100))[0] == "hold", \
        "a clean canary that has seen nothing proves nothing: hold"


def s40():
    from rollout import Rollout, compare_versions
    rng, baseline = _baseline()

    def observe(fraction):
        degraded = fraction >= 0.25
        canary = [rng.gauss(300 if degraded else 122, 30) for _ in range(20000)]
        return compare_versions(baseline, canary, 20, 400 if degraded else 21)

    result = Rollout().run(observe)
    assert result["outcome"] == "rolled_back", \
        f"a build that fails at 25% must roll back, got {result['outcome']}"
    assert result["failed_at"] == 0.25, \
        f"it should fail at the 25% stage, got {result['failed_at']}"
    assert len(result["history"]) == 3, (
        "history should record 1%, 5% and 25% — staging is what kept this off "
        "100% of traffic; a single 1% canary would have shipped it")
    assert [row["fraction"] for row in result["history"]] == [0.01, 0.05, 0.25]
    assert [row["verdict"] for row in result["history"]] == ["promote", "promote", "rollback"]

    def good(fraction):
        return {"p99_ratio": 1.0, "baseline_error_rate": 0.001, "error_rate_delta": 0.0,
                "canary_samples": 20000}

    seen = []
    done = Rollout().run(lambda fraction: seen.append(fraction) or good(fraction))
    assert done["outcome"] == "promoted" and seen == [0.01, 0.05, 0.25, 1.0], \
        "a good build walks every stage, in order, and is promoted"
    assert len(done["history"]) == 4

    seen = []
    thin = dict(good(0), canary_samples=50)
    held = Rollout().run(lambda fraction: seen.append(fraction) or thin)
    assert held["outcome"] == "held" and seen == [0.01], (
        "not enough traffic at 1%: stop there and wait. Moving on to 5% would widen the "
        "blast radius on no evidence.")

    strict = Rollout(stages=[0.5, 1.0], p99_tolerance=1.05)
    out = strict.run(lambda fraction: dict(good(0), p99_ratio=1.1))
    assert out["outcome"] == "rolled_back" and out["failed_at"] == 0.5, \
        "use the rollout's own stages and tolerances"


def s41():
    from metrics import SLO
    from rollout import rollback_triggers
    slo = SLO("api", threshold_ms=500, target=0.999)

    should, _ = rollback_triggers(slo, 0.05, 1.0)          # 36x
    assert should, "36x burn rate must auto-revert"

    should, reason = rollback_triggers(slo, 0.015, 1.0)    # 10.8x
    assert not should, (
        "10.8x is above the paging threshold but below auto-revert. Reverting "
        "automatically here is how a deploy system fights a human mid-incident.")
    assert "page" in reason.lower() or "not" in reason.lower()

    should, _ = rollback_triggers(slo, 0.002, 1.0)         # 1.4x
    assert not should, "1.4x is within budget"
    week = SLO("api", threshold_ms=500, target=0.999, window_days=7)
    assert rollback_triggers(week, 0.1, 1.0)[0], \
        "10% of a 7-day budget in an hour is 16.8x: use the SLO's own window"
    assert not rollback_triggers(slo, 0.019, 1.0)[0], "13.7x is still below 14.4x"
    assert rollback_triggers(slo, 0.021, 1.0)[0], "15.1x is above it"
    assert isinstance(rollback_triggers(slo, 0.002, 1.0)[1], str)


CHECKS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16,
          s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31, s32,
          s33, s34, s35, s36, s37, s38, s39, s40, s41]
