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
    mine = []
    for item in pods:
        if item["namespace"] != rs["namespace"]:
            continue
        if not selects(rs["selector"], item["labels"]):
            continue
        if item["owner"] == rs["uid"]:
            mine.append(item)
        elif item["owner"] is None and not item["deleting"]:
            mine.append(item)
    return sorted(mine, key=lambda item: item["name"])


def active(pods):
    """The pods that count toward the replica total, in the order given.

    A pod whose phase is Succeeded or Failed will never run again, and a pod
    that is deleting is already on its way out. Neither counts.
    """
    return [item for item in pods
            if item["phase"] not in ("Succeeded", "Failed") and not item["deleting"]]


def rs_status(rs, pods, now, min_ready_seconds=0):
    """{"replicas", "ready", "available"} counted from the pods that exist.

    replicas is the number of active claimed pods. Status is always
    recounted from the pods, never incremented from the last status.
    """
    mine = active(claim(rs, pods))
    return {"replicas": len(mine),
            "ready": sum(1 for item in mine if pod_ready(item)),
            "available": sum(1 for item in mine
                             if available(item, now, min_ready_seconds))}


def deletion_order(pods):
    """Pod names, the first to delete first, when scaling down.

    Delete the pod that costs least: one with no node before one with a
    node, then Pending before Running, then not ready before ready, then the
    most recently created. Break remaining ties by name.
    """
    return [item["name"] for item in sorted(
        pods, key=lambda item: (item["node"] is not None,
                                item["phase"] == "Running",
                                pod_ready(item), -item["created"], item["name"]))]


def reconcile_rs(rs, pods):
    """The actions that move the ReplicaSet toward rs["replicas"].

    Too few active claimed pods: [("create", how_many)]. Too many:
    one ("delete", name) per extra pod, in deletion_order. Exactly right: [].
    """
    mine = active(claim(rs, pods))
    diff = rs["replicas"] - len(mine)
    if diff > 0:
        return [("create", diff)]
    if diff < 0:
        return [("delete", name) for name in deletion_order(mine)[:-diff]]
    return []
