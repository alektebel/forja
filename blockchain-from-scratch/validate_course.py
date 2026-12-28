"""Check the parts of the course that a learner never edits.

Networks with random cuts and random payments must agree in the end, and the coins must be
those that a simple count gives. The examples on the pages must be true. And the stage pages
must match lessons.json. The critic (.claude/skills/stage-critic) does the rest.

    python3 validate_course.py [networks]
"""

import json
import pathlib
import random
import sys
from functools import lru_cache

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "solutions"), str(ROOT.parent), str(ROOT)]
NAMES = "abcdef"


def count(chain):
    """The coins on the line to the tip, counted without apply_tx and run_txs."""
    from money import tx_id
    from world import HALVING
    made, used, free = {}, set(), 0
    for height, name in enumerate(chain.line(chain.tip)):
        txs = chain.entries[name].block.txs
        free += 5000 // 2 ** (height // HALVING)
        for tx in txs:
            for spend in tx.spends:
                place = spend.tx, spend.index
                assert place in made and place not in used, "a coin that is not there, or twice"
                used.add(place)
            made.update({(tx_id(tx), i): coin for i, coin in enumerate(tx.coins)})
    left = {place: coin for place, coin in made.items() if place not in used}
    assert sum(coin.amount for coin in left.values()) == free, "not the money that the rewards made"
    return left


def networks(first, last):
    """Returns how many payments and how many changes of branch there were."""
    import money
    from blocks import make_block
    from keys import public, verify
    from node import Node
    from world import EASIEST, Invalid, Network
    money.verify = lru_cache(None)(verify)
    secret = {name: 11 + i for i, name in enumerate(NAMES)}
    keys = {name: public(s) for name, s in secret.items()}
    start = make_block("0" * 64, 0, 0, EASIEST, (), {}, keys["a"])
    paid = changes = 0
    for seed in range(first, last):
        rng = random.Random(seed)
        network = Network(seed, delay=(1, rng.choice([2, 10, 40])))
        for name in NAMES:
            network.join(Node(name, start, network, keys[name]), rng.random() * 16 / 60 / 3)
        for node in network.nodes.values():
            def watched(old, node=node, real=node.refresh):
                nonlocal changes
                changes += old not in node.chain.line(node.chain.tip)
                real(old)
            node.refresh = watched
        for _ in range(12):
            if rng.random() < 0.3:
                network.cut(rng.sample(NAMES, rng.randrange(1, 4)))
            elif rng.random() < 0.6:
                network.heal()
            for _ in range(3):
                a, b, at = rng.choice(NAMES), rng.choice(NAMES), network.nodes[rng.choice(NAMES)]
                try:
                    tx = money.pay(at.coins(), secret[a], keys[b], rng.randrange(1, 4000), rng.randrange(9))
                except Invalid:
                    continue
                at.on_tx("nobody", tx)
                paid += 1
            network.run(rng.randrange(20, 300))
        network.heal()
        network.run(1500)
        network.power = dict.fromkeys(NAMES, 0)     # nobody finds blocks any more: let the messages arrive
        network.run(400)
        works = {node.chain.entries[node.chain.tip].work for node in network.nodes.values()}
        assert len(works) == 1, f"seed {seed}: some have more work than others"
        for node in network.nodes.values():
            assert count(node.chain) == node.coins(), f"seed {seed}: {node.name} has the wrong coins"
            for tx in node.pool.txs.values():
                money.check_spends(tx, node.coins())
                assert not node.chain.confirmations(money.tx_id(tx)), f"seed {seed}: paid, and still waits"
    return paid, changes


def strangers():
    """Odd messages must neither stop a computer nor change what it has. Returns how many there were."""
    from blocks import make_block, mine
    from hashes import merkle_root
    from keys import public
    from money import pay, tx_id
    from node import Node
    from world import EASIEST, Block, Coin, G, Network, Spend, Tx
    me = public(11)
    first = make_block("0" * 64, 0, 0, EASIEST, (), {}, me)
    network = Network()
    node = Node("a", first, network, me)
    for name in ("a", "b"):
        network.join(node if name == "a" else Node("b", first, network, public(12)))
    good = pay(node.coins(), 11, G, 5, 1)
    spend, coin = good.spends[0], good.coins[0]
    odd = [None, -1, 1.5, float("nan"), float("inf"), "x", "\ud800", "", (), [], (1,), (1, 2), (5, 0), 10 ** 5000, b"x", True, {}, G, (G, -1), (G, 2 ** 200000), (None, 5), (G, 5, 5)]
    txs = [good._replace(**{field: x}) for field in ("spends", "coins", "note") for x in odd]
    txs += [good._replace(spends=(spend._replace(**{field: x}),)) for field in Spend._fields for x in odd]
    txs += [good._replace(coins=(coin._replace(**{field: x}),)) for field in Coin._fields for x in odd]
    txs = [tx for tx in txs if tx != good]
    messages = [("tx", x) for x in odd + txs] + [("want", x) for x in odd] + [("block", x) for x in odd] + [(x, good) for x in odd if type(x) is str]
    base = make_block(node.chain.tip, 1, 60, EASIEST, (), {}, me)

    def block(txs):
        try:
            return Block(mine(base.header._replace(root=merkle_root([tx_id(tx) for tx in txs]))), tuple(txs))
        except (TypeError, ValueError, AttributeError, IndexError):
            return Block(base.header, tuple(txs))
    messages += [("block", Block(mine(base.header), ()))] + [("block", block([base.txs[0], tx])) for tx in txs]
    messages += [("block", block([Tx((), coins, "block 1")])) for coins in [(Coin(10 ** 9, G), Coin(5000 - 10 ** 9, me)), (Coin(5001, me),)]]
    messages += [("block", base._replace(header=base.header._replace(**{field: x}))) for field in base.header._fields for x in odd]
    before = node.coins()
    bad = [m for m in messages if m[1] != good]
    for kind, data in bad:
        node.receive("b", kind, data)
        assert node.coins() == before and not node.pool.txs, f"this was accepted: {kind} {str(data)[:200]}"
    return len(bad)


