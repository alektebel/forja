"""
A grid: wide layers in each row, copies in each column.

DESIGN DECISION — which machines share a layer?
  Wide layers talk many times in each step, copies only once.
  CHOSEN: neighbours, with the fast wires between them, are one row.
"""

import numpy as np

import wide
from copies import average
from talk import total


def teams(me, columns):
    """(my row, my column) in a grid with so many columns. Machine 0 is the first row's first."""
    # TODO: stage 51: Rows and columns
    raise NotImplementedError("teams")


async def gradients(me, layers, params, x, y, columns):
    """My rows of the batch, my part of each layer. Returns (loss of all rows, gradients)."""
    # TODO: stage 52: Two ways at once
    raise NotImplementedError("gradients")
