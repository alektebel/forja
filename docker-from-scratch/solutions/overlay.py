"""The overlay mount: many containers, one copy of the image.

A running container needs a writable root, but the image must stay as it
is. An overlay mount stacks read-only lower directories under one writable
upper directory. Reads fall through to the image. Writes land in the upper
directory, which belongs to that container alone.

DESIGN DECISION — why copy on write?
Copying the whole image for each container would cost seconds and
gigabytes. With an overlay a new container costs an empty directory, and
only the files it changes are ever copied.

A mount is {"lowers": [bottom, ..., top], "upper": {}}. In the upper
directory the value None marks a path as deleted.
"""


def read(mount, path):
    """The bytes at a path, looking in the upper directory first.

    Then in the lowers from the top one down. A path marked deleted in the
    upper directory, or found nowhere, raises FileNotFoundError.
    """
    if path in mount["upper"]:
        if mount["upper"][path] is None:
            raise FileNotFoundError(path)
        return mount["upper"][path]
    for lower in reversed(mount["lowers"]):
        if path in lower:
            return lower[path]
    raise FileNotFoundError(path)


def write(mount, path, data):
    """Write a file. Only the upper directory changes.

    The lowers are shared with every other container of the image and are
    never written, even when the path exists there.
    """
    mount["upper"][path] = data


def remove(mount, path):
    """Delete a file as the container sees it.

    A path that cannot be read raises FileNotFoundError. If any lower has
    the path, mark it deleted in the upper directory (None), because the
    lower cannot be changed. Otherwise just drop it from the upper one.
    """
    read(mount, path)
    if any(path in lower for lower in mount["lowers"]):
        mount["upper"][path] = None
    else:
        del mount["upper"][path]


def listdir(mount, directory):
    """Sorted names directly inside a directory ("" is the root).

    Merge every lower with the upper directory. A name is a file or a
    subdirectory that has at least one visible file under it. Paths marked
    deleted are not visible.
    """
    prefix = directory + "/" if directory else ""
    paths = set(mount["upper"])
    for lower in mount["lowers"]:
        paths.update(lower)
    names = set()
    for path in paths:
        if path.startswith(prefix) and mount["upper"].get(path, b"") is not None:
            names.add(path[len(prefix):].split("/", 1)[0])
    return sorted(names)
