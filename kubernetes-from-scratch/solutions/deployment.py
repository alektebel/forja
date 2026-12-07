"""The Deployment controller: replace every pod without dropping traffic.

A Deployment owns ReplicaSets, one per version of its pod template. A rolling
update is nothing more than scaling the new one up and the old ones down, a
few pods at a time, inside two limits: never more than replicas + maxSurge
pods in total, never fewer than replicas - maxUnavailable available.

DESIGN DECISION — why does a bad image not cause an outage?
The old ReplicaSet only shrinks as new pods become available. If the new
pods never get ready, the rollout stops with the old pods still serving.
That safety comes from counting available pods, not created ones.
"""

import copy
import hashlib
import json

HASH_LABEL = "pod-template-hash"


def template_hash(template):
    """A 10-character name for a pod template.

    sha256 of the template as JSON with sorted keys and separators
    (",", ":"), first 10 hex digits. Two templates with the same content
    share a hash whatever order their keys were written in.
    """
    text = json.dumps(template, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]


def find_new_rs(deploy, rss):
    """The ReplicaSet that already runs the Deployment's template, or None.

    A ReplicaSet's template carries one extra label, pod-template-hash, that
    the Deployment's does not: ignore it when comparing. If several match,
    return the oldest (smallest created, then name).
    """
    matches = []
    for rs in rss:
        tmpl = copy.deepcopy(rs["template"])
        tmpl["labels"].pop(HASH_LABEL, None)
        if tmpl == deploy["template"]:
            matches.append(rs)
    matches.sort(key=lambda rs: (rs["created"], rs["name"]))
    return matches[0] if matches else None


