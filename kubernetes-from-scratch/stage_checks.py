"""One focused acceptance check per Kubernetes From Scratch stage.

Setup may use behaviour from earlier stages. Each assertion introduces only the
behaviour named by its stage.
"""

import copy
from fractions import Fraction

import world as w

MI = 2 ** 20
GI = 2 ** 30


def _raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


# --- quantity.py --------------------------------------------------------------

def s01():
    from quantity import parse_cpu
    assert parse_cpu("500m") == 500, "The m suffix is millicores."
    assert parse_cpu("2") == 2000, "A bare number is whole cores: 1 core is 1000m."
    assert parse_cpu("0.5") == 500 and parse_cpu("1.5") == 1500
    assert parse_cpu("0.1") == 100, "Stay exact: 0.1 cores is 100m, not 100.00000000000001."
    assert isinstance(parse_cpu("0.1"), int), "Return an int."
    assert parse_cpu("0.0005") == 1, "Anything finer than 1m rounds up to 1m."
    assert parse_cpu("0") == 0
    for bad in ("", "abc", "-1", "m", "1.2.3", "1 "):
        assert _raises(parse_cpu, bad), "%r is not a cpu quantity: raise ValueError." % bad


def s02():
    from quantity import parse_memory
    assert parse_memory("128Mi") == 128 * MI, "Mi is 2**20 bytes."
    assert parse_memory("1Gi") == GI and parse_memory("4Ki") == 4096
    assert parse_memory("1Ti") == 2 ** 40
    assert parse_memory("128M") == 128 * 10 ** 6, "M is 10**6 bytes, about 5% less than Mi."
    assert parse_memory("1k") == 1000 and parse_memory("2G") == 2 * 10 ** 9
    assert parse_memory("1T") == 10 ** 12
    assert parse_memory("1024") == 1024, "No suffix is bytes."
    assert parse_memory("1.5Gi") == 1610612736
    assert parse_memory("128m") == 1, (
        "Lowercase m is milli: 128m is 0.128 bytes, rounded up to 1. "
        "This typo gives a container one byte of memory.")
    assert parse_memory("3000m") == 3 and parse_memory("1001m") == 2, (
        "m divides by 1000 and rounds up: 3000m is 3 bytes, 1001m is 2.")
    for bad in ("", "Mi", "-1Gi", "1Xi", "one"):
        assert _raises(parse_memory, bad), "%r is not a memory quantity: raise ValueError." % bad


def s03():
    from quantity import container_requests
    assert container_requests(w.container(cpu="250m", memory="64Mi")) == (250, 64 * MI)
    assert container_requests(w.container()) == (0, 0), "No request and no limit is 0."
    assert container_requests(w.container(lcpu="1", lmemory="1Gi")) == (1000, GI), (
        "A limit with no request means the request equals the limit.")
    assert container_requests(w.container(cpu="100m", lcpu="2", lmemory="512Mi")) == (
        100, 512 * MI), "An explicit request wins; only the missing one falls back to its limit."


def s04():
    from quantity import pod_requests
    two = w.pod("p", containers=[w.container("a", cpu="250m", memory="64Mi"),
                                 w.container("b", cpu="500m", memory="128Mi")])
    assert pod_requests(two) == (750, 192 * MI), "Containers run together: add their requests."
    with_init = w.pod("p", containers=[w.container("a", cpu="250m", memory="64Mi"),
                                       w.container("b", cpu="500m", memory="128Mi")],
                      init=[w.container("migrate", cpu="2", memory="32Mi"),
                            w.container("warm", cpu="100m", memory="1Gi")])
    assert pod_requests(with_init) == (2000, GI), (
        "Init containers run one at a time: take the largest of them against the "
        "containers' sum, cpu and memory each on its own. Got %r" % (pod_requests(with_init),))
    small_init = w.pod("p", containers=[w.container(cpu="1", memory="1Gi")],
                       init=[w.container("i", cpu="100m", memory="16Mi")])
    assert pod_requests(small_init) == (1000, GI), "A small init container changes nothing."
    assert pod_requests(w.pod("p")) == (0, 0)


def s05():
    from quantity import qos_class
    assert qos_class(w.pod("p")) == "BestEffort", "No requests and no limits anywhere."
    assert qos_class(w.pod("p", containers=[
        w.container(cpu="1", memory="1Gi", lcpu="1", lmemory="1Gi")])) == "Guaranteed"
    assert qos_class(w.pod("p", containers=[w.container(lcpu="1", lmemory="1Gi")])) == (
        "Guaranteed"), "Limits with no requests are Guaranteed: the requests default to them."
    assert qos_class(w.pod("p", containers=[
        w.container(cpu="500m", memory="1Gi", lcpu="1", lmemory="1Gi")])) == "Burstable", (
        "A request below its limit is Burstable.")
    assert qos_class(w.pod("p", containers=[w.container(cpu="100m")])) == "Burstable"
    assert qos_class(w.pod("p", containers=[
        w.container(cpu="1", memory="1Gi", lcpu="1")])) == "Burstable", (
        "Guaranteed needs a memory limit as well as a cpu limit.")
    assert qos_class(w.pod("p", containers=[
        w.container("a", lcpu="1", lmemory="1Gi"), w.container("b")])) == "Burstable", (
        "One container without limits makes the whole pod Burstable.")
    assert qos_class(w.pod("p", containers=[
        w.container(cpu="1000m", memory="1024Mi", lcpu="1", lmemory="1Gi")])) == "Guaranteed", (
        "Compare parsed values: 1000m is 1 and 1024Mi is 1Gi.")


# --- labels.py ----------------------------------------------------------------

def s06():
    from labels import match_labels
    labels = {"app": "web", "tier": "front", "env": "prod"}
    assert match_labels({"app": "web"}, labels)
    assert match_labels({"app": "web", "env": "prod"}, labels)
    assert not match_labels({"app": "web", "env": "dev"}, labels), "Every pair must match."
    assert not match_labels({"zone": "a"}, labels), "A missing key does not match."
    assert match_labels({}, labels) and match_labels({}, {}), (
        "An empty requirement matches everything.")
    assert not match_labels({"app": "web"}, {})
    assert not match_labels({"a": None}, {}), "A missing key is not the value None."


def s07():
    from labels import match_expression
    labels = {"env": "prod", "tier": "front"}
    assert match_expression({"key": "env", "operator": "In", "values": ["prod", "stage"]}, labels)
    assert not match_expression({"key": "env", "operator": "In", "values": ["dev"]}, labels)
    assert not match_expression({"key": "zone", "operator": "In", "values": ["a"]}, labels), (
        "In needs the key to be present.")
    assert match_expression({"key": "env", "operator": "NotIn", "values": ["dev"]}, labels)
    assert not match_expression({"key": "env", "operator": "NotIn", "values": ["prod"]}, labels)
    assert match_expression({"key": "zone", "operator": "NotIn", "values": ["a"]}, labels), (
        "NotIn matches an object that does not have the key at all.")
    assert match_expression({"key": "tier", "operator": "Exists"}, labels)
    assert not match_expression({"key": "zone", "operator": "Exists"}, labels)
    assert match_expression({"key": "zone", "operator": "DoesNotExist"}, labels)
    assert not match_expression({"key": "tier", "operator": "DoesNotExist"}, labels)
    assert _raises(match_expression, {"key": "env", "operator": "Equals", "values": ["prod"]},
                   labels), "An unknown operator is an error, not a silent False."


