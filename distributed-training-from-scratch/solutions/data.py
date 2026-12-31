"""
Data: who trains on which rows.

DESIGN DECISION — one machine that hands out the rows?
  Everybody would wait for it.
  CHOSEN: nobody asks. Each machine computes the same order from the same number, and
  takes its own rows. So the step alone says which rows come: easy to continue later.
"""

from random import Random


def order(count, epoch):
    """The numbers 0 to count - 1, mixed. The same epoch gives the same order."""
    rows = list(range(count))
    Random(epoch).shuffle(rows)
    return rows


def my_rows(step, count, batch, rank, size):
    """The rows of this machine at this step. All machines together take `batch` rows."""
    epoch, at = divmod(step, count // batch)
    return order(count, epoch)[at * batch:(at + 1) * batch][rank::size]
