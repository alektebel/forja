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
        # TODO: stage 43: Tell the others
        raise NotImplementedError("Node.tell")

    def on_tx(self, sender, tx):
        """A payment arrives. If it is new and correct, let it wait and tell the others."""
        # TODO: stage 44: A payment arrives
        raise NotImplementedError("Node.on_tx")

    def refresh(self, old):
        """The tip was `old` and has changed: bring the pool up to date.

        Payments that lost their block wait again, if they are still correct.
        """
        # TODO: stage 45: After a change
        raise NotImplementedError("Node.refresh")

    def accept(self, sender, block):
        """A block whose parent we know: add it, refresh the pool if the tip changed, tell the others.

        Returns False if it is not correct.
        """
        # TODO: stage 46: A good block
        raise NotImplementedError("Node.accept")

    def on_block(self, sender, block):
        """A block arrives. Known: do nothing. Parent missing: keep it, and ask the sender for the parent.

        Otherwise accept it, and then those that were waiting for it.
        """
        # TODO: stage 47: A piece is missing
        raise NotImplementedError("Node.on_block")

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
        # TODO: stage 48: Your turn
        raise NotImplementedError("Node.found")
