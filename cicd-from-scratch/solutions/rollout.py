"""Progressive delivery: let a little traffic find the bug before all of it does.

A canary sends a small share of requests to the new version and compares it
with the old one over the same minutes. If it is worse it goes back to 0
on its own. Nobody has to be awake.

DESIGN DECISION — why compare with a baseline and not a fixed number?
An absolute threshold fires when the whole site has a bad hour, and stays
quiet when the canary is three times worse than normal on a good one.
Comparing canary against baseline over the same window cancels the weather.
"""

from fractions import Fraction


def percentile(values, p):
    """The p-th percentile (p from 1 to 100) by nearest rank.

    Sort the values; the answer is the one at rank ceil(p / 100 * n),
    counting from 1. It is always one of the values. Raise ValueError when
    there are none.
    """
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    rank = -(-p * len(ordered) // 100)
    return ordered[max(rank, 1) - 1]


def canary_verdict(baseline, canary, policy):
    """"wait", "rollback" or "promote" for one observation window.

    baseline and canary are {"requests", "errors", "latencies"}. policy is
    {"min_requests", "error_margin", "latency_factor"}.
    wait: the canary has served fewer than min_requests.
    rollback: its error rate is more than error_margin above the baseline's
    (rates are exact Fractions; a group with no requests has rate 0), or
    its p99 latency is more than latency_factor times the baseline's p99.
    The latency rule is skipped when either group has no latencies.
    promote: otherwise.
    """
    if canary["requests"] < policy["min_requests"]:
        return "wait"

    def rate(group):
        return Fraction(group["errors"], group["requests"]) if group["requests"] else Fraction(0)

    if rate(canary) > rate(baseline) + policy["error_margin"]:
        return "rollback"
    if baseline["latencies"] and canary["latencies"]:
        if percentile(canary["latencies"], 99) > (
                policy["latency_factor"] * percentile(baseline["latencies"], 99)):
            return "rollback"
    return "promote"


def next_weight(steps, weight, verdict):
    """The canary's traffic percentage after a verdict.

    steps is the ladder, for example [5, 25, 50, 100]. promote moves to the
    next step and stays at the last one; wait keeps the weight; rollback
    goes to 0.
    """
    if verdict == "rollback":
        return 0
    if verdict == "wait":
        return weight
    later = [step for step in steps if step > weight]
    return later[0] if later else weight


def run_canary(steps, observe, policy, max_checks=20):
    """Drive a canary to an end. Return {"result", "history"}.

    Start at steps[0]. Each check: (baseline, canary) = observe(weight),
    take the verdict, append (weight, verdict) to history, move to
    next_weight. The canary is "promoted" once a promote verdict is given
    at the last step, and "rolled-back" at a rollback verdict. After
    max_checks checks without an end it is "timed-out": a canary that
    never gets enough traffic must not sit at 5% forever.
    """
    weight = steps[0]
    history = []
    for _ in range(max_checks):
        baseline, canary = observe(weight)
        verdict = canary_verdict(baseline, canary, policy)
        history.append((weight, verdict))
        if verdict == "rollback":
            return {"result": "rolled-back", "history": history}
        if verdict == "promote" and weight == steps[-1]:
            return {"result": "promoted", "history": history}
        weight = next_weight(steps, weight, verdict)
    return {"result": "timed-out", "history": history}


def cutover(state, action, healthy=True):
    """Blue-green: the router state after "switch" or "rollback".

    state is {"live", "idle", "previous"}. switch makes the idle colour
    live, but only when it is healthy; the colour that was live becomes
    both idle and previous. rollback makes previous live again and clears
    previous; with no previous it changes nothing. Return a new dict.
    """
    if action == "switch" and healthy:
        return {"live": state["idle"], "idle": state["live"], "previous": state["live"]}
    if action == "rollback" and state["previous"] is not None:
        return {"live": state["previous"], "idle": state["live"], "previous": None}
    return dict(state)


def burn_rate(slo, errors, total):
    """How fast the error budget is being spent, as an exact Fraction.

    slo is the target success share, for example Fraction(999, 1000). The
    budget is 1 - slo. Burn rate is the error rate divided by the budget:
    1 spends the budget exactly over the SLO period, 14.4 spends a 30-day
    budget in about two days. No requests is a burn rate of 0.
    """
    if total == 0:
        return Fraction(0)
    return Fraction(errors, total) / (1 - slo)


def burn_alert(slo, long_window, short_window, threshold=Fraction(144, 10)):
    """True when both windows burn faster than the threshold.

    Each window is (errors, total). The long window shows the problem is
    real; the short window shows it is still happening. Requiring both
    stops the alert the moment the errors stop.
    """
    return (burn_rate(slo, *long_window) > threshold
            and burn_rate(slo, *short_window) > threshold)
