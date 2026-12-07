"""References: the dependency graph is already written in the configuration.

Nobody tells Terraform the order to create things in. A subnet that says
"${network.main.id}" depends on the network, and that one string is all the
tool needs. Read every reference and you have the graph; sort the graph and
you have the plan's order.

DESIGN DECISION — why derive the order and not ask for it?
An order written by hand goes stale the first time someone adds a resource.
The references cannot go stale: they are the values the resource needs.
"""

import re

_REF = re.compile(r"\$\{([^}]*)\}")


def find_refs(text):
    """The reference inside each ${...} in a string, in order.

    "a-${var.env}-${bucket.logs.arn}" gives ["var.env", "bucket.logs.arn"].
    "$${" is an escape for a literal "${" and is not a reference.
    """
    raise NotImplementedError("stage 1")


def resource_refs(value):
    """Sorted, unique addresses ("type.name") referenced anywhere in a value.

    The value may be a string, a list or a dict, nested to any depth; other
    types hold no references. References to variables (var.x) are not
    resources and are left out.
    """
    raise NotImplementedError("stage 2")


def dependencies(config):
    """{address: sorted addresses it depends on} for a whole configuration.

    A resource depends on everything its attrs reference and everything in
    its depends_on. Raise ValueError if it depends on an address that is not
    in the configuration, or on itself.
    """
    raise NotImplementedError("stage 3")


def order(config):
    """Every address once, each after everything it depends on.

    Among the addresses that are ready take the one that sorts first. Raise
    ValueError when a cycle leaves nothing ready.
    """
    raise NotImplementedError("stage 4")
