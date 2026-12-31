"""
Short numbers: two bytes for each weight in place of four.

DESIGN DECISION — train with short numbers only?
  0.5 + 0.0001 is 0.5 again, so small steps disappear for ever.
  CHOSEN: compute with short numbers, and collect the steps in long ones.
"""

import numpy as np


def bf16(x):
    """The nearest numbers with only 8 binary digits, like the type bfloat16."""
    # TODO: stage 58: Only 8 digits
    raise NotImplementedError("bf16")


class Master:
    """Keeps the exact weights, and gives out short copies."""

    def __init__(self, weights, adam):
        self.exact, self.adam = weights, adam

    def step(self, grad, lr):
        """Update the exact weights. Returns the short copy for the next forward."""
        # TODO: stage 59: Small steps get lost
        raise NotImplementedError("Master.step")
