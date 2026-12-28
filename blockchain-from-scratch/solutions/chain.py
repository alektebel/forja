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
        names = [name]
        while self.entries[name].height > 0:
            name = self.entries[name].block.header.parent
            names.append(name)
        return names[::-1]

    def target_after(self, parent):
        """The target for a block after `parent`: usually the same as that of `parent`.

        But if the height of the parent is WINDOW, 2 * WINDOW, ..., it is next_target, for the
        seconds between the parent and the block WINDOW places before it.
        """
        entry = self.entries[parent]
        old = entry.block.header.target
        if entry.height == 0 or entry.height % WINDOW:
            return old
        start = self.entries[self.line(parent)[-1 - WINDOW]].block.header.time
        return next_target(old, entry.block.header.time - start)

    def check_header(self, header):
        """Invalid if it is not later than its parent, has the wrong target or not enough work."""
        if header.time <= self.entries[header.parent].block.header.time:
            raise Invalid("this block is not later than its parent")
        if header.target != self.target_after(header.parent):
            raise Invalid("this is not the target")
        if not enough_work(header):
            raise Invalid("not enough work")

    def add(self, block):
        """Check the block and keep it. If its branch has more work than the tip, it is the new tip."""
        self.check_header(block.header)
        parent = self.entries[block.header.parent]
        height = parent.height + 1
        coins = check_body(block, height, parent.coins)
        name = block_id(block.header)
        self.entries[name] = Entry(block, height, parent.work + work(block.header.target), coins)
        if self.entries[name].work > self.entries[self.tip].work:
            self.tip = name

    def confirmations(self, name):
        """How deep a transaction is: 1 in the tip, 2 in the block before it. Not on the line to the tip: 0."""
        for depth, block in enumerate(reversed(self.line(self.tip)), 1):
            if name in [tx_id(tx) for tx in self.entries[block].block.txs]:
                return depth
        return 0

    def dropped(self, old, new):
        """The transactions on the line to `old` that are not on the line to `new`, without first ones."""
        stay = set(self.line(new))
        gone = [self.entries[name].block for name in self.line(old) if name not in stay]
        again = {tx_id(tx) for name in stay for tx in self.entries[name].block.txs}
        return [tx for block in gone for tx in block.txs[1:] if tx_id(tx) not in again]
