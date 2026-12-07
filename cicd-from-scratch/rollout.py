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
    raise NotImplementedError("stage 22")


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
    raise NotImplementedError("stage 23")


def next_weight(steps, weight, verdict):
    """The canary's traffic percentage after a verdict.

    steps is the ladder, for example [5, 25, 50, 100]. promote moves to the
    next step and stays at the last one; wait keeps the weight; rollback
    goes to 0.
    """
    raise NotImplementedError("stage 24")


def run_canary(steps, observe, policy, max_checks=20):
    """Drive a canary to an end. Return {"result", "history"}.

    Start at steps[0]. Each check: (baseline, canary) = observe(weight),
    take the verdict, append (weight, verdict) to history, move to
    next_weight. The canary is "promoted" once a promote verdict is given
    at the last step, and "rolled-back" at a rollback verdict. After
    max_checks checks without an end it is "timed-out": a canary that
    never gets enough traffic must not sit at 5% forever.
    """
    raise NotImplementedError("stage 25")


def cutover(state, action, healthy=True):
    """Blue-green: the router state after "switch" or "rollback".

    state is {"live", "idle", "previous"}. switch makes the idle colour
    live, but only when it is healthy; the colour that was live becomes
    both idle and previous. rollback makes previous live again and clears
    previous; with no previous it changes nothing. Return a new dict.
    """
    raise NotImplementedError("stage 26")


def burn_rate(slo, errors, total):
    """How fast the error budget is being spent, as an exact Fraction.

    slo is the target success share, for example Fraction(999, 1000). The
    budget is 1 - slo. Burn rate is the error rate divided by the budget:
    1 spends the budget exactly over the SLO period, 14.4 spends a 30-day
    budget in about two days. No requests is a burn rate of 0.
    """
    raise NotImplementedError("stage 27")


def burn_alert(slo, long_window, short_window, threshold=Fraction(144, 10)):
    """True when both windows burn faster than the threshold.

    Each window is (errors, total). The long window shows the problem is
    real; the short window shows it is still happening. Requiring both
    stops the alert the moment the errors stop.
    """
    raise NotImplementedError("stage 28")