def s08():
    from labels import selects
    labels = {"app": "web", "env": "prod"}
    both = {"matchLabels": {"app": "web"},
            "matchExpressions": [{"key": "env", "operator": "In", "values": ["prod"]}]}
    assert selects(both, labels)
    assert not selects(dict(both, matchLabels={"app": "api"}), labels), "Terms are ANDed."
    assert not selects({"matchLabels": {"app": "web"}, "matchExpressions": [
        {"key": "env", "operator": "NotIn", "values": ["prod"]}]}, labels), "Terms are ANDed."
    assert selects({"matchLabels": {"app": "web"}}, labels)
    assert selects({"matchExpressions": [{"key": "app", "operator": "Exists"}]}, labels)
    assert selects({}, labels) and selects({}, {}), "An empty selector matches every object."
    assert not selects(None, labels), "No selector at all (None) matches nothing."


# --- scheduler.py -------------------------------------------------------------

def _busy():
    return [
        w.pod("a", node="n1", containers=[w.container(cpu="1", memory="2Gi")]),
        w.pod("b", node="n1", containers=[w.container(cpu="500m", memory="1Gi")]),
        w.pod("c", node="n2", containers=[w.container(cpu="3", memory="1Gi")]),
        w.pod("done", node="n1", phase="Succeeded",
              containers=[w.container(cpu="2", memory="4Gi")]),
        w.pod("crashed", node="n1", phase="Failed",
              containers=[w.container(cpu="1", memory="1Gi")]),
        w.pod("waiting", node=None, phase="Pending",
              containers=[w.container(cpu="1", memory="1Gi")]),
    ]


def s09():
    from scheduler import node_free
    n1 = w.node("n1", cpu="4", memory="8Gi")
    assert node_free(n1, []) == (4000, 8 * GI), "An empty node has all of its allocatable."
    assert node_free(n1, _busy()) == (2500, 5 * GI), (
        "Subtract the requests of pods bound to this node only, and skip Succeeded and "
        "Failed pods. Got %r" % (node_free(n1, _busy()),))
    assert node_free(w.node("n2"), _busy()) == (1000, 7 * GI)
    starting = [w.pod("s", node="n1", phase="Pending", containers=[w.container(cpu="1")])]
    assert node_free(n1, starting) == (3000, 8 * GI), (
        "A Pending pod already bound to the node holds its request.")


def s10():
    from scheduler import fits
    n1 = w.node("n1", cpu="4", memory="8Gi")
    pods = _busy()
    assert fits(w.pod("x", node=None, containers=[w.container(cpu="2500m", memory="5Gi")]),
                n1, pods), "Filling the node exactly still fits."
    assert not fits(w.pod("x", node=None, containers=[w.container(cpu="2501m", memory="1Gi")]),
                    n1, pods)
    assert not fits(w.pod("x", node=None, containers=[w.container(cpu="100m", memory="6Gi")]),
                    n1, pods), "Memory must fit as well as cpu."
    assert fits(w.pod("x", node=None), n1, pods), "A pod that requests nothing fits anywhere."
    big_limit = w.pod("x", node=None, containers=[w.container(cpu="1", memory="1Gi", lcpu="64")])
    assert fits(big_limit, n1, pods), "The scheduler looks at requests. Limits may overcommit."


def s11():
    from scheduler import tolerates
    gpu = {"key": "gpu", "value": "a100", "effect": "NoSchedule"}
    assert not tolerates([], gpu)
    assert tolerates([{"key": "gpu", "operator": "Equal", "value": "a100",
                       "effect": "NoSchedule"}], gpu)
    assert tolerates([{"key": "gpu", "value": "a100", "effect": "NoSchedule"}], gpu), (
        "operator defaults to Equal.")
    assert not tolerates([{"key": "gpu", "value": "t4", "effect": "NoSchedule"}], gpu), (
        "Equal compares the value too.")
    assert tolerates([{"key": "gpu", "operator": "Exists", "effect": "NoSchedule"}], gpu), (
        "Exists ignores the value.")
    assert not tolerates([{"key": "disk", "operator": "Exists"}], gpu)
    assert tolerates([{"operator": "Exists"}], gpu), (
        "Exists with no key tolerates every taint.")
    assert tolerates([{"key": "gpu", "value": "a100"}], gpu), (
        "A toleration with no effect matches every effect.")
    assert not tolerates([{"key": "gpu", "value": "a100", "effect": "NoExecute"}], gpu), (
        "A toleration for another effect does not match.")
    assert tolerates([{"key": "disk", "operator": "Exists"},
                      {"key": "gpu", "operator": "Exists"}], gpu), "Any one toleration is enough."


def s12():
    from scheduler import feasible
    nodes = [
        w.node("n1", cpu="4", memory="8Gi", labels={"disk": "ssd"}),
        w.node("n2", cpu="4", memory="8Gi", labels={"disk": "hdd"}),
        w.node("n3", cpu="4", memory="8Gi", labels={"disk": "ssd"}, unschedulable=True),
        w.node("n4", cpu="4", memory="8Gi", labels={"disk": "ssd"},
               taints=[{"key": "gpu", "value": "a100", "effect": "NoSchedule"}]),
        w.node("n5", cpu="4", memory="8Gi", labels={"disk": "ssd"},
               taints=[{"key": "old", "value": "yes", "effect": "PreferNoSchedule"}]),
        w.node("n6", cpu="1", memory="8Gi", labels={"disk": "ssd"}),
        w.node("n7", cpu="4", memory="8Gi", labels={"disk": "ssd"},
               taints=[{"key": "down", "value": "", "effect": "NoExecute"}]),
    ]
    plain = w.pod("x", node=None, containers=[w.container(cpu="2", memory="1Gi")])
    assert feasible(plain, nodes, []) == ["n1", "n2", "n5"], (
        "Out: n3 is cordoned, n4 and n7 have taints the pod does not tolerate, n6 is too "
        "small. PreferNoSchedule (n5) does not filter. Got %r" % (feasible(plain, nodes, []),))
    ssd = w.pod("x", node=None, node_selector={"disk": "ssd"},
                containers=[w.container(cpu="2", memory="1Gi")])
    assert feasible(ssd, nodes, []) == ["n1", "n5"], "node_selector must match the node's labels."
    gpu = w.pod("x", node=None, containers=[w.container(cpu="2", memory="1Gi")],
                tolerations=[{"key": "gpu", "operator": "Exists"}])
    assert feasible(gpu, nodes, []) == ["n1", "n2", "n4", "n5"], (
        "A toleration lets the pod onto a tainted node. It does not force it there.")
    taken = [w.pod("big", node="n1", containers=[w.container(cpu="3")])]
    assert feasible(plain, nodes, taken) == ["n2", "n5"], "A full node is filtered out."
    assert feasible(plain, [], []) == []


