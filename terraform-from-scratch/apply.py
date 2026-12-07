"""Apply: carry out the plan, and write down every step as it lands.

The state file is Terraform's memory of which real resource belongs to which
block. apply updates it after each operation, not at the end, because an
apply that dies halfway has still created things, and a resource the state
does not know about is one nobody will ever clean up.

DESIGN DECISION — why resolve again at apply time?
The plan could not know the network's id. By the time the subnet is
created the network exists and the state has its id, so the reference is
resolved against the state as it is now.
"""

from refs import dependencies
from values import resolve
from world import UNKNOWN, CloudError


def create(cloud, state, config, variables, address):
    """Create one resource and record it in the state.

    Resolve the block's attrs against the state as it is now. If anything
    is still UNKNOWN raise ValueError: a dependency was not applied first.
    Call cloud.create(type, attrs) and store
    {"type", "id", "attrs": everything the cloud returned, "deps"} under
    the address, where deps are the block's dependencies.
    """
    raise NotImplementedError("stage 16")


def update(cloud, state, config, variables, address):
    """Update one resource in place and record its new attributes.

    Resolve the attrs, call cloud.update(id, attrs) with the id the state
    holds, and store the returned attributes and the block's current
    dependencies. The id does not change.
    """
    raise NotImplementedError("stage 17")


def delete(cloud, state, address):
    """Delete one resource from the cloud, then forget it.

    Remove the address from the state only after the cloud call succeeded:
    if the cloud refuses, the state must still know the resource exists.
    """
    raise NotImplementedError("stage 18")


def create_replacement(cloud, state, config, variables, address):
    """Create the new copy of a resource while the old one still exists.

    Remember the old id, create the resource as usual, then store the old
    id in the new state entry under "deposed" so it can be deleted later.
    """
    raise NotImplementedError("stage 19")


def delete_deposed(cloud, state, address):
    """Delete the old copy left behind by create_replacement.

    Delete the id stored under "deposed", then remove that key. The
    resource itself stays in the state.
    """
    raise NotImplementedError("stage 20")


def apply(cloud, state, config, variables, ops):
    """Run the operations in order. Return {"done", "error", "pending"}.

    Each op is (verb, address) with verb create, update, delete,
    create-replacement or delete-deposed. If the cloud raises CloudError,
    stop: "error" is its message, "done" the ops that finished and
    "pending" the failed op and everything after it. The state keeps
    everything that was done. With no failure "error" is None.
    """
    raise NotImplementedError("stage 21")
