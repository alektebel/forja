"""
The chain. It is really a tree: two blocks can have the same parent.

DESIGN DECISION: how do we go back when another branch wins?
  You can take back each payment, one by one. It saves memory, and one mistake is enough.
  CHOSEN: keep the coins after each block. Going back means looking at another entry.
"""

from typing import NamedTuple

from blocks import block_id, check_body, enough_work, next_target, work
from world import WINDOW, Block, Invalid
from money import tx_id


class Entry(NamedTuple):
    block: Block
    height: int                 # how many blocks are before it
    work: int                   # of this block and all before it
    coins: dict                 # what exists after it


class Chain:
    def __init__(self, first):
        self.tip = block_id(first.header)       # the end of the branch that counts
        self.entries = {self.tip: Entry(first, 0, work(first.header.target), check_body(first, 0, {}))}

    def line(self, name):
        """All blocks from the first one to this one, as a list of names."""
        # TODO: stage 33: From the first to the last
        raise NotImplementedError("Chain.line")

    def target_after(self, parent):
        """The target for a block after `parent`: usually the same as that of `parent`.

        But if the height of the parent is WINDOW, 2 * WINDOW, ..., it is next_target, for the
        seconds between the parent and the block WINDOW places before it.
        """
        # TODO: stage 34: Harder or easier
        raise NotImplementedError("Chain.target_after")

    def check_header(self, header):
        """Invalid if it is not later than its parent, has the wrong target or not enough work."""
        # TODO: stage 35: Look at the head first
        raise NotImplementedError("Chain.check_header")

    def add(self, block):
        """Check the block and keep it. If its branch has more work than the tip, it is the new tip."""
        # TODO: stage 36: The branch with more work
        raise NotImplementedError("Chain.add")

    def confirmations(self, name):
        """How deep a transaction is: 1 in the tip, 2 in the block before it. Not on the line to the tip: 0."""
        # TODO: stage 37: How deep?
        raise NotImplementedError("Chain.confirmations")

    def dropped(self, old, new):
        """The transactions on the line to `old` that are not on the line to `new`, without first ones."""
        # TODO: stage 38: What was lost
        raise NotImplementedError("Chain.dropped")