def s13():
    from scheduler import score
    n1 = w.node("n1", cpu="4", memory="8Gi")
    new = w.pod("x", node=None, containers=[w.container(cpu="1", memory="2Gi")])
    assert score(new, n1, []) == 75, (
        "After placing 1 of 4 cores and 2 of 8Gi, 75% of each is free. Got %r"
        % (score(new, n1, []),))
    pods = [w.pod("a", node="n1", containers=[w.container(cpu="2", memory="1Gi")])]
    assert score(new, n1, pods) == 43, (
        "cpu: 1000 of 4000 free is 25. memory: 5Gi of 8Gi free is 62 (floor). "
        "(25 + 62) // 2 is 43. Got %r" % (score(new, n1, pods),))
    assert score(w.pod("x", node=None), n1, []) == 100
    mem_only = w.pod("x", node=None, containers=[w.container(memory="2Gi")])
    assert score(mem_only, n1, []) == 87, (
        "cpu 100, memory 75: (100 + 75) // 2 is 87. Got %r" % (score(mem_only, n1, []),))
    full = w.pod("x", node=None, containers=[w.container(cpu="4", memory="8Gi")])
    assert score(full, n1, []) == 0
    assert isinstance(score(new, n1, pods), int)


def s14():
    from scheduler import schedule
    nodes = [w.node("n3"), w.node("n1"), w.node("n2")]
    new = w.pod("x", node=None, containers=[w.container(cpu="1", memory="1Gi")])
    pods = [w.pod("a", node="n1", containers=[w.container(cpu="2", memory="2Gi")]),
            w.pod("b", node="n3", containers=[w.container(cpu="1", memory="1Gi")])]
    assert schedule(new, nodes, pods) == "n2", "The emptiest node scores highest."
    assert schedule(new, nodes, []) == "n1", (
        "On a tie take the name that sorts first, whatever order the nodes came in.")
    assert schedule(new, list(reversed(nodes)), []) == "n1"
    huge = w.pod("x", node=None, containers=[w.container(cpu="16")])
    assert schedule(huge, nodes, pods) is None, "No feasible node: the pod stays Pending."
    crowded = pods + [w.pod("c", node="n2", containers=[w.container(cpu="3500m")])]
    assert schedule(new, nodes, crowded) == "n3", (
        "n2 would score best if it were empty, but the pod does not fit there: "
        "score only the feasible nodes.")
    tainted = [w.node("n1", taints=[{"key": "k", "value": "v", "effect": "NoSchedule"}]),
               w.node("n2")]
    assert schedule(new, tainted, [w.pod("a", node="n2", containers=[w.container(cpu="3")])]) == "n2"


# --- probes.py ----------------------------------------------------------------

def s15():
    from probes import probe_state
    T, F = True, False
    assert probe_state([], True) is True and probe_state([], False) is False
    assert probe_state([F, F], True) is True, "Two failures are below failureThreshold 3."
    assert probe_state([F, F, F], True) is False
    assert probe_state([F, F, T, F, F], True) is True, (
        "Failures must be consecutive: a success resets the count.")
    assert probe_state([F, F, F, T], True) is True, "successThreshold 1: one success recovers."
    assert probe_state([T], False, success_threshold=2) is False
    assert probe_state([T, F, T], False, success_threshold=2) is False, (
        "Successes must be consecutive too.")
    assert probe_state([T, T], False, success_threshold=2) is True
    assert probe_state([F], True, failure_threshold=1) is False
    assert probe_state([F, F, F, T, F, F], True) is True, (
        "After recovering, the failure count starts again from 0.")
    assert probe_state([T, F, F, F], True) is False, (
        "Three failures right after a success are still three in a row.")


def s16():
    from probes import backoff
    assert [backoff(n, 5) for n in (1, 2, 3, 4, 5)] == [10, 20, 40, 80, 160], (
        "10s, doubling with each consecutive crash.")
    assert backoff(6, 5) == 300, "Capped at 300s: 320 is over the cap."
    assert backoff(30, 5) == 300
    assert backoff(7, 600) == 10, "A container that ran 600s before crashing starts over."
    assert backoff(7, 599) == 300


def s17():
    from probes import probe_plan
    assert probe_plan(None, True, True) == (False, True)
    assert probe_plan(None, True, False) == (False, False), (
        "Readiness failing removes traffic. It never restarts the container.")
    assert probe_plan(None, False, True) == (True, False), (
        "Liveness failing restarts, and a restarting container serves nothing.")
    assert probe_plan(False, False, False) == (False, False), (
        "While the startup probe has not passed, liveness is not run: no restart.")
    assert probe_plan(False, True, True) == (False, False), "And no traffic either."
    assert probe_plan(True, False, True) == (True, False), "Once started, liveness applies."
    assert probe_plan(True, True, True) == (False, True)


def s18():
    from probes import pod_ready
    assert pod_ready(w.pod("p"))
    assert not pod_ready(w.pod("p", phase="Pending"))
    assert not pod_ready(w.pod("p", containers=[w.container("a"), w.container("b", ready=False)])), (
        "Every container must be ready.")
    assert not pod_ready(w.pod("p", deleting=True)), (
        "A terminating pod is not ready, even while its containers still answer.")
    assert not pod_ready(w.pod("p", phase="Succeeded"))


def s19():
    from probes import available
    assert available(w.pod("p", ready_since=10), 10), "minReadySeconds 0: ready is available."
    assert not available(w.pod("p", ready_since=10), 19, 10)
    assert available(w.pod("p", ready_since=10), 20, 10), "Exactly minReadySeconds is enough."
    assert not available(w.pod("p", ready_since=10, containers=[w.container(ready=False)]),
                         100, 10), "A pod that is not ready is not available."
    assert not available(w.pod("p", ready_since=None), 100, 0)
    assert not available(w.pod("p", ready_since=0, deleting=True), 100, 10)


# --- service.py ---------------------------------------------------------------

def s20():
    from service import endpoints
    svc = {"name": "web", "namespace": "default", "selector": {"app": "web"}}
    pods = [
        w.pod("w2", labels={"app": "web"}, ip="10.0.0.2"),
        w.pod("w1", labels={"app": "web", "v": "2"}, ip="10.0.0.1"),
        w.pod("starting", labels={"app": "web"}, ip="10.0.0.3",
              containers=[w.container(ready=False)]),
        w.pod("leaving", labels={"app": "web"}, ip="10.0.0.4", deleting=True),
        w.pod("api", labels={"app": "api"}, ip="10.0.0.5"),
        w.pod("other-ns", labels={"app": "web"}, ip="10.0.0.6", namespace="staging"),
        w.pod("no-ip", labels={"app": "web"}, ip=None),
    ]
    assert endpoints(svc, pods) == ["10.0.0.1", "10.0.0.2"], (
        "Sorted IPs of ready, matching pods in the Service's namespace. A pod that is not "
        "ready, is terminating, has no IP, or lives in another namespace is left out. "
        "Got %r" % (endpoints(svc, pods),))
    assert endpoints(dict(svc, selector={}), pods) == [], (
        "A Service with an empty selector selects no pods; it does not select all of them.")
    assert endpoints(dict(svc, selector=None), pods) == []
    assert endpoints(dict(svc, selector={"app": "web", "v": "2"}), pods) == ["10.0.0.1"]


# --- replicaset.py ------------------------------------------------------------

