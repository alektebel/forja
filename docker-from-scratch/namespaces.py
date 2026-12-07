"""Namespaces: a container is a process that was lied to, consistently.

There is no container object in the kernel. There is a process whose view
of the system was narrowed: it sees its own process tree, its own mounts,
its own network ports and its own user ids. Each of those views is a
namespace, and each is a table you can write down.

DESIGN DECISION — why is PID 1 special?
Inside its namespace the first process is PID 1, and the kernel treats it
as init: orphans are handed to it, and when it exits everything else in the
namespace is killed. An application that was never written to be init gets
both jobs.
"""


def ps(processes, ns):
    """Sorted (pid, cmd) pairs for the processes visible from a namespace.

    From "host" every process is visible, by its host pid. From any other
    namespace only that namespace's processes are, by their nspid.
    """
    raise NotImplementedError("stage 15")


def reparent(processes, pid):
    """The process list after `pid` exits, its children handed to init.

    Remove the process with that host pid. Each of its children gets a new
    ppid: the host pid of the init of the namespace the exiting process was
    in, which is the process with nspid 1 there. The input list and its
    dicts are not modified.
    """
    raise NotImplementedError("stage 16")


def exit_process(processes, pid):
    """The process list after `pid` exits, whatever it was.

    If it was the init (nspid 1) of a namespace other than "host", the
    kernel kills every process in that namespace: remove them all.
    Otherwise it is an ordinary exit: reparent its children.
    """
    raise NotImplementedError("stage 17")


def _parts(path):
    return [part for part in path.split("/") if part]


def mount_order(mounts):
    """The mounts sorted so a parent is always mounted before its child.

    Each mount is a dict with a "path". Sort by the number of path
    components ("/" has none), then by path. Mounting /data/cache before
    /data would hide it.
    """
    raise NotImplementedError("stage 18")


def find_mount(mounts, path):
    """The mount that serves a path: the deepest mount point at or above it.

    Compare whole components: /database is not under /data. _parts() is
    provided. Raise LookupError when no mount covers the path.
    """
    raise NotImplementedError("stage 19")


def parse_publish(spec):
    """A -p option as {"host_ip", "host_port", "container_port", "proto"}.

    "8080:80" publishes host port 8080 to container port 80: host first.
    "127.0.0.1:8080:80" adds the address to listen on (default "0.0.0.0").
    "80" alone means any free host port: host_port is None. A "/udp" or
    "/tcp" suffix sets the protocol (default "tcp"). Raise ValueError for a
    port outside 1 to 65535 or a protocol other than those two.
    """
    raise NotImplementedError("stage 20")


def map_uid(uid_map, uid):
    """The host uid behind a uid inside a user namespace.

    uid_map is a list of (container_start, host_start, length) ranges. A
    uid inside a range maps to host_start plus its offset. A uid in no
    range maps to 65534, the overflow uid ("nobody").
    """
    raise NotImplementedError("stage 21")
