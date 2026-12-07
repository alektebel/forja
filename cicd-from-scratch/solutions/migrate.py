"""Database migrations: the part of a deploy that cannot be rolled back.

Code can be replaced in seconds. A dropped column is gone. During a rolling
deploy the old and the new version of the code run against the same schema
at once, so every schema change has to be safe for both.

DESIGN DECISION — why refuse an edited migration?
A migration that already ran in production and was then edited means the
file no longer describes the database. Every environment created after the
edit silently differs from every one created before it.
"""


def pending(migrations, applied):
    """The ids of the migrations still to run, in order.

    Both arguments are lists of {"id", "checksum"}; migrations is sorted by
    id. Raise ValueError when an applied migration is missing from the
    list, when its checksum differs (it was edited after it ran), or when
    an unapplied migration has an id below the highest applied one (it was
    merged late and would run out of order).
    """
    known = {item["id"]: item["checksum"] for item in migrations}
    done = set()
    for item in applied:
        if item["id"] not in known:
            raise ValueError("applied migration %s is missing" % item["id"])
        if known[item["id"]] != item["checksum"]:
            raise ValueError("migration %s was edited after it ran" % item["id"])
        done.add(item["id"])
    todo = [item["id"] for item in migrations if item["id"] not in done]
    if done and todo and min(todo) < max(done):
        raise ValueError("migration %s would run out of order" % min(todo))
    return todo


def unsafe_ops(ops, in_use):
    """The indexes of the operations that would break the running version.

    in_use is a set of (table, column) pairs the code now in production
    reads or writes. Unsafe: drop_column or rename_column on a column in
    use, and add_column that is not nullable and has no default (old code
    inserts rows without it). Everything else is safe.
    """
    bad = []
    for index, item in enumerate(ops):
        column = (item["table"], item.get("column"))
        if item["op"] in ("drop_column", "rename_column") and column in in_use:
            bad.append(index)
        elif (item["op"] == "add_column" and not item.get("nullable", True)
              and item.get("default") is None):
            bad.append(index)
    return bad