def _rs(replicas=3):
    rs = w.replicaset("web-1", replicas, tmpl=w.template(labels={"app": "web"}))
    return rs


def s21():
    from replicaset import claim
    rs = _rs()
    pods = [
        w.pod("mine-b", labels={"app": "web"}, owner=rs["uid"]),
        w.pod("mine-a", labels={"app": "web"}, owner=rs["uid"]),
        w.pod("orphan", labels={"app": "web"}, owner=None),
        w.pod("theirs", labels={"app": "web"}, owner="rs-other"),
        w.pod("relabeled", labels={"app": "web-debug"}, owner=rs["uid"]),
        w.pod("unrelated", labels={"app": "api"}, owner=None),
        w.pod("dying-orphan", labels={"app": "web"}, owner=None, deleting=True),
        w.pod("far", labels={"app": "web"}, owner=None, namespace="staging"),
        w.pod("mine-dying", labels={"app": "web"}, owner=rs["uid"], deleting=True),
    ]
    got = [p["name"] for p in claim(rs, pods)]
    assert "theirs" not in got, "A pod owned by another controller is never claimed."
    assert "relabeled" not in got, (
        "An owned pod whose labels stopped matching is released. Relabeling a pod is how "
        "you take it out of rotation to debug it.")
    assert "orphan" in got, "A matching pod with no owner is adopted."
    assert "dying-orphan" not in got, "Do not adopt a pod that is already being deleted."
    assert "far" not in got, "Never across namespaces."
    assert got == ["mine-a", "mine-b", "mine-dying", "orphan"], (
        "Return the pods sorted by name: %r" % (got,))
    assert claim(rs, pods)[0] is pods[1], "Return the pod objects themselves, not copies."


def s22():
    from replicaset import active
    pods = [w.pod("run"), w.pod("pending", phase="Pending", node=None),
            w.pod("done", phase="Succeeded"), w.pod("failed", phase="Failed"),
            w.pod("leaving", deleting=True),
            w.pod("not-ready", containers=[w.container(ready=False)])]
    assert [p["name"] for p in active(pods)] == ["run", "pending", "not-ready"], (
        "Pending and not-ready pods count: they are on their way. Succeeded, Failed and "
        "deleting pods do not. Got %r" % ([p["name"] for p in active(pods)],))
    assert active([]) == []


def s23():
    from replicaset import rs_status
    rs = _rs()
    web, uid = {"app": "web"}, rs["uid"]
    pods = [
        w.pod("a", labels=web, owner=uid, ready_since=0),
        w.pod("b", labels=web, owner=uid, ready_since=95),
        w.pod("c", labels=web, owner=uid, containers=[w.container(ready=False)], ready_since=None),
        w.pod("d", labels=web, owner=uid, phase="Pending", node=None, ready_since=None),
        w.pod("e", labels=web, owner=uid, phase="Failed"),
        w.pod("f", labels=web, owner="rs-other", ready_since=0),
    ]
    assert rs_status(rs, pods, 100, 10) == {"replicas": 4, "ready": 2, "available": 1}, (
        "4 active pods are mine, 2 are ready, and only one has been ready for 10s. Got %r"
        % (rs_status(rs, pods, 100, 10),))
    assert rs_status(rs, pods, 95) == {"replicas": 4, "ready": 2, "available": 2}, (
        "minReadySeconds defaults to 0: a pod that became ready this second is available.")
    assert rs_status(rs, [], 100) == {"replicas": 0, "ready": 0, "available": 0}


def s24():
    from replicaset import deletion_order
    pods = [
        w.pod("old-ready", node="n1", created=1),
        w.pod("new-ready", node="n1", created=9),
        w.pod("not-ready", node="n1", created=1, containers=[w.container(ready=False)]),
        w.pod("pending-bound", phase="Pending", node="n1", created=1,
              containers=[w.container(ready=False)]),
        w.pod("unscheduled", phase="Pending", node=None, created=1,
              containers=[w.container(ready=False)]),
    ]
    assert deletion_order(pods) == [
        "unscheduled", "pending-bound", "not-ready", "new-ready", "old-ready"], (
        "No node first, then Pending, then not ready, then the newest. Got %r"
        % (deletion_order(pods),))
    same = [w.pod("b", node="n1", created=5), w.pod("a", node="n1", created=5),
            w.pod("c", node="n1", created=7)]
    assert deletion_order(same) == ["c", "a", "b"], "Newest first, then by name."
    assert deletion_order([]) == []


def s25():
    from replicaset import reconcile_rs
    rs = _rs(3)
    web, uid = {"app": "web"}, rs["uid"]
    assert reconcile_rs(rs, []) == [("create", 3)]
    one = [w.pod("a", labels=web, owner=uid)]
    assert reconcile_rs(rs, one) == [("create", 2)], "Create only the difference."
    three = [w.pod(n, labels=web, owner=uid, created=i) for i, n in enumerate("abc")]
    assert reconcile_rs(rs, three) == [], "Nothing to do is an empty list, every time."
    assert reconcile_rs(rs, three + [w.pod("x", labels=web, owner="rs-other")]) == [], (
        "Another controller's pod is not an extra copy of mine.")
    dead = three[:2] + [w.pod("c", labels=web, owner=uid, phase="Failed")]
    assert reconcile_rs(rs, dead) == [("create", 1)], "A Failed pod is replaced."
    five = three + [w.pod("d", labels=web, owner=uid, created=8),
                    w.pod("e", labels=web, owner=uid, created=9, phase="Pending", node=None,
                          containers=[w.container(ready=False)])]
    assert reconcile_rs(rs, five) == [("delete", "e"), ("delete", "d")], (
        "Delete the cheapest pods first, in deletion_order: %r" % (reconcile_rs(rs, five),))
    assert reconcile_rs(dict(rs, replicas=0), three) == [
        ("delete", "c"), ("delete", "b"), ("delete", "a")]
    adopted = three[:2] + [w.pod("stray", labels=web, owner=None)]
    assert reconcile_rs(rs, adopted) == [], "An adopted orphan counts toward the total."


# --- deployment.py ------------------------------------------------------------

def s26():
    import hashlib
    import json
    from deployment import template_hash
    tmpl = w.template("app:v1", {"app": "web"})
    want = hashlib.sha256(json.dumps(tmpl, sort_keys=True, separators=(",", ":"))
                          .encode("utf-8")).hexdigest()[:10]
    assert template_hash(tmpl) == want, (
        "sha256 over json.dumps(template, sort_keys=True, separators=(',', ':')), "
        "first 10 hex digits.")
    shuffled = {"containers": tmpl["containers"], "labels": {"app": "web"}}
    assert template_hash(shuffled) == want, "Key order must not change the hash."
    assert template_hash(w.template("app:v2", {"app": "web"})) != want, (
        "A new image is a new template, so a new hash and a new ReplicaSet.")
    assert len(template_hash(tmpl)) == 10


def _with_hash(image, name):
    tmpl = w.template(image, {"app": "web"})
    tmpl["labels"]["pod-template-hash"] = name
    return tmpl


