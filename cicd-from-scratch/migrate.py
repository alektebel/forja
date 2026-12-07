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
    raise NotImplementedError("stage 29")


def unsafe_ops(ops, in_use):
    """The indexes of the operations that would break the running version.

    in_use is a set of (table, column) pairs the code now in production
    reads or writes. Unsafe: drop_column or rename_column on a column in
    use, and add_column that is not nullable and has no default (old code
    inserts rows without it). Everything else is safe.
    """
    raise NotImplementedError("stage 30")
