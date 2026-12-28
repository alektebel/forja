"""Provided, not an exercise: your money, as far as it goes.

    python3 run.py
"""

import json
import pathlib
from functools import lru_cache
from random import Random

from world import EASIEST, Network

PEOPLE = {"ann": 11, "bob": 12, "shop": 13, "eve": 14, "thief": 15}         # their secrets
POWER = {"ann": 3, "bob": 3, "shop": 2, "eve": 2, "thief": 0}               # tenths of all


def line(label, value):
    print(f"  {label:<12} {value}", flush=True)


def heights(network):
    return ", ".join(f"{name} {node.chain.entries[node.chain.tip].height}"
                     for name, node in network.nodes.items())


def run():
    from hashes import check_proof, digest, merkle_root, proof
    line("fingerprint", f"'pay 10' {digest('pay 10')[:12]}...  'pay 11' {digest('pay 11')[:12]}...")
    ids = [digest(i) for i in range(1000)]
    partners = proof(ids, 700)
    assert check_proof(ids[700], partners, merkle_root(ids))
    line("proof", f"{len(partners)} fingerprints prove that number 700 is one of 1000")

    from keys import public, sign, steal, verify
    from world import N
    keys = {name: public(secret) for name, secret in PEOPLE.items()}
    line("key", f"ann is {keys['ann'][0]:x}"[:40] + "...")
    signature = sign(PEOPLE["ann"], "pay 10")
    line("signature", f"'pay 10' {verify(keys['ann'], 'pay 10', signature)}, "
                      f"'pay 99' {verify(keys['ann'], 'pay 99', signature)}")
    from keys import challenge
    k, messages = 12345, ("pay 10", "pay 20")
    careless = [(m, (public(k), (k + challenge(public(k), keys["bob"], m) * PEOPLE["bob"]) % N)) for m in messages]
    line("one k, twice", f"bob signed carelessly, and his secret is {steal(keys['bob'], *careless)}")

    import money
    from money import apply_tx, balance, pay, tx_id
    from world import Coin, Tx
    money.verify = lru_cache(None)(verify)      # each signature is checked by all, but calculated once
    start = apply_tx(Tx((), (Coin(500, keys["ann"]),), "a gift"), {})
    after = apply_tx(pay(start, PEOPLE["ann"], keys["bob"], 120, 3), start)
    line("payment", f"ann had 500 and pays 120: ann {balance(after, keys['ann'])}, bob {balance(after, keys['bob'])}")

    from blocks import block_id, make_block
    first = make_block("0" * 64, 0, 0, EASIEST // 1000, (), {}, keys["thief"])
    line("mined", f"{block_id(first.header)[:12]}... after {first.header.nonce + 1} tries")
    first = make_block("0" * 64, 0, 0, EASIEST, (), {}, keys["thief"])

    from node import Node
    network = Network(seed=3)
    for name in PEOPLE:
        network.join(Node(name, first, network, keys[name]), POWER[name] / 10 * 16 / 60)
    nodes = network.nodes
    network.run(1200)
    print()
    line("20 minutes", "blocks: " + heights(network))
    network.cut(["shop"])
    coins = nodes["thief"].coins()
    honest = pay(coins, PEOPLE["thief"], keys["shop"], 4000, 10)
    other = pay(coins, PEOPLE["thief"], keys["thief"], 4000, 10)
    nodes["shop"].on_tx("thief", honest)
    nodes["ann"].on_tx("thief", other)
    network.run(1500)
    line("cut", "the shop is alone for 25 minutes. The thief pays there, and pays himself with the same coin outside")
    line("", "blocks: " + heights(network))
    seen = nodes["shop"].chain.confirmations
    line("", f"the shop sees its 4000 with {seen(tx_id(honest))} confirmations")
    network.heal()
    network.run(900)
    line("healed", "blocks: " + heights(network))
    line("", f"now the shop sees {seen(tx_id(honest))} confirmations for its 4000, "
             f"and {seen(tx_id(other))} for the same coin, paid to the thief")

    from attack import race, risk, wait_for
    print()
    for share in (0.1, 0.3, 0.45):
        random, races = Random(1), 5000
        won = sum(race(share, 3, random) for _ in range(races)) / races
        line(f"thief {share:.0%}", f"3 confirmations: he wins {risk(share, 3):.1%} (in {races} races: {won:.1%}). "
                                   f"Below 0.1%: wait for {wait_for(share, 0.001)}")


def next_stage():
    """The number and the name of the first function that is not written yet."""
    here = pathlib.Path(__file__).resolve().parent
    for lesson in json.loads((here / "lessons.json").read_text(encoding="utf-8")):
        if f'NotImplementedError("{lesson["target"]}")' in (here / lesson["file"]).read_text(encoding="utf-8"):
            return f"stage {lesson['id']}, {lesson['target']} in {lesson['file']}"
    return "the function that is missing"


if __name__ == "__main__":
    print()
    try:
        run()
    except NotImplementedError:
        print(f"\n  Next: {next_stage()}. Then run this again.")
