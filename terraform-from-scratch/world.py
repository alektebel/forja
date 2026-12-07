"""The provided cloud and its resource types. Nothing here is an exercise.

    resource()  one resource block for a configuration
    SCHEMAS     per type: which attributes force a replacement, which the
                cloud computes
    UNKNOWN     the value of anything that will only exist after apply
    Cloud       an API that creates, reads, updates and deletes resources,
                and refuses to delete one that another still points at
    backend()   an empty remote state: {"state", "serial", "lock"}

A configuration is {address: resource block}, where an address is
"type.name". A reference to another resource is written inside a string:
"${network.main.id}". A variable is "${var.env}".
"""

import copy

UNKNOWN = "(known after apply)"

SCHEMAS = {
    "network": {"force_new": ["cidr"], "computed": ["id"]},
    "subnet": {"force_new": ["network_id", "cidr"], "computed": ["id"]},
    "bucket": {"force_new": ["name"], "computed": ["id", "arn"]},
    "instance": {"force_new": ["image", "subnet_id"], "computed": ["id", "ip"]},
    "dns": {"force_new": [], "computed": ["id"]},
}


class CloudError(Exception):
    """The cloud refused a call."""


def resource(kind, depends_on=(), create_before_destroy=False,
             prevent_destroy=False, **attrs):
    """One resource block."""
    return {"type": kind, "attrs": dict(attrs), "depends_on": list(depends_on),
            "lifecycle": {"create_before_destroy": create_before_destroy,
                          "prevent_destroy": prevent_destroy}}


def backend():
    return {"state": {}, "serial": 0, "lock": None}


def _mentions(value, needle):
    if isinstance(value, dict):
        return any(_mentions(item, needle) for item in value.values())
    if isinstance(value, list):
        return any(_mentions(item, needle) for item in value)
    return isinstance(value, str) and needle in value.split("/")


class Cloud:
    """A deterministic cloud. `calls` records every write, in order."""

    def __init__(self, fail_create=()):
        self.resources = {}
        self.calls = []
        self.fail_create = set(fail_create)
        self._seq = 0

    def _computed(self, kind, ident, attrs):
        extra = {"id": ident}
        if kind == "bucket":
            extra["arn"] = "arn:cloud:bucket:%s" % attrs.get("name")
        if kind == "instance":
            extra["ip"] = "10.0.0.%d" % int(ident.rsplit("-", 1)[1])
        return extra

    def create(self, kind, attrs):
        """Create a resource. Returns all of its attributes, computed ones included."""
        if kind not in SCHEMAS:
            raise CloudError("unknown type %s" % kind)
        if UNKNOWN in repr(attrs):
            raise CloudError("an attribute is still unknown")
        if kind in self.fail_create:
            self.calls.append(("create-failed", kind))
            raise CloudError("quota exceeded for %s" % kind)
        self._seq += 1
        ident = "%s-%d" % (kind, self._seq)
        full = dict(copy.deepcopy(attrs), **self._computed(kind, ident, attrs))
        self.resources[ident] = {"type": kind, "attrs": full}
        self.calls.append(("create", ident))
        return copy.deepcopy(full)

    def update(self, ident, attrs):
        """Replace the user attributes in place. Returns all attributes."""
        if ident not in self.resources:
            raise CloudError("no such resource %s" % ident)
        kind = self.resources[ident]["type"]
        full = dict(copy.deepcopy(attrs), **self._computed(kind, ident, attrs))
        self.resources[ident]["attrs"] = full
        self.calls.append(("update", ident))
        return copy.deepcopy(full)

    def delete(self, ident):
        """Delete a resource. Refused while another resource still points at it."""
        if ident not in self.resources:
            raise CloudError("no such resource %s" % ident)
        mine = self.resources[ident]["attrs"]
        for other, item in self.resources.items():
            if other == ident:
                continue
            if _mentions(item["attrs"], ident) or (
                    "arn" in mine and _mentions(item["attrs"], mine["arn"])):
                raise CloudError("%s is in use by %s" % (ident, other))
        del self.resources[ident]
        self.calls.append(("delete", ident))

    def read(self, ident):
        """All attributes of a resource, or None if it does not exist."""
        if ident not in self.resources:
            return None
        return copy.deepcopy(self.resources[ident]["attrs"])

    def type_of(self, ident):
        return self.resources[ident]["type"] if ident in self.resources else None


def stack(image="img-1", cidr="10.0.0.0/16", record="app"):
    """A small configuration: a network, a subnet in it, an instance, a bucket, a DNS name."""
    return {
        "network.main": resource("network", cidr=cidr),
        "subnet.app": resource("subnet", network_id="${network.main.id}",
                               cidr="10.0.1.0/24"),
        "instance.web": resource("instance", subnet_id="${subnet.app.id}",
                                 image=image, size="small",
                                 tags={"env": "${var.env}"}),
        "bucket.logs": resource("bucket", name="logs-${var.env}"),
        "dns.www": resource("dns", name=record, target="${instance.web.ip}"),
    }
