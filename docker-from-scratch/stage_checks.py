"""One focused acceptance check per Docker From Scratch stage.

Setup may use behaviour from earlier stages. Each assertion introduces only the
behaviour named by its stage.
"""

import copy
import json

import world as w

IMAGE_FS = {"app/main.py": b"print('v1')\n", "app/static/logo.txt": b"logo\n",
            "bin/sh": b"#!shell", "etc/os-release": b"ID=tiny\n",
            "etc/passwd": b"root:x:0:0\napp:x:1000:1000\n"}


def _raises(kind, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except kind:
        return True
    return False


# --- layers.py ----------------------------------------------------------------

def s01():
    from layers import whiteout_target
    assert whiteout_target("etc/passwd") is None, "An ordinary file removes nothing."
    assert whiteout_target("tmp/.wh.build.log") == ("delete", "tmp/build.log")
    assert whiteout_target(".wh.secret") == ("delete", "secret"), "At the top level, no slash."
    assert whiteout_target("a/b/.wh.c") == ("delete", "a/b/c")
    assert whiteout_target("var/cache/.wh..wh..opq") == ("opaque", "var/cache")
    assert whiteout_target(".wh..wh..opq") == ("opaque", ""), "Opaque at the root: directory ''."
    assert whiteout_target("docs/notes.wh.txt") is None, (
        "Only a name that starts with .wh. is a whiteout.")
    assert whiteout_target(".wh.dir/file") is None, (
        "Look at the last component only: this is a file inside a directory named .wh.dir.")


def s02():
    from layers import apply_layer
    base = dict(w.BASE)
    got = apply_layer(base, w.APP)
    assert got["app/main.py"] == b"print('v1')\n" and got["bin/sh"] == b"#!shell"
    assert got["etc/passwd"] == w.APP["etc/passwd"], "The upper layer's copy of a file wins."
    assert base == w.BASE, "Return a new filesystem; the one below is shared and never changes."
    cleaned = apply_layer(got, w.CLEANUP)
    assert cleaned == IMAGE_FS, (
        "tmp/build.log is deleted, everything under var/cache is hidden, and no whiteout "
        "entry is left in the result: %r" % (sorted(cleaned),))
    tree = {"d/a": b"1", "d/sub/b": b"2", "dd/c": b"3", "d": b"file-or-dir"}
    assert apply_layer(tree, {".wh.d": b""}) == {"dd/c": b"3"}, (
        "Deleting d removes d and everything under d/, but not dd/.")
    assert apply_layer({"conf/old": b"1", "conf/keep": b"2"},
                       {"conf/.wh..wh..opq": b"", "conf/new": b"3"}) == {"conf/new": b"3"}, (
        "An opaque directory hides what was below and keeps what this layer adds.")
    assert apply_layer({"conf/x": b"1", "confx": b"2"}, {"conf/.wh..wh..opq": b""}) == {
        "confx": b"2"}
    assert apply_layer({"a": b"1", "b/c": b"2"}, {".wh..wh..opq": b"", "z": b"9"}) == {"z": b"9"}
    assert apply_layer({"a": b"1"}, {".wh.missing": b""}) == {"a": b"1"}, (
        "A whiteout for something that is not there does nothing.")


def s03():
    from layers import flatten
    assert flatten([w.BASE, w.APP, w.CLEANUP]) == IMAGE_FS
    assert flatten([]) == {}
    assert flatten([w.BASE]) == w.BASE
    readd = flatten([w.BASE, {"tmp/.wh.build.log": b""}, {"tmp/build.log": b"again"}])
    assert readd["tmp/build.log"] == b"again", "Bottom first: a later layer can add it back."
    assert "tmp/build.log" in flatten([{"tmp/.wh.build.log": b""}, w.BASE]), (
        "Order matters: a whiteout below the file it names removes nothing.")


def s04():
    from layers import chain_ids
    a, b, c = w.digest(b"a"), w.digest(b"b"), w.digest(b"c")
    assert chain_ids([a]) == [a], "The first chain ID is the layer's own digest."
    second = w.digest(("%s %s" % (a, b)).encode("utf-8"))
    third = w.digest(("%s %s" % (second, c)).encode("utf-8"))
    assert chain_ids([a, b, c]) == [a, second, third], (
        "Each chain ID is digest(previous chain ID + ' ' + this digest).")
    assert chain_ids([b, a])[1] != chain_ids([a, b])[1], "The same layers in another order differ."
    assert chain_ids([a, c])[1] != chain_ids([b, c])[1], (
        "The same layer c on a different base has a different chain ID.")
    assert chain_ids([]) == []


def s05():
    from layers import apply_layer, diff_layer
    lower = dict(w.BASE)
    upper = dict(w.BASE, **{"etc/passwd": b"changed", "app/new.py": b"new"})
    del upper["tmp/build.log"]
    layer = diff_layer(lower, upper)
    assert layer == {"etc/passwd": b"changed", "app/new.py": b"new", "tmp/.wh.build.log": b""}, (
        "Changed and new files, plus a whiteout for the removed one. Unchanged files stay "
        "out: %r" % (sorted(layer),))
    assert apply_layer(lower, layer) == upper, "Applying the diff gives back the upper filesystem."
    assert diff_layer(lower, lower) == {}, "No change is an empty layer."
    assert diff_layer({"top": b"1"}, {}) == {".wh.top": b""}
    assert diff_layer({}, {"a/b": b"1"}) == {"a/b": b"1"}
    assert apply_layer(IMAGE_FS, diff_layer(IMAGE_FS, w.BASE)) == w.BASE


# --- overlay.py ---------------------------------------------------------------

def _mount():
    return {"lowers": [dict(w.BASE), dict(w.APP)], "upper": {}}


def s06():
    from overlay import read
    mount = _mount()
    assert read(mount, "bin/sh") == b"#!shell", "Fall through to the bottom lower."
    assert read(mount, "etc/passwd") == w.APP["etc/passwd"], "The top lower hides the one below."
    mount["upper"]["etc/passwd"] = b"mine"
    assert read(mount, "etc/passwd") == b"mine", "The upper directory wins over every lower."
    mount["upper"]["bin/sh"] = None
    assert _raises(FileNotFoundError, read, mount, "bin/sh"), (
        "None in the upper directory marks the path as deleted, even though a lower has it.")
    assert _raises(FileNotFoundError, read, mount, "no/such/file")
    mount["upper"]["empty"] = b""
    assert read(mount, "empty") == b"", "An empty file exists."


def s07():
    from overlay import read, write
    mount = _mount()
    shared = mount["lowers"]
    before = copy.deepcopy(shared)
    write(mount, "etc/passwd", b"edited")
    write(mount, "data/new", b"fresh")
    assert mount["upper"] == {"etc/passwd": b"edited", "data/new": b"fresh"}
    assert shared == before, (
        "The lowers are the image, shared by every container: a write never touches them.")
    assert read(mount, "etc/passwd") == b"edited" and read(mount, "data/new") == b"fresh"
    other = {"lowers": shared, "upper": {}}
    assert read(other, "etc/passwd") == w.APP["etc/passwd"], (
        "A second container on the same image does not see the first one's write.")
    mount["upper"]["bin/sh"] = None
    write(mount, "bin/sh", b"back")
    assert read(mount, "bin/sh") == b"back", "Writing a deleted path brings it back."


def s08():
    from overlay import read, remove, write
    mount = _mount()
    before = copy.deepcopy(mount["lowers"])
    remove(mount, "bin/sh")
    assert mount["upper"] == {"bin/sh": None}, (
        "The file is in a lower, which cannot change: mark it deleted in the upper directory.")
    assert mount["lowers"] == before and _raises(FileNotFoundError, read, mount, "bin/sh")
    write(mount, "scratch", b"x")
    remove(mount, "scratch")
    assert "scratch" not in mount["upper"], (
        "A file that exists only in the upper directory is simply dropped: no marker needed.")
    write(mount, "etc/passwd", b"edited")
    remove(mount, "etc/passwd")
    assert mount["upper"]["etc/passwd"] is None, (
        "Edited then removed: the lower copy must stay hidden.")
    assert _raises(FileNotFoundError, remove, mount, "bin/sh"), "It is already gone."
    assert _raises(FileNotFoundError, remove, mount, "never/was")


def s09():
    from overlay import listdir, remove, write
    mount = _mount()
    assert listdir(mount, "") == ["app", "bin", "etc", "tmp", "var"], listdir(mount, "")
    assert listdir(mount, "etc") == ["os-release", "passwd"], "Both lowers merged, each name once."
    assert listdir(mount, "app") == ["main.py", "static"], "A subdirectory is listed by its name."
    write(mount, "etc/hosts", b"h")
    remove(mount, "etc/os-release")
    assert listdir(mount, "etc") == ["hosts", "passwd"], "Upper files appear; deleted ones do not."
    remove(mount, "tmp/build.log")
    assert "tmp" not in listdir(mount, ""), "A directory with no visible file left is gone."
    assert listdir(mount, "nope") == []
    write(mount, "application", b"x")
    assert listdir(mount, "app") == ["main.py", "static"], (
        "'application' is not inside 'app': match whole path components.")


# --- image.py -----------------------------------------------------------------

DOCKERFILE = """# syntax=docker/dockerfile:1
FROM python:3.12-slim

  # dependencies first
copy requirements.txt /app/
RUN pip install -r /app/requirements.txt \\
    && rm -rf /root/.cache
COPY . /app
CMD ["python", "/app/main.py"]
"""

SOURCES = {"requirements.txt": b"flask\n", "main.py": b"print(1)\n", "lib/util.py": b"x = 1\n"}


def s10():
    from image import parse_dockerfile
    got = parse_dockerfile(DOCKERFILE)
    assert got == [("FROM", "python:3.12-slim"), ("COPY", "requirements.txt /app/"),
                   ("RUN", "pip install -r /app/requirements.txt && rm -rf /root/.cache"),
                   ("COPY", ". /app"), ("CMD", '["python", "/app/main.py"]')], got
    assert parse_dockerfile("") == [] and parse_dockerfile("\n\n# only a comment\n") == []
    assert parse_dockerfile("RUN echo '# not a comment'") == [("RUN", "echo '# not a comment'")], (
        "# starts a comment only at the beginning of a line.")
    assert parse_dockerfile("RUN a \\\n  b \\\n  c") == [("RUN", "a b c")], (
        "Several continuation lines join with single spaces.")
    assert parse_dockerfile("RUN a\\\nb") == [("RUN", "a b")], (
        "Only the backslash is dropped: with no space before it, 'a' keeps its last letter.")
    assert parse_dockerfile("EXPOSE 80") == [("EXPOSE", "80")]
    assert parse_dockerfile("WORKDIR    /app   ") == [("WORKDIR", "/app")]


def s11():
    from image import step_key
    run = ("RUN", "pip install -r requirements.txt")
    key = step_key("parent", run, SOURCES)
    assert key == w.digest(b"parent\nRUN pip install -r requirements.txt"), (
        "digest of parent key + newline + instruction + space + arguments.")
    assert step_key("parent", run, dict(SOURCES, **{"main.py": b"changed"})) == key, (
        "RUN does not look at your files: its key is the same whatever they contain.")
    assert step_key("other", run, SOURCES) != key, "The parent's key is part of the key."
    copy_all = ("COPY", ". /app")
    listing = "".join("%s\0%s\n" % (p, w.digest(SOURCES[p])) for p in sorted(SOURCES))
    assert step_key("p", copy_all, SOURCES) == w.digest(
        ("p\nCOPY . /app\n" + w.digest(listing.encode("utf-8"))).encode("utf-8")), (
        "COPY appends the digest of the copied files' listing.")
    assert step_key("p", copy_all, dict(SOURCES, **{"main.py": b"changed"})) != step_key(
        "p", copy_all, SOURCES), "COPY . changes when any file changes."
    one = ("COPY", "requirements.txt /app/")
    assert step_key("p", one, dict(SOURCES, **{"main.py": b"changed"})) == step_key(
        "p", one, SOURCES), "COPY of one file ignores every other file."
    assert step_key("p", one, dict(SOURCES, **{"requirements.txt": b"django\n"})) != step_key(
        "p", one, SOURCES)
    lib = ("ADD", "lib /app/lib")
    assert step_key("p", lib, dict(SOURCES, **{"lib/util.py": b"y"})) != step_key("p", lib, SOURCES)
    assert step_key("p", lib, dict(SOURCES, **{"library.py": b"y"})) == step_key("p", lib, SOURCES), (
        "A directory source covers what is under lib/, not everything starting with 'lib'.")


def s12():
    from image import build_plan, parse_dockerfile
    steps = parse_dockerfile(DOCKERFILE)
    cold = build_plan(steps, SOURCES, {})
    assert [status for status, _ in cold] == ["BUILD"] * 5
    cache = {key for _, key in cold}
    assert [s for s, _ in build_plan(steps, SOURCES, cache)] == ["CACHED"] * 5
    edited = dict(SOURCES, **{"main.py": b"print(2)\n"})
    assert [s for s, _ in build_plan(steps, edited, cache)] == [
        "CACHED", "CACHED", "CACHED", "BUILD", "BUILD"], (
        "A code change misses at COPY . and everything after it. The pip install above it "
        "stays cached, which is why requirements are copied first.")
    deps = dict(SOURCES, **{"requirements.txt": b"django\n"})
    assert [s for s, _ in build_plan(steps, deps, cache)] == [
        "CACHED", "BUILD", "BUILD", "BUILD", "BUILD"]
    bad_order = [steps[0], steps[3], steps[2], steps[4]]
    warm = {key for _, key in build_plan(bad_order, SOURCES, {})}
    assert [s for s, _ in build_plan(bad_order, edited, warm)] == [
        "CACHED", "BUILD", "BUILD", "BUILD"], (
        "With COPY . before the install, every code change reinstalls the dependencies.")
    holed = cache - {cold[1][1]}
    assert [s for s, _ in build_plan(steps, SOURCES, holed)] == [
        "CACHED", "BUILD", "BUILD", "BUILD", "BUILD"], (
        "After the first miss everything is rebuilt, even steps whose key is in the cache.")
    assert build_plan([], SOURCES, cache) == []


def s13():
    from image import make_manifest
    config, one, two = b'{"cmd":["sh"]}', w.pack(w.BASE), w.pack(w.APP)
    got = make_manifest(config, [one, two])
    assert got == {"schemaVersion": 2,
                   "config": {"digest": w.digest(config), "size": len(config)},
                   "layers": [{"digest": w.digest(one), "size": len(one)},
                              {"digest": w.digest(two), "size": len(two)}]}, got
    assert make_manifest(config, [two, one])["layers"][0]["digest"] == w.digest(two), (
        "Layer order is part of the image.")
    assert make_manifest(config, [])["layers"] == []


def _published():
    reg = w.registry()
    top = w.publish(reg, "app:1", b'{"cmd":["sh"]}', [w.BASE, w.APP, w.CLEANUP])
    return reg, top


def s14():
    from image import pull
    reg, top = _published()
    store = {}
    got = pull(reg, "app:1", store)
    manifest = json.loads(reg["blobs"][top])
    want = [top, manifest["config"]["digest"]] + [l["digest"] for l in manifest["layers"]]
    assert got == want, "Manifest, config, then layers in order: %r" % (got,)
    assert all(store[name] == reg["blobs"][name] for name in want) and len(store) == 5
    assert pull(reg, "app:1", store) == [], "Everything is already local: download nothing."
    w.publish(reg, "app:2", b'{"cmd":["sh"]}', [w.BASE, w.APP, {"app/main.py": b"print('v2')\n"}])
    second = pull(reg, "app:2", store)
    assert len(second) == 2, (
        "app:2 shares the config and two layers with app:1: only its manifest and its one "
        "new layer are fetched. Got %d" % len(second))
    assert _raises(LookupError, pull, reg, "app:missing", store)

    reg, top = _published()
    layer = json.loads(reg["blobs"][top])["layers"][1]["digest"]
    reg["blobs"][layer] = reg["blobs"][layer].replace(b"7072", b"7073")
    store = {}
    assert _raises(ValueError, pull, reg, "app:1", store), (
        "The registry served different bytes under that digest: refuse them.")
    assert layer not in store, "A blob that fails its check is never stored."

    reg, top = _published()
    manifest = json.loads(reg["blobs"][top])
    manifest["layers"][0]["size"] += 1
    forged = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    reg["blobs"][w.digest(forged)] = forged
    reg["tags"]["app:1"] = w.digest(forged)
    assert _raises(ValueError, pull, reg, "app:1", {}), "A layer whose size is wrong is refused."

    reg, top = _published()
    reg["blobs"][top] = reg["blobs"][top] + b" "
    assert _raises(ValueError, pull, reg, "app:1", {}), "The manifest is checked by digest too."


# --- namespaces.py ------------------------------------------------------------

def _procs():
    return [w.proc(1, 0, cmd="init"), w.proc(50, 1, cmd="dockerd"),
            w.proc(4000, 50, "c1", 1, "tini"), w.proc(4001, 4000, "c1", 7, "app"),
            w.proc(4002, 4001, "c1", 8, "worker"), w.proc(4003, 4001, "c1", 9, "worker"),
            w.proc(5000, 50, "c2", 1, "nginx"), w.proc(60, 1, cmd="sshd"),
            w.proc(61, 60, cmd="bash")]


def s15():
    from namespaces import ps
    assert ps(_procs(), "c1") == [(1, "tini"), (7, "app"), (8, "worker"), (9, "worker")], (
        "Inside c1 only its own processes exist, numbered from 1.")
    assert ps(_procs(), "c2") == [(1, "nginx")]
    assert ps(_procs(), "host") == [(1, "init"), (50, "dockerd"), (60, "sshd"), (61, "bash"),
                                    (4000, "tini"), (4001, "app"), (4002, "worker"),
                                    (4003, "worker"), (5000, "nginx")], (
        "The host sees every process, containers included, by host pid.")
    assert ps(_procs(), "c9") == []


def s16():
    from namespaces import reparent
    procs = _procs()
    before = copy.deepcopy(procs)
    got = reparent(procs, 4001)
    assert [p["pid"] for p in got] == [1, 50, 4000, 4002, 4003, 5000, 60, 61]
    assert [p["ppid"] for p in got if p["pid"] in (4002, 4003)] == [4000, 4000], (
        "The orphans go to the init of the namespace their parent was in (host pid "
        "4000), not to the host's pid 1.")
    assert procs == before, "Return a new list; do not modify the processes passed in."
    assert [p["ppid"] for p in got if p["pid"] in (50, 4000, 5000, 61)] == [1, 50, 50, 60], (
        "Only the children of the exiting process get a new parent.")
    got = reparent(procs, 60)
    assert next(p for p in got if p["pid"] == 61)["ppid"] == 1, "On the host, init is pid 1."
    got = reparent(procs, 50)
    assert [p["ppid"] for p in got if p["pid"] in (4000, 5000)] == [1, 1], (
        "dockerd lived in the host namespace, so its children go to the host's init, even "
        "though they are the inits of their own namespaces.")
    assert len(reparent(procs, 4003)) == len(procs) - 1


def s17():
    from namespaces import exit_process
    procs = _procs()
    got = exit_process(procs, 4000)
    assert [p["pid"] for p in got] == [1, 50, 5000, 60, 61], (
        "PID 1 of c1 exited: the kernel kills every process in that namespace.")
    got = exit_process(procs, 4001)
    assert [p["pid"] for p in got] == [1, 50, 4000, 4002, 4003, 5000, 60, 61]
    assert all(p["ppid"] == 4000 for p in got if p["pid"] in (4002, 4003)), (
        "An ordinary exit: the children are reparented.")
    got = exit_process(procs, 5000)
    assert all(p["ns"] != "c2" for p in got) and len(got) == len(procs) - 1
    got = exit_process(procs, 60)
    assert next(p for p in got if p["pid"] == 61)["ppid"] == 1 and len(got) == len(procs) - 1


def s18():
    from namespaces import mount_order
    mounts = [{"path": "/data/cache"}, {"path": "/proc"}, {"path": "/"}, {"path": "/data"},
              {"path": "/app/config/secrets"}, {"path": "/app"}]
    assert [m["path"] for m in mount_order(mounts)] == [
        "/", "/app", "/data", "/proc", "/data/cache", "/app/config/secrets"], (
        "Fewer components first, then by path: %r" % ([m["path"] for m in mount_order(mounts)],))
    assert mount_order([]) == []
    keep = [{"path": "/b", "type": "volume"}, {"path": "/a", "type": "proc"}]
    assert mount_order(keep) == [{"path": "/a", "type": "proc"}, {"path": "/b", "type": "volume"}], (
        "Return the mount dicts, whole.")
    assert [m["path"] for m in mount_order([{"path": "/zz"}, {"path": "/a/b"}])] == ["/zz", "/a/b"], (
        "Depth comes before the alphabet.")


def s19():
    from namespaces import find_mount
    mounts = [{"path": "/", "type": "overlay"}, {"path": "/data", "type": "volume"},
              {"path": "/data/cache", "type": "tmpfs"}, {"path": "/proc", "type": "proc"}]
    assert find_mount(mounts, "/etc/passwd")["type"] == "overlay"
    assert find_mount(mounts, "/data/db/file")["type"] == "volume"
    assert find_mount(mounts, "/data/cache/x")["type"] == "tmpfs", "The deepest mount wins."
    assert find_mount(mounts, "/data")["type"] == "volume", "A mount point is served by itself."
    assert find_mount(mounts, "/database/file")["type"] == "overlay", (
        "/database is not under /data: compare whole components, not string prefixes.")
    assert find_mount(mounts, "/")["type"] == "overlay"
    assert find_mount(list(reversed(mounts)), "/data/cache/x")["type"] == "tmpfs", (
        "Whatever order the table is in.")
    assert _raises(LookupError, find_mount, mounts[1:], "/etc/passwd")


def s20():
    from namespaces import parse_publish
    assert parse_publish("8080:80") == {"host_ip": "0.0.0.0", "host_port": 8080,
                                        "container_port": 80, "proto": "tcp"}, (
        "host:container. The host port comes first.")
    assert parse_publish("127.0.0.1:8080:80") == {"host_ip": "127.0.0.1", "host_port": 8080,
                                                  "container_port": 80, "proto": "tcp"}
    assert parse_publish("53:53/udp")["proto"] == "udp"
    assert parse_publish("80") == {"host_ip": "0.0.0.0", "host_port": None,
                                   "container_port": 80, "proto": "tcp"}, (
        "A lone port is the container's; the host port is chosen later.")
    assert parse_publish("80/tcp")["container_port"] == 80
    assert parse_publish("65535:1")["host_port"] == 65535
    for bad in ("0:80", "8080:65536", "80/sctp", "1:2:3:4", "8080:", ":80", "70000"):
        assert _raises(ValueError, parse_publish, bad), "%r is not a valid publish spec." % bad


def s21():
    from namespaces import map_uid
    uid_map = [(0, 100000, 65536)]
    assert map_uid(uid_map, 0) == 100000, (
        "Root inside the container is an unprivileged uid on the host.")
    assert map_uid(uid_map, 1000) == 101000 and map_uid(uid_map, 65535) == 165535
    assert map_uid(uid_map, 65536) == 65534, "Outside every range: the overflow uid, nobody."
    two = [(0, 1000, 1), (1, 100000, 1000)]
    assert map_uid(two, 0) == 1000 and map_uid(two, 1) == 100000 and map_uid(two, 1000) == 100999
    assert map_uid(two, 1001) == 65534
    assert map_uid([], 0) == 65534
    assert map_uid([(1000, 5000, 10)], 999) == 65534 and map_uid([(1000, 5000, 10)], 1009) == 5009


# --- cgroups.py ---------------------------------------------------------------

def s22():
    from cgroups import cpu_quota
    assert cpu_quota("1") == 100000 and cpu_quota("0.5") == 50000 and cpu_quota("1.5") == 150000
    assert cpu_quota("2", period=50000) == 100000
    assert cpu_quota("0.1") == 10000 and isinstance(cpu_quota("0.1"), int), "Exact, and an int."
    assert cpu_quota("0.000015") == 1, "Rounded down to a whole microsecond."
    for bad in ("0", "-1", "abc", ""):
        assert _raises(ValueError, cpu_quota, bad), "%r is not a positive number." % bad


def s23():
    from cgroups import throttle
    assert throttle([30, 40, 50], 50) == ([30, 40, 50], 0), "Within the quota: never paused."
    assert throttle([80, 0, 0], 50) == ([50, 30, 0], 1), (
        "80ms of work on a 50ms quota: 50 now, the other 30 next period. One period was "
        "throttled, and the request took an extra period of wall time.")
    assert throttle([60, 60, 60, 0], 50) == ([50, 50, 50, 30], 3), (
        "The backlog grows by 10 each period and is paid off at the end: %r"
        % (throttle([60, 60, 60, 0], 50),))
    assert throttle([100, 100], 50) == ([50, 50], 2), "Work still queued at the end is just late."
    assert throttle([51, 0], 50) == ([50, 1], 1), "One unit left over is still throttled."
    assert throttle([], 50) == ([], 0)
    assert throttle([50], 50) == ([50], 0), "Using the quota exactly is not being throttled."


def _groups():
    return {"docker": {"parent": None, "limit": 1000, "usage": 300},
            "web": {"parent": "docker", "limit": 500, "usage": 300},
            "db": {"parent": "docker", "limit": None, "usage": 0}}


def s24():
    from cgroups import charge
    groups = _groups()
    charge(groups, "web", 200)
    assert groups["web"]["usage"] == 500 and groups["docker"]["usage"] == 500, (
        "Charged to the group and to every group above it. Reaching the limit exactly is allowed.")
    before = copy.deepcopy(groups)
    assert _raises(w.OutOfMemory, charge, groups, "web", 1), "One byte over web's limit."
    assert groups == before, "A charge that does not fit changes nothing, anywhere."
    charge(groups, "db", 500)
    assert groups["db"]["usage"] == 500 and groups["docker"]["usage"] == 1000
    before = copy.deepcopy(groups)
    try:
        charge(groups, "db", 1)
        raise AssertionError("db has no limit of its own, but its parent is full: OutOfMemory.")
    except w.OutOfMemory as exc:
        assert str(exc) == "docker", "Name the group whose limit was hit: %r" % str(exc)
    assert groups == before, "Nothing charged to db when the parent refused."
    groups = _groups()
    groups["docker"]["usage"] = 1000
    try:
        charge(groups, "web", 300)
    except w.OutOfMemory as exc:
        assert str(exc) == "web", "The first group over its limit on the way up: %r" % str(exc)


def s25():
    from cgroups import oom_victim
    procs = [{"pid": 10, "rss": 100, "oom_score_adj": 0},
             {"pid": 11, "rss": 600, "oom_score_adj": 0},
             {"pid": 12, "rss": 300, "oom_score_adj": 0}]
    assert oom_victim(procs, 1000) == 11, "The process using the most memory."
    procs[2]["oom_score_adj"] = 500
    assert oom_victim(procs, 1000) == 12, "300 + 500 beats 600: the adjustment is added."
    procs[1]["oom_score_adj"] = -1000
    procs[2]["oom_score_adj"] = 0
    assert oom_victim(procs, 1000) == 12, "-1000 means never: the next one dies."
    tie = [{"pid": 30, "rss": 500, "oom_score_adj": 0}, {"pid": 20, "rss": 500, "oom_score_adj": 0}]
    assert oom_victim(tie, 1000) == 20, "On a tie, the lowest pid."
    assert oom_victim(list(reversed(tie)), 1000) == 20, "In whatever order they are listed."
    full = [{"pid": 1, "rss": 0, "oom_score_adj": 1000}, {"pid": 2, "rss": 1000, "oom_score_adj": 0}]
    assert oom_victim(full, 1000) == 1 and oom_victim(list(reversed(full)), 1000) == 1, (
        "Using the whole limit scores exactly 1000, the same as an adjustment of 1000.")
    full[0]["pid"] = 3
    assert oom_victim(full, 1000) == 2
    assert oom_victim([{"pid": 1, "rss": 999, "oom_score_adj": -1000}], 1000) is None
    assert oom_victim([], 1000) is None
    close = [{"pid": 1, "rss": 1999, "oom_score_adj": 0}, {"pid": 2, "rss": 1001, "oom_score_adj": 1}]
    assert oom_victim(close, 4000) == 1, (
        "rss * 1000 // limit: 499 against 250 + 1. Floor the division, then add.")
    assert oom_victim([{"pid": 5, "rss": 0, "oom_score_adj": -999}], 1000) == 5, (
        "A negative score can still be the highest one there is.")


# --- security.py --------------------------------------------------------------

def s26():
    from security import effective_caps
    assert effective_caps([], []) == sorted(w.DEFAULT_CAPS)
    assert effective_caps([], ["ALL"]) == [], "Drop everything."
    assert effective_caps(["NET_BIND_SERVICE"], ["ALL"]) == ["NET_BIND_SERVICE"], (
        "Drop ALL and add back the one you need.")
    got = effective_caps(["SYS_ADMIN"], ["NET_RAW"])
    assert "SYS_ADMIN" in got and "NET_RAW" not in got and len(got) == len(w.DEFAULT_CAPS)
    assert effective_caps(["ALL"], []) == sorted(w.ALL_CAPS)
    assert effective_caps(["ALL"], ["SYS_ADMIN"]) == sorted(set(w.ALL_CAPS) - {"SYS_ADMIN"})
    assert "CHOWN" not in effective_caps(["CHOWN"], ["CHOWN"]), (
        "Named in both lists: the drop wins.")
    assert effective_caps(["ALL"], ["ALL"]) == sorted(w.ALL_CAPS), (
        "With ALL in add, an ALL in drop names no real capability.")
    assert _raises(ValueError, effective_caps, ["SYS_ADMN"], []), "A typo is an error."
    assert _raises(ValueError, effective_caps, [], ["net_raw"]), "Names are upper-case."


def s27():
    from security import permitted
    root = {"caps": sorted(w.DEFAULT_CAPS), "privileged": False, "user": 0}
    assert permitted(root, "bind", 80), "The default set has NET_BIND_SERVICE."
    assert permitted(root, "chown") and permitted(root, "raw_socket")
    assert not permitted(root, "mount"), (
        "Root in a default container cannot mount: SYS_ADMIN is not in the default set.")
    assert not permitted(root, "load_module") and not permitted(root, "set_time")
    app = dict(root, user=1000)
    assert not permitted(app, "bind", 80), (
        "A non-root user holds none of the container's capabilities: port 80 is refused.")
    assert permitted(app, "bind", 8080) and permitted(app, "bind", 1024), (
        "Ports from 1024 up need no capability.")
    assert not permitted(app, "bind", 1023) and not permitted(app, "chown")
    locked = {"caps": [], "privileged": False, "user": 0}
    assert not permitted(locked, "bind", 443) and not permitted(locked, "chown")
    wide = {"caps": [], "privileged": True, "user": 1000}
    assert permitted(wide, "mount") and permitted(wide, "load_module") and permitted(wide, "bind", 80), (
        "--privileged gives everything back, to any user.")


# --- runtime.py ---------------------------------------------------------------

def s28():
    from runtime import health_status
    T, F = True, False
    assert health_status([], 30, 10, 3) == "starting"
    assert health_status([F, F, F], 30, 10, 3) == "starting", (
        "Failures inside the start period (seconds 10, 20, 30) are not counted.")
    assert health_status([F, F, F, F, F], 30, 10, 3) == "starting", "Two counted failures so far."
    assert health_status([F, F, F, F, F, F], 30, 10, 3) == "unhealthy", "Three in a row after it."
    assert health_status([F, T], 30, 10, 3) == "healthy"
    assert health_status([T, F, F], 30, 10, 3) == "healthy", (
        "Once healthy, two failures are below retries.")
    assert health_status([T, F, F, F], 60, 10, 3) == "unhealthy", (
        "After the first success the start period no longer protects it.")
    assert health_status([T, F, F, T, F, F], 0, 10, 3) == "healthy", "A success resets the count."
    assert health_status([T, F, F, F, T], 0, 10, 3) == "healthy", "It can recover."
    assert health_status([F], 0, 10, 1) == "unhealthy"
    assert health_status([F, F, F], 25, 10, 2) == "starting", (
        "Seconds 10 and 20 are inside a 25s start period; only the check at 30 counts.")


def s29():
    from runtime import should_restart
    assert not should_restart("no", 1, 0, False)
    assert should_restart("always", 0, 0, False) and should_restart("always", 1, 9, False)
    assert should_restart("unless-stopped", 0, 0, False)
    assert should_restart("on-failure", 1, 99, False)
    assert not should_restart("on-failure", 0, 0, False), "A clean exit is not a failure."
    assert should_restart("on-failure:3", 1, 2, False)
    assert not should_restart("on-failure:3", 1, 3, False), "Three restarts were the limit."
    assert not should_restart("on-failure:3", 0, 0, False)
    for policy in ("always", "unless-stopped", "on-failure", "on-failure:3"):
        assert not should_restart(policy, 1, 0, True), (
            "%s: a container the user stopped stays stopped." % policy)
    assert should_restart("on-failure", 137, 0, False), "Killed (137) is a failure."
    for bad in ("sometimes", "always:3", ""):
        assert _raises(ValueError, should_restart, bad, 1, 0, False), "%r is not a policy." % bad


def s30():
    from runtime import stop_exit_code
    assert stop_exit_code(True, True, 2) == 0, "A handler and a quick shutdown: a clean exit."
    assert stop_exit_code(True, True, 10) == 0, "Exactly the grace period is in time."
    assert stop_exit_code(True, True, 11) == 137, "Too slow: SIGKILL, 128 + 9."
    assert stop_exit_code(False, False, 0) == 143, (
        "An ordinary process with no handler dies of SIGTERM: 128 + 15.")
    assert stop_exit_code(True, False, 0) == 137, (
        "PID 1 with no handler ignores SIGTERM, waits out the grace period and is killed. "
        "This is the ten-second docker stop.")
    assert stop_exit_code(False, True, 30, grace=60) == 0
    assert stop_exit_code(False, True, 30, grace=5) == 137


def s31():
    from image import pull
    from overlay import read, write
    from runtime import create_container
    reg, top = _published()
    store = {}
    pull(reg, "app:1", store)
    host = w.host()
    spec = {"name": "web", "cpus": "0.5", "memory": 512, "ports": ["8080:80"],
            "volumes": ["/data/cache", "/data"], "cap_add": ["NET_BIND_SERVICE"],
            "cap_drop": ["ALL"]}
    web = create_container(host, store, top, spec)
    assert web["name"] == "web" and host["containers"]["web"] is web
    assert web["mount"]["upper"] == {} and web["mount"]["lowers"] == [IMAGE_FS], (
        "The root filesystem is the image's layers flattened, under an empty upper directory.")
    assert [m["path"] for m in web["mounts"]] == ["/", "/data", "/proc", "/data/cache"]
    assert web["mounts"][0] == {"path": "/", "type": "overlay"} and (
        web["mounts"][1] == {"path": "/data", "type": "volume"})
    assert web["caps"] == ["NET_BIND_SERVICE"] and web["cpu_quota"] == 50000
    assert web["ports"] == [{"host_ip": "0.0.0.0", "host_port": 8080, "container_port": 80,
                             "proto": "tcp"}]
    assert web["pid"] == 100 and host["next_pid"] == 101
    assert host["processes"][-1] == {"pid": 100, "ppid": 1, "ns": "web", "nspid": 1, "cmd": "app"}, (
        "The container's process is PID 1 of its own namespace.")
    assert host["groups"]["web"] == {"parent": "docker", "limit": 512, "usage": 0}

    api = create_container(host, store, top, dict(spec, name="api", ports=["8081:80", "9000"]))
    assert api["mount"]["lowers"][0] is web["mount"]["lowers"][0], (
        "Two containers of one image share the same root filesystem object: build it once.")
    assert len(host["rootfs"]) == 1
    write(web["mount"], "etc/passwd", b"hacked")
    assert read(api["mount"], "etc/passwd") == IMAGE_FS["etc/passwd"], (
        "A write in one container is invisible in the other.")
    assert api["pid"] == 101 and api["ports"][1]["host_port"] is None

    before = copy.deepcopy(host)
    clash = dict(spec, name="dup", ports=["9090:80", "8080:8080"])
    assert _raises(ValueError, create_container, host, store, top, clash), (
        "Host port 8080 is already published by web.")
    assert host == before, "A refused container leaves no process, cgroup or record behind."
    udp = create_container(host, store, top, dict(spec, name="dns", ports=["8080:53/udp"]))
    assert udp["pid"] == 102, "The same port number on another protocol is free."
    free = create_container(host, store, top, dict(spec, name="a", ports=["80"]))
    more = create_container(host, store, top, dict(spec, name="b", ports=["80"]))
    assert free["pid"] == 103 and more["pid"] == 104, (
        "Two containers that both ask for any free host port do not clash.")

    w.publish(reg, "app:2", b"{}", [w.BASE, w.APP])
    pull(reg, "app:2", store)
    other = create_container(host, store, reg["tags"]["app:2"], dict(spec, name="v2", ports=[]))
    assert len(host["rootfs"]) == 2 and "tmp/build.log" in other["mount"]["lowers"][0], (
        "A different stack of layers is a different root filesystem.")
    w.publish(reg, "app:3", b"{}", [w.BASE, w.APP, {"extra": b"1"}])
    pull(reg, "app:3", store)
    third = create_container(host, store, reg["tags"]["app:3"], dict(spec, name="v3", ports=[]))
    assert len(host["rootfs"]) == 3 and third["mount"]["lowers"][0]["extra"] == b"1", (
        "Key the shared filesystem by the LAST chain ID: app:3 differs from app:1 only in "
        "its top layer.")


CHECKS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16,
          s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31]
