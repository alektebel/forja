"""The scheduler: pick a node for a pod that has none.

Scheduling is two passes. Filter throws out every node the pod cannot run on.
Score ranks what is left. The scheduler then writes one field, the pod's node,
and is done; the kubelet on that node does the rest.

DESIGN DECISION — why requests and not usage?
The scheduler never looks at how much CPU a pod is using. It adds up what
pods asked for. A node full of idle pods with big requests is full, and a node
of busy pods with no requests looks empty. That is why requests matter more
than any other number you set.
"""

from labels import match_labels
from quantity import parse_cpu, parse_memory, pod_requests


def node_free(node, pods):
    """(millicores, bytes) of the node's allocatable not yet requested.

    Count the pods bound to this node, except those whose phase is Succeeded
    or Failed: a finished pod holds nothing.
    """
    raise NotImplementedError("stage 9")


def fits(pod, node, pods):
    """True when the pod's requests fit in what the node has free.

    Exactly filling the node fits. Both cpu and memory must fit.
    """
    raise NotImplementedError("stage 10")


def tolerates(tolerations, taint):
    """True when any toleration matches the taint {"key", "value", "effect"}.

    A toleration is {"key", "operator", "value", "effect"}. operator defaults
    to "Equal": key and value must both match. "Exists" matches any value,
    and with no key it matches every taint. A toleration with no effect
    matches every effect; otherwise the effect must be the taint's.
    """
    raise NotImplementedError("stage 11")


def feasible(pod, nodes, pods):
    """Names of the nodes that pass every filter, in the order given.

    A node is out when it is unschedulable (cordoned), when its labels do not
    satisfy the pod's node_selector, when it has a NoSchedule or NoExecute
    taint the pod does not tolerate, or when the pod does not fit.
    PreferNoSchedule taints never filter.
    """
    raise NotImplementedError("stage 12")


def score(pod, node, pods):
    """LeastAllocated score, 0 to 100: higher means emptier after placement.

    For cpu and for memory: (free after placing the pod) * 100 // allocatable.
    The score is the two added and floor-divided by 2.
    """
    raise NotImplementedError("stage 13")


def schedule(pod, nodes, pods):
    """The name of the node to bind the pod to, or None if no node is feasible.

    Highest score wins. Ties go to the name that sorts first, so the answer
    never depends on the order the nodes were listed in.
    """
    raise NotImplementedError("stage 14")
