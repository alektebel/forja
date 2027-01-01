"""Metadata filters: "search only the patents from 2021".

Each key has metadata, a dict like {"source": "news", "year": 2021}. A filter `where` is a
dict of fields and the values allowed: {"source": "patent"} or {"year": {2020, 2021}}.

DESIGN DECISION — filter before the search, or after?
  After (post-filter): ask the index for the top k, then drop what does not match. Cheap,
  and wrong for a rare filter: if 1 document in 20 is a patent, the top 10 often holds no
  patent at all, and the answer is short or empty.
  Before (pre-filter): keep only what matches, then search that. Exact, and its cost is the
  number of matches; an approximate index built on everything cannot be used for the subset.
  CHOSEN: both, measured. And the common repair of the post-filter: ask again for twice as
  many until k match or everything has been asked for.
"""

from exact import scan


def matches(info, where):
    """True if every field of where allows info's value (one value, or a set/list of them)."""
    for field, allowed in where.items():
        value = info.get(field)
        if value != allowed and not (isinstance(allowed, (set, list, tuple)) and value in allowed):
            return False
    return True


def pre_filter_search(query, vectors, meta, where, k, score):
    """Exact top k among only the vectors whose metadata matches."""
    keep = {key: v for key, v in vectors.items() if matches(meta[key], where)}
    return scan(query, keep, k, score)


def post_filter_search(search, meta, where, query, k):
    """search(query, k), then drop the rows whose metadata does not match."""
    return [row for row in search(query, k) if matches(meta[row[0]], where)]


def overfetch_search(search, meta, where, query, k, n):
    """Post-filter, asking for k, 2k, 4k ... rows until k match or all n were asked for."""
    fetch = k
    while True:
        rows = post_filter_search(search, meta, where, query, fetch)
        if len(rows) >= k or fetch >= n:
            return rows[:k]
        fetch *= 2
