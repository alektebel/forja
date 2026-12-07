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
    raise NotImplementedError("stage 15")


def backoff(crashes, last_run_seconds):
    """Seconds the kubelet waits before restarting a crashed container.

    `crashes` counts consecutive crashes, starting at 1. The delay is 10s,
    then doubles each crash, capped at 300s (CrashLoopBackOff). A container
    that ran for 600s or more before this crash is back to 10s.
    """
    raise NotImplementedError("stage 16")


def probe_plan(started, live, ready):
    """(restart, serve) from the three probe states.

    started is None when the container has no startup probe. While a startup
    probe has not passed (started is False) the other two are not run: no
    restart, no traffic. After that, a failed liveness probe restarts the
    container and a restarting container serves nothing. A failed readiness
    probe only removes traffic; it never restarts.
    """
    raise NotImplementedError("stage 17")


def pod_ready(pod):
    """True when the pod may receive traffic.

    It must be Running, every container must be ready, and it must not be
    deleting: a terminating pod is removed from load balancers first.
    """
    raise NotImplementedError("stage 18")


def available(pod, now, min_ready_seconds=0):
    """True when the pod has been ready for at least min_ready_seconds.

    A rollout counts available pods, not ready ones, so a pod that crashes
    ten seconds after starting does not let the rollout move on.
    """
    raise NotImplementedError("stage 19")
