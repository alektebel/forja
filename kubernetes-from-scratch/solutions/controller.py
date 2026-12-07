"""The control plane, assembled: one pass over everything you built.

sync() is the whole of Kubernetes in miniature. It reads the cluster, runs
each controller once, and writes the difference. Called again and again it
turns a Deployment into running pods, replaces them on a new image, and puts
them back when a node dies, without ever being told what changed.

DESIGN DECISION — why level-triggered?
sync() is never handed an event. It compares what is wanted with what
exists, so a missed notification costs nothing: the next pass sees the same
gap. A pass over a cluster that is already right must write nothing.
"""

from deployment import find_new_rs, rollout_step, template_hash
from replicaset import reconcile_rs, rs_status
from scheduler import schedule


def sync(cluster):
    """Run every controller once. Return how many writes this pass made.

    For each Deployment, by name: refresh rs["available"] of its ReplicaSets
    from rs_status (using the Deployment's min_ready_seconds); find the new
    ReplicaSet or create it with cluster.create_rs(deploy, hash); take one
    rollout_step and cluster.set_replicas where the count differs.
    Then for each ReplicaSet, by name: carry out reconcile_rs with
    cluster.create_pod(rs) and cluster.delete_pod(name).
    Then for each pod with no node, by name: schedule it and cluster.bind.
    A pod with no feasible node stays Pending and is not a write.
    """
    before = cluster.writes
    for name in sorted(cluster.deployments):
        deploy = cluster.deployments[name]
        rss = [rs for rs in cluster.rss.values() if rs["owner"] == deploy["uid"]]
        pods = list(cluster.pods.values())
        for rs in rss:
            rs["available"] = rs_status(
                rs, pods, cluster.now, deploy["min_ready_seconds"])["available"]
        new_rs = find_new_rs(deploy, rss)
        if new_rs is None:
            new_rs = cluster.create_rs(deploy, template_hash(deploy["template"]))
        old_rss = [rs for rs in rss if rs is not new_rs]
        for rs_name, replicas in sorted(rollout_step(deploy, new_rs, old_rss).items()):
            if cluster.rss[rs_name]["replicas"] != replicas:
                cluster.set_replicas(rs_name, replicas)
    for name in sorted(cluster.rss):
        rs = cluster.rss[name]
        for action, argument in reconcile_rs(rs, list(cluster.pods.values())):
            if action == "create":
                for _ in range(argument):
                    cluster.create_pod(rs)
            else:
                cluster.delete_pod(argument)
    for name in sorted(cluster.pods):
        target = cluster.pods[name]
        if target["node"] is None:
            choice = schedule(target, list(cluster.nodes.values()),
                              list(cluster.pods.values()))
            if choice is not None:
                cluster.bind(name, choice)
    return cluster.writes - before
