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
    if ns == "host":
        return sorted((item["pid"], item["cmd"]) for item in processes)
    return sorted((item["nspid"], item["cmd"]) for item in processes if item["ns"] == ns)


def reparent(processes, pid):
    """The process list after `pid` exits, its children handed to init.

    Remove the process with that host pid. Each of its children gets a new
    ppid: the host pid of the init of the namespace the exiting process was
    in, which is the process with nspid 1 there. The input list and its
    dicts are not modified.
    """
    gone = next(item for item in processes if item["pid"] == pid)
    reaper = next(item["pid"] for item in processes
                  if item["ns"] == gone["ns"] and item["nspid"] == 1)
    result = []
    for item in processes:
        if item["pid"] == pid:
            continue
        if item["ppid"] == pid:
            item = dict(item, ppid=reaper)
        result.append(item)
    return result


def exit_process(processes, pid):
    """The process list after `pid` exits, whatever it was.

    If it was the init (nspid 1) of a namespace other than "host", the
    kernel kills every process in that namespace: remove them all.
    Otherwise it is an ordinary exit: reparent its children.
    """
    gone = next(item for item in processes if item["pid"] == pid)
    if gone["nspid"] == 1 and gone["ns"] != "host":
        return [item for item in processes if item["ns"] != gone["ns"]]
    return reparent(processes, pid)


def _parts(path):
    return [part for part in path.split("/") if part]


def mount_order(mounts):
    """The mounts sorted so a parent is always mounted before its child.

    Each mount is a dict with a "path". Sort by the number of path
    components ("/" has none), then by path. Mounting /data/cache before
    /data would hide it.
    """
    return sorted(mounts, key=lambda item: (len(_parts(item["path"])), item["path"]))


def find_mount(mounts, path):
    """The mount that serves a path: the deepest mount point at or above it.

    Compare whole components: /database is not under /data. _parts() is
    provided. Raise LookupError when no mount covers the path.
    """
    wanted = _parts(path)
    best = None
    for item in mounts:
        point = _parts(item["path"])
        if wanted[:len(point)] == point and (best is None or len(point) > best[0]):
            best = (len(point), item)
    if best is None:
        raise LookupError("no mount for %s" % path)
    return best[1]


def parse_publish(spec):
    """A -p option as {"host_ip", "host_port", "container_port", "proto"}.

    "8080:80" publishes host port 8080 to container port 80: host first.
    "127.0.0.1:8080:80" adds the address to listen on (default "0.0.0.0").
    "80" alone means any free host port: host_port is None. A "/udp" or
    "/tcp" suffix sets the protocol (default "tcp"). Raise ValueError for a
    port outside 1 to 65535 or a protocol other than those two.
    """
    body, _, proto = spec.partition("/")
    proto = proto or "tcp"
    if proto not in ("tcp", "udp"):
        raise ValueError("unknown protocol %r" % proto)
    parts = body.split(":")
    if len(parts) > 3 or not all(part for part in parts):
        raise ValueError("bad publish spec %r" % spec)
    host_ip = parts[0] if len(parts) == 3 else "0.0.0.0"
    ports = [int(part) for part in parts[-2:]] if len(parts) > 1 else [None, int(parts[0])]
    for port in ports:
        if port is not None and not 1 <= port <= 65535:
            raise ValueError("port %d out of range" % port)
    return {"host_ip": host_ip, "host_port": ports[0], "container_port": ports[1],
            "proto": proto}


def map_uid(uid_map, uid):
    """The host uid behind a uid inside a user namespace.

    uid_map is a list of (container_start, host_start, length) ranges. A
    uid inside a range maps to host_start plus its offset. A uid in no
    range maps to 65534, the overflow uid ("nobody").
    """
    for inside, outside, length in uid_map:
        if inside <= uid < inside + length:
            return outside + (uid - inside)
    return 65534
