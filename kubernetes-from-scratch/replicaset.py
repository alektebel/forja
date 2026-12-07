"""The ReplicaSet controller: keep N copies of a pod alive.

This is the smallest complete control loop in Kubernetes. Look at what
exists, compare it with what was asked for, and act on the difference. It
never remembers what it did last time, so a crash, a lost event or a pod
deleted by hand all heal the same way: on the next pass.

DESIGN DECISION — why owner references and not just labels?
Two ReplicaSets can have selectors that match the same pod. Labels say which
pods a controller may take; the owner reference says which ones it has
taken. A pod owned by someone else is never touched.
"""

from labels import selects
from probes import available, pod_ready


def claim(rs, pods):
    """The pods this ReplicaSet is responsible for, sorted by name.

    Owned by this ReplicaSet (owner == rs["uid"]) and still matching its
    selector: kept. Owned but no longer matching: released, not returned.
    No owner, matching, same namespace and not deleting: adopted. Owned by
    anybody else: never, whatever its labels say.
    """
    raise NotImplementedError("stage 21")


def active(pods):
    """The pods that count toward the replica total, in the order given.

    A pod whose phase is Succeeded or Failed will never run again, and a pod
    that is deleting is already on its way out. Neither counts.
    """
    raise NotImplementedError("stage 22")


def rs_status(rs, pods, now, min_ready_seconds=0):
    """{"replicas", "ready", "available"} counted from the pods that exist.

    replicas is the number of active claimed pods. Status is always
    recounted from the pods, never incremented from the last status.
    """
    raise NotImplementedError("stage 23")


def deletion_order(pods):
    """Pod names, the first to delete first, when scaling down.

    Delete the pod that costs least: one with no node before one with a
    node, then Pending before Running, then not ready before ready, then the
    most recently created. Break remaining ties by name.
    """
    raise NotImplementedError("stage 24")


def reconcile_rs(rs, pods):
    """The actions that move the ReplicaSet toward rs["replicas"].

    Too few active claimed pods: [("create", how_many)]. Too many:
    one ("delete", name) per extra pod, in deletion_order. Exactly right: [].
    """
    raise NotImplementedError("stage 25")