# What the examples on the pages need before they begin. {stage: code}
FIRST = "start = make_block('0' * 64, 0, 0, EASIEST, (), {}, public(11)); coins = {(tx_id(start.txs[0]), 0): start.txs[0].coins[0]}; "
CHAIN = FIRST + "chain = Chain(start); target = EASIEST; "
NODE = FIRST + """
class Net:
    def __init__(self): self.sent = []
    def neighbours(self, name): return ['bob', 'eve']
    def send(self, *message): self.sent.append(message)
node = Node('ann', start, Net(), public(12))
payment = pay(coins, 11, G, 70, 1)
def block_after(parent, height, txs=(), time=0):
    entry = coins if height == 1 else {}
    return make_block(block_id(parent.header), height, time or height * 60, EASIEST, txs, entry, public(12))
"""
BEFORE = {
    33: CHAIN + "b = make_block(chain.tip, 1, 60, EASIEST, (), {}, 'x'); chain.add(b); first = block_id(start.header); second = chain.tip; c = make_block(second, 2, 120, EASIEST, (), {}, 'x'); chain.add(c); third = chain.tip",
    34: CHAIN + """
for h in range(1, 11):
    chain.add(make_block(chain.tip, h, h * 30, EASIEST, (), {}, 'x'))
tenth, old = chain.tip, EASIEST""",
    35: CHAIN, 36: CHAIN + "block = make_block(chain.tip, 1, 60, EASIEST, (), {}, 'x')",
    37: CHAIN + """
payment = pay(coins, 11, G, 70, 1)
for h in range(1, 4):
    chain.add(make_block(chain.tip, h, h * 60, EASIEST, (payment,) if h == 1 else (), coins, 'x'))""",
    38: CHAIN + """
payment = pay(coins, 11, G, 70, 1)
first = chain.tip
chain.add(make_block(first, 1, 60, EASIEST, (payment,), coins, 'x')); old = chain.tip
chain.add(make_block(first, 1, 61, EASIEST, (), coins, 'x')); chain.add(make_block(block_id(make_block(first, 1, 61, EASIEST, (), coins, 'x').header), 2, 120, EASIEST, (), coins, 'x')); new = chain.tip""",
    39: "pool = Pool()", 40: "pool = Pool(); coins = {('t', 0): Coin(80, public(11))}",
    41: "pool = Pool(); coins = {('t', i): Coin(80, public(11)) for i in range(3)}\nfor i, f in enumerate((3, 9, 5)): pool.add(pay({('t', i): coins['t', i]}, 11, G, 60, f), coins)",
    42: "pool = Pool()", 43: NODE, 44: NODE,
    45: NODE + """
old = block_after(start, 1, (payment,)); node.chain.add(old); old = node.chain.tip
b = block_after(start, 1, time=61); node.chain.add(b); node.chain.add(block_after(b, 2))""",
    46: NODE + "block = block_after(start, 1); wrong = block_after(start, 1, time=61); wrong = wrong._replace(txs=wrong.txs * 2)",
    47: NODE + "second = block_after(block_after(start, 1), 2)", 48: NODE,
}


def examples():
    """The examples on the pages say what the official code really does."""
    import doctest
    import importlib
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    names = {}
    for file in ("world", *dict.fromkeys(lesson["file"][:-3] for lesson in lessons)):
        names.update(vars(importlib.import_module(file)))
    for lesson in lessons:
        own = dict(names)
        exec(BEFORE.get(lesson["id"], ""), own)
        test = doctest.DocTestParser().get_doctest(lesson["example"] + "\n", own, f"stage {lesson['id']}", None, 0)
        result = doctest.DocTestRunner(verbose=False).run(test)
        assert result.attempted and not result.failed, f"stage {lesson['id']}: the example is wrong"
    return len(lessons)


def pages():
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    from stage_checks import CHECKS
    course = load("blockchain-from-scratch")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    assert len(lessons) == len(CHECKS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(lessons)
    return len(lessons)


if __name__ == "__main__":
    number = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    paid, changes = networks(0, number)
    print(f"{number} networks agree in the end, after {paid} payments and {changes} changes of branch")
    print(f"{strangers()} odd messages change nothing")
    print(f"{examples()} examples are true")
    print(f"{pages()} stage pages match lessons.json")
