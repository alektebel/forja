"""One check per stage. Reading this file gives the answers away: try the stage first."""

from hashlib import sha256
from random import Random

from world import EASIEST, HALVING, SPACING, WINDOW, Block, Coin, G, Header, Invalid, N, P, Spend, Tx

A, B, C = (111, 222, 333)       # three secrets


# --- helpers, written without your code -------------------------------------------

def _enc(value):
    if isinstance(value, (list, tuple)):
        body = b"".join(map(_enc, value))
        return b"L" + len(body).to_bytes(4, "big") + body
    body = str(value).encode()
    return b"V" + len(body).to_bytes(4, "big") + body


def _dig(value):
    return sha256(_enc(value)).hexdigest()


def _id(tx):
    return _dig([[(s.tx, s.index) for s in tx.spends], tx.coins, tx.note])


def _short(value):
    text = repr(value)
    return text if len(text) < 300 else text[:297] + "..."


def _same(name, got, want, why=""):
    assert got == want and type(got) is type(want), (
        f"{name} should be {_short(want)}; got {_short(got)}" + (f". {why}" if why else ""))


def _refused(work, *args):
    """Whether work(*args) raises Invalid."""
    try:
        work(*args)
    except Invalid:
        return True
    except (LookupError, TypeError, ValueError, AttributeError, UnboundLocalError) as error:
        raise AssertionError(f"With wrong data your code stopped with {type(error).__name__}: {error}. It should raise Invalid") from None
    return False


def _ask(name, work, *args):
    """work(*args). If it stops with an error, that is explained with the input."""
    try:
        return work(*args)
    except (ArithmeticError, LookupError, TypeError, ValueError, AttributeError, UnboundLocalError) as error:
        raise AssertionError(f"{name} stopped with {type(error).__name__}: {error}") from None


def _fine(name, work, *args):
    """work(*args), which must not raise Invalid."""
    try:
        return _ask(name, work, *args)
    except Invalid as error:
        raise AssertionError(f"{name} is correct, but it was refused: {error}") from None


# --- hashes.py -------------------------------------------------------------------

def s01():
    from hashes import encode
    for value in (7, "7", "pay", "", -12, 2 ** 80, "ñandú", [], [7], (1, 23), [12, 3], [1, [2, 3]], [[1, 2], 3], ["a" * 300], ("x", ((5, 6), "y"), None), Coin(5, "ann"), " pay ", "a" * 70000):
        got, want = encode(value), _enc(value)
        assert got == want, f"encode({value!r}) should be {_short(want)}; got {_short(got)}"


def s02():
    from hashes import digest
    zero = next(i for i in range(999) if _dig(i)[0] == "0")
    for value in ("pay 10", zero, 7, [1, 23], [12, 3], [], ("a", [G, 5])):
        _same(f"digest({value!r})", digest(value), _dig(value))


def _up(ids):
    row = [_dig(ids[i:i + 2]) for i in range(0, len(ids) - 1, 2)]
    return row + ([ids[-1]] if len(ids) % 2 else [])


def _root(ids):
    while len(ids) > 1:
        ids = _up(ids)
    return ids[0]


LETTERS = list("abcdefghijk") + [f"id{i}" for i in range(60)]


def s03():
    from hashes import level_up
    for n in (1, 2, 3, 4, 5, 8):
        ids = LETTERS[:n]
        _same(f"level_up({ids})", level_up(ids), _up(ids))
        assert ids == LETTERS[:n], "level_up must not change the list that it gets."
    for ids in (["a", "b", "a"], ["a", "b", "a", "c"]):
        _same(f"level_up({ids}), where one is there twice,", level_up(ids), _up(ids))


def s04():
    from hashes import merkle_root
    for n in (1, 2, 3, 5, 6, 7, 11, 41):
        ids = LETTERS[:n]
        _same(f"merkle_root({_short(ids)})", merkle_root(ids), _root(ids))
        assert ids == LETTERS[:n], "merkle_root must not change the list that it gets."


def _partners(ids, index):
    found = []
    while len(ids) > 1:
        if index % 2:
            found.append(("left", ids[index - 1]))
        elif index + 1 < len(ids):
            found.append(("right", ids[index + 1]))
        ids, index = _up(ids), index // 2
    return found


def s05():
    from hashes import proof
    got = [tuple(p) for p in proof(["a", "a", "b"], 0)]
    assert got == [("right", "a"), ("right", "b")], f"proof(['a', 'a', 'b'], 0), where one is there twice, should be [('right', 'a'), ('right', 'b')]; got {got}"
    for n in (1, 2, 3, 5, 6, 7, 11, 41):
        for index in range(n):
            ids = LETTERS[:n]
            got, want = proof(ids, index), _partners(ids, index)
            assert [tuple(p) for p in got] == want, f"proof({_short(ids)}, {index}) should be {_short(want)}; got {_short(got)}"
            assert ids == LETTERS[:n], "proof must not change the list that it gets."


def s06():
    from hashes import check_proof
    assert not check_proof("r", [("left", "x")], "r"), "Only the end counts. This one begins at the root, and goes on to something else."
    for n in (1, 2, 3, 6, 11, 41):
        ids = LETTERS[:n]
        root = _root(ids)
        for index in range(n):
            way = _partners(ids, index)
            assert check_proof(ids[index], way, root) is True, f"This is a correct proof for number {index} of {n}: {_short(way)}"
            assert check_proof("wrong", way, root) is False, "The same partners do not prove another payment."
            assert check_proof(ids[index], way, "wrong") is False, "The end must be the root that you know."
            if way:
                turned = [("left" if side == "right" else "right", partner) for side, partner in way]
                assert not check_proof(ids[index], turned, root), "The side of each partner matters."
                assert not check_proof(ids[index], way[:-1], root), "A proof with a missing partner proves nothing."


# --- keys.py ---------------------------------------------------------------------

def _plus(a, b):
    if a is None or b is None:
        return a if b is None else b
    if a[0] == b[0] and a[1] != b[1]:
        return None
    s = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) if a == b else (b[1] - a[1]) * pow(b[0] - a[0], -1, P)
    x = (s * s - a[0] - b[0]) % P
    return x, (s * (a[0] - x) - a[1]) % P


def _mul(number, point=G):
    total = None
    for bit in bin(number)[2:]:
        total = _plus(total, total)
        if bit == "1":
            total = _plus(total, point)
    return total


OWNER = {secret: _mul(secret) for secret in (A, B, C)}


