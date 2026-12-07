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
    raise NotImplementedError("stage 28")


def should_restart(policy, exit_code, restarts, stopped_by_user):
    """Whether the runtime restarts a container that just exited.

    A container the user stopped is never restarted. Otherwise: "no" never;
    "always" and "unless-stopped" always; "on-failure" when the exit code
    is not 0; "on-failure:N" the same, but only while restarts < N. Raise
    ValueError for any other policy.
    """
    raise NotImplementedError("stage 29")


def stop_exit_code(is_pid1, handles_sigterm, shutdown_seconds, grace=10):
    """The exit code of a process after `docker stop`.

    stop sends SIGTERM, waits `grace` seconds, then sends SIGKILL.
    With a SIGTERM handler the process shuts down in shutdown_seconds: 0 if
    that fits in the grace period, 137 (killed) if not.
    With no handler, an ordinary process dies of SIGTERM at once: 143. PID 1
    ignores a signal it has no handler for, so it is killed after the grace
    period: 137.
    """
    raise NotImplementedError("stage 30")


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
    raise NotImplementedError("stage 31")
