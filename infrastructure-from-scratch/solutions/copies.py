"""
Copies: keep the data on several machines, so that losing one loses nothing.

An item is a pair (version, value). A version is a pair (number, writer), so two
machines that write at the same moment still have an order.
"""


def newest(items):
    """The item with the highest version. Skips None. None if nothing is left."""
    return max((item for item in items if item is not None),
               key=lambda item: item[0], default=None)


async def write_copies(sim, replicas, key, item, need):
    """Write to all replicas at once. Done when `need` of them have it."""
    await sim.first(need, [replica.write(key, item) for replica in replicas])


async def read_copies(sim, replicas, key, need):
    """Ask all replicas at once, and return the newest of the first `need` answers."""
    return newest(await sim.first(need, [replica.read(key) for replica in replicas]))


async def repair(replicas, key):
    """Give the newest item to every replica that is behind. Returns the names of those.

    All replicas are up here.
    """
    items = [await replica.read(key) for replica in replicas]
    best, fixed = newest(items), []
    for replica, item in zip(replicas, items):
        if item != best:
            await replica.write(key, best)
            fixed.append(replica.name)
    return fixed


def merge_counts(a, b):
    """Join two maps from machine to clicks. Each machine only ever raises its own number."""
    return {name: max(a.get(name, 0), b.get(name, 0)) for name in a.keys() | b.keys()}


def compare(a, b):
    """How do two histories relate? "same", "before" (a then b), "after" or "conflict".

    A history maps each machine to how many of its changes are included. Missing means 0.
    """
    names = a.keys() | b.keys()
    behind = any(a.get(n, 0) < b.get(n, 0) for n in names)
    ahead = any(a.get(n, 0) > b.get(n, 0) for n in names)
    if behind and ahead:
        return "conflict"
    return "before" if behind else "after" if ahead else "same"
