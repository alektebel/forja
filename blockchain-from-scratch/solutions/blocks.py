"""
Blocks: a page of transactions that somebody had to work for.
"""

from hashes import digest, merkle_root
from money import apply_tx, check_amounts, check_spends, fee, tx_id
from world import EASIEST, HALVING, SPACING, WINDOW, Block, Coin, Header, Invalid, Tx


def block_id(header):
    """Given: the number of a block, as 64 hex digits."""
    return digest(header)


def enough_work(header):
    """Whether the number of this block is below its target."""
    return int(block_id(header), 16) < header.target


def mine(header):
    """The same header with the first nonce, from header.nonce on, that gives enough work."""
    while not enough_work(header):
        header = header._replace(nonce=header.nonce + 1)
    return header


def work(target):
    """How many nonces you have to try for this target, on average."""
    return 2 ** 256 // target


def next_target(target, seconds):
    """The next target, when the last WINDOW blocks took so many seconds.

    Twice as long as planned: twice as large. But at most 4 times larger or smaller, and
    never larger than EASIEST.
    """
    planned = WINDOW * SPACING
    seconds = max(planned // 4, min(planned * 4, seconds))
    return min(EASIEST, target * seconds // planned)


def reward(height):
    """New money for block number `height`: 5000, and half of it after each HALVING blocks."""
    return 5000 >> height // HALVING


def first_tx(height, owner, amount):
    """The first transaction of a block. It spends nothing and pays the miner. note is "block 7"."""
    return Tx((), (Coin(amount, owner),), f"block {height}")


def check_first(first, height, most):
    """Invalid if this is not the first transaction of a block at this height, or if it takes more than `most`."""
    if first.spends or first.note != f"block {height}":
        raise Invalid("this is no first transaction for this block")
    if any(coin.amount < 0 for coin in first.coins):
        raise Invalid("a coin is worth less than nothing")
    if sum(coin.amount for coin in first.coins) > most:
        raise Invalid("the miner takes too much")


def run_txs(txs, coins):
    """Check and apply the transactions in their order. Returns (coins after them, all fees)."""
    fees = 0
    for tx in txs:
        check_spends(tx, coins)
        check_amounts(tx, coins)
        fees += fee(tx, coins)
        coins = apply_tx(tx, coins)
    return coins, fees


def make_block(parent, height, time, target, txs, coins, owner):
    """A mined block after `parent`, with a first transaction that takes the reward and the fees."""
    _, fees = run_txs(txs, coins)
    txs = (first_tx(height, owner, reward(height) + fees), *txs)
    root = merkle_root([tx_id(tx) for tx in txs])
    return Block(mine(Header(parent, root, time, target)), txs)


def check_body(block, height, coins):
    """The coins after this block. Invalid if it is empty, the root is wrong, or a transaction is."""
    if not block.txs or merkle_root([tx_id(tx) for tx in block.txs]) != block.header.root:
        raise Invalid("the root is not that of these transactions")
    first, *others = block.txs
    after, fees = run_txs(others, coins)
    check_first(first, height, reward(height) + fees)
    return apply_tx(first, after)