def s27():
    from deployment import find_new_rs
    deploy = w.deployment("web", image="app:v2")
    v1 = w.replicaset("web-aaa", 3, created=1, tmpl=_with_hash("app:v1", "aaa"))
    v2 = w.replicaset("web-bbb", 0, created=5, tmpl=_with_hash("app:v2", "bbb"))
    before = copy.deepcopy(v2)
    assert find_new_rs(deploy, [v1, v2]) is v2, (
        "Compare templates without the pod-template-hash label the ReplicaSet adds.")
    assert v2 == before, "Do not modify the ReplicaSet's template while comparing."
    assert find_new_rs(deploy, [v1]) is None, "No ReplicaSet runs this template yet."
    assert find_new_rs(deploy, []) is None
    twin = w.replicaset("web-ccc", 0, created=2, tmpl=_with_hash("app:v2", "ccc"))
    assert find_new_rs(deploy, [v2, twin, v1]) is twin, "Several match: take the oldest."


def s28():
    from deployment import surge_and_unavailable
    assert surge_and_unavailable(w.deployment(replicas=4)) == (1, 1)
    assert surge_and_unavailable(w.deployment(replicas=10)) == (3, 2), (
        "25% of 10 is 2.5: surge rounds up to 3, unavailable rounds down to 2.")
    assert surge_and_unavailable(w.deployment(replicas=3)) == (1, 0), (
        "25% of 3 is 0.75: surge rounds up to 1, unavailable rounds down to 0.")
    assert surge_and_unavailable(w.deployment(replicas=5, max_surge=2, max_unavailable=0)) == (2, 0), (
        "Integers are pod counts and pass through.")
    assert surge_and_unavailable(w.deployment(replicas=2, max_surge=0, max_unavailable="25%")) == (
        0, 1), "Both 0 would freeze the rollout: unavailable becomes 1."
    assert surge_and_unavailable(w.deployment(replicas=10, max_surge="100%",
                                              max_unavailable="0%")) == (10, 0)


def s29():
    from deployment import new_rs_replicas
    deploy = w.deployment(replicas=10)          # surge 3, unavailable 2
    old = [w.replicaset("old", 10)]
    assert new_rs_replicas(deploy, w.replicaset("new", 0, 0), old) == 3, (
        "10 pods exist and 13 are allowed: create 3.")
    assert new_rs_replicas(deploy, w.replicaset("new", 3, 0), old) == 3, (
        "13 pods exist already: no room until an old pod goes.")
    assert new_rs_replicas(deploy, w.replicaset("new", 3, 3), [w.replicaset("old", 8)]) == 5
    assert new_rs_replicas(deploy, w.replicaset("new", 9, 9), [w.replicaset("old", 0)]) == 10, (
        "Never grow past the desired count, however much room there is.")
    assert new_rs_replicas(deploy, w.replicaset("new", 10, 10), []) == 10
    assert new_rs_replicas(deploy, w.replicaset("new", 12, 12), []) == 10, (
        "Above the desired count (the Deployment was scaled down): come back to it.")
    assert new_rs_replicas(deploy, w.replicaset("new", 12, 12), [w.replicaset("old", 3)]) == 10, (
        "Above the desired count comes back to it even when there is no surge room.")
    assert new_rs_replicas(deploy, w.replicaset("new", 3, 0), [w.replicaset("old", 12)]) == 3, (
        "15 pods against a limit of 13: no room, and the new ReplicaSet does not shrink.")
    assert new_rs_replicas(deploy, w.replicaset("new", 3, 0), [w.replicaset("old", 9)]) == 4, (
        "12 pods against a limit of 13: room for exactly one more.")
    assert new_rs_replicas(deploy, w.replicaset("new", 0, 0), []) == 10, (
        "A first rollout has no old pods: go straight to the desired count.")
    two_old = [w.replicaset("o1", 4), w.replicaset("o2", 5)]
    assert new_rs_replicas(deploy, w.replicaset("new", 2, 0), two_old) == 4, (
        "Count the pods of every old ReplicaSet.")
    no_surge = w.deployment(replicas=4, max_surge=0, max_unavailable=1)
    assert new_rs_replicas(no_surge, w.replicaset("new", 0, 0), [w.replicaset("old", 4)]) == 0


def s30():
    from deployment import cleanup_unhealthy
    deploy = w.deployment(replicas=10)          # surge 3, unavailable 2, so 8 must be available
    new = w.replicaset("new", 3, 3)
    assert cleanup_unhealthy(deploy, new, [w.replicaset("old", 10, 10)]) == {"old": 10}, (
        "Every old pod is available: there is nothing unhealthy to clean up.")
    sick = [w.replicaset("old", 10, 7)]
    assert cleanup_unhealthy(deploy, new, sick) == {"old": 7}, (
        "Three old pods are not available. Removing them costs no availability.")
    assert sick[0]["replicas"] == 10, "Return the new counts; do not change the inputs."
    starting = w.replicaset("new", 3, 0)
    assert cleanup_unhealthy(deploy, starting, [w.replicaset("old", 10, 7)]) == {"old": 8}, (
        "Budget: 13 pods - 8 that must stay - 3 new pods not available yet = 2. Got %r"
        % (cleanup_unhealthy(deploy, starting, [w.replicaset("old", 10, 7)]),))
    assert cleanup_unhealthy(deploy, w.replicaset("new", 0, 0),
                             [w.replicaset("old", 8, 5)]) == {"old": 8}, (
        "A budget of 0 or less changes nothing.")
    assert cleanup_unhealthy(deploy, starting, [w.replicaset("old", 9, 7)]) == {"old": 8}, (
        "Budget: 12 pods - 8 - 3 = 1. Two old pods are unhealthy but only one may go.")
    two = [w.replicaset("o2", 5, 3, created=2), w.replicaset("o1", 5, 2, created=1)]
    assert cleanup_unhealthy(deploy, starting, two) == {"o1": 3, "o2": 5}, (
        "Budget 2, and the oldest ReplicaSet is cleaned first. Got %r"
        % (cleanup_unhealthy(deploy, starting, two),))


def s31():
    from deployment import scale_down_old
    deploy = w.deployment(replicas=10)          # 8 must stay available
    assert scale_down_old(deploy, w.replicaset("new", 3, 0), [w.replicaset("old", 10)]) == {
        "old": 8}, "10 available, 8 needed: 2 old pods can go before any new pod is ready."
    assert scale_down_old(deploy, w.replicaset("new", 3, 3), [w.replicaset("old", 8)]) == {
        "old": 5}, "11 available, 8 needed: 3 can go."
    assert scale_down_old(deploy, w.replicaset("new", 3, 0), [w.replicaset("old", 8)]) == {
        "old": 8}, "Exactly 8 available: nothing to spare. This is where a bad image stops."
    assert scale_down_old(deploy, w.replicaset("new", 3, 0), [w.replicaset("old", 8, 7)]) == {
        "old": 8}, "Fewer available than needed: remove nothing, and never add old pods back."
    assert scale_down_old(deploy, w.replicaset("new", 10, 10), [w.replicaset("old", 1)]) == {
        "old": 0}, "Never below 0, however many could be spared."
    two = [w.replicaset("o2", 4, created=2), w.replicaset("o1", 2, created=1)]
    assert scale_down_old(deploy, w.replicaset("new", 6, 5), two) == {"o1": 0, "o2": 3}, (
        "11 available, 3 to spare: empty the oldest first, then the next. Got %r"
        % (scale_down_old(deploy, w.replicaset("new", 6, 5), two),))
    assert two[1]["replicas"] == 2, "Do not change the inputs."
    strict = w.deployment(replicas=4, max_surge=1, max_unavailable=0)
    assert scale_down_old(strict, w.replicaset("new", 1, 0), [w.replicaset("old", 4)]) == {
        "old": 4}, "maxUnavailable 0: no old pod goes until a new one is available."
    assert scale_down_old(strict, w.replicaset("new", 1, 1), [w.replicaset("old", 4)]) == {"old": 3}


