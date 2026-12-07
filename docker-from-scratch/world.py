"""The provided pieces of a container host. Nothing here is an exercise.

    digest()      "sha256:..." of some bytes
    pack/unpack   a layer as bytes and back
    publish()     put an image into a registry: config, layers, manifest, tag
    BASE, APP, CLEANUP   three small layers that make one image
    ALL_CAPS, DEFAULT_CAPS, REQUIRES   Linux capabilities and what needs them
    host()        an empty container host
    OutOfMemory   raised when a memory charge does not fit

A filesystem is a dict {path: bytes} with paths like "etc/passwd": no
leading slash, and directories exist only because files are in them. A
layer is the same kind of dict, where a file named ".wh.<name>" deletes
<name> below it and ".wh..wh..opq" hides everything below its directory.
"""

import hashlib
import json


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def pack(layer):
    """A layer as deterministic bytes (stands in for a tar archive)."""
    return json.dumps({path: content.hex() for path, content in sorted(layer.items())},
                      separators=(",", ":")).encode("utf-8")


def unpack(blob):
    return {path: bytes.fromhex(content) for path, content in json.loads(blob).items()}


BASE = {"bin/sh": b"#!shell", "etc/passwd": b"root:x:0:0\n", "etc/os-release": b"ID=tiny\n",
        "tmp/build.log": b"base build\n", "var/cache/pkg/index": b"pkgs\n"}
APP = {"app/main.py": b"print('v1')\n", "app/static/logo.txt": b"logo\n",
       "etc/passwd": b"root:x:0:0\napp:x:1000:1000\n"}
CLEANUP = {"tmp/.wh.build.log": b"", "var/cache/.wh..wh..opq": b""}

ALL_CAPS = ["AUDIT_WRITE", "CHOWN", "DAC_OVERRIDE", "FOWNER", "FSETID", "KILL", "MKNOD",
            "NET_ADMIN", "NET_BIND_SERVICE", "NET_RAW", "SETFCAP", "SETGID", "SETPCAP",
            "SETUID", "SYS_ADMIN", "SYS_CHROOT", "SYS_MODULE", "SYS_PTRACE", "SYS_TIME"]
DEFAULT_CAPS = ["AUDIT_WRITE", "CHOWN", "DAC_OVERRIDE", "FOWNER", "FSETID", "KILL", "MKNOD",
                "NET_BIND_SERVICE", "NET_RAW", "SETFCAP", "SETGID", "SETPCAP", "SETUID",
                "SYS_CHROOT"]
REQUIRES = {"chown": "CHOWN", "mount": "SYS_ADMIN", "ptrace": "SYS_PTRACE",
            "raw_socket": "NET_RAW", "set_time": "SYS_TIME", "load_module": "SYS_MODULE",
            "net_config": "NET_ADMIN"}


class OutOfMemory(Exception):
    """A memory charge did not fit in a cgroup's limit."""


def registry():
    return {"tags": {}, "blobs": {}}


def publish(reg, ref, config, layers):
    """Push an image. Returns the manifest's digest."""
    blobs = [pack(layer) for layer in layers]
    for blob in [config] + blobs:
        reg["blobs"][digest(blob)] = blob
    manifest = json.dumps({
        "schemaVersion": 2,
        "config": {"digest": digest(config), "size": len(config)},
        "layers": [{"digest": digest(blob), "size": len(blob)} for blob in blobs],
    }, sort_keys=True, separators=(",", ":")).encode("utf-8")
    reg["blobs"][digest(manifest)] = manifest
    reg["tags"][ref] = digest(manifest)
    return digest(manifest)


def proc(pid, ppid, ns="host", nspid=None, cmd="proc"):
    return {"pid": pid, "ppid": ppid, "ns": ns, "nspid": pid if nspid is None else nspid,
            "cmd": cmd}


def host():
    """A container host with only its own init running."""
    return {"rootfs": {}, "containers": {}, "next_pid": 100,
            "processes": [proc(1, 0, cmd="init"), proc(50, 1, cmd="dockerd")],
            "groups": {"docker": {"parent": None, "limit": None, "usage": 0}}}
