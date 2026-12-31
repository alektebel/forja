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
    # TODO: stage 17: The same dice
    raise NotImplementedError("order")


def my_rows(step, count, batch, rank, size):
    """The rows of this machine at this step. All machines together take `batch` rows."""
    # TODO: stage 18: Who takes which rows?
    raise NotImplementedError("my_rows")
