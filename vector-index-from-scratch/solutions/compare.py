"""Choosing an index: compare them at equal recall.

Each index gives a row {"name", "recall", "work", "bytes", ...}, measured after its dial
was tuned to a target recall.

DESIGN DECISION — compare what against what?
  "HNSW is 12x faster than brute force" means nothing without the recall it kept, and an
  nprobe of 4 cannot be compared with an ef of 40. CHOSEN: tune each index to the same
  recall first; then compare the one cost you care about (work, bytes or seconds) among the
  rows that reach the floor.
"""


def choose(rows, floor, by):
    """The name of the row with the smallest rows[by] among those with recall >= floor."""
    good = [row for row in rows if row["recall"] >= floor]
    if not good:
        raise ValueError(f"no index reaches a recall of {floor}")
    return min(good, key=lambda row: (row[by], row["name"]))["name"]
