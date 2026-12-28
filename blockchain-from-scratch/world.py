"""Provided, not an exercise: the shapes of the data, the curve, and a network of computers.

DESIGN DECISION: real numbers or small ones?
  With a small curve you could check the sums by hand, and anybody could break the keys.
  CHOSEN: the curve that Bitcoin uses. Your signatures are as large as real ones.
"""

import heapq
from random import Random
from typing import NamedTuple, Optional

# --- the curve: points (x, y) with y*y = x*x*x + 7, and all sums modulo P --------
P = 2 ** 256 - 2 ** 32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141     # N times G is nothing
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

EASIEST = 2 ** 252              # a target: 1 of 16 random block numbers is below it
SPACING = 60                    # seconds that should pass between two blocks
WINDOW = 10                     # the target changes after so many blocks
HALVING = 100                   # the reward halves after so many blocks


class Invalid(Exception):
    """This breaks a rule. The message says which one."""


class Coin(NamedTuple):
    """Money in one piece: how much, and whose. The owner is a public key."""
    amount: int
    owner: tuple


class Spend(NamedTuple):
    """Uses up a coin: number `index` that the transaction `tx` made."""
    tx: str
    index: int
    signature: Optional[tuple] = None


class Tx(NamedTuple):
    """A transaction: uses up coins and makes new ones. `note` is any text."""
    spends: tuple
    coins: tuple
    note: str = ""


class Header(NamedTuple):
    """The head of a block. Its number (block_id) stands for the whole block."""
    parent: str                 # the block before
    root: str                   # stands for all transactions
    time: int
    target: int                 # the number of this block must be below it
    nonce: int = 0


class Block(NamedTuple):
    header: Header
    txs: tuple


# --- strangers --------------------------------------------------------------------

def _number(x, low=0):
    return type(x) is int and low <= x <= 2 ** 256


def _text(x):
    return type(x) is str and len(x) <= 1000 and x.isprintable()


def _point(x):
    return type(x) is tuple and len(x) == 2 and all(map(_number, x)) and (x[1] ** 2 - x[0] ** 3 - 7) % P == 0


def _tx(x):
    return (type(x) is Tx and type(x.spends) is tuple and type(x.coins) is tuple and _text(x.note)
            and all(type(s) is Spend and _text(s.tx) and _number(s.index) and
                    (s.signature is None or type(s.signature) is tuple and len(s.signature) == 2
                     and _point(s.signature[0]) and _number(s.signature[1])) for s in x.spends)
            and all(type(c) is Coin and _number(c.amount, -2 ** 256) and _point(c.owner) for c in x.coins))


def sound(kind, data):
    """Whether a message has the right shape: numbers where numbers belong, and none too large.

    Anybody can send anything. This does not look at the rules of money: that is your part.
    """
    if kind == "want":
        return _text(data)
    if kind == "tx":
        return _tx(data)
    return (kind == "block" and type(data) is Block and type(data.header) is Header
            and all(map(_text, data.header[:2])) and all(map(_number, data.header[2:]))
            and data.header.target > 0 and type(data.txs) is tuple and all(map(_tx, data.txs)))


# --- the network -----------------------------------------------------------------

class Network:
    """Computers that send each other messages, and find blocks from time to time. No real time passes."""

    def __init__(self, seed=1, delay=(1, 4)):
        self.now = 0
        self.random = Random(seed)
        self.delay = delay
        self.nodes = {}             # name: node
        self.power = {}             # name: how many numbers it can try in a second
        self.sides = {}             # name: which side of a cut it is on
        self.queue, self.count = [], 0

    def join(self, node, power=0):
        self.nodes[node.name], self.power[node.name], self.sides[node.name] = node, power, 0

    def neighbours(self, name):
        return [other for other in self.nodes if other != name]

    def cut(self, names):
        """These cannot talk to the others any more."""
        for name in self.sides:
            self.sides[name] = int(name in names)

    def heal(self):
        self.cut(())

    def send(self, sender, receiver, kind, data):
        """The message arrives a few seconds later, or never if the network is cut."""
        if self.sides[sender] == self.sides[receiver]:
            self.count += 1
            when = self.now + self.random.uniform(*self.delay)
            heapq.heappush(self.queue, (when, self.count, sender, receiver, kind, data))

    def run(self, seconds):
        """Let time pass. Who finds the next block is chance: the more power, the more often."""
        end = self.now + seconds
        while True:
            name, found = None, end
            for miner, power in self.power.items():
                if power:
                    tries = 2 ** 256 / self.nodes[miner].next_target()
                    when = self.now + self.random.expovariate(power / tries)
                    if when < found:
                        name, found = miner, when
            if self.queue and self.queue[0][0] <= found:
                self.now, _, sender, receiver, kind, data = heapq.heappop(self.queue)
                if self.sides[sender] == self.sides[receiver]:
                    self.nodes[receiver].receive(sender, kind, data)
                continue
            self.now = found
            if name is None:
                return
            self.nodes[name].found(int(self.now))
