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
    raise NotImplementedError("stage 1")


def apply_layer(fs, layer):
    """A new filesystem: the layer applied on top of fs.

    First the removals: "delete" removes that path and everything under it;
    "opaque" removes everything under the directory but not what this layer
    itself puts there. Then every ordinary file of the layer is written.
    Whiteout entries never appear in the result. fs is not modified.
    """
    raise NotImplementedError("stage 2")


def flatten(layers):
    """The filesystem a container sees: every layer applied, bottom first."""
    raise NotImplementedError("stage 3")


def chain_ids(diff_ids):
    """The chain ID of each layer, given each layer's own digest.

    The first chain ID is the first digest. Each later one is
    digest(previous chain ID + " " + this layer's digest), as UTF-8. A
    chain ID names a layer together with everything below it, so the same
    layer on a different base is a different thing on disk.
    """
    raise NotImplementedError("stage 4")


def diff_layer(lower, upper):
    """The layer that turns the filesystem `lower` into `upper`.

    It holds every file that is new or changed in upper, and a whiteout
    entry (empty bytes) for every path of lower that upper no longer has.
    Unchanged files are left out: that is what makes a layer small.
    """
    raise NotImplementedError("stage 5")
