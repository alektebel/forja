"""Services: a stable name in front of pods that come and go.

A Service has no list of pods. It has a selector, and a controller keeps an
endpoints list up to date from the pods that match. A rollout is safe only
because a pod leaves that list before it stops and joins it after it is ready.

DESIGN DECISION — why does readiness gate endpoints?
Sending a request to a pod that is still loading its model is an error the
user sees. The endpoints list is where readiness becomes routing.
"""

from labels import selects
from probes import pod_ready


def endpoints(service, pods):
    """Sorted IPs of the pods this Service sends traffic to.

    A pod is an endpoint when it is in the Service's namespace, its labels
    match the selector, it is ready, and it has an IP. A Service whose
    selector is None or empty has no endpoints of its own.
    """
    if not service["selector"]:
        return []
    return sorted(
        item["ip"] for item in pods
        if item["namespace"] == service["namespace"]
        and selects({"matchLabels": service["selector"]}, item["labels"])
        and pod_ready(item) and item["ip"])
