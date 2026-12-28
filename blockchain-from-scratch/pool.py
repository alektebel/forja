"""
The pool: payments that wait for a block.
"""

from money import check_amounts, check_spends, fee, tx_id
from world import Invalid


class Pool:
    def __init__(self):
        self.txs = {}               # name: transaction

    def rivals(self, tx):
        """The names of waiting transactions that want to use a coin that `tx` uses too."""
        # TODO: stage 39: The same coin twice
        raise NotImplementedError("Pool.rivals")

    def add(self, tx, coins):
        """Let it wait, if it is correct. Rivals must go, but only if it pays more than all of them."""
        # TODO: stage 40: Who pays more?
        raise NotImplementedError("Pool.add")

    def pick(self, coins, most):
        """The transactions for the next block: those with the highest fee, `most` or fewer."""
        # TODO: stage 41: The best first
        raise NotImplementedError("Pool.pick")

    def clean(self, coins):
        """Remove those that use a coin that does not exist any more."""
        # TODO: stage 42: Tidy up
        raise NotImplementedError("Pool.clean")