def s32():
    from deployment import rollout_step
    deploy = w.deployment(replicas=10)
    assert rollout_step(deploy, w.replicaset("new", 0, 0), [w.replicaset("old", 10)]) == {
        "new": 3, "old": 10}, (
        "The new ReplicaSet can grow, so this pass only grows it. Got %r"
        % (rollout_step(deploy, w.replicaset("new", 0, 0), [w.replicaset("old", 10)]),))
    assert rollout_step(deploy, w.replicaset("new", 3, 0), [w.replicaset("old", 10)]) == {
        "new": 3, "old": 8}, "No room to grow: shrink the old one by what can be spared."
    assert rollout_step(deploy, w.replicaset("new", 5, 0), [w.replicaset("old", 8)]) == {
        "new": 5, "old": 8}, "13 pods, 8 available: nothing moves until a new pod is available."
    assert rollout_step(deploy, w.replicaset("new", 10, 10), [w.replicaset("old", 0)]) == {
        "new": 10, "old": 0}
    sick = [w.replicaset("old", 10, 7)]
    assert rollout_step(deploy, w.replicaset("new", 3, 3), sick) == {"new": 3, "old": 5}, (
        "Clean up the 3 unhealthy old pods (10 -> 7), then 10 are available and 8 are "
        "needed, so 2 more can go. Got %r"
        % (rollout_step(deploy, w.replicaset("new", 3, 3), sick),))
    out = rollout_step(deploy, w.replicaset("new", 2, 2),
                       [w.replicaset("o1", 4, created=1), w.replicaset("o2", 4, created=2)])
    assert out == {"new": 5, "o1": 4, "o2": 4}, "Every ReplicaSet appears in the result: %r" % (out,)


def s33():
    from deployment import run_rollout

    def healthy(rs):
        return rs["replicas"]

    deploy = w.deployment(replicas=10)
    new, old = w.replicaset("new", 0, 0), w.replicaset("old", 10)
    trace = run_rollout(deploy, new, [old], healthy)
    assert (new["replicas"], old["replicas"]) == (10, 0), (
        "A healthy rollout ends with every pod on the new ReplicaSet: %r"
        % ((new["replicas"], old["replicas"]),))
    assert trace[0] == (13, 13) and trace[-1] == (10, 10), trace
    assert all(total <= 13 for total, _ in trace), "Never more than replicas + maxSurge pods."
    assert all(avail >= 8 for _, avail in trace), (
        "Never fewer than replicas - maxUnavailable available.")
    assert trace == [(13, 13), (8, 8), (13, 13), (8, 8), (10, 10)], (
        "Record one (total, available) per round that changed something, and not the "
        "final round that changed nothing: %r" % (trace,))

    def broken(rs):
        return 0 if rs["name"] == "new" else rs["replicas"]

    new, old = w.replicaset("new", 0, 0), w.replicaset("old", 10)
    trace = run_rollout(deploy, new, [old], broken)
    assert (new["replicas"], old["replicas"]) == (5, 8), (
        "A new version that never gets ready stops the rollout with 8 old pods still "
        "serving: %r" % ((new["replicas"], old["replicas"]),))
    assert trace == [(13, 10), (11, 8), (13, 8)], trace

    def slow(rs):
        return max(0, rs["replicas"] - 1) if rs["name"] == "new" else rs["replicas"]

    new, old = w.replicaset("new", 0, 0), w.replicaset("old", 10)
    assert len(run_rollout(deploy, new, [old], slow, max_rounds=4)) == 4, (
        "Stop after max_rounds even if the rollout is still moving.")


def s34():
    from deployment import rollout_status
    deploy = w.deployment(replicas=4, progress_deadline=600, last_progress=1000)
    done = w.replicaset("new", 4, 4)
    assert rollout_status(deploy, done, [w.replicaset("old", 0, 0)], 1010) == "complete"
    assert rollout_status(deploy, done, [], 99999) == "complete", (
        "A finished rollout is complete however long ago it finished.")
    assert rollout_status(deploy, done, [w.replicaset("old", 1, 1)], 1010) == "progressing", (
        "Not complete while an old ReplicaSet still has replicas.")
    assert rollout_status(deploy, w.replicaset("new", 4, 3), [], 1010) == "progressing", (
        "Not complete until every new pod is available.")
    assert rollout_status(deploy, w.replicaset("new", 2, 2), [w.replicaset("old", 2)], 1600) == (
        "progressing"), "Exactly at the deadline is still progressing."
    assert rollout_status(deploy, w.replicaset("new", 2, 0), [w.replicaset("old", 3)], 1601) == (
        "stalled"), "No progress for longer than progress_deadline."


def s35():
    from deployment import rollback
    deploy = w.deployment("web", image="app:v3")
    rss = [w.replicaset("web-a", 0, revision=1, tmpl=_with_hash("app:v1", "a")),
           w.replicaset("web-b", 0, revision=2, tmpl=_with_hash("app:v2", "b")),
           w.replicaset("web-c", 3, revision=3, tmpl=_with_hash("app:v3", "c"))]
    before = copy.deepcopy((deploy, rss))
    undone, revision = rollback(deploy, rss)
    assert undone["template"]["containers"][0]["image"] == "app:v2", (
        "With no revision given, go back to the one before the highest.")
    assert "pod-template-hash" not in undone["template"]["labels"], (
        "The Deployment's template never carries the pod-template-hash label.")
    assert revision == 4, (
        "The ReplicaSet rolled back to becomes revision 4. A rollback is a new revision, "
        "not a rewind to 2.")
    assert (deploy, rss) == before, "Return a copy; leave the Deployment and ReplicaSets alone."
    assert undone["replicas"] == deploy["replicas"] and undone["name"] == "web"
    first, revision = rollback(deploy, rss, 1)
    assert first["template"]["containers"][0]["image"] == "app:v1" and revision == 4
    two, revision = rollback(deploy, rss[1:])
    assert two["template"]["containers"][0]["image"] == "app:v2" and revision == 4, (
        "Two revisions are enough to undo.")
    assert _raises(rollback, deploy, rss, 9), "An unknown revision is a ValueError."
    assert _raises(rollback, deploy, rss[2:]), "With one revision there is nothing to undo."


