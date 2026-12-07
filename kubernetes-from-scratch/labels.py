"""Labels and selectors: how one object finds another.

Nothing in Kubernetes points at a pod by name. A Service, a ReplicaSet and a
PodDisruptionBudget each carry a selector, and the pods whose labels match are
theirs. Get the matching rule wrong and a Service sends traffic nowhere, or a
controller deletes pods that belong to somebody else.

DESIGN DECISION — why two kinds of term?
matchLabels covers the common case (key equals value). matchExpressions adds
set operators. A selector is the AND of every term in both.
"""


def match_labels(want, labels):
    """True when every key in `want` is in `labels` with the same value.

    An empty `want` asks for nothing, so it matches every object.
    """
    raise NotImplementedError("stage 6")


def match_expression(expr, labels):
    """One matchExpressions term: {"key", "operator", "values"}.

    In: the key is present and its value is in values.
    NotIn: the value is not in values. A missing key matches.
    Exists: the key is present. DoesNotExist: the key is absent.
    Any other operator raises ValueError.
    """
    raise NotImplementedError("stage 7")


def selects(selector, labels):
    """True when a full selector matches the labels.

    selector is {"matchLabels": {...}, "matchExpressions": [...]}, either key
    optional; every term must hold. An empty selector {} matches everything.
    None is "no selector" and matches nothing.
    """
    raise NotImplementedError("stage 8")