def _resolve(value, replicas, round_up):
    if isinstance(value, int):
        return value
    scaled = int(value[:-1]) * replicas
    return -(-scaled // 100) if round_up else scaled // 100


def surge_and_unavailable(deploy):
    """(max_surge, max_unavailable) as pod counts.

    Each is an int or a percentage of replicas like "25%". Surge rounds up,
    unavailable rounds down. If both come out 0 the rollout could never
    move, so unavailable becomes 1.
    """
    surge = _resolve(deploy["max_surge"], deploy["replicas"], True)
    unavailable = _resolve(deploy["max_unavailable"], deploy["replicas"], False)
    if surge == 0 and unavailable == 0:
        unavailable = 1
    return surge, unavailable


def new_rs_replicas(deploy, new_rs, old_rss):
    """How many replicas the new ReplicaSet should have after this step.

    Grow by as much as the surge limit allows: the total over all
    ReplicaSets may reach replicas + max_surge. Never go above
    deploy["replicas"]; if it is already above, come back down to it.
    """
    desired = deploy["replicas"]
    if new_rs["replicas"] >= desired:
        return desired
    surge, _ = surge_and_unavailable(deploy)
    total = new_rs["replicas"] + sum(rs["replicas"] for rs in old_rss)
    room = desired + surge - total
    if room <= 0:
        return new_rs["replicas"]
    return new_rs["replicas"] + min(room, desired - new_rs["replicas"])


def _oldest_first(rss):
    return sorted(rss, key=lambda rs: (rs["created"], rs["name"]))


def cleanup_unhealthy(deploy, new_rs, old_rss):
    """{old rs name: replicas} after removing old pods that are not available.

    An old pod that is not available serves nothing, so removing it costs no
    availability. Remove them oldest ReplicaSet first, at most
        total replicas - (desired - max_unavailable) - new pods not yet available
    in all. If that budget is 0 or less, change nothing.
    """
    _, unavailable = surge_and_unavailable(deploy)
    result = {rs["name"]: rs["replicas"] for rs in old_rss}
    total = new_rs["replicas"] + sum(rs["replicas"] for rs in old_rss)
    budget = (total - (deploy["replicas"] - unavailable)
              - (new_rs["replicas"] - new_rs["available"]))
    for rs in _oldest_first(old_rss):
        if budget <= 0:
            break
        cut = min(budget, rs["replicas"] - rs["available"])
        if cut > 0:
            result[rs["name"]] -= cut
            budget -= cut
    return result


def scale_down_old(deploy, new_rs, old_rss):
    """{old rs name: replicas} after removing the old pods that can be spared.

    Count the available pods over every ReplicaSet. Whatever is above
    desired - max_unavailable can go: take it from the oldest ReplicaSet
    first. With nothing to spare, change nothing.
    """
    _, unavailable = surge_and_unavailable(deploy)
    result = {rs["name"]: rs["replicas"] for rs in old_rss}
    spare = (new_rs["available"] + sum(rs["available"] for rs in old_rss)
             - (deploy["replicas"] - unavailable))
    for rs in _oldest_first(old_rss):
        if spare <= 0:
            break
        cut = min(spare, rs["replicas"])
        result[rs["name"]] -= cut
        spare -= cut
    return result


def rollout_step(deploy, new_rs, old_rss):
    """{rs name: replicas} for every ReplicaSet after one controller pass.

    One pass makes one kind of change. If the new ReplicaSet can grow, grow
    it and leave the old ones alone. Otherwise shrink the old ones: clean up
    unhealthy pods first, then scale down what the result can still spare.
    """
    result = {rs["name"]: rs["replicas"] for rs in old_rss}
    grown = new_rs_replicas(deploy, new_rs, old_rss)
    result[new_rs["name"]] = grown
    if grown != new_rs["replicas"]:
        return result
    cleaned = cleanup_unhealthy(deploy, new_rs, old_rss)
    trimmed = [dict(rs, replicas=cleaned[rs["name"]],
                    available=min(rs["available"], cleaned[rs["name"]]))
               for rs in old_rss]
    result.update(scale_down_old(deploy, new_rs, trimmed))
    return result


def run_rollout(deploy, new_rs, old_rss, kubelet, max_rounds=50):
    """Drive a rollout to rest and return what happened, round by round.

    Each round: take a rollout_step, set every ReplicaSet's replicas to the
    result, then ask kubelet(rs) how many of its pods are available now and
    store it. Record (total replicas, total available) after each round.
    Stop when a step changes no replica count, without recording that round,
    or after max_rounds. The ReplicaSets passed in are updated in place.
    """
    trace = []
    everyone = [new_rs] + list(old_rss)
    for _ in range(max_rounds):
        target = rollout_step(deploy, new_rs, old_rss)
        if all(target[rs["name"]] == rs["replicas"] for rs in everyone):
            break
        for rs in everyone:
            rs["replicas"] = target[rs["name"]]
            rs["available"] = kubelet(rs)
        trace.append((sum(rs["replicas"] for rs in everyone),
                      sum(rs["available"] for rs in everyone)))
    return trace


def rollout_status(deploy, new_rs, old_rss, now):
    """"complete", "progressing" or "stalled".

    Complete: the new ReplicaSet has the desired replicas, all of them
    available, and every old ReplicaSet is at 0. Otherwise stalled once more
    than deploy["progress_deadline"] seconds have passed since
    deploy["last_progress"], and progressing until then.
    """
    desired = deploy["replicas"]
    if (new_rs["replicas"] == desired and new_rs["available"] == desired
            and all(rs["replicas"] == 0 for rs in old_rss)):
        return "complete"
    if now - deploy["last_progress"] > deploy["progress_deadline"]:
        return "stalled"
    return "progressing"


def rollback(deploy, rss, to_revision=None):
    """(deployment, revision) for `kubectl rollout undo`.

    Return a copy of the Deployment whose template is the template of the
    ReplicaSet at to_revision, without the pod-template-hash label, and the
    revision that ReplicaSet will carry afterwards: the highest revision
    plus one. A rollback moves forward; history is never rewritten.
    to_revision None means the revision before the highest one. Raise
    ValueError if there is no such revision. The inputs are not changed.
    """
    by_revision = {rs["revision"]: rs for rs in rss}
    if to_revision is None:
        ordered = sorted(by_revision)
        if len(ordered) < 2:
            raise ValueError("no previous revision")
        to_revision = ordered[-2]
    if to_revision not in by_revision:
        raise ValueError("no revision %r" % (to_revision,))
    tmpl = copy.deepcopy(by_revision[to_revision]["template"])
    tmpl["labels"].pop(HASH_LABEL, None)
    result = copy.deepcopy(deploy)
    result["template"] = tmpl
    return result, max(by_revision) + 1


def prune_history(new_rs, old_rss, limit):
    """Names of the old ReplicaSets to delete, oldest revision first.

    Only an old ReplicaSet scaled to 0 is history. Keep the `limit` with the
    highest revisions and delete the rest. A ReplicaSet that still has
    replicas, and the new one, are never deleted.
    """
    history = sorted((rs for rs in old_rss
                      if rs["replicas"] == 0 and rs["name"] != new_rs["name"]),
                     key=lambda rs: rs["revision"])
    extra = len(history) - limit
    return [rs["name"] for rs in history[:extra]] if extra > 0 else []