def s36():
    from deployment import prune_history
    new = w.replicaset("web-e", 3, revision=5)
    old = [w.replicaset("web-c", 0, revision=3), w.replicaset("web-a", 0, revision=1),
           w.replicaset("web-d", 2, revision=4), w.replicaset("web-b", 0, revision=2)]
    assert prune_history(new, old, 2) == ["web-a"], (
        "Three ReplicaSets are at 0; keep the 2 with the highest revisions. Got %r"
        % (prune_history(new, old, 2),))
    assert prune_history(new, old, 0) == ["web-a", "web-b", "web-c"], (
        "Limit 0 deletes all the history, oldest first, but never a ReplicaSet with replicas.")
    assert prune_history(new, old, 3) == [] and prune_history(new, old, 10) == []
    assert prune_history(new, [], 0) == []
    idle = w.replicaset("web-e", 0, revision=5)
    assert prune_history(idle, old + [idle], 0) == ["web-a", "web-b", "web-c"], (
        "The new ReplicaSet is never history, even scaled to 0.")


# --- hpa.py -------------------------------------------------------------------

def s37():
    from hpa import utilization
    assert utilization([{"usage": 350, "request": 500}]) == 70
    uneven = [{"usage": 900, "request": 1000}, {"usage": 10, "request": 100}]
    assert utilization(uneven) == 82, (
        "910 used of 1100 requested is 82%. The mean of 90% and 10% would say 50. Got %r"
        % (utilization(uneven),))
    assert utilization([{"usage": 1, "request": 3}]) == 33 and isinstance(
        utilization([{"usage": 1, "request": 3}]), int), "A whole percent, rounded down."
    assert utilization([{"usage": 1500, "request": 500}]) == 300, "Usage can exceed the request."
    assert _raises(utilization, []), "No pods: there is nothing to measure."
    assert _raises(utilization, [{"usage": 100, "request": 0}]), (
        "A pod with no cpu request has no utilization: raise ValueError.")
    assert _raises(utilization, [{"usage": 100, "request": 500}, {"usage": 100, "request": 0}]), (
        "One pod without a request is enough to refuse.")
    assert utilization([{"usage": 1, "request": 1}]) == 100, "A request of 1m is a request."


def s38():
    from hpa import desired_replicas
    assert desired_replicas(4, 100, 50) == 8, "Twice the target: twice the pods."
    assert desired_replicas(4, 25, 50) == 2
    assert desired_replicas(3, 90, 60) == 5, "4.5 rounds up to 5."
    assert desired_replicas(3, 61, 60) == 4, "Always round up: 3.05 is 4."
    assert desired_replicas(10, 59, 60) == 10
    assert desired_replicas(5, 0, 50) == 0
    assert desired_replicas(7, 60, 60) == 7
    big = desired_replicas(3 * 10 ** 17, 100, 100)
    assert big == 3 * 10 ** 17 and isinstance(big, int), "Integer arithmetic, not math.ceil of a float."


def s39():
    from hpa import recommend
    assert recommend(10, 55, 50) == 10, "A ratio of 1.1 is inside the 10% tolerance: no change."
    assert recommend(10, 45, 50) == 10, "0.9 is inside it too."
    assert recommend(10, 56, 50) == 12, "1.12 is outside: ceil(10 * 1.12)."
    assert recommend(10, 44, 50) == 9
    assert recommend(3, 61, 60) == 3, (
        "Without the tolerance, one percent over target would add a pod on every pass.")
    assert recommend(10, 51, 50, tolerance=Fraction(0)) == 11
    assert recommend(4, 100, 50) == 8
    assert recommend(100, 111, 100) == 111, "A ratio of 1.11 is outside a tolerance of 0.1."


def s40():
    from hpa import recommend_with_unready

    def pods(n, usage, request=1000):
        return [{"usage": usage, "request": request} for _ in range(n)]

    assert recommend_with_unready(4, pods(4, 1000), [], 50) == 8
    assert recommend_with_unready(4, pods(4, 520), [], 50) == 4, "Within tolerance: no change."
    assert recommend_with_unready(10, pods(10, 550), [], 50) == 10, (
        "A ratio of exactly 1.1 is still inside the tolerance.")
    assert recommend_with_unready(100, pods(100, 555), [], 50) == 111, (
        "A ratio of 1.11 is outside it: ceil(1.11 * 100).")
    assert recommend_with_unready(20, pods(11, 1000), pods(9, 0), 50) == 20, (
        "11000 of 20000 is 55%, a ratio of exactly 1.1 over all pods: inside the tolerance.")
    assert recommend_with_unready(5, pods(3, 900), pods(2, 0), 50) == 5, (
        "Three ready pods at 90% against 50%. Counting the two starting pods as idle, "
        "2700 of 5000 is 54%, a ratio of 1.08: inside the tolerance, so keep 5.")
    assert recommend_with_unready(4, pods(3, 1000), pods(1, 0), 50) == 6, (
        "3000 of 4000 is 75%%, a ratio of 1.5 over all 4 pods: 6. Got %r"
        % (recommend_with_unready(4, pods(3, 1000), pods(1, 0), 50),))
    assert recommend_with_unready(6, pods(2, 800), pods(4, 999), 50) == 6, (
        "An unready pod's own usage is ignored and counted as 0: 1600 of 6000 is below "
        "target, so a scale-up is cancelled.")
    assert recommend_with_unready(5, pods(4, 200), pods(1, 0), 50) == 2, (
        "On a scale-down the unready pod is left out: ratio 0.4 over the 4 ready pods.")
    assert recommend_with_unready(4, pods(2, 1000), pods(2, 0), 80) == 4, (
        "Ready pods are at 100% against 80%, but over all 4 pods it is 50%: the pods "
        "already starting are enough, so keep 4.")


def s41():
    from hpa import stabilize
    history = [(0, 10), (100, 8), (200, 6), (300, 4)]
    assert stabilize(history, 300) == 10, "The highest recommendation in the last 300s."
    assert stabilize(history, 301) == 8, "The entry at second 0 has left the window."
    assert stabilize(history, 300, window=100) == 6
    assert stabilize(history, 300, window=0) == 4, "No window: just the latest."
    assert stabilize([(0, 3), (10, 9)], 10) == 9, "A scale-up is never delayed."
    assert stabilize([(0, 3), (10, 9), (20, 2)], 10) == 9, (
        "Ignore entries later than now.")


def s42():
    from hpa import autoscale

    def pods(n, usage):
        return [{"usage": usage, "request": 1000} for _ in range(n)]

    hpa = {"target": 50, "min": 2, "max": 10, "window": 300}
    history = []
    assert autoscale(hpa, 4, pods(4, 1000), [], history, 0) == 8
    assert history == [(0, 8)], "Append this pass's recommendation to history."
    assert autoscale(hpa, 8, pods(8, 100), [], history, 60) == 8, (
        "Load fell and the recommendation is 2, but 8 is still inside the window.")
    assert history == [(0, 8), (60, 2)], "History records the raw recommendation, not the result."
    assert autoscale(hpa, 8, pods(8, 100), [], history, 301) == 2, (
        "The 8 has left the window: scale down now.")
    assert autoscale(hpa, 8, pods(8, 1000), [], [], 0) == 10, "Clamp to max."
    assert autoscale(hpa, 4, pods(4, 10), [], [], 0) == 2, "Clamp to min."
    assert autoscale(hpa, 5, pods(3, 900), pods(2, 0), [], 0) == 5, (
        "Pods that are still starting are taken into account.")


# --- disruption.py ------------------------------------------------------------

def _web(n, not_ready=(), node="n1", namespace="default"):
    return [w.pod("web-%d" % i, labels={"app": "web"}, node=node, namespace=namespace,
                  containers=[w.container(ready=i not in not_ready)]) for i in range(n)]


