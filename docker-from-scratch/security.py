"""Capabilities: root in a container is not root on the host.

Linux split root's power into about forty capabilities. A container starts
with a short list of them, so its root can change file owners but cannot
mount a filesystem or load a kernel module. Most container escapes begin
with someone handing those back with --privileged.

DESIGN DECISION — why drop everything and add back?
The default list is a guess at what applications need. An application that
only serves HTTP needs one capability or none. Dropping ALL and adding the
one you need turns a bug in the application into much less.
"""

from world import ALL_CAPS, DEFAULT_CAPS, REQUIRES


def effective_caps(add, drop):
    """The sorted capabilities of a container for --cap-add and --cap-drop.

    add and drop are lists of capability names; either may contain "ALL".
    With "ALL" in add: every capability, minus the ones dropped.
    Else with "ALL" in drop: only the ones added.
    Else: the defaults plus the added ones, minus the dropped ones.
    Raise ValueError for a name that is neither "ALL" nor in ALL_CAPS.
    """
    raise NotImplementedError("stage 26")


def permitted(container, action, port=None):
    """Whether a process in the container may perform an action.

    container is {"caps", "privileged", "user"}. A privileged container may
    do anything. Otherwise the process holds the container's capabilities
    only when it runs as uid 0; any other user holds none. The action
    "bind" needs NET_BIND_SERVICE for a port below 1024 and nothing for
    higher ports. Every other action needs REQUIRES[action].
    """
    raise NotImplementedError("stage 27")
