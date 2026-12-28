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
        wanted = {spend[:2] for spend in tx.spends}
        return [name for name, other in self.txs.items()
                if any(spend[:2] in wanted for spend in other.spends)]

    def add(self, tx, coins):
        """Let it wait, if it is correct. Rivals must go, but only if it pays more than all of them."""
        check_spends(tx, coins)
        check_amounts(tx, coins)
        rivals = self.rivals(tx)
        if rivals and fee(tx, coins) <= sum(fee(self.txs[name], coins) for name in rivals):
            raise Invalid("another payment already uses this coin")
        for name in rivals:
            del self.txs[name]
        self.txs[tx_id(tx)] = tx

    def pick(self, coins, most):
        """The transactions for the next block: those with the highest fee, `most` or fewer."""
        return sorted(self.txs.values(), key=lambda tx: -fee(tx, coins))[:most]

    def clean(self, coins):
        """Remove those that use a coin that does not exist any more."""
        self.txs = {name: tx for name, tx in self.txs.items()
                    if all(spend[:2] in coins for spend in tx.spends)}