def s43():
    from disruption import disruptions_allowed
    sel = {"matchLabels": {"app": "web"}}
    pdb = {"namespace": "default", "selector": sel, "min_available": 2}
    assert disruptions_allowed(pdb, _web(3)) == 1
    assert disruptions_allowed(pdb, _web(3, not_ready={0})) == 0, (
        "Only healthy pods count: 2 healthy, 2 needed.")
    assert disruptions_allowed(pdb, _web(3, not_ready={0, 1})) == 0, "Never negative."
    assert disruptions_allowed(pdb, _web(3) + [w.pod("api", labels={"app": "api"})]) == 1, (
        "Pods the selector does not match are not covered.")
    assert disruptions_allowed(pdb, _web(3) + _web(3, namespace="staging")) == 1, (
        "A budget covers its own namespace only.")
    assert disruptions_allowed(dict(pdb, min_available="50%"), _web(5)) == 2, (
        "50% of 5 rounds up to 3 that must stay.")
    assert disruptions_allowed(dict(pdb, min_available="100%"), _web(5)) == 0
    by_max = {"namespace": "default", "selector": sel, "max_unavailable": 1}
    assert disruptions_allowed(by_max, _web(4)) == 1
    assert disruptions_allowed(by_max, _web(4, not_ready={3})) == 0, (
        "One pod is already unavailable, and that uses up maxUnavailable 1.")
    assert disruptions_allowed(dict(by_max, max_unavailable="25%"), _web(5)) == 2, (
        "25% of 5 rounds up to 2.")
    assert disruptions_allowed(pdb, []) == 0


def s44():
    from disruption import drain
    sel = {"matchLabels": {"app": "web"}}
    pdb = {"namespace": "default", "selector": sel, "min_available": 2}
    pods = _web(3, node="n1") + [
        w.pod("web-9", labels={"app": "web"}, node="n2"),
        w.pod("batch", labels={"app": "batch"}, node="n1"),
        w.pod("logs", labels={"app": "logs"}, node="n1", daemon=True),
        w.pod("elsewhere", labels={"app": "batch"}, node="n2"),
    ]
    before = copy.deepcopy(pods)
    got = drain("n1", pods, [pdb])
    assert got == {"evicted": ["batch", "web-0", "web-1"], "blocked": ["web-2"],
                   "skipped": ["logs"]}, (
        "4 web pods, 2 must stay: the first two evictions are allowed, and the third "
        "would leave only 1, so recount the budget before each one. Got %r" % (got,))
    assert pods == before, "Report what would happen; do not change the pods."
    assert drain("n1", pods, []) == {"evicted": ["batch", "web-0", "web-1", "web-2"],
                                     "blocked": [], "skipped": ["logs"]}, (
        "With no budget, everything except daemon pods is evicted.")
    strict = dict(pdb, min_available=4)
    assert drain("n1", pods, [pdb, strict])["blocked"] == ["web-0", "web-1", "web-2"], (
        "Every budget that covers a pod must allow the eviction.")
    assert drain("n3", pods, [pdb]) == {"evicted": [], "blocked": [], "skipped": []}


# --- controller.py ------------------------------------------------------------

def _settle(cluster, sync, rounds=40):
    for _ in range(rounds):
        sync(cluster)
        cluster.tick()


def _serving(cluster, image):
    from probes import pod_ready
    return sum(1 for p in cluster.pods.values()
               if pod_ready(p) and p["containers"][0]["image"] == image)


def s45():
    from controller import sync
    from probes import pod_ready
    cluster = w.Cluster([w.node("n1"), w.node("n2"), w.node("n3")], startup=2)
    cluster.apply(w.deployment("web", replicas=4, image="app:v1"))
    assert sync(cluster) > 0, "Return the number of writes the pass made."
    assert len(cluster.rss) == 1 and len(cluster.pods) == 4, (
        "The first pass creates the ReplicaSet and its 4 pods: %d ReplicaSets, %d pods"
        % (len(cluster.rss), len(cluster.pods)))
    assert all(p["node"] for p in cluster.pods.values()), "And schedules them in the same pass."
    _settle(cluster, sync, 6)
    assert _serving(cluster, "app:v1") == 4
    assert sorted(p["node"] for p in cluster.pods.values()) == ["n1", "n1", "n2", "n3"], (
        "LeastAllocated spreads the pods over the nodes: %r"
        % (sorted(p["node"] for p in cluster.pods.values()),))
    writes = cluster.writes
    assert sync(cluster) == 0 and cluster.writes == writes, (
        "A pass over a cluster that is already right must write nothing.")

    cluster.apply(w.deployment("web", replicas=4, image="app:v2"))
    low = 4
    for _ in range(40):
        sync(cluster)
        cluster.tick()
        assert len(cluster.pods) <= 5, "Never more than replicas + maxSurge pods."
        low = min(low, sum(1 for p in cluster.pods.values() if pod_ready(p)))
    assert low >= 3, "Never fewer than replicas - maxUnavailable ready pods: saw %d" % low
    assert _serving(cluster, "app:v2") == 4 and _serving(cluster, "app:v1") == 0, (
        "The rollout replaces every pod with the new image.")
    assert len(cluster.rss) == 2, "The old ReplicaSet stays, scaled to 0, as history."
    assert sync(cluster) == 0

    cluster.kill_node("n1")
    assert len(cluster.pods) < 4
    _settle(cluster, sync, 6)
    assert _serving(cluster, "app:v2") == 4, (
        "Nobody told sync() the node died. It must notice the missing pods and replace them.")
    assert all(p["node"] in ("n2", "n3") for p in cluster.pods.values())

    cluster.delete_pod(sorted(cluster.pods)[0])
    _settle(cluster, sync, 6)
    assert _serving(cluster, "app:v2") == 4, "A pod deleted by hand comes back."

    bad = w.Cluster([w.node("n1"), w.node("n2")], startup=1, bad_images=["app:broken"])
    bad.apply(w.deployment("web", replicas=4, image="app:v1"))
    _settle(bad, sync, 6)
    bad.apply(w.deployment("web", replicas=4, image="app:broken"))
    _settle(bad, sync, 30)
    assert _serving(bad, "app:v1") == 3, (
        "A version that never gets ready must stop the rollout with 3 old pods still "
        "serving, not take the application down: %d" % _serving(bad, "app:v1"))
    assert sync(bad) == 0, "A stalled rollout is at rest: it does not keep writing."

    tiny = w.Cluster([w.node("n1", cpu="1")], startup=1)
    tiny.apply(w.deployment("web", replicas=3, image="app:v1"))
    _settle(tiny, sync, 6)
    pending = [p for p in tiny.pods.values() if p["node"] is None]
    assert len(tiny.pods) == 3 and len(pending) == 1, (
        "Two 500m pods fit on a 1-core node. The third stays Pending: %d pods, %d pending"
        % (len(tiny.pods), len(pending)))
    assert sync(tiny) == 0, "A pod that cannot be scheduled is not a write on every pass."


CHECKS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
          s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30,
          s31, s32, s33, s34, s35, s36, s37, s38, s39, s40, s41, s42, s43, s44, s45]
