"""The plan: the difference between what is written and what exists.

plan compares three things: the configuration (what you want), the state
(what Terraform made last time) and, through the schema, the rules of each
resource type. Its output is a list of actions and nothing else. Nothing is
touched until someone reads that list and says yes.

DESIGN DECISION — why can a small edit destroy a database?
Some attributes cannot be changed on a live resource: an instance's image,
a bucket's name. Changing one means delete and create. The plan says
"replace", and reading that word before applying is the whole job.
"""

from refs import dependencies, order
from values import resolve
from world import UNKNOWN


def changed(schema, prior, desired):
    """Sorted names of the attributes that differ.

    prior is what the state recorded, desired is what the configuration
    resolves to. Compare every key in desired, and every key in prior that
    is not computed (an attribute removed from the configuration is a
    change). Computed attributes that the configuration does not set are
    never a change. An UNKNOWN desired value differs from anything.
    """
    keys = set(desired) | (set(prior) - set(schema["computed"]))
    return sorted(key for key in keys if prior.get(key) != desired.get(key)
                  or desired.get(key) == UNKNOWN)


def action(schema, prior, desired):
    """"create", "noop", "update" or "replace" for one resource.

    prior is None when the state has no such resource. With no changed
    attribute it is a noop. If any changed attribute is in
    schema["force_new"] the resource must be replaced; otherwise it is
    updated in place.
    """
    if prior is None:
        return "create"
    names = changed(schema, prior, desired)
    if not names:
        return "noop"
    if any(name in schema["force_new"] for name in names):
        return "replace"
    return "update"


def plan_changes(config, state, schemas, variables):
    """[(action, address)] for the resources in the configuration, in order.

    Go through order(config). Resolve each resource's attrs against a view
    of the state, take its action, and leave noops out. When a resource is
    created or replaced, its entry in the view becomes {"attrs": desired}:
    its computed attributes are gone, so whatever references them resolves
    to UNKNOWN and is planned as a change too. The real state is not
    modified.
    """
    view = dict(state)
    steps = []
    for address in order(config):
        block = config[address]
        desired = resolve(block["attrs"], view, variables)
        prior = state[address]["attrs"] if address in state else None
        verb = action(schemas[block["type"]], prior, desired)
        if verb in ("create", "replace"):
            view[address] = {"attrs": desired}
        if verb != "noop":
            steps.append((verb, address))
    return steps


def delete_order(state, addresses):
    """The given addresses, ordered so nothing is deleted while still needed.

    state[address]["deps"] lists what each resource depended on when it was
    made. A resource goes before everything it depends on. Among those that
    can go, take the address that sorts first.
    """
    left = set(addresses)
    result = []
    while left:
        free = sorted(address for address in left
                      if not any(address in state[other]["deps"] for other in left))
        result.append(free[0])
        left.discard(free[0])
    return result


def plan(config, state, schemas, variables):
    """The whole plan: the changes, then a delete for every orphan.

    An orphan is a resource in the state that is no longer in the
    configuration. Orphans are deleted in delete_order. An empty
    configuration therefore plans the destruction of everything.
    """
    orphans = [address for address in state if address not in config]
    return (plan_changes(config, state, schemas, variables)
            + [("delete", address) for address in delete_order(state, orphans)])


def guard(steps, config):
    """Raise ValueError if the plan would destroy a protected resource.

    A resource whose lifecycle has prevent_destroy set may not be replaced.
    A delete step is always allowed: an orphan's block is gone from the
    configuration, and its protection went with it.
    """
    for verb, address in steps:
        if verb == "replace" and config[address]["lifecycle"]["prevent_destroy"]:
            raise ValueError("%s has prevent_destroy set and would be replaced" % address)


def sequence(steps, config, state):
    """The plan as the operations apply will run, in a safe order.

    First every destroy that must happen up front, in delete_order: the
    delete steps, and the replace steps without create_before_destroy, each
    as ("delete", address). Then, in the plan's order: create and update as
    they are, a replace as ("create", address), or as
    ("create-replacement", address) when create_before_destroy is set.
    Last, in delete_order, ("delete-deposed", address) for each
    create_before_destroy replace: the old copy goes once nothing uses it.
    """
    def keeps(address):
        return config[address]["lifecycle"]["create_before_destroy"]

    first = [address for verb, address in steps
             if verb == "delete" or (verb == "replace" and not keeps(address))]
    ops = [("delete", address) for address in delete_order(state, first)]
    late = []
    for verb, address in steps:
        if verb in ("create", "update"):
            ops.append((verb, address))
        elif verb == "replace" and keeps(address):
            ops.append(("create-replacement", address))
            late.append(address)
        elif verb == "replace":
            ops.append(("create", address))
    return ops + [("delete-deposed", address) for address in delete_order(state, late)]


def summary(steps):
    """"Plan: A to add, C to change, D to destroy."

    A replace is one resource added and one destroyed. With no steps the
    answer is "No changes."
    """
    if not steps:
        return "No changes."
    add = sum(1 for verb, _ in steps if verb in ("create", "replace"))
    change = sum(1 for verb, _ in steps if verb == "update")
    destroy = sum(1 for verb, _ in steps if verb in ("delete", "replace"))
    return "Plan: %d to add, %d to change, %d to destroy." % (add, change, destroy)