def s07():
    from keys import on_curve
    large = next((x, y) for x in range(P - 1, 0, -1) for y in [pow(x ** 3 + 7, (P + 1) // 4, P)] if (y * y - x ** 3 - 7) % P == 0)
    for point in (G, OWNER[A], (G[0], P - G[1]), large):
        assert on_curve(point) is True, f"{_short(point)} is on the curve"
    for point, why in (((1, 1), "1 is not 1 + 7"), ((G[0], G[1] + 1), "y is one too large"), ((G[0] + 1, G[1]), "x is one too large"),
                       ((G[0] + P, G[1]), "x must be below P"), ((G[0], G[1] + P), "y must be below P"), ((G[0], G[1] - P), "y must not be negative"),
                       ((G[0] - P, G[1]), "x must not be negative"), ((G[1], G[0]), "x and y are exchanged")):
        assert on_curve(point) is False, f"This point is not correct: {why}"


def s08():
    from keys import slope
    _same("slope((1, 2), (3, 8))", slope((1, 2), (3, 8)), 3)
    _same("slope((3, 8), (1, 2))", slope((3, 8), (1, 2)), 3)
    _same("slope((1, 5), (3, 6))", slope((1, 5), (3, 6)), pow(2, -1, P), "Half of 1, modulo P.")
    _same("slope((4, 9), (6, 3))", slope((4, 9), (6, 3)), P - 3, "The slope is -3, and that is P - 3 here.")
    _same("slope((7, 5), (9, 5))", slope((7, 5), (9, 5)), 0)
    _same("slope((5, 2), (5, 2))", slope((5, 2), (5, 2)), 75 * pow(4, -1, P) % P, "The same point: 3 * 5 * 5 / (2 * 2).")
    _same("slope(a, b) with two equal points that are not the same object", _ask("slope", slope, (5, 2), tuple([5, 2])), 75 * pow(4, -1, P) % P)
    _same("slope(G, G)", slope(G, G), 3 * G[0] ** 2 * pow(2 * G[1], -1, P) % P)


def s09():
    from keys import add
    two, mirror = _mul(2), (G[0], P - G[1])
    assert _ask("add(G, None)", add, G, None) == G and _ask("add(None, G)", add, None, G) == G and add(None, None) is None, "None is the zero: a + None and None + a are a, and None + None is None."
    assert _ask("The sum of G and its mirror image", add, G, mirror) is None and add(mirror, G) is None, "A point and its mirror image give None."
    third = pow(3, (P - 1) // 3, P)
    other = (G[0] * third % P, P - G[1])
    for a, b, want in ((G, other, _plus(G, other)), (G, tuple(list(G)), two), (G, G, two), (G, two, _mul(3)), (two, G, _mul(3)), (OWNER[A], OWNER[B], OWNER[C]), (OWNER[B], OWNER[B], _mul(2 * B)), (_mul(5), mirror, _mul(4))):
        _same(f"add({_short(a)}, {_short(b)})", add(a, b), want)


def s10():
    from keys import times
    assert times(0, G) is None, "0 * G is None."
    for number in (1, 2, 3, 7, 13, 14, 255, 256, 10 ** 30 + 7, N - 1):
        _same(f"times({number}, G)", times(number, G), _mul(number))
    _same("times(7, 2 * G)", times(7, _mul(2)), _mul(14), "Use the point that you get.")
    _same("times(2 ** 256 + 3, G)", times(2 ** 256 + 3, G), _mul(2 ** 256 + 3))
    _same("times(5, 2 * G)", times(5, _mul(2)), _mul(10), "Use the point that you get.")
    assert times(N, G) is None, "N * G is None."


def _question(point, owner, message):
    return int(_dig([point, owner, message]), 16) % N


def s11():
    from keys import challenge
    for point, owner, message in ((G, OWNER[A], "hi"), (OWNER[A], G, "hi"), (G, OWNER[A], "ho"), (OWNER[B], OWNER[C], "0" * 64)):
        _same(f"challenge(..., ..., {message!r})", challenge(point, owner, message), _question(point, owner, message))
    import keys
    real, keys.digest = keys.digest, lambda value: f"{N + 5:x}"
    try:
        got = challenge(G, G, "hi")
    finally:
        keys.digest = real
    assert got == 5, f"If the digest is the number N + 5, the challenge is 5: modulo N, not P. Got {got}"


def _sign(secret, message):
    k = int(_dig([secret, message]), 16) % N
    return _mul(k), (k + _question(_mul(k), _mul(secret), message) * secret) % N


def s12():
    from keys import sign
    for secret, message in ((A, "pay 10"), (B, "pay 10"), (A, "pay 11")):
        got, want = sign(secret, message), _sign(secret, message)
        assert isinstance(got, tuple) and len(got) == 2, f"sign returns (point, s); got {_short(got)}"
        assert got[0] == want[0], f"sign({secret}, {message!r}): the point should be k * G, with k from the digest of [secret, message]; got {_short(got[0])}"
        assert got[1] == want[1], f"sign({secret}, {message!r}): s should be k + challenge * secret, modulo N: {want[1]}; got {got[1]}"


def s13():
    from keys import verify
    good = _sign(A, "pay 10")
    assert verify(OWNER[A], "pay 10", good) is True, "This is a correct signature."
    for owner, message, signature, why in (
            (OWNER[A], "pay 99", good, "it is for another message"), (OWNER[B], "pay 10", good, "it is from somebody else"),
            (OWNER[A], "pay 10", (good[0], good[1] + 1), "s is one too large"), (OWNER[A], "pay 10", (_mul(5), good[1]), "it has another point"), (OWNER[A], "pay 10", (good[0], N - good[1]), "s has another sign"),
            (OWNER[A], "pay 10", (good[0], good[1] + N), "s is not below N"), (OWNER[A], "pay 10", (good[0], good[1] - N), "s is negative"), (OWNER[A], "pay 10", ((1, 1), 5), "its point is not on the curve"),
            (OWNER[A], "pay 10", _sign(B, "pay 10"), "it is from somebody else")):
        assert verify(owner, message, signature) is False, f"This signature is wrong: {why}. Return False."
    x, y = good[0]
    outside = (x + P, y)
    s = (int(_dig([A, "pay 10"]), 16) + _question(outside, OWNER[A], "pay 10") * A) % N
    assert not verify(OWNER[A], "pay 10", (outside, s)), "The point of this signature is not on the curve: return False."


def s14():
    from keys import steal
    for secret, k, m1, m2 in ((B, 5, "a", "b"), (C, 10 ** 40, "pay 1", "pay 2"), (N - 3, 77, "x", "y"), (A, 9, "b", "a")):
        two = [(m, (_mul(k), (k + _question(_mul(k), _mul(secret), m) * secret) % N)) for m in (m1, m2)]
        got = steal(_mul(secret), *two)
        assert got == secret, f"Two signatures of the secret {secret} with the same k: you should find the secret; got {got}"


# --- money.py --------------------------------------------------------------------

def _tx(places=(), amounts=(), owner=OWNER[B], note="", secret=None):
    tx = Tx(tuple(Spend(*place) for place in places), tuple(Coin(n, owner) for n in amounts), note)
    if secret:
        signature = _sign(secret, _id(tx))
        tx = tx._replace(spends=tuple(s._replace(signature=signature) for s in tx.spends))
    return tx


def _wallet(*amounts, owner=OWNER[A], tx="t"):
    return {(tx, i): Coin(n, owner) for i, n in enumerate(amounts)}


def s15():
    from money import tx_id
    base = _tx([("t", 0), ("u", 3)], [5, 6], note="hello")
    signed = base._replace(spends=tuple(s._replace(signature=(G, 5)) for s in base.spends))
    for tx in (_tx(amounts=[5], note="a gift"), base, _tx([("t", 1), ("u", 3)], [5, 6], note="hello"), _tx([("t", 0), ("u", 3)], [6, 5], note="hello"),
               _tx([("t", 0), ("u", 3)], [5, 6], OWNER[C], "hello"), _tx([("t", 0), ("u", 3)], [5, 6]), _tx([("u", 3), ("t", 0)], [5, 6]), _tx([("t", 2), ("t", 1)], [5])):
        _same(f"tx_id({_short(tx)})", tx_id(tx), _id(tx))
    assert tx_id(signed) == tx_id(base), "The name must be the same with and without signatures."


def s16():
    from money import choose
    coins = {**_wallet(30, 50, 5, 20), **_wallet(99, 98, owner=OWNER[B], tx="b")}
    before = dict(coins)
    for owner, amount, want in ((OWNER[A], 70, [("t", 1), ("t", 0)]), (OWNER[A], 50, [("t", 1)]), (OWNER[A], 51, [("t", 1), ("t", 0)]), (OWNER[A], 80, [("t", 1), ("t", 0)]),
                                (OWNER[A], 105, [("t", 1), ("t", 0), ("t", 3), ("t", 2)]), (OWNER[B], 1, [("b", 0)]), (tuple(list(OWNER[A])), 5, [("t", 1)]), (OWNER[A], 0, [])):
        shown = [c.amount for c in coins.values() if c.owner == owner]
        got = _fine(f"choose with coins of {shown} and amount {amount}", choose, coins, owner, amount)
        assert coins == before, "choose must not change the coins."
        assert list(got) == want, f"Coins of {shown}, amount {amount}: choose those of {[coins[p].amount for p in want]}, at {want}; got {got}"
    assert _refused(choose, coins, OWNER[A], 106), "The coins are worth 105 and the amount is 106: raise Invalid."
    assert _refused(choose, coins, OWNER[C], 1), "This owner has no coins: raise Invalid."
    assert coins == before, "choose must not change the coins."


def s17():
    from money import sign_tx
    for secret, old in ((A, None), (B, _sign(A, "old"))):
        tx = _tx([("t", 0), ("u", 7)], [5, 9], note="for you")
        tx = tx._replace(spends=tuple(s._replace(signature=old) for s in tx.spends))
        got = sign_tx(tx, secret)
        want = _sign(secret, _id(tx))
        assert isinstance(got, Tx) and (got.coins, got.note) == (tx.coins, tx.note), f"Only the signatures should change; got {_short(got)}"
        assert [tuple(s[:2]) for s in got.spends] == [("t", 0), ("u", 7)], f"The spent coins should stay the same; got {_short(got.spends)}"
        assert isinstance(got.spends, tuple) and all(isinstance(s, Spend) for s in got.spends), "spends should be a tuple of Spend."
        assert all(s.signature == want for s in got.spends), "Each spend needs sign(secret, tx_id(tx)) as its signature."


def s18():
    from money import pay
    for amounts, amount, fee, places, made in (((80,), 70, 1, [0], [70, 9]), ((80,), 75, 5, [0], [75]), ((80,), 78, 1, [0], [78, 1]), ((80,), 70, 6, [0], [70, 4]), ((30, 50, 5), 60, 0, [1, 0], [60, 20]), ((30, 50), 50, 3, [1, 0], [50, 27]),
                                               ((8, 9), 1, 0, [1], [1, 8])):
        coins = _wallet(*amounts)
        got = _fine(f"A payment of {amount} with coins of {amounts}", pay, coins, A, OWNER[B], amount, fee)
        about = f"pay {amount} with fee {fee}, from coins of {amounts}"
        assert [tuple(s[:2]) for s in got.spends] == [("t", i) for i in places], f"{about}: it should spend {[('t', i) for i in places]}; got {[tuple(s[:2]) for s in got.spends]}"
        want = [Coin(made[0], OWNER[B])] + [Coin(n, OWNER[A]) for n in made[1:]]
        assert list(got.coins) == want, (
            f"{about}: the new coins should be {made}, the first for `to` and the change for the payer; got amounts {[c.amount for c in got.coins]}")
        signature = _sign(A, _id(got))
        assert all(s.signature == signature for s in got.spends), f"{about}: the transaction is not signed correctly."
    got = pay(_wallet(80), A, OWNER[A], 50, 1)
    assert [c.amount for c in got.coins] == [50, 29], f"A pays 50 to A: that makes two coins, 50 and 29; got {[c.amount for c in got.coins]}"
    assert _refused(pay, _wallet(80), A, OWNER[B], 80, 1), "80 and a fee of 1 is more than 80: raise Invalid."


def s19():
    from money import fee
    coins = _wallet(80, 30, 7)
    for spent, made in (([0], [70, 9]), ([0, 1], [100]), ([2], [7]), ([1], [31]), ([0, 1, 2], []), ([1, 2], [1, 2, 3])):
        want = sum((80, 30, 7)[i] for i in spent) - sum(made)
        _same(f"fee, if coins of {[(80, 30, 7)[i] for i in spent]} become {made},", fee(_tx([("t", i) for i in spent], made), coins), want)


    coins = {**_wallet(5, 5, 9), **_wallet(40, tx="u")}
    _same("fee, if two coins of 5 and one of 40 become 4, 4 and 30,", fee(_tx([("t", 0), ("t", 1), ("u", 0)], [4, 4, 30]), coins), 12)


def s20():
    from money import check_spends
    coins = {**_wallet(80, 30), **_wallet(9, owner=OWNER[B], tx="b")}
    good = _tx([("t", 0), ("t", 1)], [100], secret=A)
    _fine("A payment with two coins of one owner, and signed,", check_spends, good, coins)
    first, second = good.spends
    two = _tx([("t", 0), ("b", 0)], [80])
    mixed = two._replace(spends=(two.spends[0]._replace(signature=_sign(A, _id(two))), two.spends[1]._replace(signature=_sign(B, _id(two)))))
    _fine("A payment with coins of two owners, each signed by its owner,", check_spends, mixed, coins)
    def places(*indexes):
        return _tx([("t", i) for i in indexes], [5], secret=A)
    s = places(0, 0)
    second_k = _mul(77), (77 + _question(_mul(77), OWNER[A], _id(s)) * A) % N          # correct too, with another k
    other = s._replace(spends=(s.spends[0], s.spends[1]._replace(signature=second_k)))
    for tx, why in ((places(0, 1, 0), "It uses the first coin twice, with another one between"), (places(0, 1, 1), "It uses the second coin twice"),
                    (other, "It uses one coin twice, with two different signatures that are both correct"), (good._replace(spends=(first, second._replace(signature=(G, 5)))), "The second signature is wrong, although the owner is the same"),
                    (_tx([], [5]), "It spends nothing"), (_tx([("t", 0), ("t", 0)], [150], secret=A), "It uses one coin twice"),
                    (_tx([("t", 5)], [5], secret=A), "There is no coin at ('t', 5)"), (_tx([("t", 0)], [5], secret=B), "It is signed by somebody else"),
                    (_tx([("t", 0)], [5]), "The signature is missing (None)"), (good._replace(coins=(Coin(100, OWNER[C]),)), "Somebody changed who gets the money after it was signed"),
                    (good._replace(spends=(first, second._replace(signature=None))), "Only the first spend is signed"),
                    (_tx([("t", 0), ("b", 0)], [80], secret=A), "The second coin belongs to somebody else")):
        try:
            refused = _refused(check_spends, tx, coins)
        except AssertionError as error:
            raise AssertionError(f"{why}. {error}") from None
        assert refused, f"{why}: raise Invalid"


def s21():
    from money import check_amounts
    coins = _wallet(80, 30)
    for spent, made in (([0], [70]), ([0], [80]), ([0, 1], [1, 109]), ([1], [])):
        _fine(f"Coins of {[(80, 30)[i] for i in spent]} become {made}: this", check_amounts, _tx([("t", i) for i in spent], made), coins)
    for spent, made, why in (([0], [81], "81 from 80"), ([0], [1000, -930], "one coin is negative"), ([0], [-930, 1000], "one coin is negative"), ([0], [5, 0], "one coin is worth nothing"),
                             ([0, 1], [60, 51], "111 from 110"), ([1], [-5], "the coin is negative")):
        assert _refused(check_amounts, _tx([("t", i) for i in spent], made), coins), f"New coins {made}: {why}, so raise Invalid"


def s22():
    from money import apply_tx
    coins = _wallet(80, 30, 7)
    before = dict(coins)
    tx = _tx([("t", 0), ("t", 2)], [60, 20], note="x")
    want = {("t", 1): Coin(30, OWNER[A]), (_id(tx), 0): Coin(60, OWNER[B]), (_id(tx), 1): Coin(20, OWNER[B])}
    got = apply_tx(tx, coins)
    assert isinstance(got, dict), f"apply_tx should return a dict; got {_short(got)}"
    assert got == want, f"Coins 80, 30, 7; a payment uses 80 and 7 and makes 60 and 20. Afterwards there should be {_short(want)}; got {_short(got)}"
    assert coins == before, "apply_tx must not change the dict that it gets: another branch may still need it."
    coins = {**_wallet(80, 80), **_wallet(80, tx="u")}
    got = apply_tx(_tx([("t", 0)], []), coins)
    assert set(got) == {("t", 1), ("u", 0)}, f"There are equal coins at t0, t1 and u0, and only t0 is spent. t1 and u0 should be left; got {list(got)}"
    gift = _tx(amounts=[5])
    _same("apply_tx of a gift with no coins before", apply_tx(gift, {}), {(_id(gift), 0): Coin(5, OWNER[B])})


# --- blocks.py -------------------------------------------------------------------

def _number(header):
    return int(_dig(header), 16)


def s23():
    from blocks import enough_work
    header = Header("p", "r", 5, 0)
    for target, want in ((2 ** 256, True), (1, False), (2 ** 240, False)):
        _same(f"enough_work with target {target}", enough_work(header._replace(target=target)), want)
    seen = set()
    for nonce in range(60):
        target = (1, 2, 3, 8)[nonce % 4] * 2 ** 252
        h = Header("p", "r", 5, target, nonce)
        want = _number(h) < target
        seen.add(want)
        _same(f"The number of the block is {_dig(h)[:8]}..., the target {target:064x}"[:80] + "...: enough_work", enough_work(h), want)
    assert seen == {True, False}


def s24():
    from blocks import mine
    for start, target, parent in ((0, 2 ** 252, "p"), (0, 2 ** 250, "q"), (1000, 2 ** 251, "p"), (0, 2 ** 244, "away"), (3, 2 ** 256, "p")):
        header = Header(parent, "r", 9, target, start)
        want = start
        while _number(header._replace(nonce=want)) >= target:
            want += 1
        got = mine(header)
        assert isinstance(got, Header) and got._replace(nonce=0) == header._replace(nonce=0), f"mine should return the same header with another nonce; got {_short(got)}"
        assert got.nonce == want, f"From nonce {start} on, the first good one is {want}; got {got.nonce}"


def s25():
    from blocks import work
    for target in (2 ** 256, 2 ** 255, EASIEST, 2 ** 200, 3 * 2 ** 253, 2 ** 80 + 1, 3 * 2 ** 250, 2 ** 256 // 1000):
        _same(f"work({_short(target)})", work(target), 2 ** 256 // target)


def s26():
    from blocks import next_target
    plan = WINDOW * SPACING
    for target, seconds, want, why in (
            (2 ** 240, plan, 2 ** 240, "Exactly as planned"), (2 ** 240, 2 * plan, 2 ** 241, "Twice as long: twice as large"), (2 ** 240, plan // 2, 2 ** 239, "Too fast: smaller"),
            (2 ** 240, 4 * plan, 2 ** 242, "4 times"), (2 ** 240, 50 * plan, 2 ** 242, "At most 4 times larger"), (2 ** 240, 1, 2 ** 238, "At most 4 times smaller"), (2 ** 240, 0, 2 ** 238, "At most 4 times smaller"), (1001, plan + 1, 1001 * (plan + 1) // plan, "Rounded down"), (EASIEST, 4 * plan, EASIEST, "Never larger than EASIEST"),
            (2 ** 240, -500, 2 ** 238, "At most 4 times smaller"), (EASIEST, 2 * plan, EASIEST, "Never larger than EASIEST"), (EASIEST // 2, 3 * plan, EASIEST, "Never larger than EASIEST"),
            (EASIEST, plan // 3, EASIEST * (plan // 3) // plan, "A third"), (10 ** 60 + 1, 7 * plan // 5, (10 ** 60 + 1) * (7 * plan // 5) // plan, "Whole numbers, multiply first")):
        got = next_target(target, seconds)
        assert isinstance(got, int), f"next_target should return a whole number, so divide with //; got {got!r}"
        _same(f"next_target({_short(target)}, {seconds}), planned were {plan} seconds,", got, want, why)


def s27():
    from blocks import reward
    for height, want in ((0, 5000), (1, 5000), (HALVING - 1, 5000), (HALVING, 2500), (2 * HALVING, 1250), (3 * HALVING - 1, 1250), (3 * HALVING, 625), (4 * HALVING + 7, 312), (12 * HALVING, 1), (13 * HALVING, 0), (90 * HALVING, 0)):
        _same(f"reward({height})", reward(height), want)


def s28():
    from blocks import first_tx
    for height, owner, amount in ((7, "ann", 5000), (0, OWNER[A], 12), (1234, "bob", 1), (1500, "bob", 0)):
        _same(f"first_tx({height}, {_short(owner)}, {amount})", first_tx(height, owner, amount), Tx((), (Coin(amount, owner),), f"block {height}"))


def s29():
    from blocks import check_first
    for height, most, amounts in ((7, 5000, [5000]), (7, 5000, [4000, 1000]), (0, 12, [3]), (9, 5, []), (1400, 0, [0])):
        _fine(f"At height {height}, where the miner may take {most}: coins {amounts}. This", check_first, _tx(amounts=amounts, note=f"block {height}"), height, most)
    for height, most, tx, why in ((7, 5000, _tx(amounts=[5001], note="block 7"), "5001 is more than 5000"), (7, 5000, _tx(amounts=[4000, 1001], note="block 7"), "Two coins are worth 5001 together"),
                                  (7, 5000, _tx(amounts=[1000000, -995000], note="block 7"), "Together the coins are worth 5000, but one is negative, and the miner would have a million"),
                                  (7, 5000, _tx(amounts=[5000], note="block 8"), "The note is that of another height"), (3, 5000, _tx(amounts=[5000], note="block 13"), "The note is that of height 13, and this is height 3"),
                                  (3, 5000, _tx(amounts=[5000], note="block 31"), "The note is that of height 31, and this is height 3"), (7, 5000, _tx(amounts=[5000]), "It has no note"),
                                  (7, 5000, _tx([("t", 0)], [5], note="block 7"), "It spends a coin")):
        assert _refused(check_first, tx, height, most), f"{why}: raise Invalid"


def s30():
    from blocks import run_txs
    coins = _wallet(80, 30)
    before = dict(coins)
    one = _tx([("t", 0)], [70], note="1", secret=A)
    two = _tx([(_id(one), 0)], [40, 25], OWNER[C], secret=B)
    three = _tx([("t", 1)], [28], secret=A)
    result = _fine("Three payments, the second with a coin from the first,", run_txs, [one, two, three], coins)
    assert isinstance(result, tuple) and len(result) == 2, f"run_txs returns (coins, fees); got {_short(result)}"
    after, fees = result
    assert fees == 10 + 5 + 2, f"The fees are 10, 5 and 2, together 17; got {fees}"
    assert sorted(c.amount for c in after.values()) == [25, 28, 40], f"Afterwards there are coins of 40, 25 and 28; got {[c.amount for c in after.values()]}"
    assert coins == before, "run_txs must not change the dict that it gets."
    again = _tx([("t", 0)], [60], note="2", secret=A)
    free, rest = _tx([("t", 0)], [80], secret=A), _tx([("t", 1)], [26], secret=A)
    after, fees = run_txs([free, rest], coins)
    assert fees == 4 and len(after) == 2, f"The first payment has a fee of 0 and the second one of 4. Do both: the fees are 4, and there are 2 coins; got {fees} and {len(after)}"
    both = _tx([("t", 0), ("t", 1)], [100], secret=A)
    after, fees = _fine("A payment with two coins, and then one that uses what it made,", run_txs, [both, _tx([(_id(both), 0)], [99], secret=B)], coins)
    assert fees == 11, f"The fees are 10 and 1; got {fees}"
    for txs, why in (([one, one], "The same payment comes twice"), ([one, again], "Two payments use the same coin"), ([two, one], "The second payment makes the coin that the first one uses"),
                     ([one, _tx([("t", 1)], [28], secret=B)], "The second one is signed by somebody else"), ([one, _tx([("t", 1)], [31], secret=A)], "The second one makes 31 from 30")):
        try:
            refused = _refused(run_txs, txs, coins)
        except AssertionError as error:
            raise AssertionError(f"{why}. {error}") from None
        assert refused, f"{why}: raise Invalid"
    got = run_txs((), coins)
    assert got == (coins, 0), f"Without transactions nothing changes, and there are no fees; got {_short(got)}"


def _pays(block, height, owner, amount):
    want = Tx((), (Coin(amount, owner),), f"block {height}")
    assert block.txs[0] == want, f"The first transaction should be {_short(want)}; got {_short(block.txs[0])}"


def s31():
    from blocks import make_block
    coins = _wallet(80, 30)
    txs = [_tx([("t", 0)], [70], secret=A), _tx([("t", 1)], [27], secret=A)]
    chained = _tx([(_id(txs[0]), 0)], [65], secret=B)
    for height, time, target, given, amount in ((3, 60, 2 ** 255, [], 5000), (3, 61, 2 ** 255, txs[::-1], 5013), (4, 62, 2 ** 255, [*txs, chained], 5018), (HALVING + 1, 777, 2 ** 253, txs, 2513), (5, 90, 2 ** 254, txs[:1], 5010)):
        block = _fine(f"A block with {len(given)} payments", make_block, "p" * 5, height, time, target, given, coins, OWNER[C])
        assert isinstance(block, Block) and isinstance(block.txs, tuple), f"make_block returns a Block, and its txs are a tuple; got {_short(block)}"
        _pays(block, height, OWNER[C], amount)
        assert list(block.txs[1:]) == given, "After the first transaction come the given ones, in their order."
        root = _root([_id(tx) for tx in block.txs])
        assert block.header[:4] == ("p" * 5, root, time, target), f"The header should have parent, Merkle root, time and target: {_short(('p' * 5, root, time, target))}; got {_short(block.header)}"
        assert _number(block.header) < target, "The header is not mined: its number is not below the target."


def _block(parent="p", height=1, time=60, target=EASIEST, txs=(), amount=None, owner=OWNER[C], fees=0, first=None):
    amount = (5000 >> height // HALVING) + fees if amount is None else amount
    txs = (first or Tx((), (Coin(amount, owner),), f"block {height}"), *txs)
    header = Header(parent, _root([_id(tx) for tx in txs]), time, target)
    while _number(header) >= target:
        header = header._replace(nonce=header.nonce + 1)
    return Block(header, txs)


def _name(block):
    return _dig(block.header)


def s32():
    from blocks import check_body
    coins = _wallet(80, 30)
    before = dict(coins)
    tx = _tx([("t", 0)], [70], secret=A)
    for height, amount in ((3, 5010), (HALVING, 2510), (3, 100), (3, 5009)):
        block = _block(height=height, txs=[tx], amount=amount)
        got = _fine(f"A block at height {height} with a fee of 10, where the miner takes {amount},", check_body, block, height, coins)
        want = {("t", 1): coins["t", 1], (_id(tx), 0): tx.coins[0], (_id(block.txs[0]), 0): Coin(amount, OWNER[C])}
        assert got == want, f"The coins after the block should be {_short(want)}; got {_short(got)}"
    assert coins == before, "check_body must not change the dict that it gets."
    good = _block(height=3, txs=[tx], amount=5010)
    split = Tx((), (Coin(5000, OWNER[A]), Coin(11, OWNER[A])), "block 3")
    early = _tx([(_id(Tx((), (Coin(5000, OWNER[A]),), "block 3")), 0)], [4000], secret=A)
    modest = _block(height=3, txs=[tx], amount=100)
    for block, why in ((modest._replace(txs=()), "The block has no transactions at all"), (modest._replace(txs=modest.txs[:1]), "Somebody took a payment out after the block was mined, so the root is not right"),
                       (_block(height=3, amount=100)._replace(txs=modest.txs), "Somebody put a payment in after the block was mined, so the root is not right"), (_block(height=3, txs=[tx], amount=5011), "The miner takes 5011, but 5010 is all he may"),
                       (_block(height=HALVING, txs=[tx], amount=5010), "The reward at this height is only 2500"), (_block(height=4, txs=[tx], amount=5010), "The note says block 4, but the height is 3"),
                       (_block(height=3, first=split, txs=[tx]), "The first transaction makes two coins, together 5011"),
                       (_block(height=3, first=Tx((), (Coin(9000, OWNER[A]), Coin(-4000, OWNER[A])), "block 3")), "The first transaction makes coins of 9000 and -4000"), (_block(height=3, txs=[_tx([("t", 0)], [70], secret=B)]), "A signature is wrong"),
                       (_block(height=3, first=_tx([("t", 1)], [5], note="block 3")), "The first transaction must not spend anything"),
                       (_block(height=3, txs=[tx, _tx([("t", 0)], [60], secret=A)], fees=20), "Two payments use the same coin"),
                       (_block(height=3, first=Tx((), (Coin(5000, OWNER[A]),), "block 3"), txs=[early]), "A payment uses the coin of the first transaction of the same block")):
        height = HALVING if "only 2500" in why else 3
        assert _refused(check_body, block, height, coins), f"{why}: raise Invalid"


# --- chain.py --------------------------------------------------------------------

def _tree(*rows):
    """A Chain with entries that nobody checked. rows: (name, parent, height, time, target, txs)."""
    from chain import Chain, Entry
    chain = Chain.__new__(Chain)
    chain.entries = {name: Entry(Block(Header(parent, "r", time, target), tuple(txs)), height, height + 1, {}) for name, parent, height, time, target, txs in rows}
    chain.tip = rows[-1][0]
    return chain


def _plain(name, parent, height, txs=()):
    return name, parent, height, height * 60, EASIEST, (Tx((), (), f"first {name}"), *txs)


FORK = [("a", "0", 0), ("b", "a", 1), ("c", "b", 2), ("x", "b", 2), ("y", "x", 3), ("z", "y", 4)]


def s33():
    chain = _tree(*[_plain(*row) for row in FORK])
    chain.tip = "c"
    for name, want in (("a", "a"), ("b", "ab"), ("c", "abc"), ("z", "abxyz"), ("y", "abxy")):
        _same(f"The parents are {({r[0]: r[1] for r in FORK})}. line({name!r})", chain.line(name), list(want))
    names = "qwertyuio"
    chain = _tree(*[_plain(name, parent, height) for height, (parent, name) in enumerate(zip("0" + names, names))])
    _same(f"Each of {' '.join(names)} is the parent of the next. line('o')", chain.line("o"), list(names))


def s34():
    from blocks import next_target
    times = [0, 31, 90, 100, 180, 250, 260, 300, 420, 480, 500, 530, 700, 801, 900, 1000, 1100, 1300, 1500, 1900, 2100, 2200]
    old = EASIEST // 64
    rows = [(f"n{h}", f"n{h - 1}", h, t, old + h // 11, ()) for h, t in enumerate(times)]
    chain = _tree(*rows, ("side", "n9", 10, 2000, old, ()))
    for h in (0, 1, WINDOW - 1, WINDOW + 1, 2 * WINDOW - 1, 2 * WINDOW + 1):
        got = _ask(f"target_after for a parent at height {h} (nothing is before height 0)", chain.target_after, f"n{h}")
        _same(f"target_after a parent at height {h}", got, rows[h][4], f"The target changes only after a parent at height {WINDOW}, {2 * WINDOW}, ...")
    for name, h, start in (("n10", 10, 0), ("n20", 20, 10), ("side", 10, 0)):
        time, target = (2000, old) if name == "side" else (times[h], rows[h][4])
        _same(f"The parent has height {h} and time {time}, and the block {WINDOW} places before it has time {times[start]}. target_after", chain.target_after(name),
              next_target(target, time - times[start]), f"It should be next_target(target of the parent, {time - times[start]})")
    rows = [("n0", "", 0, 0, old, ())] + [(f"n{h}", f"n{h - 1}", h, h * 50, old, ()) for h in range(1, 31)]
    rows += [(f"m{h}", f"m{h - 1}" if h > 3 else "n2", h, h * 70, old, ()) for h in range(3, 31)]
    chain = _tree(*rows)
    for name, seconds in (("n10", 500), ("m10", 700), ("m20", 700), ("n20", 500), ("m30", 700), ("n30", 500)):
        _same(f"Two branches, n with 50 and m with 70 seconds for each block. target_after({name!r})", chain.target_after(name), next_target(old, seconds),
              f"Between this parent and the block 10 places before it on its own line there are {seconds} seconds")


def s35():
    old = EASIEST // 2
    chain = _tree(*[(f"n{h}", f"n{h - 1}", h, h * 30, old, ()) for h in range(12)])
    new = chain.target_after("n10")

    def header(parent, time, target, good=True):
        head = Header(parent, "r", time, target)
        while (_number(head) < target) != good:
            head = head._replace(nonce=head.nonce + 1)
        return head
    for parent, time, target in (("n5", 151, old), ("n5", 9999, old), ("n5", 999999, old), ("n10", 301, new), ("n3", 91, old)):
        _fine(f"A header after {parent} with time {time}", chain.check_header, header(parent, time, target))
    for head, why in ((header("n5", 150, old), "It has the same time as its parent"), (header("n5", 20, old), "It is older than its parent"),
                      (header("n5", 200, EASIEST), "Its target is too easy"), (header("n5", 200, old - 1), "Its target is one too small"), (header("n5", 200, old // 2), "Its target is not the one from target_after, although it is harder"),
                      (header("n10", 400, old), "After height 10 the target has changed"), (header("n5", 200, old, good=False), "Its number is not below its target")):
        assert _refused(chain.check_header, head), f"{why}: raise Invalid"


def _start(owner=OWNER[A]):
    """A real chain with one block, whose 5000 belong to A."""
    from chain import Chain
    first = _block("0" * 64, 0, 0, owner=owner)
    return Chain(first), first, {(_id(first.txs[0]), 0): Coin(5000, owner)}


def s36():
    chain, first, coins = _start()
    zero = _name(first)
    tx = _tx([(_id(first.txs[0]), 0)], [4990], secret=A)
    one = _block(zero, 1, 60, txs=[tx], fees=10)
    _fine("A correct block", chain.add, one)
    entry = chain.entries.get(_name(one))
    assert entry, "The block should be in self.entries under the name block_id(header)."
    assert chain.tip == _name(one), "The new block has more work behind it than the first one alone, so it is the new tip."
    assert (entry.block, entry.height, entry.work) == (one, 1, 32), f"Entry should have the block, height 1 and work 16 + 16 = 32; got height {entry.height} and work {entry.work}"
    assert sorted(c.amount for c in entry.coins.values()) == [4990, 5010], f"The coins after it should be 4990 and 5010; got {[c.amount for c in entry.coins.values()]}"
    rival = _block(zero, 1, 70)
    _fine("A second block with the same parent", chain.add, rival)
    assert _name(rival) in chain.entries and chain.tip == _name(one), "Both branches have the same work: keep the new block, but the tip stays."
    assert sorted(c.amount for c in chain.entries[_name(rival)].coins.values()) == [5000, 5000], "The other branch has its own coins: nobody spent anything there."
    longer = _block(_name(rival), 2, 130, txs=[_tx([(_id(first.txs[0]), 0)], [4000], secret=A)], fees=1000)
    _fine("A block that spends the coin on the other branch", chain.add, longer)
    assert chain.tip == _name(longer) and chain.entries[chain.tip].work == 48, "Now the other branch has more work (48), so its end is the tip."
    assert _name(one) in chain.entries, "The other branch has less work now. Keep it: it may win again."
    before = dict(chain.entries), chain.tip
    for bad, why in ((_block(zero, 1, 0), "Its time is not later than that of its parent"), (_block(chain.tip, 3, 190, amount=5001), "The miner takes too much"),
                     (_block(chain.tip, 2, 190), "Its note has the wrong height"), (_block(chain.tip, 3, 190, target=EASIEST // 2), "It has the wrong target")):
        assert _refused(chain.add, bad), f"{why}: raise Invalid"
        assert (chain.entries, chain.tip) == before, f"{why}: nothing in the chain may change."
    # more work, not more blocks
    chain, first, _ = _start()
    entry = chain.entries[_name(first)]
    chain.entries["heavy"] = entry._replace(height=1, work=1000)
    chain.tip = "heavy"
    chain.add(_block(_name(first), 1, 60))
    light = _block(_name(first), 1, 61)
    chain.entries["light"], chain.tip = entry._replace(height=1, work=20), "light"
    chain.add(light)
    assert chain.tip == _name(light), "The tip has work 20 and the new block 32: the new one wins, also if the difference is not that of a whole block."
    chain.tip = "heavy"
    second = _block(_name(_block(_name(first), 1, 60)), 2, 120)
    chain.add(second)
    assert chain.tip == "heavy", "A branch with 3 blocks and work 48 does not win against one with 2 blocks and work 1000."


def s37():
    p, q, r = (Tx((), (Coin(5, "ann"),), note) for note in "pqr")
    rows = [("a", "0", 0, (p,)), ("b", "a", 1), ("c", "b", 2, (r,)), ("x", "b", 2, (q,)), ("y", "x", 3), ("z", "y", 4, (Tx((), (), "other"),))]
    chain = _tree(*[_plain(*row) for row in rows])
    for tx, want, why in ((p, 5, "It is in the first of 5 blocks"), (q, 3, "It is in the block of height 2, and the tip has height 4"), (r, 0, "It is only on the other branch"),
                          (Tx((), (), "never"), 0, "It is in no block"), (rows[5][3][0], 1, "It is in the tip"), (Tx((), (), "first y"), 2, "It is the first transaction in the block before the tip")):
        _same("confirmations", chain.confirmations(_id(tx)), want, why)
    names = "qwertyuio"
    long = _tree(*[_plain(name, parent, height, (p,) if height == 1 else ()) for height, (parent, name) in enumerate(zip("0" + names, names))])
    _same("It is in the second of 9 blocks. confirmations", long.confirmations(_id(p)), 8)
    chain.tip = "c"
    _same("Now the tip is c. confirmations", chain.confirmations(_id(r)), 1)
    _same("Now the tip is c. confirmations", chain.confirmations(_id(q)), 0)


def s38():
    p, q, r, s, t = (Tx((), (Coin(5, "ann"),), note) for note in "pqrst")
    rows = [("a", "0", 0, (p,)), ("b", "a", 1, (q, r)), ("c", "b", 2, (s,)), ("x", "a", 1, (t,)), ("y", "x", 2), ("z", "y", 3, (r,))]
    chain = _tree(*[_plain(*row) for row in rows])
    names = dict(zip((_id(tx) for tx in (p, q, r, s, t)), "pqrst"))
    for old, new, want, why in (("c", "z", [q, s], "r is in both branches, and p is before the fork"), ("z", "c", [t], "r is in both branches"), ("b", "c", [], "c comes after b, so nothing is lost"),
                                ("c", "b", [s], "Only c is gone"), ("c", "x", [q, r, s], "b and c are gone"), ("y", "y", [], "Nothing has changed")):
        got = chain.dropped(old, new)
        assert all(isinstance(tx, Tx) for tx in got), f"dropped should return transactions; got {_short(got)}"
        shown = [names.get(_id(tx), tx.note) for tx in got]
        assert list(got) == want, f"dropped({old!r}, {new!r}) should be {[tx.note for tx in want]}: {why}; got {shown}"
    signed, other = (_tx([("t", 0)], [5], secret=secret) for secret in (A, B))
    chain = _tree(_plain("a", "0", 0), _plain("b", "a", 1, (signed,)), _plain("x", "a", 1, (other,)))
    _same("The same payment is in both branches, with two different signatures. Its tx_id is the same. dropped", list(chain.dropped("b", "x")), [])
    one, two = _tx([("t", 0)], [5]), _tx([("t", 1)], [6])
    chain = _tree(_plain("a", "0", 0), _plain("b", "a", 1, (one,)), _plain("x", "a", 1, (two,)))
    _same("Two different payments without notes, one in each branch. dropped", list(chain.dropped("b", "x")), [one])


# --- pool.py ---------------------------------------------------------------------

def _pool(**txs):
    from pool import Pool
    pool = Pool()
    pool.txs.update(txs)
    return pool


def s39():
    pool = _pool(a=_tx([("t", 0)]), b=_tx([("t", 1), ("u", 0)]), c=_tx([("u", 1)], secret=A), d=_tx([("t", 3), ("t", 2)]))
    for places, want in (([("t", 1)], ["b"]), ([("t", 0), ("u", 1)], ["a", "c"]), ([("t", 9)], []), ([("t", 2), ("t", 3)], ["d"]), ([("u", 2), ("u", 0)], ["b"]), ([("u", 0), ("t", 0), ("t", 1)], ["a", "b"])):
        for secret in (None, B):
            got = pool.rivals(_tx(places, [1], secret=secret))
            assert sorted(got) == want, f"a uses t0, b uses t1 and u0, c uses u1, d uses t3 and t2. The rivals of one that uses {places} are {want}; got {got}. Signatures do not matter."


    pool = _pool(a=_tx([("t1", 1)]), b=_tx([("x", 0), ("x", 1), ("x", 2)]))
    _same("a uses number 1 of t1. The rivals of one that uses number 11 of t", pool.rivals(_tx([("t", 11)])), [])
    _same("b uses x0, x1 and x2. The rivals of one that uses x2", pool.rivals(_tx([("x", 2)])), ["b"])


def s40():
    coins = _wallet(80, 30, 50)
    one = _tx([("t", 0)], [79], secret=A)
    two = _tx([("t", 1)], [26], secret=A)
    pool = _pool()
    _fine("A payment without rivals", pool.add, one, coins)
    _fine("Another one without rivals", pool.add, two, coins)
    assert pool.txs == {_id(one): one, _id(two): two}, f"Both should wait, under their tx_id; got {_short(pool.txs)}"
    before = dict(pool.txs)
    for tx, why in ((_tx([("t", 0)], [79], OWNER[C], secret=A), "The rival pays 1 and this one pays 1 as well"), (_tx([("t", 0)], [80], secret=A), "It pays less than its rival"),
                    (_tx([("t", 0), ("t", 1)], [105], secret=A), "It has two rivals that pay 1 and 4 together, and it pays 5"),
                    (_tx([("t", 2)], [40], secret=B), "It has a wrong signature"), (_tx([("t", 2)], [51], secret=A), "It makes money out of nothing"), (_tx([("t", 7)], [1], secret=A), "Its coin does not exist")):
        assert _refused(pool.add, tx, coins), f"{why}: raise Invalid"
        assert pool.txs == before, f"{why}: the pool must stay as it is."
    child = _tx([(_id(one), 0)], [5], secret=B)
    assert _refused(pool.add, child, coins), "It uses a coin that a waiting payment will make. That coin is not in `coins` yet: raise Invalid"
    both = _tx([("t", 0), ("t", 1)], [104], secret=A)
    _fine("One with two rivals (fees 1 and 4) and a fee of 6", pool.add, both, coins)
    assert pool.txs == {_id(both): both}, f"Now only the new one should wait; there are {len(pool.txs)}"
    pool, free = _pool(), _tx([("t", 0)], [80], secret=A)
    _fine("A payment without a fee and without rivals", pool.add, free, coins)
    _fine("One with a fee of 1, whose rival has a fee of 0,", pool.add, one, coins)
    assert pool.txs == {_id(one): one}, "The rival with a fee of 0 should be gone."
    pool = _pool(x=_tx([("t", 0)], [75]), y=_tx([("t", 1)], [25]))
    assert _refused(pool.add, _tx([("t", 0), ("t", 1)], [103], secret=A), coins), "Two rivals have fees of 5 and 5, and it pays 7. That is not more than both together: raise Invalid"


def s41():
    coins = _wallet(80, 30, 50, 20, 9)
    pool = _pool(a=_tx([("t", 0)], [77]), b=_tx([("t", 1)], [21]), c=_tx([("t", 2)], [45]), d=_tx([("t", 3)], [19]), e=_tx([("t", 4)], [2]))
    for most, want in ((2, [9, 7]), (3, [9, 7, 5]), (1, [9]), (0, []), (5, [9, 7, 5, 3, 1]), (50, [9, 7, 5, 3, 1])):
        got = pool.pick(coins, most)
        assert isinstance(got, list) and all(isinstance(tx, Tx) for tx in got), f"pick should return a list of transactions; got {_short(got)}"
        fees = [coins[tx.spends[0][:2]].amount - tx.coins[0].amount for tx in got]
        assert fees == want, f"The fees in the pool are 3, 9, 5, 1 and 7. pick(coins, {most}) should take those with {want}; got {fees}"
    assert len(pool.txs) == 5, "pick only looks. The payments stay in the pool."
    pool = _pool(a=_tx([("t", 0)], [70, 9]), b=_tx([("t", 1)], [20]), c=_tx([("t", 2)], [40]), d=_tx([("t", 3), ("t", 4)], [17]), e=_tx([("t", 0)], [80]))
    got = pool.pick(coins, 5)
    names = [name for tx in got for name in pool.txs if pool.txs[name] is tx]
    assert len(got) == 5 and names[0] == "d" and set(names[1:3]) == {"b", "c"} and names[3:] == ["a", "e"], (
        f"The fees are a 1 (with change), b 10, c 10, d 12 (from two coins) and e 0. pick(coins, 5) should give d, then b and c, then a and e; got {names}")


def s42():
    a, b, c, d = _tx([("t", 0)]), _tx([("t", 1), ("t", 2)]), _tx([("t", 2)]), _tx([("t", 1), ("t", 5)])
    for coins, want in ((_wallet(1, 1, 1), "abc"), ({("t", 1): 1, ("t", 2): 1}, "bc"), ({("t", 2): 1}, "c"), ({}, ""), ({("t", 0): 1, ("t", 1): 1, ("t", 5): 1}, "ad")):
        pool = _pool(a=a, b=b, c=c, d=d)
        pool.clean(coins)
        assert "".join(sorted(pool.txs)) == want, (
            f"a uses t0, b uses t1 and t2, c uses t2, d uses t1 and t5. If only {[f'{t}{i}' for t, i in coins]} exist, {list(want)} should stay; got {sorted(pool.txs)}")
        assert all(isinstance(tx, Tx) for tx in pool.txs.values()), "self.txs should still be {name: transaction}."
    pool = _pool(a=_tx([("t", 0)]), b=_tx([("u", 0), ("u", 1), ("u", 2)]))
    pool.clean({("u", 0): 1, ("u", 1): 1})
    _same("a uses t0, b uses u0, u1 and u2. Only u0 and u1 exist. The pool", pool.txs, {})


# --- node.py ---------------------------------------------------------------------

class _Net:
    """Remembers what was sent, and delivers nothing."""
    def __init__(self, *names):
        self.names, self.sent = names, []

    def neighbours(self, name):
        return [n for n in self.names if n != name]

    def send(self, sender, receiver, kind, data):
        self.sent.append((sender, receiver, kind, data))


def _node(name="ann", *others):
    from node import Node
    first = _block("0" * 64, 0, 0, owner=OWNER[A])
    return Node(name, first, _Net(*(others or ("bob", "ann", "eve"))), OWNER[B]), first


def _told(node, want, why):
    got = [(s, r, k, d) for s, r, k, d in node.network.sent]
    node.network.sent.clear()
    key = repr
    assert sorted(got, key=key) == sorted(want, key=key), f"{why}: the messages should be {[w[:3] for w in want]}; they are {[g[:3] for g in got]}"


def s43():
    for name, others in (("ann", ("bob", "ann", "eve")), ("x", ("x", "p", "q", "r")), ("ann", ("ann", "bo", "bob", "bobby", "eve", "dan"))):
        node, _ = _node(name, *others)
        rest = [n for n in others if n != name]
        for kind, data, but in (("tx", "data 1", rest[0]), ("tx", "data 3", "".join(list(rest[1]))), ("block", "data 2", None), ("tx", 5, rest[-1])):
            node.tell(kind, data, but=but)
            _told(node, [(name, n, kind, data) for n in rest if n != but], f"tell({kind!r}, {data!r}, but={but!r}) with neighbours {rest}")
        node.tell("want", "z")
        _told(node, [(name, n, "want", "z") for n in rest], "tell without `but`")


def s44():
    node, first = _node()
    coin = (_id(first.txs[0]), 0)
    tx = _tx([coin], [4000], secret=A)
    node.on_tx("bob", tx)
    assert node.pool.txs == {_id(tx): tx}, "A new and correct payment should wait in the pool."
    _told(node, [("ann", "eve", "tx", tx)], "A new payment from bob")
    node.on_tx("eve", tx)
    _told(node, [], "The same payment again")
    for bad, why in ((_tx([coin], [4000], OWNER[C], secret=B), "wrong signature"), (_tx([("t", 0)], [1], secret=A), "no such coin"), (_tx([coin], [4500], secret=A), "a rival that pays more is there")):
        try:
            node.on_tx("bob", bad)
        except Invalid:
            raise AssertionError(f"A wrong payment ({why}) must not stop the computer: catch Invalid.") from None
        _told(node, [], f"A wrong payment ({why})")
        assert node.pool.txs == {_id(tx): tx}, f"A wrong payment ({why}) must not change the pool."
    better = _tx([coin], [3000], secret=A)
    node.on_tx("bob", better)
    assert node.pool.txs == {_id(better): better}, "A rival with a higher fee is a good payment: it should take the place of the old one."
    _told(node, [("ann", "eve", "tx", better)], "A rival with a higher fee")


def _grow(node, parent, height, txs=(), fees=0, time=None, owner=OWNER[C]):
    block = _block(parent, height, time or height * 60, txs=txs, fees=fees, owner=owner)
    node.chain.add(block)
    return block


def s45():
    node, first = _node()
    zero, coin = _name(first), (_id(first.txs[0]), 0)
    honest, thief = _tx([coin], [4990], secret=A), _tx([coin], [4980], OWNER[A], secret=A)
    split = _tx([coin], [2000, 2990], OWNER[A], secret=A)
    one = _grow(node, zero, 1, [honest], 10)
    node.pool.txs = {_id(honest): honest}
    node.refresh(zero)
    assert node.pool.txs == {}, "The payment is in the new block now. It should not wait any more."
    a = _grow(node, zero, 1, time=61)
    b = _grow(node, _name(a), 2)
    assert node.chain.tip == _name(b)
    node.refresh(_name(one))
    assert node.pool.txs == {_id(honest): honest}, "The branch with the payment has lost, and its coin is still there: the payment should wait again."
    # a branch where the same coin was used differently
    node, first = _node()
    s1 = _grow(node, zero, 1, [split], 10)
    left = _tx([(_id(split), 0)], [1999], OWNER[C], secret=A)
    s2 = _grow(node, _name(s1), 2, [left], 1)
    old = node.chain.tip
    x = _grow(node, zero, 1, time=61)
    y = _grow(node, _name(x), 2, [], time=121)
    z = _grow(node, _name(y), 3)
    try:
        node.refresh(old)
    except Invalid:
        raise AssertionError("A payment that is not possible any more must not stop the others: catch Invalid.") from None
    assert node.pool.txs == {_id(split): split}, "Of the two lost payments, the first can wait again. The second needs a coin from the first, which is in no block, so it goes."
    node, first = _node()
    s1 = _grow(node, zero, 1, [honest], 10)
    x = _grow(node, zero, 1, [thief], 20, time=61)
    y = _grow(node, _name(x), 2)
    try:
        node.refresh(_name(s1))
    except Invalid:
        raise AssertionError("The coin is gone on the new branch. Catch Invalid.") from None
    assert node.pool.txs == {}, "On the new branch the coin is used by somebody else: the payment is not possible any more."
    # payments that waited all the time
    node, first = _node()
    waiting = _tx([coin], [4000], secret=A)
    node.pool.txs = {_id(waiting): waiting}
    one = _grow(node, zero, 1)
    node.refresh(zero)
    assert node.pool.txs == {_id(waiting): waiting}, "An empty block came. The payment is still possible, so it should go on waiting."
    mixed = _tx([coin, (_id(one.txs[0]), 0)], [9000])
    mixed = mixed._replace(spends=(mixed.spends[0]._replace(signature=_sign(A, _id(mixed))), mixed.spends[1]._replace(signature=_sign(C, _id(mixed)))))
    node, first = _node()
    one = _grow(node, zero, 1, [], 0)
    two = _grow(node, _name(one), 2, [honest], 10)
    x = _grow(node, zero, 1, time=61, owner=OWNER[B])
    y = _grow(node, _name(x), 2, time=121)
    z = _grow(node, _name(y), 3)
    node.pool.txs = {_id(mixed): mixed}
    _ask("refresh, where a waiting payment uses a coin of the old branch, and a lost one is its rival,", node.refresh, _name(two))
    assert node.pool.txs == {_id(honest): honest}, "A waiting payment uses a coin that only the old branch had, so it goes. Then the lost one can wait. Clean the pool first."
    # an impossible one first, then a possible one
    node, first = _node()
    s1 = _grow(node, zero, 1, [honest], 10)
    mine = (_id(s1.txs[0]), 0)
    x = _grow(node, zero, 1, [], time=61)
    y = _grow(node, _name(x), 2, [thief], 20)
    waiting = _tx([(_id(x.txs[0]), 0)], [4000], secret=C)
    node.chain.dropped = lambda old, new: [_tx([mine], [1], secret=C), waiting]
    node.refresh(_name(s1))
    assert list(node.pool.txs.values()) == [waiting], "The first lost payment is impossible and the second is possible: go on after an Invalid."


def s46():
    node, first = _node()
    zero, coin = _name(first), (_id(first.txs[0]), 0)
    calls = []
    real = node.refresh
    node.refresh = lambda old: (calls.append(old), real(old))
    tx = _tx([coin], [4990], secret=A)
    node.pool.txs = {_id(tx): tx}
    one = _block(zero, 1, 60, txs=[tx], fees=10)
    _same("accept of a correct block", _fine("A correct block", node.accept, "bob", one), True)
    assert node.chain.tip == _name(one) and calls == [zero], f"The tip changed: call self.refresh once, with the old tip; calls: {len(calls)}, tip changed: {node.chain.tip == _name(one)}"
    assert node.pool.txs == {}, "After the block the payment should not wait any more."
    _told(node, [("ann", "eve", "block", one)], "A correct block from bob")
    rival = _block(zero, 1, 90)
    _same("accept of a block with less work", node.accept("eve", rival), True)
    assert len(calls) == 1, "The tip did not change, so there is nothing to refresh."
    _told(node, [("ann", "bob", "block", rival)], "A correct block that does not change the tip")
    last = _block(_name(rival), 2, 150)
    _same("accept of a block that makes another branch win", node.accept("eve", last), True)
    assert calls[1:] == [_name(one)], "The tip moved to another branch: call self.refresh once, with the old tip. That is not the parent of the new block."
    assert node.pool.txs == {_id(tx): tx}, "The payment was only in the old branch. It should wait again."
    _told(node, [("ann", "bob", "block", last)], "A block that makes another branch win")
    wrong = _block(zero, 1, 95, amount=9999)
    try:
        got = node.accept("bob", wrong)
    except Invalid:
        raise AssertionError("A wrong block must not stop the computer: catch Invalid, and return False.") from None
    _same("accept of a wrong block", got, False)
    _told(node, [], "A wrong block")


def s47():
    node, first = _node()
    line, parent = [], _name(first)
    for height in range(1, 6):
        line.append(_block(parent, height, height * 60))
        parent = _name(line[-1])
    one, two, three, four, five = line
    node.on_block("bob", three)
    _told(node, [("ann", "bob", "want", _name(two))], "Block 3 arrives from bob, and block 2 is missing")
    assert node.waiting == {_name(two): [three]}, f"Block 3 should be in self.waiting under the name of block 2; got {_short(node.waiting)}"
    node.on_block("bob", two)
    _told(node, [("ann", "bob", "want", _name(one))], "Block 2 arrives, and block 1 is missing")
    other = _block(_name(two), 3, 200)
    node.on_block("eve", other)
    _told(node, [("ann", "eve", "want", _name(two))], "Another block 3 arrives from eve, and block 2 is still not in the chain")
    assert len(node.waiting[_name(two)]) == 2, "Two blocks wait for block 2 now. Keep both."
    node.on_block("bob", one)
    height = node.chain.entries[node.chain.tip].height
    assert node.chain.tip == _name(three), f"Block 1 arrives. Block 2 waited for it, and block 3 waited for block 2. All can follow now, so the tip should have height 3; it has {height}. Call on_block for each that waited"
    assert _name(other) in node.chain.entries, "The other block 3 waited too, and should be in the chain now."
    assert not node.waiting, f"Nobody waits any more; self.waiting is {_short(node.waiting)}"
    _told(node, [("ann", "eve", "block", b) for b in (one, two, three, other)], "All four are told to eve, because they came from bob or because of him")
    node.on_block("eve", two)
    _told(node, [], "A block that we have already")
    node.on_block("eve", four)
    _told(node, [("ann", "bob", "block", four)], "Block 4 arrives in order")
    bad = _block(_name(four), 5, 300, amount=9999)
    after = _block(_name(bad), 6, 360)
    node.on_block("bob", after)
    node.network.sent.clear()
    node.on_block("bob", bad)
    assert node.chain.tip == _name(four), "A wrong block changes nothing."
    _told(node, [], "A wrong block, with another one waiting for it")
    # a wrong block with the name of a good one
    node, first = _node()
    one = _block(_name(first), 1, 60, txs=[_tx([(_id(first.txs[0]), 0)], [4000], secret=A)])
    two = _block(_name(one), 2, 120)
    node.on_block("bob", two)
    node.on_block("bob", one._replace(txs=one.txs[:1]))
    node.on_block("eve", one)
    assert node.chain.tip == _name(two), "Block 2 waits. Bob sends block 1 without its payment, which is wrong but has the same name. Then eve sends the right one. Block 2 should follow: let blocks wait until their parent is accepted."


def s48():
    from node import MOST
    node, first = _node()
    given = []
    real = node.on_block
    node.on_block = lambda sender, block: (given.append((sender, block)), real(sender, block))
    tx = _tx([(_id(first.txs[0]), 0)], [4000], secret=A)
    node.pool.txs = {_id(tx): tx}
    node.found(75)
    assert len(given) == 1 and given[0][0] == "ann", "Give the new block to self.on_block, with self.name as the sender."
    block = given[0][1]
    assert node.chain.tip == _name(block), "The new block should be the tip."
    assert block.header.time == 75 and block.header.parent == _name(first) and block.header.target == EASIEST, f"Parent, time 75 and target should be right; got {_short(block.header)}"
    _pays(block, 1, OWNER[B], 6000)
    assert block.txs[1:] == (tx,) and not node.pool.txs, "The payment that waited should be in the block, and not in the pool any more."
    _told(node, [("ann", "bob", "block", block), ("ann", "eve", "block", block)], "A block of our own")
    node.found(75)
    time = given[1][1].header.time
    assert time == 76, f"The tip has time 75, and it is still 75: the new block gets 76; got {time}"
    asked = []
    node.pool.pick = lambda coins, most: (asked.append((coins == node.coins(), most)), [])[1]
    node.next_target = lambda: EASIEST // 2
    node.chain.target_after = lambda parent: EASIEST // 2
    node.found(200)
    assert asked == [(True, MOST)], "Ask self.pool.pick for at most MOST payments, with self.coins()."
    assert given[2][1].header.target == EASIEST // 2, "Take the target from self.next_target()."
    node, first = _node()
    for time in (60, 61, 62):
        node.chain.add(_block(_name(first), 1, time))
    node.found(100)
    _same("Three blocks have height 1. The height of the new tip", node.chain.entries[node.chain.tip].height, 2)
    node.found(30)
    _same("The tip has time 100, and our clock says 30. The time of the new block", node.chain.entries[node.chain.tip].block.header.time, 101)
    node, first = _node()
    node.chain.entries[_name(first)] = node.chain.entries[_name(first)]._replace(coins=_wallet(*[100] * (MOST + 3)))
    node.pool.txs = {_id(tx): tx for tx in (_tx([("t", i)], [90], secret=A) for i in range(MOST + 3))}
    node.found(75)
    assert len(node.pool.txs) == 3, f"{MOST + 3} payments wait, and {MOST} go into the block. The other 3 should go on waiting; there are {len(node.pool.txs)}"


# --- attack.py -------------------------------------------------------------------

def _near(name, got, want, gap=1e-9):
    assert isinstance(got, (int, float)) and abs(got - want) <= gap, f"{name} should be {want:.6g}; got {got!r}"


def s49():
    from attack import catch_up
    for share, behind, want in ((0.25, 1, 1 / 3), (0.25, 2, 1 / 9), (0.2, 3, 1 / 64), (0.1, 1, 1 / 9), (0.5, 100, 1), (0.55, 4, 1), (0.7, 3, 1), (0.3, 0, 1), (0.3, -4, 1), (0.0, 1, 0), (0.45, 10, (0.45 / 0.55) ** 10), (0.45, 40, (0.45 / 0.55) ** 40), (1.0, 5, 1)):
        _near(f"catch_up({share}, {behind})", catch_up(share, behind), want)


def _risk(share, z):
    from math import comb
    rest = 1 - share
    if share >= 0.5:
        return 1.0
    return 1 - sum(comb(z + k - 1, k) * rest ** z * share ** k * (1 - (share / rest) ** (z + 1 - k)) for k in range(z + 1))


def s50():
    from attack import risk
    for share, z in ((0.1, 1), (0.1, 2), (0.1, 6), (0.3, 1), (0.3, 5), (0.45, 3), (0.2, 4), (0.45, 40), (0.5, 3), (0.8, 2), (0.0, 2)):
        _near(f"risk({share}, {z})", _ask(f"risk({share}, {z})", risk, share, z), _risk(share, z))
    _near("risk(0.45, 900)", _ask("risk(0.45, 900)", risk, 0.45, 900), 0, 1e-4)


def s51():
    from attack import wait_for
    for share, limit in ((0.1, 0.001), (0.3, 0.001), (0.1, 0.5), (0.1, 0.05), (0.2, 0.01), (0.4, 0.05), (0.45, 0.01), (0.0, 0.001)):
        want = 1
        while _risk(share, want) >= limit:
            want += 1
        _same(f"wait_for({share}, {limit})", wait_for(share, limit), want)
    for share in (0.5, 0.51, 0.9):
        assert wait_for(share, 0.01) is None, f"With {share} of the power he always wins in the end: return None"


class _Dice:
    """Gives his blocks (0.0) and those of the others (0.99) in a fixed order, then always `after`."""
    def __init__(self, text, after=0.99):
        self.values, self.after = [0.0 if c == "h" else 0.99 for c in text], after
        self.used = 0

    def random(self):
        self.used += 1
        return self.values.pop(0) if self.values else self.after


def s52():
    from attack import race
    for text, z, want, used, why in (("oohhh", 2, True, 5, "2 to 2 is not enough, at 3 to 2 he wins"), ("hhhoo", 2, True, 5, "he is ahead early, but he must wait until the others have 2"),
                                     ("hoohh", 2, True, 5, "he gets ahead at last"), ("ohh", 1, True, 3, "2 to 1"), ("ho", 1, None, None, ""), ("hho", 1, True, 3, "2 to 1 as soon as the others have 1")):
        dice = _Dice(text)
        got = race(0.4, z, dice)
        if want:
            assert got is True, f"The blocks come as {text} (h is his, o the others'), and the shop waits for {z}: he wins, {why}; got {got!r}"
            assert dice.used == used, f"The blocks come as {text}, and the shop waits for {z}: it is over after {used} blocks; you used {dice.used}"
        else:
            assert got is False, f"The blocks come as {text} and then never his: he gives up; got {got!r}"
    dice = _Dice("")
    assert race(0.4, 3, dice) is False and dice.used == 50, f"He never finds a block: at 50 behind he gives up; you used {dice.used} blocks"
    assert race(0.4, 1, _Dice("o" * 49 + "h" * 50)) is True, "49 behind he still goes on."
    assert race(0.4, 1, _Dice("o" + "ohho" * 400 + "hh")) is True, "After 1600 blocks he gets ahead at last. That counts."
    assert race(0.4, 1, _Dice("o", 0.35)) is True, "random() is 0.35 and his share is 0.4: the block is his."
    assert race(0.3, 1, _Dice("o", 0.35)) is False, "random() is 0.35 and his share is 0.3: the block is not his."
    random, races = Random(7), 3000
    for share, z in ((0.3, 2), (0.45, 1), (0.1, 1)):
        won, want = sum(race(share, z, random) for _ in range(races)) / races, _risk(share, z)
        assert abs(won - want) < 0.045, f"In {races} races with share {share} and {z} confirmations he should win about {want:.1%}; you got {won:.1%}"


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 53)]
