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
    # TODO: stage 23: A lottery
    raise NotImplementedError("enough_work")


def mine(header):
    """The same header with the first nonce, from header.nonce on, that gives enough work."""
    # TODO: stage 24: Dig
    raise NotImplementedError("mine")


def work(target):
    """How many nonces you have to try for this target, on average."""
    # TODO: stage 25: How much was that?
    raise NotImplementedError("work")


def next_target(target, seconds):
    """The next target, when the last WINDOW blocks took so many seconds.

    Twice as long as planned: twice as large. But at most 4 times larger or smaller, and
    never larger than EASIEST.
    """
    # TODO: stage 26: Always the same speed
    raise NotImplementedError("next_target")


def reward(height):
    """New money for block number `height`: 5000, and half of it after each HALVING blocks."""
    # TODO: stage 27: New money
    raise NotImplementedError("reward")


def first_tx(height, owner, amount):
    """The first transaction of a block. It spends nothing and pays the miner. note is "block 7"."""
    # TODO: stage 28: The first line
    raise NotImplementedError("first_tx")


def check_first(first, height, most):
    """Invalid if this is not the first transaction of a block at this height, or if it takes more than `most`."""
    # TODO: stage 29: How much may they take?
    raise NotImplementedError("check_first")


def run_txs(txs, coins):
    """Check and apply the transactions in their order. Returns (coins after them, all fees)."""
    # TODO: stage 30: One after the other
    raise NotImplementedError("run_txs")


def make_block(parent, height, time, target, txs, coins, owner):
    """A mined block after `parent`, with a first transaction that takes the reward and the fees."""
    # TODO: stage 31: Make a block
    raise NotImplementedError("make_block")


def check_body(block, height, coins):
    """The coins after this block. Invalid if it is empty, the root is wrong, or a transaction is."""
    # TODO: stage 32: Trust nobody
    raise NotImplementedError("check_body")
