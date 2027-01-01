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
    # TODO: stage 20: The frontier
    raise NotImplementedError("frontier")


def smallest_setting(rows, target):
    """The smallest setting whose recall reaches the target."""
    # TODO: stage 21: The smallest that is good enough
    raise NotImplementedError("smallest_setting")


def tune_and_report(make_search, settings, tune, held_out, k, target, counted):
    """Choose on tune=(queries, gold), measure on held_out=(queries, gold).

    Returns {"setting", "tune_recall", "held_out_recall"}.
    """
    # TODO: stage 22: Tune on one set, report on another
    raise NotImplementedError("tune_and_report")
