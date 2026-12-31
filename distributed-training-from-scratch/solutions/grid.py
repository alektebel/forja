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
    row, column = divmod(me.rank, columns)
    first = row * columns
    return me.team(range(first, first + columns)), me.team(range(column, me.size, columns))


async def gradients(me, layers, params, x, y, columns):
    """My rows of the batch, my part of each layer. Returns (loss of all rows, gradients)."""
    row, column = teams(me, columns)
    scores, saved = await wide.forward_all(row, layers, params, x)
    loss, g = await wide.loss(row, scores, y)
    grads = await wide.backward_all(row, layers, params, saved, g)
    loss = await total(column, np.array(loss)) / column.size
    return float(loss), await average(column, grads)
