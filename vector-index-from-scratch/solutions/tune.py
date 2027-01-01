"""The frontier: recall against work for each setting of a dial, and choosing one honestly.

A dial is nprobe for IVF or ef for HNSW: turned up, the index finds more and works more.
make_search(setting) returns a search(query, k) with that dial set.

DESIGN DECISION — tune on the queries you report?
  The setting that reaches 0.9 on the queries it was chosen on will do a little worse on
  queries it has never seen, and the table will not show it. CHOSEN: tune on one set,
  report on another, and return both numbers, so the gap is in the output.

DESIGN DECISION — the smallest setting, or the best?
  CHOSEN: the smallest setting that reaches the target; more only costs work. If none
  reaches it, say so (ValueError) instead of returning the largest and calling it tuned.
"""

from exact import mean_recall
from measure import work_per_query


def frontier(make_search, settings, queries, gold, k, counted):
    """[{"setting", "recall", "work"}] for each setting, in the order given."""
    rows = []
    for setting in settings:
        search = make_search(setting)
        rows.append({"setting": setting, "recall": mean_recall(search, queries, gold, k),
                     "work": work_per_query(search, queries, k, counted)})
    return rows


def smallest_setting(rows, target):
    """The smallest setting whose recall reaches the target."""
    good = [row["setting"] for row in rows if row["recall"] >= target]
    if not good:
        raise ValueError(f"no setting reaches a recall of {target}")
    return min(good)


def tune_and_report(make_search, settings, tune, held_out, k, target, counted):
    """Choose on tune=(queries, gold), measure on held_out=(queries, gold).

    Returns {"setting", "tune_recall", "held_out_recall"}.
    """
    setting = smallest_setting(frontier(make_search, settings, *tune, k, counted), target)
    search = make_search(setting)
    return {"setting": setting, "tune_recall": mean_recall(search, *tune, k),
            "held_out_recall": mean_recall(search, *held_out, k)}
