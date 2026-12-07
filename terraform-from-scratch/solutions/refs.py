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
    return _REF.findall(text.replace("$${", ""))


def resource_refs(value):
    """Sorted, unique addresses ("type.name") referenced anywhere in a value.

    The value may be a string, a list or a dict, nested to any depth; other
    types hold no references. References to variables (var.x) are not
    resources and are left out.
    """
    found = set()
    if isinstance(value, str):
        for ref in find_refs(value):
            parts = ref.split(".")
            if parts[0] != "var":
                found.add(".".join(parts[:2]))
    elif isinstance(value, dict):
        for item in value.values():
            found.update(resource_refs(item))
    elif isinstance(value, list):
        for item in value:
            found.update(resource_refs(item))
    return sorted(found)


def dependencies(config):
    """{address: sorted addresses it depends on} for a whole configuration.

    A resource depends on everything its attrs reference and everything in
    its depends_on. Raise ValueError if it depends on an address that is not
    in the configuration, or on itself.
    """
    result = {}
    for address, block in config.items():
        needs = set(resource_refs(block["attrs"])) | set(block["depends_on"])
        for need in sorted(needs):
            if need == address:
                raise ValueError("%s depends on itself" % address)
            if need not in config:
                raise ValueError("%s depends on %s, which is not declared" % (address, need))
        result[address] = sorted(needs)
    return result


def order(config):
    """Every address once, each after everything it depends on.

    Among the addresses that are ready take the one that sorts first. Raise
    ValueError when a cycle leaves nothing ready.
    """
    needs = dependencies(config)
    done = []
    while len(done) < len(needs):
        ready = sorted(address for address in needs
                       if address not in done and all(n in done for n in needs[address]))
        if not ready:
            raise ValueError("dependency cycle")
        done.append(ready[0])
    return done
