"""Image layers: a filesystem stored as a stack of changes.

An image is not one big archive. It is a list of layers, each holding only
what changed since the one below. Ten images built on the same base share
that base on disk and over the network, which is why pulls are fast and
why deleting a file in a later layer does not make the image smaller.

DESIGN DECISION — how does a layer delete a file?
A layer can only add entries, so deletion is an entry too: an empty file
named ".wh.<name>" (a whiteout). The file below is still in its own layer,
byte for byte. A secret removed in a later layer is still in the image.
"""

from world import digest

WH = ".wh."
OPQ = ".wh..wh..opq"


def whiteout_target(path):
    """What a layer entry removes, or None for an ordinary file.

    "tmp/.wh.build.log" is ("delete", "tmp/build.log"). An entry whose name
    is ".wh..wh..opq" is ("opaque", its directory): "var/cache/.wh..wh..opq"
    is ("opaque", "var/cache"). At the top level the directory is "".
    """
    head, _, name = path.rpartition("/")
    if name == OPQ:
        return ("opaque", head)
    if name.startswith(WH):
        return ("delete", (head + "/" if head else "") + name[len(WH):])
    return None


def apply_layer(fs, layer):
    """A new filesystem: the layer applied on top of fs.

    First the removals: "delete" removes that path and everything under it;
    "opaque" removes everything under the directory but not what this layer
    itself puts there. Then every ordinary file of the layer is written.
    Whiteout entries never appear in the result. fs is not modified.
    """
    result = dict(fs)
    for path in layer:
        target = whiteout_target(path)
        if target is None:
            continue
        kind, name = target
        prefix = name + "/" if name else ""
        for existing in list(result):
            if existing.startswith(prefix) or (kind == "delete" and existing == name):
                del result[existing]
    for path, content in layer.items():
        if whiteout_target(path) is None:
            result[path] = content
    return result


def flatten(layers):
    """The filesystem a container sees: every layer applied, bottom first."""
    result = {}
    for layer in layers:
        result = apply_layer(result, layer)
    return result


def chain_ids(diff_ids):
    """The chain ID of each layer, given each layer's own digest.

    The first chain ID is the first digest. Each later one is
    digest(previous chain ID + " " + this layer's digest), as UTF-8. A
    chain ID names a layer together with everything below it, so the same
    layer on a different base is a different thing on disk.
    """
    result = []
    for item in diff_ids:
        result.append(item if not result else
                      digest(("%s %s" % (result[-1], item)).encode("utf-8")))
    return result


def diff_layer(lower, upper):
    """The layer that turns the filesystem `lower` into `upper`.

    It holds every file that is new or changed in upper, and a whiteout
    entry (empty bytes) for every path of lower that upper no longer has.
    Unchanged files are left out: that is what makes a layer small.
    """
    layer = {path: content for path, content in upper.items() if lower.get(path) != content}
    for path in lower:
        if path not in upper:
            head, _, name = path.rpartition("/")
            layer[(head + "/" if head else "") + WH + name] = b""
    return layer
