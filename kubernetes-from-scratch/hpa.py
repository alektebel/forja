"""The Horizontal Pod Autoscaler: one formula and the guards around it.

    desired = ceil(current * utilization / target)

Everything else in this file exists because the formula alone flaps. A
tolerance band ignores small errors, pods that are still starting are kept
out of the average, and scale-down waits to see whether the quiet lasts.

DESIGN DECISION — why is utilization measured against requests?
70% means 70% of what the pods requested, not of the node or of the limit.
A pod with no cpu request has no utilization, and the autoscaler refuses
to guess.
"""

from fractions import Fraction


def _ceil(value):
    value = Fraction(value)
    return -((-value.numerator) // value.denominator)


def utilization(pods):
    """Whole-percent cpu utilization of a group of pods.

    Each pod is {"usage": millicores, "request": millicores}. The answer is
    total usage * 100 // total request, not the mean of each pod's own
    percentage. Raise ValueError if the list is empty or any request is 0.
    """
    raise NotImplementedError("stage 37")


def desired_replicas(current, util, target):
    """ceil(current * util / target), in exact integer arithmetic."""
    raise NotImplementedError("stage 38")


def recommend(current, util, target, tolerance=Fraction(1, 10)):
    """desired_replicas, unless the ratio util/target is close enough to 1.

    When abs(util/target - 1) <= tolerance, return current unchanged.
    """
    raise NotImplementedError("stage 39")


def recommend_with_unready(current, ready, unready, target,
                           tolerance=Fraction(1, 10)):
    """Recommendation when some pods are not ready yet.

    ready and unready are lists of {"usage", "request"}; target is a whole
    percent. ratio = (ready usage / ready request) / (target / 100), exact.

    No unready pods, or ratio < 1 (a scale-down): if ratio is within
    tolerance of 1 return current, else ceil(ratio * len(ready)).
    Otherwise it is a scale-up with pods still starting: count the unready
    pods as using 0, and recompute the ratio over all pods. If the new ratio
    is within tolerance of 1 or below 1, return current. Else
    ceil(new ratio * number of all pods).
    """
    raise NotImplementedError("stage 40")


def stabilize(history, now, window=300):
    """The highest recommendation made in the last `window` seconds.

    history is a list of (second, recommendation). Use the entries with
    now - window <= second <= now. Taking the highest means a scale-up
    happens at once and a scale-down waits until the whole window agrees.
    """
    raise NotImplementedError("stage 41")


def autoscale(hpa, current, ready, unready, history, now):
    """The replica count the autoscaler sets this pass.

    hpa is {"target", "min", "max", "window"}. Compute
    recommend_with_unready, append (now, recommendation) to history,
    stabilize over hpa["window"], then clamp to hpa["min"]..hpa["max"].
    """
    raise NotImplementedError("stage 42")
