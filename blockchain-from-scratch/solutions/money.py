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
    return digest([[(spend.tx, spend.index) for spend in tx.spends], tx.coins, tx.note])


def balance(coins, owner):
    """Given: what somebody has."""
    return sum(coin.amount for coin in coins.values() if coin.owner == owner)


def choose(coins, owner, amount):
    """Places of coins of this owner that are together worth `amount` or more. The largest first.

    Invalid if the owner does not have that much.
    """
    mine = [place for place in coins if coins[place].owner == owner]
    chosen, total = [], 0
    for place in sorted(mine, key=lambda place: -coins[place].amount):
        if total >= amount:
            break
        chosen.append(place)
        total += coins[place].amount
    if total < amount:
        raise Invalid(f"you have {total}, and need {amount}")
    return chosen


def sign_tx(tx, secret):
    """The same transaction, with a signature of its tx_id in each spend."""
    signature = sign(secret, tx_id(tx))
    return tx._replace(spends=tuple(spend._replace(signature=signature) for spend in tx.spends))


def pay(coins, secret, to, amount, fee):
    """A signed transaction that gives `amount` to `to`. What is left, less the fee, comes back."""
    me = public(secret)
    places = choose(coins, me, amount + fee)
    change = sum(coins[place].amount for place in places) - amount - fee
    made = [Coin(amount, to)]
    if change:
        made.append(Coin(change, me))
    return sign_tx(Tx(tuple(Spend(*place) for place in places), tuple(made)), secret)


def fee(tx, coins):
    """What the spent coins are worth, less what the new ones are worth."""
    return sum(coins[spend[:2]].amount for spend in tx.spends) - sum(coin.amount for coin in tx.coins)


def check_spends(tx, coins):
    """Invalid if a coin does not exist, is used twice, or is not signed by its owner."""
    places = [spend[:2] for spend in tx.spends]
    if not places or len(set(places)) < len(places):
        raise Invalid("no coins, or one coin twice")
    for spend in tx.spends:
        if spend[:2] not in coins:
            raise Invalid("this coin does not exist, or is spent")
        if spend.signature is None or not verify(coins[spend[:2]].owner, tx_id(tx), spend.signature):
            raise Invalid("this is not the owner's signature")


def check_amounts(tx, coins):
    """Invalid if a new coin is not worth 1 or more, or if they are worth more than the old ones."""
    if any(coin.amount < 1 for coin in tx.coins):
        raise Invalid("a coin must be worth something")
    if fee(tx, coins) < 0:
        raise Invalid("this makes money out of nothing")


def apply_tx(tx, coins):
    """The coins after this transaction, as a new dict."""
    after = dict(coins)
    for spend in tx.spends:
        del after[spend[:2]]
    name = tx_id(tx)
    for index, coin in enumerate(tx.coins):
        after[name, index] = coin
    return after
