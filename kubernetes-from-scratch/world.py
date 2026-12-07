"""The provided cluster. Nothing in this file is an exercise.

Objects are plain dicts shaped like the fields kubectl shows, flattened so a
check fits on a screen. Time is an integer number of seconds (`now`); nothing
reads a real clock, so every run gives the same answer.

    container()  one container: requests, limits, image, ready
    pod()        one pod: labels, node, phase, owner, containers
    node()       one node: allocatable cpu and memory, labels, taints
    Cluster      the API server and the kubelets, for the last stage
"""

import copy


def container(name="app", cpu=None, memory=None, lcpu=None, lmemory=None,
              ready=True, image="app:v1"):
    """A container. cpu/memory are requests, lcpu/lmemory are limits."""
    requests, limits = {}, {}
    if cpu is not None:
        requests["cpu"] = cpu
    if memory is not None:
        requests["memory"] = memory
    if lcpu is not None:
        limits["cpu"] = lcpu
    if lmemory is not None:
        limits["memory"] = lmemory
    return {"name": name, "image": image, "requests": requests,
            "limits": limits, "ready": ready}


def pod(name, labels=None, node=None, phase="Running", containers=None,
        init=None, owner=None, created=0, deleting=False, ready_since=0,
        namespace="default", ip=None, node_selector=None, tolerations=None,
        daemon=False):
    """A pod. `owner` is the uid of the controller that owns it, or None.

    `ready_since` is the second its containers last became ready, or None.
    `deleting` is True once the pod has a deletion timestamp.
    """
    return {
        "name": name, "namespace": namespace, "labels": dict(labels or {}),
        "node": node, "phase": phase, "owner": owner, "created": created,
        "deleting": deleting, "ready_since": ready_since, "ip": ip,
        "containers": containers if containers is not None else [container()],
        "init": init or [], "node_selector": dict(node_selector or {}),
        "tolerations": list(tolerations or []), "daemon": daemon,
    }


def node(name, cpu="4", memory="8Gi", labels=None, taints=None,
         unschedulable=False):
    """A node. cpu and memory are its allocatable capacity, as quantities."""
    return {"name": name, "allocatable": {"cpu": cpu, "memory": memory},
            "labels": dict(labels or {}), "taints": list(taints or []),
            "unschedulable": unschedulable}


def template(image="app:v1", labels=None, cpu="500m", memory="256Mi"):
    """A pod template, the part of a Deployment that a rollout changes."""
    return {"labels": dict(labels or {"app": "web"}),
            "containers": [{"name": "app", "image": image,
                            "requests": {"cpu": cpu, "memory": memory},
                            "limits": {}}]}


def deployment(name="web", replicas=3, image="app:v1", max_surge="25%",
               max_unavailable="25%", min_ready_seconds=0,
               progress_deadline=600, last_progress=0):
    return {"name": name, "uid": "deploy-" + name, "namespace": "default",
            "replicas": replicas, "selector": {"matchLabels": {"app": name}},
            "template": template(image, {"app": name}),
            "max_surge": max_surge, "max_unavailable": max_unavailable,
            "min_ready_seconds": min_ready_seconds,
            "progress_deadline": progress_deadline,
            "last_progress": last_progress}


def replicaset(name, replicas, available=None, created=0, revision=1,
               tmpl=None, owner=None):
    """A ReplicaSet as the Deployment controller sees it.

    `replicas` is the spec (how many it should run); `available` is the
    status (how many of its pods are available right now).
    """
    return {"name": name, "uid": "rs-" + name, "namespace": "default",
            "replicas": replicas,
            "available": replicas if available is None else available,
            "created": created, "revision": revision, "owner": owner,
            "template": tmpl if tmpl is not None else template(),
            "selector": {"matchLabels": dict((tmpl or template())["labels"])}}


class Cluster:
    """The API server plus the kubelets, with a clock you advance by hand.

    Your controller reads `nodes`, `pods`, `rss` and `deployments` and changes
    the cluster only through the methods below. `tick()` is the kubelet: a pod
    bound to a node becomes Running and ready `startup` seconds later, unless
    its image is in `bad_images`, in which case it runs but never gets ready.
    """

    def __init__(self, nodes, startup=2, bad_images=()):
        self.nodes = {n["name"]: n for n in nodes}
        self.pods = {}
        self.rss = {}
        self.deployments = {}
        self.now = 0
        self.startup = startup
        self.bad_images = set(bad_images)
        self.writes = 0
        self._seq = 0
        self._bound_at = {}

    def apply(self, deploy):
        """Create or replace a Deployment, as `kubectl apply` does."""
        self.deployments[deploy["name"]] = deploy
        self.writes += 1

    def create_rs(self, deploy, template_hash):
        """Create an empty ReplicaSet for the Deployment's current template."""
        name = "%s-%s" % (deploy["name"], template_hash)
        assert name not in self.rss, "ReplicaSet %s already exists" % name
        tmpl = copy.deepcopy(deploy["template"])
        tmpl["labels"]["pod-template-hash"] = template_hash
        owned = [r for r in self.rss.values() if r["owner"] == deploy["uid"]]
        rs = {"name": name, "uid": "rs-" + name, "namespace": deploy["namespace"],
              "replicas": 0, "available": 0, "created": self.now,
              "revision": max([r["revision"] for r in owned], default=0) + 1,
              "owner": deploy["uid"], "template": tmpl,
              "selector": {"matchLabels": dict(tmpl["labels"])}}
        self.rss[name] = rs
        self.writes += 1
        return rs

    def set_replicas(self, rs_name, replicas):
        assert replicas >= 0
        self.rss[rs_name]["replicas"] = replicas
        self.writes += 1

    def create_pod(self, rs):
        """Create one Pending, unscheduled pod from the ReplicaSet's template."""
        self._seq += 1
        name = "%s-%03d" % (rs["name"], self._seq)
        containers = [dict(copy.deepcopy(c), ready=False)
                      for c in rs["template"]["containers"]]
        self.pods[name] = pod(name, labels=rs["template"]["labels"], node=None,
                              phase="Pending", containers=containers,
                              owner=rs["uid"], created=self.now,
                              ready_since=None, namespace=rs["namespace"],
                              ip="10.0.0.%d" % self._seq)
        self.writes += 1
        return self.pods[name]

    def delete_pod(self, name):
        del self.pods[name]
        self._bound_at.pop(name, None)
        self.writes += 1

    def bind(self, pod_name, node_name):
        """Bind a pod to a node. The scheduler's only write."""
        target = self.pods[pod_name]
        assert target["node"] is None, "%s is already bound" % pod_name
        assert node_name in self.nodes, "no node %s" % node_name
        target["node"] = node_name
        self._bound_at[pod_name] = self.now
        self.writes += 1

    def kill_node(self, name):
        """The node vanishes and its pods with it. Nobody tells your controller."""
        del self.nodes[name]
        for pod_name in [n for n, p in self.pods.items() if p["node"] == name]:
            del self.pods[pod_name]
            self._bound_at.pop(pod_name, None)

    def tick(self):
        self.now += 1
        for name, target in self.pods.items():
            bound = self._bound_at.get(name)
            if bound is None or target["phase"] != "Pending":
                continue
            if self.now - bound >= self.startup:
                target["phase"] = "Running"
                healthy = all(c["image"] not in self.bad_images
                              for c in target["containers"])
                for c in target["containers"]:
                    c["ready"] = healthy
                target["ready_since"] = self.now if healthy else None
