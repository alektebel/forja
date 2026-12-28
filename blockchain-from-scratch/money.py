"""
Money. There are no accounts, only coins: a dict {(transaction, index): Coin}.

DESIGN DECISION: accounts or coins?
  An account is a number that goes up and down. Then you must remember which payments were
  already made, or somebody sends yours twice.
  CHOSEN: coins. Each can be used once, and then it is gone.
"""

from hashes import digest
from keys import public, sign, verify
from world import Coin, Invalid, Spend, Tx


def tx_id(tx):
    """The name of a transaction: the digest of all but the signatures."""
    # TODO: stage 15: The name of a payment
    raise NotImplementedError("tx_id")


def balance(coins, owner):
    """Given: what somebody has."""
    return sum(coin.amount for coin in coins.values() if coin.owner == owner)


def choose(coins, owner, amount):
    """Places of coins of this owner that are together worth `amount` or more. The largest first.

    Invalid if the owner does not have that much.
    """
    # TODO: stage 16: Which coins?
    raise NotImplementedError("choose")


def sign_tx(tx, secret):
    """The same transaction, with a signature of its tx_id in each spend."""
    # TODO: stage 17: Sign a payment
    raise NotImplementedError("sign_tx")


def pay(coins, secret, to, amount, fee):
    """A signed transaction that gives `amount` to `to`. What is left, less the fee, comes back."""
    # TODO: stage 18: Pay
    raise NotImplementedError("pay")


def fee(tx, coins):
    """What the spent coins are worth, less what the new ones are worth."""
    # TODO: stage 19: What is missing
    raise NotImplementedError("fee")


def check_spends(tx, coins):
    """Invalid if a coin does not exist, is used twice, or is not signed by its owner."""
    # TODO: stage 20: Is it yours?
    raise NotImplementedError("check_spends")


def check_amounts(tx, coins):
    """Invalid if a new coin is not worth 1 or more, or if they are worth more than the old ones."""
    # TODO: stage 21: Money out of nothing
    raise NotImplementedError("check_amounts")


def apply_tx(tx, coins):
    """The coins after this transaction, as a new dict."""
    # TODO: stage 22: It is done
    raise NotImplementedError("apply_tx")
