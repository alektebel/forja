"""One focused acceptance check per Terraform From Scratch stage.

Setup may use behaviour from earlier stages. Each assertion introduces only the
behaviour named by its stage.
"""

import copy

import world as w
from world import UNKNOWN

V = {"env": "prod"}


def _raises(kind, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except kind:
        return True
    return False


def _state():
    """The state after the stack was applied once with env=prod."""
    return {
        "bucket.logs": {"type": "bucket", "id": "bucket-1", "deps": [],
                        "attrs": {"name": "logs-prod", "id": "bucket-1",
                                  "arn": "arn:cloud:bucket:logs-prod"}},
        "network.main": {"type": "network", "id": "network-2", "deps": [],
                         "attrs": {"cidr": "10.0.0.0/16", "id": "network-2"}},
        "subnet.app": {"type": "subnet", "id": "subnet-3", "deps": ["network.main"],
                       "attrs": {"network_id": "network-2", "cidr": "10.0.1.0/24",
                                 "id": "subnet-3"}},
        "instance.web": {"type": "instance", "id": "instance-4", "deps": ["subnet.app"],
                         "attrs": {"subnet_id": "subnet-3", "image": "img-1", "size": "small",
                                   "tags": {"env": "prod"}, "id": "instance-4",
                                   "ip": "10.0.0.4"}},
        "dns.www": {"type": "dns", "id": "dns-5", "deps": ["instance.web"],
                    "attrs": {"name": "app", "target": "10.0.0.4", "id": "dns-5"}},
    }


def _cloud():
    """A cloud holding exactly the resources _state() describes."""
    cloud = w.Cloud()
    state = _state()
    for address in ("bucket.logs", "network.main", "subnet.app", "instance.web", "dns.www"):
        entry = state[address]
        user = {k: v for k, v in entry["attrs"].items()
                if k not in w.SCHEMAS[entry["type"]]["computed"]}
        made = cloud.create(entry["type"], user)
        assert made == entry["attrs"], (made, entry["attrs"])
    cloud.calls.clear()
    return cloud


# --- refs.py ------------------------------------------------------------------

def s01():
    from refs import find_refs
    assert find_refs("${network.main.id}") == ["network.main.id"]
    assert find_refs("a-${var.env}-${bucket.logs.arn}") == ["var.env", "bucket.logs.arn"], (
        "Every ${...} in the string, in order.")
    assert find_refs("plain text") == [] and find_refs("") == []
    assert find_refs("$${not.a.ref}") == [], "$${ is an escape for a literal ${."
    assert find_refs("$${x} ${var.y}") == ["var.y"]
    assert find_refs("${a.b.c}${a.b.c}") == ["a.b.c", "a.b.c"], "Keep repeats."
    assert find_refs("cost: $5 {braces}") == []


def s02():
    from refs import resource_refs
    assert resource_refs("${network.main.id}") == ["network.main"], (
        "The address is type.name; the attribute is dropped.")
    assert resource_refs("${var.env}") == [], "A variable is not a resource."
    assert resource_refs("${subnet.b.id} ${subnet.a.id} ${subnet.b.cidr}") == [
        "subnet.a", "subnet.b"], "Sorted and unique."
    nested = {"tags": {"net": "${network.main.id}"},
              "rules": [{"from": "${subnet.app.cidr}"}, "${var.env}", 80, None],
              "name": "web-${var.env}"}
    assert resource_refs(nested) == ["network.main", "subnet.app"], (
        "Walk dicts and lists to any depth: %r" % (resource_refs(nested),))
    assert resource_refs(42) == [] and resource_refs(None) == [] and resource_refs([]) == []
    assert resource_refs(w.stack()["instance.web"]["attrs"]) == ["subnet.app"]


def s03():
    from refs import dependencies
    assert dependencies(w.stack()) == {
        "network.main": [], "subnet.app": ["network.main"], "instance.web": ["subnet.app"],
        "bucket.logs": [], "dns.www": ["instance.web"]}
    config = {"a.x": w.resource("bucket", name="x"),
              "b.y": w.resource("dns", depends_on=["a.x"], name="y"),
              "c.z": w.resource("dns", depends_on=["b.y"], name="${a.x.arn}")}
    assert dependencies(config)["b.y"] == ["a.x"], "depends_on counts without any reference."
    assert dependencies(config)["c.z"] == ["a.x", "b.y"], "References and depends_on together, sorted."
    assert _raises(ValueError, dependencies, {"a.x": w.resource("dns", name="${ghost.g.id}")}), (
        "A reference to a resource that is not declared is an error at plan time.")
    assert _raises(ValueError, dependencies, {"a.x": w.resource("dns", depends_on=["ghost.g"])})
    assert _raises(ValueError, dependencies, {"a.x": w.resource("dns", name="${a.x.id}")}), (
        "A resource cannot depend on itself.")
    assert dependencies({}) == {}


def s04():
    from refs import order
    assert order(w.stack()) == ["bucket.logs", "network.main", "subnet.app", "instance.web",
                                "dns.www"], "Ready addresses in sorted order: %r" % (order(w.stack()),)
    config = {"z.last": w.resource("bucket", name="z"),
              "a.first": w.resource("dns", name="${z.last.arn}")}
    assert order(config) == ["z.last", "a.first"], "A dependency comes first whatever its name."
    loop = {"a.x": w.resource("dns", name="${b.y.id}"), "b.y": w.resource("dns", name="${a.x.id}")}
    assert _raises(ValueError, order, loop), "A cycle has no order."
    assert order({}) == []


# --- values.py ----------------------------------------------------------------

def s05():
    from values import resolve_vars
    declared = {"env": {}, "size": {"default": "small"}, "replicas": {"default": 2}}
    assert resolve_vars(declared, {"env": "prod"}) == {"env": "prod", "size": "small", "replicas": 2}
    assert resolve_vars(declared, {"env": "dev", "size": "large"})["size"] == "large", (
        "A given value wins over the default.")
    assert _raises(ValueError, resolve_vars, declared, {}), "env has no default: it is required."
    assert _raises(ValueError, resolve_vars, declared, {"env": "prod", "sise": "large"}), (
        "A variable nobody declared is a typo: refuse it.")
    assert resolve_vars({"flag": {"default": None}}, {}) == {"flag": None}, (
        "A default of None is still a default.")
    assert resolve_vars({"n": {"default": 3}}, {"n": 0}) == {"n": 0}, "A given 0 is a value."
    assert resolve_vars({}, {}) == {}


def s06():
    from values import interpolate
    state = _state()
    assert interpolate("${network.main.id}", state, V) == "network-2"
    assert interpolate("logs-${var.env}", state, V) == "logs-prod"
    assert interpolate("plain", state, V) == "plain"
    assert interpolate("${var.n}", state, {"n": 3}) == 3, (
        "A string that is exactly one reference keeps the value's type.")
    assert interpolate("n=${var.n}", state, {"n": 3}) == "n=3", "Inside a longer string, str() it."
    assert interpolate("${instance.web.tags}", state, V) == {"env": "prod"}
    assert interpolate("${network.new.id}", state, V) == UNKNOWN, (
        "A resource that is not in the state yet is unknown.")
    assert interpolate("${network.main.nope}", state, V) == UNKNOWN, (
        "So is an attribute the state does not have.")
    assert interpolate("http://${instance.new.ip}/health", state, V) == UNKNOWN, (
        "One unknown part makes the whole string unknown.")
    assert interpolate("${var.env}-${network.main.id}-${var.env}", state, V) == "prod-network-2-prod"
    assert interpolate("$${literal} ${var.env}", state, V) == "${literal} prod", (
        "$${ becomes a literal ${.")
    assert _raises(ValueError, interpolate, "${var.missing}", state, V), (
        "An undeclared variable is an error, never unknown.")
    assert _raises(ValueError, interpolate, "${network.main}", state, V), (
        "A resource reference needs an attribute.")


def s07():
    from values import resolve
    state = _state()
    attrs = w.stack()["instance.web"]["attrs"]
    before = copy.deepcopy(attrs)
    assert resolve(attrs, state, V) == {"subnet_id": "subnet-3", "image": "img-1",
                                        "size": "small", "tags": {"env": "prod"}}
    assert attrs == before, "Return a copy; do not modify the configuration."
    assert resolve(["${var.env}", 5, None, {"k": ["${network.main.id}"]}], state, V) == [
        "prod", 5, None, {"k": ["network-2"]}], "Lists, nested dicts and non-strings."
    assert resolve({"a": "${subnet.new.id}", "b": "kept"}, state, V) == {
        "a": UNKNOWN, "b": "kept"}, "Unknown stays local to the value that needs it."
    assert resolve(True, state, V) is True


# --- plan.py ------------------------------------------------------------------

def s08():
    from plan import changed
    schema = w.SCHEMAS["instance"]
    prior = _state()["instance.web"]["attrs"]
    same = {"subnet_id": "subnet-3", "image": "img-1", "size": "small", "tags": {"env": "prod"}}
    assert changed(schema, prior, same) == [], (
        "id and ip are computed and not in the configuration: they are not a change.")
    assert changed(schema, prior, dict(same, size="large", image="img-2")) == ["image", "size"]
    assert changed(schema, prior, dict(same, tags={"env": "dev"})) == ["tags"]
    assert changed(schema, prior, dict(same, zone="a")) == ["zone"], "A new attribute is a change."
    less = {k: v for k, v in same.items() if k != "tags"}
    assert changed(schema, prior, less) == ["tags"], (
        "An attribute removed from the configuration is a change.")
    assert changed(schema, prior, dict(same, subnet_id=UNKNOWN)) == ["subnet_id"]
    assert changed(schema, dict(prior, size=UNKNOWN), dict(same, size=UNKNOWN)) == ["size"], (
        "An unknown desired value is always a change: nobody can say it is the same.")


def s09():
    from plan import action
    schema = w.SCHEMAS["instance"]
    prior = _state()["instance.web"]["attrs"]
    same = {"subnet_id": "subnet-3", "image": "img-1", "size": "small", "tags": {"env": "prod"}}
    assert action(schema, None, same) == "create"
    assert action(schema, prior, same) == "noop"
    assert action(schema, prior, dict(same, size="large")) == "update"
    assert action(schema, prior, dict(same, image="img-2")) == "replace", (
        "image is force_new: the instance cannot be changed in place.")
    assert action(schema, prior, dict(same, size="large", image="img-2")) == "replace", (
        "One force_new attribute among the changes is enough.")
    assert action(schema, prior, dict(same, subnet_id=UNKNOWN)) == "replace"
    assert action(w.SCHEMAS["dns"], {"name": "a", "target": "1", "id": "dns-1"},
                  {"name": "a", "target": UNKNOWN}) == "update"
    assert action(schema, {}, same) == "replace", (
        "An empty prior is a resource with no attributes, not a missing one.")


def s10():
    from plan import plan_changes
    S = w.SCHEMAS
    assert plan_changes(w.stack(), {}, S, V) == [
        ("create", "bucket.logs"), ("create", "network.main"), ("create", "subnet.app"),
        ("create", "instance.web"), ("create", "dns.www")], "Nothing exists: create it all, in order."
    state = _state()
    before = copy.deepcopy(state)
    assert plan_changes(w.stack(), state, S, V) == [], "State matches the configuration."
    assert plan_changes(w.stack(record="api"), state, S, V) == [("update", "dns.www")]
    assert plan_changes(w.stack(image="img-2"), state, S, V) == [
        ("replace", "instance.web"), ("update", "dns.www")], (
        "Replacing the instance makes its ip unknown, so the DNS record that points at "
        "it changes too. Got %r" % (plan_changes(w.stack(image="img-2"), state, S, V),))
    assert plan_changes(w.stack(cidr="10.9.0.0/16"), state, S, V) == [
        ("replace", "network.main"), ("replace", "subnet.app"), ("replace", "instance.web"),
        ("update", "dns.www")], (
        "A new network id forces a new subnet, which forces a new instance.")
    assert state == before, "Planning must not modify the state."
    assert plan_changes(w.stack(), state, S, {"env": "dev"}) == [
        ("replace", "bucket.logs"), ("update", "instance.web")], (
        "The variable changes the bucket's name (force_new) and the instance's tags.")
    partial = {k: v for k, v in _state().items() if k != "dns.www"}
    assert plan_changes(w.stack(), partial, S, V) == [("create", "dns.www")]


def s11():
    from plan import delete_order
    state = _state()
    assert delete_order(state, list(state)) == [
        "bucket.logs", "dns.www", "instance.web", "subnet.app", "network.main"], (
        "A resource goes before what it depends on; ties by address. Got %r"
        % (delete_order(state, list(state)),))
    assert delete_order(state, ["network.main", "subnet.app"]) == ["subnet.app", "network.main"]
    assert delete_order(state, ["network.main", "instance.web"]) == ["instance.web", "network.main"], (
        "Only the listed addresses block each other: instance.web does not name "
        "network.main directly, so the tie goes to the address that sorts first.")
    assert delete_order(state, ["subnet.app"]) == ["subnet.app"]
    assert delete_order(state, []) == []


def s12():
    from plan import plan
    S = w.SCHEMAS
    state = _state()
    assert plan(w.stack(), state, S, V) == []
    smaller = {k: v for k, v in w.stack().items() if k not in ("dns.www", "bucket.logs")}
    assert plan(smaller, state, S, V) == [("delete", "bucket.logs"), ("delete", "dns.www")], (
        "A block removed from the configuration is an orphan in the state: delete it.")
    assert plan({}, state, S, V) == [
        ("delete", "bucket.logs"), ("delete", "dns.www"), ("delete", "instance.web"),
        ("delete", "subnet.app"), ("delete", "network.main")], (
        "An empty configuration is a destroy, dependents first.")
    mixed = {k: v for k, v in w.stack(image="img-2").items() if k != "bucket.logs"}
    assert plan(mixed, state, S, V) == [("replace", "instance.web"), ("update", "dns.www"),
                                        ("delete", "bucket.logs")], "Changes first, then orphans."
    assert plan(w.stack(), {}, S, V)[0] == ("create", "bucket.logs")


def s13():
    from plan import guard
    config = w.stack()
    config["bucket.logs"] = w.resource("bucket", prevent_destroy=True, name="logs-${var.env}")
    assert guard([("update", "bucket.logs"), ("create", "dns.www")], config) is None
    assert _raises(ValueError, guard, [("create", "dns.www"), ("replace", "bucket.logs")], config), (
        "A protected resource may not be replaced: replace destroys it.")
    assert guard([("replace", "instance.web")], config) is None, "Only protected resources."
    assert guard([("delete", "old.thing")], config) is None, (
        "An orphan's block is gone, and its prevent_destroy went with it. Deleting the "
        "block is how a protected resource gets destroyed by accident.")
    assert guard([], config) is None


def s14():
    from plan import sequence
    state = _state()
    config = w.stack()
    assert sequence([("create", "dns.www"), ("update", "instance.web")], config, state) == [
        ("create", "dns.www"), ("update", "instance.web")]
    steps = [("replace", "network.main"), ("replace", "subnet.app"), ("replace", "instance.web"),
             ("update", "dns.www"), ("delete", "bucket.logs")]
    assert sequence(steps, config, state) == [
        ("delete", "bucket.logs"), ("delete", "instance.web"), ("delete", "subnet.app"),
        ("delete", "network.main"),
        ("create", "network.main"), ("create", "subnet.app"), ("create", "instance.web"),
        ("update", "dns.www")], (
        "Destroys first, dependents first; then creates in the plan's order. Got %r"
        % (sequence(steps, config, state),))
    config["instance.web"] = w.resource("instance", create_before_destroy=True,
                                        subnet_id="${subnet.app.id}", image="img-2",
                                        size="small", tags={"env": "${var.env}"})
    assert sequence([("replace", "instance.web"), ("update", "dns.www")], config, state) == [
        ("create-replacement", "instance.web"), ("update", "dns.www"),
        ("delete-deposed", "instance.web")], (
        "create_before_destroy: make the new one, repoint what uses it, then delete the old.")
    config["bucket.logs"] = w.resource("bucket", create_before_destroy=True, name="x")
    both = sequence([("replace", "bucket.logs"), ("replace", "instance.web"),
                     ("delete", "dns.www")], config, state)
    assert both == [("delete", "dns.www"), ("create-replacement", "bucket.logs"),
                    ("create-replacement", "instance.web"),
                    ("delete-deposed", "bucket.logs"), ("delete-deposed", "instance.web")], both
    assert sequence([], config, state) == []


def s15():
    from plan import summary
    assert summary([]) == "No changes."
    assert summary([("create", "a.b"), ("create", "c.d"), ("update", "e.f")]) == (
        "Plan: 2 to add, 1 to change, 0 to destroy.")
    assert summary([("replace", "a.b")]) == "Plan: 1 to add, 0 to change, 1 to destroy.", (
        "A replace is one to add and one to destroy. This is the line to read before "
        "typing yes.")
    assert summary([("delete", "a.b"), ("replace", "c.d"), ("update", "e.f"),
                    ("create", "g.h")]) == "Plan: 2 to add, 1 to change, 2 to destroy."


# --- apply.py -----------------------------------------------------------------

def s16():
    from apply import create
    cloud, state, config = w.Cloud(), {}, w.stack()
    create(cloud, state, config, V, "network.main")
    assert state["network.main"] == {"type": "network", "id": "network-1", "deps": [],
                                     "attrs": {"cidr": "10.0.0.0/16", "id": "network-1"}}, (
        "Record the type, the id, every attribute the cloud returned, and the deps.")
    create(cloud, state, config, V, "subnet.app")
    assert state["subnet.app"]["attrs"]["network_id"] == "network-1", (
        "The reference is resolved against the state as it is now.")
    assert state["subnet.app"]["deps"] == ["network.main"]
    assert cloud.calls == [("create", "network-1"), ("create", "subnet-2")]
    assert _raises(ValueError, create, cloud, state, config, V, "dns.www"), (
        "instance.web does not exist yet, so its ip is unknown: refuse, do not create "
        "a DNS record pointing at '(known after apply)'.")
    assert "dns.www" not in state and len(cloud.calls) == 2
    create(cloud, state, config, V, "bucket.logs")
    assert state["bucket.logs"]["attrs"] == {"name": "logs-prod", "id": "bucket-3",
                                             "arn": "arn:cloud:bucket:logs-prod"}


def s17():
    from apply import update
    cloud, state = _cloud(), _state()
    config = w.stack(record="api")
    update(cloud, state, config, V, "dns.www")
    assert state["dns.www"]["attrs"] == {"name": "api", "target": "10.0.0.4", "id": "dns-5"}
    assert state["dns.www"]["id"] == "dns-5", "An update keeps the id."
    assert cloud.calls == [("update", "dns-5")] and cloud.read("dns-5")["name"] == "api"
    config["dns.www"] = w.resource("dns", depends_on=["bucket.logs"], name="api",
                                   target="${instance.web.ip}")
    update(cloud, state, config, V, "dns.www")
    assert state["dns.www"]["deps"] == ["bucket.logs", "instance.web"], (
        "Record the dependencies the block has now.")


def s18():
    from apply import delete
    cloud, state = _cloud(), _state()
    delete(cloud, state, "dns.www")
    assert "dns.www" not in state and cloud.read("dns-5") is None
    assert cloud.calls == [("delete", "dns-5")]
    assert _raises(w.CloudError, delete, cloud, state, "network.main"), (
        "The subnet still points at the network: the cloud refuses.")
    assert "network.main" in state, (
        "The cloud refused, so the resource still exists and the state must still know it.")
    assert sorted(state) == ["bucket.logs", "instance.web", "network.main", "subnet.app"]


def s19():
    from apply import create_replacement
    cloud, state = _cloud(), _state()
    config = w.stack(image="img-2")
    create_replacement(cloud, state, config, V, "instance.web")
    assert state["instance.web"]["id"] == "instance-6" and (
        state["instance.web"]["attrs"]["image"] == "img-2")
    assert state["instance.web"]["deposed"] == "instance-4", (
        "Keep the old id under 'deposed': it still exists and must be deleted later.")
    assert cloud.read("instance-4") is not None, "The old instance is still running."
    assert cloud.calls == [("create", "instance-6")]


def s20():
    from apply import create_replacement, delete_deposed
    cloud, state = _cloud(), _state()
    create_replacement(cloud, state, w.stack(image="img-2"), V, "instance.web")
    delete_deposed(cloud, state, "instance.web")
    assert cloud.read("instance-4") is None and cloud.read("instance-6") is not None
    assert "deposed" not in state["instance.web"], "Clear the marker once the old copy is gone."
    assert state["instance.web"]["id"] == "instance-6", "The resource itself stays."
    cloud, state = _cloud(), _state()
    config = w.stack()
    config["network.main"] = w.resource("network", cidr="10.9.0.0/16")
    create_replacement(cloud, state, config, V, "network.main")
    assert _raises(w.CloudError, delete_deposed, cloud, state, "network.main"), (
        "The subnet still points at the old network.")
    assert state["network.main"]["deposed"] == "network-2", (
        "The delete failed: keep the marker so the next run tries again.")


def s21():
    from apply import apply
    cloud, state, config = w.Cloud(), {}, w.stack()
    ops = [("create", "bucket.logs"), ("create", "network.main"), ("create", "subnet.app"),
           ("create", "instance.web"), ("create", "dns.www")]
    got = apply(cloud, state, config, V, ops)
    assert got == {"done": ops, "error": None, "pending": []}, got
    assert state == _state(), "The state after a clean apply."

    cloud, state = _cloud(), _state()
    ops = [("update", "dns.www"), ("delete", "bucket.logs")]
    got = apply(cloud, state, w.stack(record="api"), V, ops)
    assert got["done"] == ops and "bucket.logs" not in state
    assert cloud.calls == [("update", "dns-5"), ("delete", "bucket-1")]

    cloud, state = _cloud(), _state()
    ops = [("create-replacement", "instance.web"), ("update", "dns.www"),
           ("delete-deposed", "instance.web")]
    got = apply(cloud, state, w.stack(image="img-2"), V, ops)
    assert got["error"] is None and state["dns.www"]["attrs"]["target"] == "10.0.0.6"
    assert cloud.read("instance-4") is None

    cloud, state = w.Cloud(fail_create=["instance"]), {}
    ops = [("create", "bucket.logs"), ("create", "network.main"), ("create", "subnet.app"),
           ("create", "instance.web"), ("create", "dns.www")]
    got = apply(cloud, state, config, V, ops)
    assert got == {"done": ops[:3], "error": "quota exceeded for instance",
                   "pending": ops[3:]}, got
    assert sorted(state) == ["bucket.logs", "network.main", "subnet.app"], (
        "Everything that was created before the failure is in the state. A resource the "
        "state does not know about is one nobody will clean up.")
    assert ("create", "dns-4") not in cloud.calls and len(cloud.resources) == 3, (
        "Stop at the first failure.")
    assert apply(cloud, state, config, V, []) == {"done": [], "error": None, "pending": []}


# --- statefile.py -------------------------------------------------------------

def s22():
    from statefile import lock
    backend = w.backend()
    lock(backend, "ana")
    assert backend["lock"] == "ana"
    assert _raises(ValueError, lock, backend, "ben"), "Someone else holds the lock."
    assert backend["lock"] == "ana", "A refused lock changes nothing."
    assert _raises(ValueError, lock, backend, "ana"), (
        "The same person asking again is a second run: refuse that too.")
    try:
        lock(backend, "ben")
    except ValueError as exc:
        assert "ana" in str(exc), "Say who holds the lock: %r" % str(exc)


def s23():
    from statefile import lock, unlock
    backend = w.backend()
    lock(backend, "ana")
    assert _raises(ValueError, unlock, backend, "ben"), "Only the holder may unlock."
    assert backend["lock"] == "ana"
    unlock(backend, "ana")
    assert backend["lock"] is None
    assert _raises(ValueError, unlock, backend, "ana"), "Nothing to unlock."
    lock(backend, "ana")
    unlock(backend, "ben", force=True)
    assert backend["lock"] is None, "force-unlock releases a lock left by a crashed run."
    assert _raises(ValueError, unlock, backend, "ben", force=True), (
        "Even force cannot unlock what is not locked.")


def s24():
    from statefile import save
    backend = w.backend()
    state = _state()
    assert save(backend, state, 0) == 1 and backend["serial"] == 1
    assert backend["state"] == state
    state["dns.www"]["attrs"]["name"] = "changed-after-save"
    assert backend["state"]["dns.www"]["attrs"]["name"] == "app", (
        "Store a deep copy: later edits to the working state must not leak in.")
    assert _raises(ValueError, save, backend, {}, 0), (
        "Serial 0 was read before someone else's write: this copy is stale.")
    assert backend["serial"] == 1 and "dns.www" in backend["state"], "A refused save changes nothing."
    assert _raises(ValueError, save, backend, {}, 2), "A serial from the future is wrong too."
    assert save(backend, {}, 1) == 2 and backend["state"] == {}


def s25():
    from statefile import drift
    cloud, state = _cloud(), _state()
    assert drift(cloud, state) == {}, "Nothing changed behind Terraform's back."
    cloud.update("dns-5", {"name": "app", "target": "1.2.3.4"})
    cloud.update("instance-4", {"subnet_id": "subnet-3", "image": "img-1", "size": "xlarge",
                                "tags": {"env": "prod"}, "owner": "sam"})
    del cloud.resources["bucket-1"]
    before = copy.deepcopy(state)
    got = drift(cloud, state)
    assert got == {"bucket.logs": "deleted",
                   "dns.www": {"target": ("10.0.0.4", "1.2.3.4")},
                   "instance.web": {"size": ("small", "xlarge"), "owner": (None, "sam")}}, (
        "(recorded, actual) per differing attribute; an attribute only one side has is "
        "None on the other. Got %r" % (got,))
    assert state == before, "Reporting drift does not change the state."


def s26():
    from statefile import refresh
    cloud, state = _cloud(), _state()
    assert refresh(cloud, state) == state
    cloud.update("dns-5", {"name": "app", "target": "1.2.3.4"})
    del cloud.resources["bucket-1"]
    before = copy.deepcopy(state)
    fresh = refresh(cloud, state)
    assert "bucket.logs" not in fresh, "A resource deleted by hand is dropped from the state."
    assert fresh["dns.www"]["attrs"] == {"name": "app", "target": "1.2.3.4", "id": "dns-5"}
    assert fresh["dns.www"]["id"] == "dns-5" and fresh["dns.www"]["deps"] == ["instance.web"]
    assert fresh["network.main"] == state["network.main"]
    assert state == before, "Return a copy; leave the state passed in alone."
    assert cloud.calls == [("update", "dns-5")], "Refresh only reads: it writes nothing."


def s27():
    from statefile import import_resource
    cloud = w.Cloud()
    made = cloud.create("bucket", {"name": "logs-prod"})
    other = cloud.create("network", {"cidr": "10.0.0.0/16"})
    config, state = w.stack(), {}
    import_resource(cloud, state, config, "bucket.logs", made["id"])
    assert state["bucket.logs"] == {"type": "bucket", "id": "bucket-1", "deps": [],
                                    "attrs": {"name": "logs-prod", "id": "bucket-1",
                                              "arn": "arn:cloud:bucket:logs-prod"}}
    assert _raises(ValueError, import_resource, cloud, state, config, "bucket.logs", "bucket-1"), (
        "The address is already managed.")
    assert _raises(ValueError, import_resource, cloud, state, config, "bucket.other", "bucket-1"), (
        "There is no block for bucket.other: write it first.")
    assert _raises(ValueError, import_resource, cloud, state, config, "network.main", "network-9"), (
        "The cloud has no such resource.")
    assert _raises(ValueError, import_resource, cloud, state, config, "subnet.app", other["id"]), (
        "network-2 is a network, and the block is a subnet.")
    config["bucket.copy"] = w.resource("bucket", name="logs-prod")
    assert _raises(ValueError, import_resource, cloud, state, config, "bucket.copy", "bucket-1"), (
        "One real resource under two addresses would be destroyed twice.")
    spare = cloud.create("bucket", {"name": "spare"})
    assert _raises(ValueError, import_resource, cloud, state, config, "bucket.nope", spare["id"]), (
        "No block for bucket.nope, even though the resource exists and is unmanaged.")
    assert _raises(ValueError, import_resource, cloud, state, config, "bucket.logs", spare["id"]), (
        "bucket.logs is already managed, even though this id is not.")
    assert sorted(state) == ["bucket.logs"] and len(cloud.calls) == 3, (
        "Import reads the cloud and writes only the state.")
    import_resource(cloud, state, config, "network.main", other["id"])
    assert state["network.main"]["attrs"] == other


def s28():
    from statefile import move
    state = _state()
    entry = copy.deepcopy(state["subnet.app"])
    move(state, "subnet.app", "subnet.backend")
    assert "subnet.app" not in state and state["subnet.backend"] == entry, (
        "The entry moves unchanged: same id, same attributes.")
    assert state["instance.web"]["deps"] == ["subnet.backend"], (
        "Whatever depended on the old address depends on the new one.")
    assert state["dns.www"]["deps"] == ["instance.web"]
    assert _raises(ValueError, move, state, "subnet.app", "subnet.x"), "The old address is gone."
    assert _raises(ValueError, move, state, "subnet.backend", "network.main"), (
        "The new address is taken.")
    state = _state()
    state["dns.www"]["deps"] = ["bucket.logs", "instance.web"]
    move(state, "bucket.logs", "zone.logs")
    assert state["dns.www"]["deps"] == ["instance.web", "zone.logs"], "Keep deps sorted."


# --- run.py -------------------------------------------------------------------

def s29():
    from plan import plan
    from run import run
    S = w.SCHEMAS
    cloud, backend = w.Cloud(), w.backend()
    first = run(cloud, backend, w.stack(), S, V, "ana")
    assert first["summary"] == "Plan: 5 to add, 0 to change, 0 to destroy." and first["error"] is None
    assert backend["state"] == _state() and backend["serial"] == 1
    assert backend["lock"] is None, "Release the lock when the run ends."
    again = run(cloud, backend, w.stack(), S, V, "ana")
    assert again == {"summary": "No changes.", "done": [], "error": None}, (
        "Applying the same configuration twice changes nothing: %r" % (again,))

    cloud.update("dns-5", {"name": "app", "target": "6.6.6.6"})
    del cloud.resources["bucket-1"]
    healed = run(cloud, backend, w.stack(), S, V, "ana")
    assert healed["summary"] == "Plan: 1 to add, 1 to change, 0 to destroy.", (
        "Refresh first: the deleted bucket is recreated and the edited record is put "
        "back. Got %r" % (healed["summary"],))
    assert cloud.read("dns-5")["target"] == "10.0.0.4"

    backend["lock"] = "ben"
    writes = len(cloud.calls)
    assert _raises(ValueError, run, cloud, backend, w.stack(image="img-2"), S, V, "ana"), (
        "Ben is applying: Ana's run must refuse to start.")
    assert backend["lock"] == "ben" and len(cloud.calls) == writes, (
        "A run that could not take the lock touches nothing and does not release Ben's lock.")
    backend["lock"] = None

    cloud, backend = w.Cloud(fail_create=["instance"]), w.backend()
    failed = run(cloud, backend, w.stack(), S, V, "ana")
    assert failed["error"] == "quota exceeded for instance"
    assert sorted(backend["state"]) == ["bucket.logs", "network.main", "subnet.app"], (
        "Save the state even though the apply failed: three resources really exist.")
    assert backend["lock"] is None, "And release the lock."
    cloud.fail_create.clear()
    resumed = run(cloud, backend, w.stack(), S, V, "ana")
    assert resumed["done"] == [("create", "instance.web"), ("create", "dns.www")], (
        "The next run picks up where the failed one stopped.")

    cloud, backend = w.Cloud(), w.backend()
    config = w.stack()
    config["bucket.logs"] = w.resource("bucket", prevent_destroy=True, name="logs-${var.env}")
    run(cloud, backend, config, S, V, "ana")
    writes = len(cloud.calls)
    assert _raises(ValueError, run, cloud, backend, config, S, {"env": "dev"}, "ana"), (
        "Renaming the protected bucket would replace it: refuse.")
    assert len(cloud.calls) == writes and backend["lock"] is None, (
        "A refused plan changes nothing in the cloud, and still releases the lock.")

    cloud, backend = w.Cloud(), w.backend()
    run(cloud, backend, w.stack(), S, V, "ana")
    gone = run(cloud, backend, {}, S, V, "ana")
    assert gone["summary"] == "Plan: 0 to add, 0 to change, 5 to destroy."
    assert cloud.resources == {} and backend["state"] == {} and gone["error"] is None
    assert plan({}, backend["state"], S, V) == []


CHECKS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
          s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29]
