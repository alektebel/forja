"""
Experts: many Think layers, and each token visits only one of them.

DESIGN DECISION — what if everybody wants the same expert?
  All would wait for its machine.
  CHOSEN: an expert takes only so many tokens. The others skip it: x + 0 is still x.
"""

import numpy as np


async def all_to_all(me, parts):
    """parts[i] is for machine i. Returns a list: what each machine had for me."""
    # TODO: stage 53: Everybody to everybody
    raise NotImplementedError("all_to_all")


def route(scores, limit):
    """scores (tokens, experts). Returns the expert of each token, or -1 if it was full."""
    # TODO: stage 54: Which expert?
    raise NotImplementedError("route")


async def visit(me, expert, x, chosen):
    """Each token to its expert and back. x (tokens, width), expert i lives on machine i."""
    # TODO: stage 55: There and back
    raise NotImplementedError("visit")
