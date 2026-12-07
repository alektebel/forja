"""Disruption budgets and drain: taking a node away on purpose.

A rollout protects availability against its own changes. A node drain is
somebody else's change, and the PodDisruptionBudget is how an application
says how much of that it can take. Drain asks before each eviction and stops
at the pod the budget protects.

DESIGN DECISION — why is the budget recounted for every eviction?
Each evicted pod is one fewer healthy pod. A drain that checked the budget
once and then evicted everything would take down the whole application.
"""

from labels import selects
from probes import pod_ready


def _count(value, expected):
    if isinstance(value, int):
        return value
    return -(-int(value[:-1]) * expected // 100)


def disruptions_allowed(pdb, pods):
    """How many of the budget's pods may be evicted right now.

    pdb is {"namespace", "selector", and "min_available" or
    "max_unavailable"}, each an int or a percentage that rounds up. The
    pods it covers are those in its namespace that its selector matches.
    Healthy means ready. With min_available the pods that must stay healthy
    are that many; with max_unavailable they are covered - max_unavailable.
    The answer is healthy minus that, and never below 0.
    """
    covered = [item for item in pods
               if item["namespace"] == pdb["namespace"]
               and selects(pdb["selector"], item["labels"])]
    healthy = sum(1 for item in covered if pod_ready(item))
    if "min_available" in pdb:
        needed = _count(pdb["min_available"], len(covered))
    else:
        needed = len(covered) - _count(pdb["max_unavailable"], len(covered))
    return max(0, healthy - needed)


def drain(node_name, pods, pdbs):
    """{"evicted", "blocked", "skipped"}: lists of pod names for one drain pass.

    Take the pods on the node in name order. A daemon pod is skipped: its
    controller would put it straight back. Any other pod is evicted when
    every budget that covers it allows at least one disruption, counted
    over the pods that are left after the evictions made so far. Otherwise
    it is blocked and stays. The `pods` list is not changed.
    """
    remaining = list(pods)
    result = {"evicted": [], "blocked": [], "skipped": []}
    for item in sorted((p for p in pods if p["node"] == node_name),
                       key=lambda p: p["name"]):
        if item["daemon"]:
            result["skipped"].append(item["name"])
            continue
        budgets = [pdb for pdb in pdbs
                   if pdb["namespace"] == item["namespace"]
                   and selects(pdb["selector"], item["labels"])]
        if all(disruptions_allowed(pdb, remaining) > 0 for pdb in budgets):
            result["evicted"].append(item["name"])
            remaining = [p for p in remaining if p is not item]
        else:
            result["blocked"].append(item["name"])
    return result
