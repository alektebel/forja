"""The runtime: starting a container, and knowing when it is not well.

`docker run` is every earlier file in sequence: find the image's layers,
give the container an overlay over them, build its mount table, start a
process as PID 1 of a new namespace with a short list of capabilities
inside a cgroup. After that the runtime's job is to watch: is it healthy,
should it come back when it dies, and how does it stop.

DESIGN DECISION — why does `docker stop` take ten seconds?
stop sends SIGTERM and waits. A process running as PID 1 ignores SIGTERM
unless it installed a handler, so an application started directly as the
container's command sits there until the grace period ends and SIGKILL
arrives.
"""

import json

from cgroups import cpu_quota
from layers import chain_ids, flatten
from namespaces import mount_order, parse_publish
from security import effective_caps
from world import unpack


def health_status(results, start_period, interval, retries):
    """"starting", "healthy" or "unhealthy" after a series of health checks.

    results[i] is True or False; check i runs at second (i + 1) * interval.
    The container begins as "starting". Any success makes it "healthy".
    A failure while it is still "starting" and inside the start period
    (its second <= start_period) is not counted. Otherwise failures count,
    and `retries` of them in a row make it "unhealthy". A success resets
    the count.
    """
    status = "starting"
    failures = 0
    for index, ok in enumerate(results):
        if ok:
            status, failures = "healthy", 0
            continue
        if status == "starting" and (index + 1) * interval <= start_period:
            continue
        failures += 1
        if failures >= retries:
            status = "unhealthy"
    return status


def should_restart(policy, exit_code, restarts, stopped_by_user):
    """Whether the runtime restarts a container that just exited.

    A container the user stopped is never restarted. Otherwise: "no" never;
    "always" and "unless-stopped" always; "on-failure" when the exit code
    is not 0; "on-failure:N" the same, but only while restarts < N. Raise
    ValueError for any other policy.
    """
    name, _, limit = policy.partition(":")
    if name not in ("no", "always", "unless-stopped", "on-failure") or (
            limit and name != "on-failure"):
        raise ValueError("unknown restart policy %r" % policy)
    if stopped_by_user or name == "no":
        return False
    if name in ("always", "unless-stopped"):
        return True
    if exit_code == 0:
        return False
    return not limit or restarts < int(limit)


def stop_exit_code(is_pid1, handles_sigterm, shutdown_seconds, grace=10):
    """The exit code of a process after `docker stop`.

    stop sends SIGTERM, waits `grace` seconds, then sends SIGKILL.
    With a SIGTERM handler the process shuts down in shutdown_seconds: 0 if
    that fits in the grace period, 137 (killed) if not.
    With no handler, an ordinary process dies of SIGTERM at once: 143. PID 1
    ignores a signal it has no handler for, so it is killed after the grace
    period: 137.
    """
    if handles_sigterm:
        return 0 if shutdown_seconds <= grace else 137
    return 137 if is_pid1 else 143


def create_container(host, store, manifest_digest, spec):
    """Create a container on the host from a pulled image. Return it.

    spec is {"name", "cpus", "memory", "ports", "volumes", "cap_add",
    "cap_drop"}. Parse every port first; if a host port is already
    published by another container, raise ValueError before changing
    anything.
    The root filesystem is shared: under host["rootfs"], keyed by the last
    chain ID of the image's layer digests, keep flatten() of the unpacked
    layers, building it only if it is not there. The container is
        {"name", "mount": {"lowers": [that shared dict], "upper": {}},
         "mounts": mount_order of {"path": "/", "type": "overlay"},
                   {"path": "/proc", "type": "proc"} and one
                   {"path": p, "type": "volume"} per volume,
         "caps": effective_caps, "cpu_quota": cpu_quota(spec["cpus"]),
         "ports": the parsed ports, "pid": the host pid of its process}
    Its process takes host["next_pid"] (then add 1), with ppid 1, the
    container's name as its namespace, nspid 1 and cmd "app". Add a cgroup
    named after the container under "docker" with the memory limit and
    usage 0, and store the container in host["containers"].
    """
    ports = [parse_publish(item) for item in spec["ports"]]
    taken = {(port["host_port"], port["proto"])
             for other in host["containers"].values() for port in other["ports"]
             if port["host_port"] is not None}
    for port in ports:
        if (port["host_port"], port["proto"]) in taken:
            raise ValueError("host port %s is already published" % port["host_port"])
    manifest = json.loads(store[manifest_digest])
    names = [item["digest"] for item in manifest["layers"]]
    chain = chain_ids(names)[-1]
    if chain not in host["rootfs"]:
        host["rootfs"][chain] = flatten([unpack(store[name]) for name in names])
    pid = host["next_pid"]
    host["next_pid"] += 1
    host["processes"].append({"pid": pid, "ppid": 1, "ns": spec["name"], "nspid": 1,
                              "cmd": "app"})
    host["groups"][spec["name"]] = {"parent": "docker", "limit": spec["memory"], "usage": 0}
    container = {
        "name": spec["name"],
        "mount": {"lowers": [host["rootfs"][chain]], "upper": {}},
        "mounts": mount_order([{"path": "/", "type": "overlay"},
                               {"path": "/proc", "type": "proc"}]
                              + [{"path": path, "type": "volume"} for path in spec["volumes"]]),
        "caps": effective_caps(spec["cap_add"], spec["cap_drop"]),
        "cpu_quota": cpu_quota(spec["cpus"]),
        "ports": ports,
        "pid": pid,
    }
    host["containers"][spec["name"]] = container
    return container
