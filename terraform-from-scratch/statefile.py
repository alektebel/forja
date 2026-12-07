"""The state: one shared file that two people must never write at once.

Everything Terraform knows about the real world is in the state. Two applies
at the same time, or an apply from a stale copy, each create resources the
other's state never hears about. A lock and a serial number prevent that;
refresh, import and move repair the state when the world changed without it.

DESIGN DECISION — why both a lock and a serial?
The lock stops two runs overlapping. The serial catches the run that read
the state yesterday and writes today, after someone else's apply.
"""

import copy

from refs import dependencies


def lock(backend, who):
    """Take the state lock for `who`.

    backend["lock"] is None when free. If anyone holds it, the same person
    included, raise ValueError naming the holder.
    """
    raise NotImplementedError("stage 22")


def unlock(backend, who, force=False):
    """Release the lock.

    Only the holder may release it, unless force is True (the
    `force-unlock` an operator runs after a crashed apply). Raise
    ValueError for anyone else, and when the state is not locked.
    """
    raise NotImplementedError("stage 23")


def save(backend, state, serial):
    """Write the state if nobody else wrote since `serial` was read.

    If backend["serial"] is not `serial`, raise ValueError: this copy is
    stale. Otherwise store a deep copy of the state, add 1 to the serial
    and return the new serial.
    """
    raise NotImplementedError("stage 24")


def drift(cloud, state):
    """What changed in the cloud without Terraform: {address: report}.

    For each resource in the state read the real one by its id. If it is
    gone the report is "deleted". Otherwise it is {attribute: (recorded,
    actual)} for every attribute that differs, and addresses with nothing
    different are left out.
    """
    raise NotImplementedError("stage 25")


def refresh(cloud, state):
    """A copy of the state brought up to date with the cloud.

    A resource reported as deleted is dropped. A resource with drift gets
    the attributes the cloud holds now. Nothing in the cloud is changed, and
    the state passed in is not modified.
    """
    raise NotImplementedError("stage 26")


def import_resource(cloud, state, config, address, ident):
    """Adopt a resource that already exists into the state.

    Raise ValueError when the address has no block in the configuration,
    when the address is already in the state, when the id is already
    managed at another address, when the cloud has no such resource, or
    when its type is not the block's type. Otherwise record it as create
    would have: type, id, the cloud's attributes, and the block's deps.
    """
    raise NotImplementedError("stage 27")


def move(state, old, new):
    """Rename a resource in the state without touching the real one.

    The entry moves from the old address to the new one, and every other
    entry's deps that named the old address name the new one, still
    sorted. Raise ValueError if the old address is not in the state or the
    new one already is.
    """
    raise NotImplementedError("stage 28")
