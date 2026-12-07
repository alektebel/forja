"""Probes and restarts: how the kubelet decides a container is alive and ready.

Three probes answer three different questions. Startup: has it finished
booting? Liveness: is it stuck, so that only a restart will help? Readiness:
should it get traffic right now? Mixing them up is the classic outage: a
liveness probe that checks a database restarts every pod when the database
blinks.

DESIGN DECISION — why thresholds?
One failed probe is noise. The kubelet flips state only after
failureThreshold failures in a row, or successThreshold successes in a row.
"""


def probe_state(results, initial, success_threshold=1, failure_threshold=3):
    """Fold probe results (True/False, oldest first) into the final state.

    Start from `initial`. The state becomes False after failure_threshold
    consecutive failures and True after success_threshold consecutive
    successes. A result of the other kind resets the run.
    """
    state = initial
    successes = failures = 0
    for ok in results:
        if ok:
            successes, failures = successes + 1, 0
            if successes >= success_threshold:
                state = True
        else:
            failures, successes = failures + 1, 0
            if failures >= failure_threshold:
                state = False
    return state


def backoff(crashes, last_run_seconds):
    """Seconds the kubelet waits before restarting a crashed container.

    `crashes` counts consecutive crashes, starting at 1. The delay is 10s,
    then doubles each crash, capped at 300s (CrashLoopBackOff). A container
    that ran for 600s or more before this crash is back to 10s.
    """
    if last_run_seconds >= 600:
        return 10
    return min(10 * 2 ** (crashes - 1), 300)


def probe_plan(started, live, ready):
    """(restart, serve) from the three probe states.

    started is None when the container has no startup probe. While a startup
    probe has not passed (started is False) the other two are not run: no
    restart, no traffic. After that, a failed liveness probe restarts the
    container and a restarting container serves nothing. A failed readiness
    probe only removes traffic; it never restarts.
    """
    if started is False:
        return (False, False)
    if not live:
        return (True, False)
    return (False, bool(ready))


def pod_ready(pod):
    """True when the pod may receive traffic.

    It must be Running, every container must be ready, and it must not be
    deleting: a terminating pod is removed from load balancers first.
    """
    return (pod["phase"] == "Running" and not pod["deleting"]
            and all(item["ready"] for item in pod["containers"]))


def available(pod, now, min_ready_seconds=0):
    """True when the pod has been ready for at least min_ready_seconds.

    A rollout counts available pods, not ready ones, so a pod that crashes
    ten seconds after starting does not let the rollout move on.
    """
    if not pod_ready(pod) or pod["ready_since"] is None:
        return False
    return now - pod["ready_since"] >= min_ready_seconds
