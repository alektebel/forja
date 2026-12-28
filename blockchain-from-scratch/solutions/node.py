"""
A computer in the network. It trusts nobody, and checks everything itself.
"""

from blocks import block_id, make_block
from chain import Chain
from money import tx_id
from pool import Pool
from world import Invalid, sound

MOST = 20                       # transactions in a block, without the first


class Node:
    def __init__(self, name, first, network, owner):
        self.name, self.network, self.owner = name, network, owner
        self.chain, self.pool = Chain(first), Pool()
        self.waiting = {}           # name of a parent that is missing: blocks that need it

    def coins(self):
        """Given: what exists after the tip."""
        return self.chain.entries[self.chain.tip].coins

    def next_target(self):
        """Given: the target for the next block."""
        return self.chain.target_after(self.chain.tip)

    def tell(self, kind, data, but=None):
        """Send a message to all neighbours, except to `but`."""
        for other in self.network.neighbours(self.name):
            if other != but:
                self.network.send(self.name, other, kind, data)

    def on_tx(self, sender, tx):
        """A payment arrives. If it is new and correct, let it wait and tell the others."""
        if tx_id(tx) in self.pool.txs:
            return
        try:
            self.pool.add(tx, self.coins())
        except Invalid:
            return
        self.tell("tx", tx, but=sender)

    def refresh(self, old):
        """The tip was `old` and has changed: bring the pool up to date.

        Payments that lost their block wait again, if they are still correct.
        """
        self.pool.clean(self.coins())
        for tx in self.chain.dropped(old, self.chain.tip):
            try:
                self.pool.add(tx, self.coins())
            except Invalid:
                pass

    def accept(self, sender, block):
        """A block whose parent we know: add it, refresh the pool if the tip changed, tell the others.

        Returns False if it is not correct.
        """
        old = self.chain.tip
        try:
            self.chain.add(block)
        except Invalid:
            return False
        if self.chain.tip != old:
            self.refresh(old)
        self.tell("block", block, but=sender)
        return True

    def on_block(self, sender, block):
        """A block arrives. Known: do nothing. Parent missing: keep it, and ask the sender for the parent.

        Otherwise accept it, and then those that were waiting for it.
        """
        name, parent = block_id(block.header), block.header.parent
        if name in self.chain.entries:
            return
        if parent not in self.chain.entries:
            self.waiting.setdefault(parent, []).append(block)
            self.network.send(self.name, sender, "want", parent)
        elif self.accept(sender, block):
            for child in self.waiting.pop(name, []):
                self.on_block(sender, child)

    def on_want(self, sender, name):
        """Given: somebody asks for a block."""
        if name in self.chain.entries:
            self.network.send(self.name, sender, "block", self.chain.entries[name].block)

    def receive(self, sender, kind, data):
        """Given: sends each kind of message to its place. Drops what has not even the right shape."""
        if not sound(kind, data):
            return
        {"tx": self.on_tx, "block": self.on_block, "want": self.on_want}[kind](sender, data)

    def found(self, time):
        """This computer found a block at this time: make it from the pool, and treat it like any other."""
        tip, coins = self.chain.entries[self.chain.tip], self.coins()
        time = max(time, tip.block.header.time + 1)
        block = make_block(self.chain.tip, tip.height + 1, time, self.next_target(),
                           self.pool.pick(coins, MOST), coins, self.owner)
        self.on_block(self.name, block)
