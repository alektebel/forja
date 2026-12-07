"""Values: turning "${network.main.id}" into the id, or into "not yet".

At plan time some values exist (the state has them) and some cannot: the id
of a network that has not been created. Terraform carries those through the
plan as unknown and shows them as "(known after apply)". Handling unknown
honestly is what lets one plan cover a whole stack that does not exist yet.

DESIGN DECISION — why does one unknown make the whole string unknown?
"http://${instance.web.ip}/health" with no ip yet is not "http:///health".
A value built from something unknown is unknown.
"""

from refs import find_refs
from world import UNKNOWN


def resolve_vars(declared, given):
    """The value of every declared variable.

    declared maps a name to {"default": value} or to {} when it is
    required. given maps names to the values supplied. A given value wins
    over a default. Raise ValueError for a required variable that was not
    given, and for a given variable that was never declared.
    """
    for name in sorted(given):
        if name not in declared:
            raise ValueError("variable %s is not declared" % name)
    values = {}
    for name, spec in declared.items():
        if name in given:
            values[name] = given[name]
        elif "default" in spec:
            values[name] = spec["default"]
        else:
            raise ValueError("variable %s is required" % name)
    return values


def _lookup(ref, state, variables):
    parts = ref.split(".")
    if parts[0] == "var":
        if len(parts) != 2 or parts[1] not in variables:
            raise ValueError("unknown variable in ${%s}" % ref)
        return variables[parts[1]]
    if len(parts) != 3:
        raise ValueError("a reference is type.name.attribute: ${%s}" % ref)
    address = "%s.%s" % (parts[0], parts[1])
    return state.get(address, {}).get("attrs", {}).get(parts[2], UNKNOWN)


def interpolate(text, state, variables):
    """A string with its references replaced by their values.

    A reference to a resource reads state[address]["attrs"][attribute];
    _lookup() is provided and returns UNKNOWN when the resource or the
    attribute is not there yet. If any reference is unknown the result is
    UNKNOWN. A string that is exactly one reference returns the value
    itself, with its type. Otherwise each reference is replaced by str() of
    its value, and "$${" becomes a literal "${".
    """
    refs = find_refs(text)
    values = [_lookup(ref, state, variables) for ref in refs]
    if any(value == UNKNOWN for value in values):
        return UNKNOWN
    if len(refs) == 1 and text == "${%s}" % refs[0]:
        return values[0]
    marker = "\0"
    result = text.replace("$${", marker)
    for ref, value in zip(refs, values):
        result = result.replace("${%s}" % ref, str(value), 1)
    return result.replace(marker, "${")


def resolve(value, state, variables):
    """A copy of a value with every string in it interpolated.

    Walk dicts and lists to any depth. Anything that is not a string, a
    dict or a list is returned as it is. The input is not modified.
    """
    if isinstance(value, str):
        return interpolate(value, state, variables)
    if isinstance(value, dict):
        return {key: resolve(item, state, variables) for key, item in value.items()}
    if isinstance(value, list):
        return [resolve(item, state, variables) for item in value]
    return value
