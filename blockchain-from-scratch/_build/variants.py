"""Functions written another way: (kind, description, file, target, stage, change).

"W" is wrong and its stage must catch it. "C" is correct and its stage must accept it.
A change is a new body, or a pair (text in the function, new text).
"""

V = []


def _for(file, target, stage):
    def add(kind, about, *change):
        V.append((kind, about, file, target, stage, change if len(change) == 2 else change[0]))
    return add


a = _for("hashes.py", "encode", 1)
a("W", "only the text", "return str(value).encode()")
a("W", "no lengths", ("mark + len(body).to_bytes(4, \"big\") + body", "mark + body"))
a("W", "number of parts, not of bytes", ("len(body)", "(len(value) if mark == b'L' else len(body))"))
a("W", "length of the text, not of its bytes", ("len(body)", "(len(body) if mark == b'L' else len(str(value)))"))
a("W", "little end first", ("\"big\"", "\"little\""))
a("W", "a tuple is text", ("(list, tuple)", "list"))
a("W", "repr", ("str(value)", "repr(value)"))
a("W", "one mark for all", ("b\"L\"", "b\"V\""))
a("W", "parts without their own marks", ("encode(part) for", "str(part).encode() for"))
a("W", "one byte for the length", "body = b''.join(map(encode, value)) if isinstance(value, (list, tuple)) else str(value).encode()\nreturn (b'L' if isinstance(value, (list, tuple)) else b'V') + b'\\0\\0\\0' + bytes([len(body) % 256]) + body")
a("C", "with a loop", "if type(value) in (list, tuple) or isinstance(value, tuple):\n    body = b''\n    for part in value:\n        body += encode(part)\n    return b'L' + len(body).to_bytes(4, 'big') + body\nbody = f'{value}'.encode('utf-8')\nreturn b'V' + len(body).to_bytes(4, 'big') + body")

a = _for("hashes.py", "digest", 2)
a("W", "text, not encoded", ("encode(value)", "str(value).encode()"))
a("W", "bytes", (".hexdigest()", ".digest()"))
a("W", "large letters", (".hexdigest()", ".hexdigest().upper()"))
a("W", "twice", "return sha256(sha256(encode(value)).digest()).hexdigest()")
a("W", "cut", (".hexdigest()", ".hexdigest()[:32]"))
a("C", "step by step", "h = sha256()\nh.update(encode(value))\nreturn h.hexdigest()")

a = _for("hashes.py", "level_up", 3)
a("W", "the last one is lost", "return [digest([l, r]) for l, r in zip(ids[::2], ids[1::2])]")
a("W", "the last one twice, as in Bitcoin", "ids = ids + ids[-1:] * (len(ids) % 2)\nreturn [digest([l, r]) for l, r in zip(ids[::2], ids[1::2])]")
a("W", "the last one alone gets a digest", ("ids[-1:] if", "[digest(ids[-1])] if"))
a("W", "all neighbours", ("zip(ids[::2], ids[1::2])", "zip(ids, ids[1:])"))
a("W", "texts joined", ("digest([left, right])", "digest(left + right)"))
a("W", "sorted pairs", ("digest([left, right])", "digest(sorted([right, left], reverse=True))"))
a("W", "changes the list", "row = []\nwhile len(ids) > 1:\n    row.append(digest([ids.pop(0), ids.pop(0)]))\nreturn row + ids")
a("W", "the last one first", ("row + ids[-1:] if", "ids[-1:] + row if"))
a("C", "with places", "row = []\nfor i in range(0, len(ids), 2):\n    row.append(digest(ids[i:i + 2]) if i + 1 < len(ids) else ids[i])\nreturn row")

a = _for("hashes.py", "merkle_root", 4)
a("W", "one digest of all", "return digest(ids)")
a("W", "one row", "return level_up(ids)[0]")
a("W", "a list", ("return ids[0]", "return ids"))
a("W", "one digest more", ("return ids[0]", "return digest(ids[0])"))
a("W", "stops at two", ("len(ids) > 1", "len(ids) > 2"))
a("W", "changes the list", "while len(ids) > 1:\n    ids[:] = level_up(ids)\nreturn ids[0]")
a("C", "calls itself", "return ids[0] if len(ids) == 1 else merkle_root(level_up(ids))")

a = _for("hashes.py", "proof", 5)
a("W", "sides exchanged", ("\"left\" if partner < index else \"right\"", "\"right\" if partner < index else \"left\""))
a("W", "partner always on the right", ("index ^ 1", "index + 1"))
a("W", "place not halved", ("index // 2", "index"))
a("W", "only the first row", ("ids, index = level_up(ids), index // 2", "break"))
a("W", "no partner: itself", "partners = []\nwhile len(ids) > 1:\n    p = min(index ^ 1, len(ids) - 1)\n    partners.append(('left' if p < index else 'right', ids[p]))\n    ids, index = level_up(ids), index // 2\nreturn partners")
a("W", "stops when there is no partner", "partners = []\nwhile len(ids) > 1:\n    p = index ^ 1\n    if p >= len(ids):\n        break\n    partners.append(('left' if p < index else 'right', ids[p]))\n    ids, index = level_up(ids), index // 2\nreturn partners")
a("W", "from the top down", ("return partners", "return partners[::-1]"))
a("W", "with the root", ("return partners", "return partners + [('right', ids[0])]"))
a("C", "with the rest of a division", "found = []\nwhile len(ids) > 1:\n    if index % 2 == 1:\n        found += [('left', ids[index - 1])]\n    elif index < len(ids) - 1:\n        found += [('right', ids[index + 1])]\n    index //= 2\n    ids = level_up(ids)\nreturn found")

a = _for("hashes.py", "check_proof", 6)
a("W", "sides ignored", ("digest([partner, id] if side == \"left\" else [id, partner])", "digest([id, partner])"))
a("W", "sides exchanged", ("side == \"left\"", "side == \"right\""))
a("W", "always true", "return True")
a("W", "only the last partner", "for side, partner in partners[-1:]:\n    id = digest([partner, id] if side == 'left' else [id, partner])\nreturn id == root")
a("W", "true as soon as the root appears", "for side, partner in partners:\n    if partner == root:\n        return True\n    id = digest([partner, id] if side == 'left' else [id, partner])\nreturn id == root or not partners")
a("W", "no partners: false", ("return id == root", "return bool(partners) and id == root"))
a("C", "with if", "here = id\nfor way, other in partners:\n    if way == 'right':\n        here = digest([here, other])\n    else:\n        here = digest((other, here))\nreturn here == root")

a = _for("keys.py", "on_curve", 7)
a("W", "no limits", "x, y = point\nreturn (y * y - x ** 3 - 7) % P == 0")
a("W", "limits only for x", ("and 0 <= y < P", ""))
a("W", "limits only for y", ("0 <= x < P and", ""))
a("W", "only the upper limits", ("0 <= x < P and 0 <= y < P", "x < P and y < P"))
a("W", "without the modulo", ("(y * y - x * x * x - 7) % P == 0", "y * y == x * x * x + 7"))
a("W", "only the limits", ("and (y * y - x * x * x - 7) % P == 0", ""))
a("W", "7 forgotten", ("- 7)", ")"))
a("W", "x and y exchanged", ("x, y = point", "y, x = point"))
a("C", "both sides modulo P", "x, y = point\nif x not in range(P) or y not in range(P):\n    return False\nreturn pow(y, 2, P) == (pow(x, 3, P) + 7) % P")

a = _for("keys.py", "slope", 8)
a("W", "real division", ("(b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P", "(b[1] - a[1]) // (b[0] - a[0]) % P"))
a("W", "upside down", "if a == b:\n    return 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P\nreturn (b[0] - a[0]) * pow(b[1] - a[1], -1, P) % P")
a("W", "no modulo at the end", ("pow(b[0] - a[0], -1, P) % P", "pow(b[0] - a[0], -1, P)"))
a("W", "no modulo for one point", ("pow(2 * a[1], -1, P) % P", "pow(2 * a[1], -1, P)"))
a("W", "x once", ("3 * a[0] * a[0]", "3 * a[0]"))
a("W", "y in place of 2 * y", ("pow(2 * a[1]", "pow(a[1]"))
a("W", "modulo N", ("pow(b[0] - a[0], -1, P) % P", "pow(b[0] - a[0], -1, N) % N"))
a("W", "same x is the same point", ("if a == b:", "if a[0] == b[0] or a[1] == b[1]:"))
a("C", "with Fermat", "(x1, y1), (x2, y2) = a, b\ntop, low = (3 * x1 ** 2, 2 * y1) if (x1, y1) == (x2, y2) else (y1 - y2, x1 - x2)\nreturn top * pow(low % P, P - 2, P) % P")

a = _for("keys.py", "add", 9)
a("W", "None only on the left", ("if a is None or b is None:\n        return a or b", "if a is None:\n        return b"))
a("W", "None only on the right", ("if a is None or b is None:\n        return a or b", "if b is None:\n        return a"))
a("W", "None + a is None", ("return a or b", "return None"))
a("W", "mirror images forgotten", ("if a[0] == b[0] and a[1] != b[1]:\n        return None\n", ""))
a("W", "a point and itself give None", ("and a[1] != b[1]", ""))
a("W", "not mirrored", ("(s * (a[0] - x) - a[1]) % P", "(s * (x - a[0]) + a[1]) % P"))
a("W", "x of one point twice", ("s * s - a[0] - b[0]", "s * s - 2 * a[0]"))
a("W", "y without modulo", ("(s * (a[0] - x) - a[1]) % P", "s * (a[0] - x) - a[1]"))
a("C", "from the other point", ("(s * (a[0] - x) - a[1]) % P", "(s * (b[0] - x) - b[1]) % P"))
a("C", "one after the other", "if not a:\n    return b\nif not b:\n    return a\nif a[0] == b[0] and (a[1] + b[1]) % P == 0:\n    return None\nm = slope(b, a)\nx = (m ** 2 - (a[0] + b[0])) % P\nreturn (x, (m * (a[0] - x) - a[1]) % P)")

a = _for("keys.py", "times", 10)
a("W", "one by one", "total = None\nfor _ in range(min(number, 300)):\n    total = add(total, point)\nreturn total")
a("W", "doubles G", ("point = add(point, point)", "point = add(point, G)"))
a("W", "doubled first", "total = None\nwhile number:\n    point = add(point, point)\n    if number % 2:\n        total = add(total, point)\n    number //= 2\nreturn total")
a("W", "always G", "point, total = G, None\nwhile number:\n    if number % 2:\n        total = add(total, point)\n    point = add(point, point)\n    number //= 2\nreturn total")
a("W", "stops at 1", ("while number:", "while number > 1:"))
a("W", "every bit counts", ("if number % 2:\n            total = add(total, point)", "total = add(total, point)"))
a("W", "0 gives the point", ("total = None", "total = None if number else point"))
a("C", "calls itself", "if number == 0:\n    return None\nhalf = times(number // 2, point)\ntwice = add(half, half)\nreturn add(twice, point) if number % 2 else twice")
a("C", "from the first bit", "total = None\nfor bit in f'{number:b}':\n    total = add(total, total)\n    if bit == '1':\n        total = add(total, point)\nreturn total")

a = _for("keys.py", "challenge", 11)
a("W", "without the message", ("[point, owner, message]", "[point, owner]"))
a("W", "without the owner", ("[point, owner, message]", "[point, message]"))
a("W", "without the point", ("[point, owner, message]", "[owner, message]"))
a("W", "other order", ("[point, owner, message]", "[owner, point, message]"))
a("W", "modulo P", ("% N", "% P"))
a("W", "decimal text", "return int(''.join(c for c in digest([point, owner, message]) if c.isdigit())) % N")
a("C", "from bytes", "return int.from_bytes(bytes.fromhex(digest((point, owner, message))), 'big') % N")

a = _for("keys.py", "sign", 12)
a("W", "the same k for all messages", ("digest([secret, message])", "digest([secret])"))
a("W", "k from the message alone", ("digest([secret, message])", "digest([message])"))
a("W", "k from chance", ("int(digest([secret, message]), 16) % N", "__import__('random').randrange(1, N)"))
a("W", "gives k away", ("return point,", "return k,"))
a("W", "minus", ("(k + challenge", "(k - challenge"))
a("W", "no modulo", (" * secret) % N", " * secret)"))
a("W", "modulo P", (" * secret) % N", " * secret) % P"))
a("W", "s first", "k = int(digest([secret, message]), 16) % N\npoint = public(k)\nreturn (k + challenge(point, public(secret), message) * secret) % N, point")
a("W", "the secret in the question", ("challenge(point, public(secret), message)", "challenge(point, secret, message)"))
a("C", "step by step", "me = times(secret, G)\nk = int(digest((secret, message)), 16) % N\nr = times(k, G)\nreturn (r, (secret * challenge(r, me, message) + k) % N)")

a = _for("keys.py", "verify", 13)
a("W", "not on the curve is fine", ("on_curve(point) and ", ""))
a("W", "only on the curve", ("and times(s, G) == add(point, times(challenge(point, owner, message), owner))", ""))
a("W", "point forgotten", ("add(point, times(challenge(point, owner, message), owner))", "times(challenge(point, owner, message), owner)"))
a("W", "G in place of the owner", ("message), owner))", "message), G))"))
a("W", "always true", "return True")
a("C", "the other way round", "r, s = signature\nif not on_curve(r) or not 0 <= s < N:\n    return False\nc = challenge(r, owner, message)\nreturn add(public(s), times(N - c, owner)) == r")

a = _for("keys.py", "steal", 14)
a("W", "real division", ("(s1 - s2) * pow(difference, -1, N) % N", "(s1 - s2) // difference % N"))
a("W", "modulo P", ("pow(difference, -1, N) % N", "pow(difference, -1, P) % P"))
a("W", "wrong sign", ("(s1 - s2)", "(s2 - s1)"))
a("W", "no modulo", ("pow(difference, -1, N) % N", "pow(difference, -1, N)"))
a("W", "tries small secrets", "secret = 1\nwhile public(secret) != owner and secret < 400:\n    secret += 1\nreturn secret")
a("C", "finds k first", "(m1, (r, s1)), (m2, (_, s2)) = first, second\nc1, c2 = challenge(r, owner, m1), challenge(r, owner, m2)\nk = (s2 * c1 - s1 * c2) * pow(c1 - c2, -1, N) % N\nreturn (s1 - k) * pow(c1, -1, N) % N")

a = _for("money.py", "tx_id", 15)
a("W", "with the signatures", ("[(spend.tx, spend.index) for spend in tx.spends]", "tx.spends"))
a("W", "without the note", (", tx.note]", "]"))
a("W", "without the coins", ("tx.coins, ", ""))
a("W", "without the index", ("(spend.tx, spend.index)", "spend.tx"))
a("W", "only the amounts", ("tx.coins,", "[c.amount for c in tx.coins],"))
a("W", "only the first spend", ("in tx.spends]", "in tx.spends[:1]]"))
a("W", "sorted coins", ("tx.coins,", "sorted(tx.coins),"))
a("C", "with a slice", "return digest((tuple(s[:2] for s in tx.spends), tx.coins, tx.note))")

a = _for("money.py", "choose", 16)
a("W", "coins of anybody", (" if coins[place].owner == owner", ""))
a("W", "the smallest first", ("-coins[place].amount", "coins[place].amount"))
a("W", "all coins", ("            break\n", "            pass\n"))
a("W", "one coin more", ("total >= amount", "total > amount"))
a("W", "too little is fine", "mine = sorted((p for p in coins if coins[p].owner == owner), key=lambda p: -coins[p].amount)\nchosen, total = [], 0\nfor place in mine:\n    if total >= amount:\n        break\n    chosen.append(place)\n    total += coins[place].amount\nreturn chosen")
a("W", "exactly enough is refused", ("if total < amount:", "if total <= amount:"))
a("W", "coins, not places", ("chosen.append(place)", "chosen.append(coins[place])"))
a("W", "not sorted", ("sorted(mine, key=lambda place: -coins[place].amount)", "mine"))
a("W", "removes the coins", ("total += coins[place].amount", "total += coins.pop(place).amount"))
a("C", "tests the sum first", "mine = {p: c.amount for p, c in coins.items() if c.owner == owner}\nif sum(mine.values()) < amount:\n    raise Invalid('not enough')\nchosen = []\nwhile sum(mine[p] for p in chosen) < amount:\n    chosen.append(max((p for p in mine if p not in chosen), key=mine.get))\nreturn chosen")

a = _for("money.py", "sign_tx", 17)
a("W", "only the first spend", "signature = sign(secret, tx_id(tx))\nreturn tx._replace(spends=(tx.spends[0]._replace(signature=signature), *tx.spends[1:]))")
a("W", "signs the transaction itself", ("sign(secret, tx_id(tx))", "sign(secret, tx)"))
a("W", "a list", ("spends=tuple(", "spends=list("))
a("W", "each its own place", "return tx._replace(spends=tuple(s._replace(signature=sign(secret, s[:2])) for s in tx.spends))")
a("W", "note forgotten", "signature = sign(secret, tx_id(tx))\nreturn Tx(tuple(s._replace(signature=signature) for s in tx.spends), tx.coins)")
a("W", "returns the old one", "signature = sign(secret, tx_id(tx))\nfor spend in tx.spends:\n    spend._replace(signature=signature)\nreturn tx")
a("C", "with new ones", "name = tx_id(tx)\nreturn Tx(tuple(Spend(s.tx, s.index, sign(secret, name)) for s in tx.spends), tx.coins, tx.note)")

a = _for("money.py", "pay", 18)
a("W", "no change", ("if change:", "if False:"))
a("W", "the fee forgotten", ("- amount - fee", "- amount"))
a("W", "coins without the fee", ("amount + fee)", "amount)"))
a("W", "change of 0", ("if change:", "if True:"))
a("W", "change for the other", ("Coin(change, me)", "Coin(change, to)"))
a("W", "change first", ("made.append(Coin(change, me))", "made.insert(0, Coin(change, me))"))
a("W", "not signed", "me = public(secret)\nplaces = choose(coins, me, amount + fee)\nchange = sum(coins[p].amount for p in places) - amount - fee\nreturn Tx(tuple(Spend(*p) for p in places), (Coin(amount, to),) + ((Coin(change, me),) if change else ()))")
a("W", "change only from the first coin", ("sum(coins[place].amount for place in places)", "coins[places[0]].amount"))
a("W", "the other also gets the fee", ("Coin(amount, to)", "Coin(amount + fee, to)"))
a("C", "with balance", "me = public(secret)\nused = choose(coins, me, amount + fee)\nrest = balance({p: coins[p] for p in used}, me) - (amount + fee)\nnew = (Coin(amount, to), Coin(rest, me)) if rest > 0 else (Coin(amount, to),)\nreturn sign_tx(Tx(spends=tuple(Spend(tx=t, index=i) for t, i in used), coins=new), secret)")

a = _for("money.py", "fee", 19)
a("W", "turned around", "return sum(c.amount for c in tx.coins) - sum(coins[s[:2]].amount for s in tx.spends)")
a("W", "never negative", "return max(0, sum(coins[s[:2]].amount for s in tx.spends) - sum(c.amount for c in tx.coins))")
a("W", "only the first new coin", ("in tx.coins)", "in tx.coins[:1])"))
a("W", "only the first old coin", ("in tx.spends)", "in tx.spends[:1])"))
a("W", "all coins that exist", ("sum(coins[spend[:2]].amount for spend in tx.spends)", "sum(coin.amount for coin in coins.values())"))
a("C", "with a loop", "rest = 0\nfor tx_name, index, _ in tx.spends:\n    rest += coins[tx_name, index].amount\nfor coin in tx.coins:\n    rest -= coin.amount\nreturn rest")

a = _for("money.py", "check_spends", 20)
a("W", "nothing spent is fine", ("not places or ", ""))
a("W", "one coin twice is fine", ("not places or len(set(places)) < len(places)", "not places"))
a("W", "twice is found only with equal signatures", ("[spend[:2] for spend in tx.spends]", "[spend[:2] for spend in tx.spends[:2]] if len(tx.spends) < 2 else list(range(len(tx.spends)))"))
a("W", "a missing coin gives a KeyError", ("if spend[:2] not in coins:\n            raise Invalid(\"this coin does not exist, or is spent\")\n        ", ""))
a("W", "missing coins are skipped", ("raise Invalid(\"this coin does not exist, or is spent\")", "continue"))
a("W", "a missing signature is fine", ("spend.signature is None or not verify", "spend.signature is not None and not verify"))
a("W", "a missing signature gives a TypeError", ("spend.signature is None or ", ""))
a("W", "only the first signature", ("for spend in tx.spends:\n        if spend[:2] not", "for spend in tx.spends[:1]:\n        if spend[:2] not"))
a("W", "one owner for all", ("coins[spend[:2]].owner, tx_id", "coins[places[0]].owner, tx_id"))
a("W", "signatures not checked", (" or not verify(coins[spend[:2]].owner, tx_id(tx), spend.signature)", ""))
a("W", "returns False", "places = [s[:2] for s in tx.spends]\nif not places or len(set(places)) < len(places) or any(p not in coins for p in places):\n    return False\nreturn all(s.signature and verify(coins[s[:2]].owner, tx_id(tx), s.signature) for s in tx.spends)")
a("C", "with a set of those seen", "if len(tx.spends) == 0:\n    raise Invalid('nothing')\nseen = set()\nname = tx_id(tx)\nfor tx_name, index, signature in tx.spends:\n    coin = coins.get((tx_name, index))\n    if coin is None or (tx_name, index) in seen or not signature:\n        raise Invalid('no')\n    seen.add((tx_name, index))\n    if not verify(coin.owner, name, signature):\n        raise Invalid('signature')")

a = _for("money.py", "check_amounts", 21)
a("W", "only the sum", "if fee(tx, coins) < 0:\n    raise Invalid('')")
a("W", "only the coins", "if any(c.amount < 1 for c in tx.coins):\n    raise Invalid('')")
a("W", "0 is fine", ("coin.amount < 1", "coin.amount < 0"))
a("W", "only the first coin", ("in tx.coins)", "in tx.coins[:1])"))
a("W", "no fee is refused", ("fee(tx, coins) < 0", "fee(tx, coins) <= 0"))
a("W", "refuses only if all are wrong", ("if any(", "if tx.coins and all("))
a("W", "no new coin is refused", ("if any(coin.amount < 1 for coin in tx.coins)", "if min([c.amount for c in tx.coins], default=0) < 1"))
a("C", "with a loop", "total = 0\nfor coin in tx.coins:\n    if coin.amount <= 0:\n        raise Invalid('small')\n    total += coin.amount\nif total > sum(coins[s.tx, s.index].amount for s in tx.spends):\n    raise Invalid('much')")

a = _for("money.py", "apply_tx", 22)
a("W", "changes the dict", ("dict(coins)", "coins"))
a("W", "old coins stay", ("del after[spend[:2]]", "pass"))
a("W", "only one old coin goes", ("in tx.spends:", "in tx.spends[:1]:"))
a("W", "new coins from 1 on", ("enumerate(tx.coins)", "enumerate(tx.coins, 1)"))
a("W", "all at index 0", ("after[name, index]", "after[name, 0]"))
a("W", "only the new ones", ("after = dict(coins)", "after = {s[:2]: coins[s[:2]] for s in tx.spends}"))
a("W", "nothing returned", ("return after", "coins.update(after)"))
a("C", "with one expression", "gone = {s[:2] for s in tx.spends}\nreturn {**{p: c for p, c in coins.items() if p not in gone}, **{(tx_id(tx), i): c for i, c in enumerate(tx.coins)}}")

a = _for("blocks.py", "enough_work", 23)
a("W", "above", ("< header.target", "> header.target"))
a("W", "zeros counted", "return block_id(header).startswith('0')")
a("W", "text compared with text", "return block_id(header) < str(header.target)")
a("W", "always one bit", "return int(block_id(header), 16) < 2 ** 255 and header.target > 1")
a("W", "the end of the number", ("block_id(header)", "block_id(header)[::-1]"))
a("C", "as text with 64 digits", "return int.from_bytes(bytes.fromhex(block_id(header)), 'big') < header.target")

a = _for("blocks.py", "mine", 24)
a("W", "begins at 0", "header = header._replace(nonce=0)\nwhile not enough_work(header):\n    header = header._replace(nonce=header.nonce + 1)\nreturn header")
a("W", "begins one later", "header = header._replace(nonce=header.nonce + 1)\nwhile not enough_work(header):\n    header = header._replace(nonce=header.nonce + 1)\nreturn header")
a("W", "in steps of 2", ("header.nonce + 1", "header.nonce + 2"))
a("W", "returns the nonce", ("return header", "return header.nonce"))
a("W", "changes the time", "while not enough_work(header):\n    header = header._replace(time=header.time + 1)\nreturn header")
a("W", "does not try", "return header")
a("C", "with count", "from itertools import count\nfor nonce in count(header.nonce):\n    tried = header._replace(nonce=nonce)\n    if enough_work(tried):\n        return tried")

a = _for("blocks.py", "work", 25)
a("W", "a decimal number", ("//", "/"))
a("W", "the target itself", "return target")
a("W", "one less", "return (2 ** 256 - 1) // target")
a("W", "from the easiest", "return EASIEST // target * 16")
a("W", "rounded up", "return -(-2 ** 256 // target)")
a("C", "with a shift", "return (1 << 256) // target")

a = _for("blocks.py", "next_target", 26)
a("W", "turned around", ("target * seconds // planned", "target * planned // seconds"))
a("W", "no lower limit", ("max(planned // 4, min(planned * 4, seconds))", "min(planned * 4, seconds)"))
a("W", "no upper limit", ("max(planned // 4, min(planned * 4, seconds))", "max(planned // 4, seconds)"))
a("W", "no EASIEST", ("min(EASIEST, target * seconds // planned)", "target * seconds // planned"))
a("W", "divided first", ("target * seconds // planned", "target // planned * seconds"))
a("W", "whole times only", ("target * seconds // planned", "target * (seconds // planned)"))
a("W", "one block fewer", ("WINDOW * SPACING", "(WINDOW - 1) * SPACING"))
a("W", "decimal", ("target * seconds // planned", "int(target * (seconds / planned))"))
a("W", "limits of 2", ("max(planned // 4, min(planned * 4, seconds))", "max(planned // 2, min(planned * 2, seconds))"))
a("C", "with if", "plan = SPACING * WINDOW\nif seconds < plan / 4:\n    seconds = plan // 4\nif seconds > 4 * plan:\n    seconds = 4 * plan\nnew = (target * seconds) // plan\nreturn new if new < EASIEST else EASIEST")

a = _for("blocks.py", "reward", 27)
a("W", "always 5000", "return 5000")
a("W", "one block too late", ("height // HALVING", "max(0, height - 1) // HALVING"))
a("W", "in small steps", "return int(5000 * 0.5 ** (height / HALVING))")
a("W", "decimal", "return 5000 / 2 ** (height // HALVING)")
a("W", "divided by the times", "return 5000 // (1 + height // HALVING)")
a("W", "never less than 1", "return max(1, 5000 >> height // HALVING)")
a("W", "2 * times", "return 5000 // max(1, 2 * (height // HALVING))")
a("C", "with a loop", "amount = 5000\nfor _ in range(height // HALVING):\n    amount //= 2\nreturn amount")

a = _for("blocks.py", "first_tx", 28)
a("W", "without note", (", f\"block {height}\")", ")"))
a("W", "only the number", ("f\"block {height}\"", "str(height)"))
a("W", "a list", ("(Coin(amount, owner),)", "[Coin(amount, owner)]"))
a("W", "the reward in place of amount", ("Coin(amount,", "Coin(reward(height),"))
a("W", "a coin, not a tuple", ("(Coin(amount, owner),)", "Coin(amount, owner)"))
a("C", "with names", "return Tx(note='block ' + str(height), spends=(), coins=(Coin(owner=owner, amount=amount),))")

a = _for("blocks.py", "check_first", 29)
a("W", "spends not checked", ("first.spends or ", ""))
a("W", "note not checked", (" or first.note != f\"block {height}\"", ""))
a("W", "negative coins", ("any(coin.amount < 0 for coin in first.coins)", "False"))
a("W", "a sum below 0", ("any(coin.amount < 0 for coin in first.coins)", "sum(coin.amount for coin in first.coins) < 0"))
a("W", "0 is refused", ("coin.amount < 0", "coin.amount < 1"))
a("W", "takes what it wants", ("> most", "> 10 ** 9"))
a("W", "must take all", ("> most", "!= most"))
a("W", "only the first coin", ("sum(coin.amount for coin in first.coins)", "sum(coin.amount for coin in first.coins[:1])"))
a("W", "each coin alone", ("sum(coin.amount for coin in first.coins)", "max([coin.amount for coin in first.coins], default=0)"))
a("W", "one too little", ("> most", ">= most"))
a("W", "one coin only", ("if first.spends or", "if len(first.coins) != 1 or first.spends or"))
a("C", "with a loop", "if len(first.spends) > 0 or first.note != 'block ' + str(height):\n    raise Invalid('kind')\nleft = most\nfor coin in first.coins:\n    left -= coin.amount\n    if coin.amount < 0 or left < 0:\n        raise Invalid('much')")

a = _for("blocks.py", "run_txs", 30)
a("W", "each sees the old coins", ("fees += fee(tx, coins)\n        coins = apply_tx(tx, coins)", "fees += fee(tx, coins)\n    for tx in txs:\n        coins = apply_tx(tx, coins)"))
a("W", "spends not checked", ("check_spends(tx, coins)\n        ", ""))
a("W", "amounts not checked", ("check_amounts(tx, coins)\n        ", ""))
a("W", "only the last fee", ("fees += fee", "fees = fee"))
a("W", "wrong ones are skipped", "fees = 0\nfor tx in txs:\n    try:\n        check_spends(tx, coins)\n        check_amounts(tx, coins)\n    except Invalid:\n        continue\n    fees += fee(tx, coins)\n    coins = apply_tx(tx, coins)\nreturn coins, fees")
a("W", "only the first two", ("for tx in txs:", "for tx in txs[:2]:"))
a("W", "fees first", ("return coins, fees", "return fees, coins"))
a("C", "other order", "total, now = 0, coins\nfor tx in txs:\n    check_spends(tx, now)\n    check_amounts(tx, now)\n    after = apply_tx(tx, now)\n    total += fee(tx, now)\n    now = after\nreturn now, total")

a = _for("blocks.py", "make_block", 31)
a("W", "fees are lost", ("reward(height) + fees", "reward(height)"))
a("W", "fees without the reward", ("reward(height) + fees", "fees or reward(height)"))
a("W", "not mined", ("mine(Header(parent, root, time, target))", "Header(parent, root, time, target)"))
a("W", "the first one last", ("txs = (first_tx(height, owner, reward(height) + fees), *txs)", "txs = (*txs, first_tx(height, owner, reward(height) + fees))"))
a("W", "root without the first one", ("for tx in txs]", "for tx in txs[1:] or txs]"))
a("W", "root of the transactions, not of their names", ("[tx_id(tx) for tx in txs]", "list(txs)"))
a("W", "a list", ("target)), txs)", "target)), list(txs))"))
a("W", "always at the first height", ("reward(height)", "reward(0)"))
a("W", "one digest of all", ("merkle_root([tx_id(tx) for tx in txs])", "digest([tx_id(tx) for tx in txs])"))
a("C", "step by step", "fees = run_txs(txs, coins)[1]\nall_txs = [first_tx(height, owner, fees + reward(height))] + list(txs)\nheader = Header(parent=parent, root=merkle_root(list(map(tx_id, all_txs))), time=time, target=target)\nreturn Block(mine(header), tuple(all_txs))")

a = _for("blocks.py", "check_body", 32)
a("W", "root not checked", ("not block.txs or merkle_root([tx_id(tx) for tx in block.txs]) != block.header.root", "not block.txs"))
a("W", "an empty block stops it", ("not block.txs or ", ""))
a("W", "the first one not checked", ("check_first(first, height, reward(height) + fees)", "pass"))
a("W", "without fees", ("reward(height) + fees", "reward(height)"))
a("W", "without the reward", ("reward(height) + fees", "fees or reward(height)"))
a("W", "the reward of the beginning", ("reward(height)", "reward(0)"))
a("W", "the first one is applied first", ("run_txs(others, coins)", "run_txs(others, apply_tx(first, coins))"))
a("W", "the first one is not applied", ("return apply_tx(first, after)", "return after"))
a("W", "returns True", ("return apply_tx(first, after)", "return True"))
a("W", "others not checked", ("after, fees = run_txs(others, coins)", "after, fees = coins, 0\n    for tx in others:\n        fees += fee(tx, after)\n        after = apply_tx(tx, after)"))
a("W", "the first one with the old coins", ("apply_tx(first, after)", "apply_tx(first, coins)"))
a("C", "other order", "if len(block.txs) == 0:\n    raise Invalid('empty')\nafter, fees = run_txs(block.txs[1:], coins)\ncheck_first(block.txs[0], height, fees + reward(height))\nif block.header.root != merkle_root([tx_id(t) for t in block.txs]):\n    raise Invalid('root')\nreturn apply_tx(block.txs[0], after)")

a = _for("chain.py", "Chain.line", 33)
a("W", "from the end", ("names[::-1]", "names"))
a("W", "without the first", ("height > 0", "height > 1"))
a("W", "without itself", "names = []\nwhile self.entries[name].height > 0:\n    name = self.entries[name].block.header.parent\n    names.append(name)\nreturn names[::-1]")
a("W", "always from the tip", "name = self.tip\nnames = [name]\nwhile self.entries[name].height > 0:\n    name = self.entries[name].block.header.parent\n    names.append(name)\nreturn names[::-1]")
a("W", "all known blocks", "return [n for n in self.entries if self.entries[n].height <= self.entries[name].height]")
a("W", "blocks, not names", ("return names[::-1]", "return [self.entries[n].block for n in names[::-1]]"))
a("C", "calls itself", "entry = self.entries[name]\nreturn ([] if entry.height == 0 else self.line(entry.block.header.parent)) + [name]")
a("C", "until the parent is unknown", "names = []\nwhile name in self.entries:\n    names.insert(0, name)\n    name = self.entries[name].block.header.parent\nreturn names")

a = _for("chain.py", "Chain.target_after", 34)
a("W", "never changes", "return self.entries[parent].block.header.target")
a("W", "always changes", ("if entry.height == 0 or entry.height % WINDOW:", "if entry.height < WINDOW:"))
a("W", "one block too early", ("entry.height == 0 or entry.height % WINDOW", "(entry.height + 1) % WINDOW or entry.height < WINDOW"))
a("W", "changes at height 0", "entry = self.entries[parent]\nif entry.height % WINDOW:\n    return entry.block.header.target\nstart = self.entries[self.line(parent)[-1 - min(WINDOW, entry.height)]].block.header.time\nreturn next_target(entry.block.header.target, entry.block.header.time - start)")
a("W", "one interval too few, as in Bitcoin", ("[-1 - WINDOW]", "[-WINDOW]"))
a("W", "from the first block", ("[-1 - WINDOW]", "[0]"))
a("W", "on the line of the tip", ("self.line(parent)", "self.line(self.tip)"))
a("W", "target of the first block", ("old = entry.block.header.target", "old = self.entries[self.line(parent)[0]].block.header.target"))
a("W", "only at the first change", ("entry.height == 0 or entry.height % WINDOW", "entry.height != WINDOW"))
a("W", "the time alone", ("entry.block.header.time - start", "entry.block.header.time"))
a("C", "goes back itself", "now = self.entries[parent]\nif now.height % WINDOW or not now.height:\n    return now.block.header.target\nold = now\nfor _ in range(WINDOW):\n    old = self.entries[old.block.header.parent]\nreturn next_target(now.block.header.target, now.block.header.time - old.block.header.time)")

a = _for("chain.py", "Chain.check_header", 35)
a("W", "time not checked", ("header.time <= self.entries", "False and header.time <= self.entries"))
a("W", "the same time is fine", ("header.time <= self", "header.time < self"))
a("W", "target not checked", ("header.target != self.target_after(header.parent)", "False"))
a("W", "a harder target is fine", ("header.target != self", "header.target > self"))
a("W", "target of the parent", ("self.target_after(header.parent)", "self.entries[header.parent].block.header.target"))
a("W", "work not checked", ("not enough_work(header)", "False"))
a("W", "looks at the tip", ("self.entries[header.parent].block.header.time", "self.entries[self.tip].block.header.time"))
a("W", "target after the tip", ("self.target_after(header.parent)", "self.target_after(self.tip)"))
a("W", "returns False", "return header.time > self.entries[header.parent].block.header.time and header.target == self.target_after(header.parent) and enough_work(header)")
a("C", "one test", "before = self.entries[header.parent].block.header\nif not (enough_work(header) and header.target == self.target_after(header.parent) and header.time > before.time):\n    raise Invalid('wrong header')")

a = _for("chain.py", "Chain.add", 36)
a("W", "header not checked", ("self.check_header(block.header)", "pass"))
a("W", "body not checked", ("check_body(block, height, parent.coins)", "parent.coins"))
a("W", "the last one is the tip", ("if self.entries[name].work > self.entries[self.tip].work:", "if True:"))
a("W", "equal work wins", ("[name].work > self", "[name].work >= self"))
a("W", "the longest wins", ("if self.entries[name].work > self.entries[self.tip].work:", "if height > self.entries[self.tip].height:"))
a("W", "work of one block only", ("parent.work + work", "work"))
a("W", "one work for each block", ("parent.work + work(block.header.target)", "parent.work + 1"))
a("W", "coins of the tip", ("parent.coins", "self.entries[self.tip].coins"))
a("W", "height of the parent", ("parent.height + 1", "parent.height"))
a("W", "height after the tip", ("parent.height + 1", "self.entries[self.tip].height + 1"))
a("W", "kept before it is checked", ("coins = check_body(block, height, parent.coins)\n        name = block_id(block.header)\n", "name = block_id(block.header)\n        self.entries[name] = None\n        coins = check_body(block, height, parent.coins)\n"))
a("W", "only the tip is kept", "self.check_header(block.header)\nparent = self.entries[block.header.parent]\ncoins = check_body(block, parent.height + 1, parent.coins)\ntotal = parent.work + work(block.header.target)\nif total > self.entries[self.tip].work:\n    self.tip = block_id(block.header)\n    self.entries[self.tip] = Entry(block, parent.height + 1, total, coins)")
a("W", "wrong blocks are ignored", "try:\n    self.check_header(block.header)\n    parent = self.entries[block.header.parent]\n    coins = check_body(block, parent.height + 1, parent.coins)\nexcept Invalid:\n    return\nname = block_id(block.header)\nself.entries[name] = Entry(block, parent.height + 1, parent.work + work(block.header.target), coins)\nself.tip = max((self.tip, name), key=lambda n: self.entries[n].work)")
a("C", "with max", "self.check_header(block.header)\nbefore = self.entries[block.header.parent]\nafter = check_body(block, before.height + 1, before.coins)\nme = block_id(block.header)\nself.entries[me] = Entry(work=before.work + work(block.header.target), height=before.height + 1, block=block, coins=after)\nself.tip = max(self.tip, me, key=lambda n: self.entries[n].work)")

a = _for("chain.py", "Chain.confirmations", 37)
a("W", "the tip counts 0", (", 1):", ", 0):"))
a("W", "from the first block", ("reversed(self.line(self.tip))", "self.line(self.tip)"))
a("W", "all known blocks", "for name_, e in self.entries.items():\n    if name in [tx_id(tx) for tx in e.block.txs]:\n        return self.entries[self.tip].height - e.height + 1\nreturn 0")
a("W", "first transactions not seen", (".block.txs]", ".block.txs[1:]]"))
a("W", "None", ("return 0", "return None"))
a("W", "height of the block", ("return depth", "return self.entries[block].height"))
a("W", "only the first transaction", (".block.txs]", ".block.txs[:1]]"))
a("C", "by height", "for block in self.line(self.tip):\n    entry = self.entries[block]\n    if any(tx_id(tx) == name for tx in entry.block.txs):\n        return self.entries[self.tip].height - entry.height + 1\nreturn 0")

a = _for("chain.py", "Chain.dropped", 38)
a("W", "those in both are lost too", (" if tx_id(tx) not in again", ""))
a("W", "with first transactions", ("block.txs[1:]", "block.txs"))
a("C", "without the first filter: the second is enough", ("if name not in stay]", "]"))
a("W", "from new to old", "old, new = new, old\nstay = set(self.line(new))\ngone = [self.entries[n].block for n in self.line(old) if n not in stay]\nagain = {tx_id(t) for n in stay for t in self.entries[n].block.txs}\nreturn [t for b in gone for t in b.txs[1:] if tx_id(t) not in again]")
a("W", "only the last block", ("for block in gone", "for block in gone[-1:]"))
a("W", "last block first", ("for block in gone", "for block in gone[::-1]"))
a("W", "names", ("return [tx for block", "return [tx_id(tx) for block"))
a("W", "one of each block", ("block.txs[1:]", "block.txs[1:2]"))
a("W", "looks only at the new tip", ("for name in stay for tx", "for name in [new] for tx"))
a("C", "with two dicts", "def all_of(end):\n    return {tx_id(t): t for n in self.line(end) for t in self.entries[n].block.txs[1:]}\nthere = all_of(new)\nreturn [t for name, t in all_of(old).items() if name not in there]")

a = _for("pool.py", "Pool.rivals", 39)
a("W", "signatures count", ("wanted = {spend[:2] for", "wanted = {spend for") )
a("W", "the same payment twice", "return [n for n, o in self.txs.items() if {s[:2] for s in o.spends} == {s[:2] for s in tx.spends}]")
a("W", "only the transaction, not the index", "wanted = {s.tx for s in tx.spends}\nreturn [n for n, o in self.txs.items() if any(s.tx in wanted for s in o.spends)]")
a("W", "only the first coin of `tx`", ("in tx.spends}", "in tx.spends[:1]}"))
a("W", "only the first coin of the others", ("in other.spends)", "in other.spends[:1])"))
a("W", "all coins must be the same", ("if any(", "if all("))
a("W", "only one", "wanted = {s[:2] for s in tx.spends}\nreturn [n for n, o in self.txs.items() if any(s[:2] in wanted for s in o.spends)][:1]")
a("W", "transactions, not names", ("return [name for", "return [other for"))
a("C", "with sets", "mine = {(s.tx, s.index) for s in tx.spends}\nreturn [n for n, o in self.txs.items() if mine & {(s.tx, s.index) for s in o.spends}]")

a = _for("pool.py", "Pool.add", 40)
a("W", "spends not checked", ("check_spends(tx, coins)\n        ", ""))
a("W", "amounts not checked", ("check_amounts(tx, coins)\n        ", ""))
a("W", "the same fee is enough", ("<= sum", "< sum"))
a("W", "the first one always stays", ("rivals and fee(tx, coins) <= sum(fee(self.txs[name], coins) for name in rivals)", "rivals"))
a("W", "the last one always wins", ("rivals and fee(tx, coins) <= sum(fee(self.txs[name], coins) for name in rivals)", "False"))
a("W", "more than the best, not than all", ("<= sum(fee(self.txs[name], coins) for name in rivals)", "<= max(fee(self.txs[name], coins) for name in rivals)"))
a("W", "rivals stay", ("for name in rivals:\n            del self.txs[name]\n        ", ""))
a("W", "only one rival goes", ("for name in rivals:\n            del", "for name in rivals[:1]:\n            del"))
a("W", "rivals go first", ("rivals = self.rivals(tx)\n        if rivals and fee(tx, coins) <= sum(fee(self.txs[name], coins) for name in rivals):", "rivals = self.rivals(tx)\n        gone = [self.txs.pop(name) for name in rivals]\n        rivals = []\n        if gone and fee(tx, coins) <= sum(fee(t, coins) for t in gone):"))
a("W", "refused in silence", ("raise Invalid(\"another payment already uses this coin\")", "return"))
a("W", "under the coin", ("self.txs[tx_id(tx)] = tx", "self.txs[tx.spends[0][:2]] = tx"))
a("C", "with a new dict", "check_spends(tx, coins)\ncheck_amounts(tx, coins)\nout = set(self.rivals(tx))\nif out and not fee(tx, coins) > sum(fee(self.txs[n], coins) for n in out):\n    raise Invalid('fee')\nself.txs = {n: t for n, t in self.txs.items() if n not in out}\nself.txs[tx_id(tx)] = tx")

a = _for("pool.py", "Pool.pick", 41)
a("W", "the lowest first", ("-fee(tx, coins)", "fee(tx, coins)"))
a("W", "the largest amount", ("-fee(tx, coins)", "-sum(c.amount for c in tx.coins)"))
a("W", "all", ("[:most]", ""))
a("W", "one too many", ("[:most]", "[:most + 1]"))
a("W", "in the order of arrival", "return list(self.txs.values())[:most]")
a("W", "names", "return sorted(self.txs, key=lambda n: -fee(self.txs[n], coins))[:most]")
a("W", "takes them out", "best = sorted(self.txs.values(), key=lambda tx: -fee(tx, coins))[:most]\nself.txs = {n: t for n, t in self.txs.items() if t not in best}\nreturn best")
a("C", "with reverse", "all_txs = list(self.txs.values())\nall_txs.sort(key=lambda t: fee(t, coins), reverse=True)\nreturn all_txs[0:most]")
a("C", "with heapq", "import heapq\nreturn heapq.nlargest(most, self.txs.values(), key=lambda t: fee(t, coins))")

a = _for("pool.py", "Pool.clean", 42)
a("W", "one coin is enough", ("if all(", "if any("))
a("W", "only the first coin", ("in tx.spends)}", "in tx.spends[:1])}"))
a("W", "turned around", ("spend[:2] in coins", "spend[:2] not in coins"))
a("W", "removes only one", "for name, tx in self.txs.items():\n    if any(s[:2] not in coins for s in tx.spends):\n        del self.txs[name]\n        return")
a("W", "returns it and keeps nothing", "return {n: t for n, t in self.txs.items() if all(s[:2] in coins for s in t.spends)}")
a("W", "empty", "self.txs = {}")
a("C", "deletes from a copy", "for name, tx in list(self.txs.items()):\n    if any(s[:2] not in coins for s in tx.spends):\n        del self.txs[name]")

a = _for("node.py", "Node.tell", 43)
a("W", "also to `but`", ("if other != but:\n                ", ""))
a("W", "only to the first", "for other in self.network.neighbours(self.name):\n    if other != but:\n        self.network.send(self.name, other, kind, data)\n        return")
a("W", "the wrong sender", ("send(self.name, other", "send(but, other"))
a("W", "receiver first", ("send(self.name, other", "send(other, self.name"))
a("W", "stops at `but`", "for other in self.network.neighbours(self.name):\n    if other == but:\n        break\n    self.network.send(self.name, other, kind, data)")
a("W", "always a tx", ("other, kind, data", "other, 'tx', data"))
a("C", "with a list", "for n in [n for n in self.network.neighbours(self.name) if n is not None and n != but]:\n    self.network.send(self.name, n, kind, data)")

a = _for("node.py", "Node.on_tx", 44)
a("C", "without the first test: the pool refuses its own payment", ("if tx_id(tx) in self.pool.txs:\n            return\n        ", ""))
a("W", "tells the sender too", (", but=sender", ""))
a("W", "wrong ones stop it", "if tx_id(tx) not in self.pool.txs:\n    self.pool.add(tx, self.coins())\n    self.tell('tx', tx, but=sender)")
a("W", "wrong ones are told", ("except Invalid:\n            return", "except Invalid:\n            pass"))
a("W", "tells nobody", ("self.tell(\"tx\", tx, but=sender)", "pass"))
a("W", "kept without a check", ("self.pool.add(tx, self.coins())", "self.pool.txs[tx_id(tx)] = tx"))
a("W", "tells the name only", ("self.tell(\"tx\", tx,", "self.tell(\"tx\", tx_id(tx),"))
a("W", "kind forgotten", ("self.tell(\"tx\",", "self.tell(\"payment\","))
a("C", "with else", "if tx_id(tx) not in self.pool.txs:\n    try:\n        self.pool.add(tx, self.coins())\n    except Invalid:\n        pass\n    else:\n        self.tell('tx', tx, sender)")

a = _for("node.py", "Node.refresh", 45)
a("W", "not cleaned", ("self.pool.clean(self.coins())\n        ", ""))
a("W", "only cleaned", "self.pool.clean(self.coins())")
a("W", "lost ones are not checked", ("self.pool.add(tx, self.coins())", "self.pool.txs[tx_id(tx)] = tx"))
a("W", "stops at the first wrong one", "self.pool.clean(self.coins())\ntry:\n    for tx in self.chain.dropped(old, self.chain.tip):\n        self.pool.add(tx, self.coins())\nexcept Invalid:\n    pass")
a("W", "wrong ones stop it", "self.pool.clean(self.coins())\nfor tx in self.chain.dropped(old, self.chain.tip):\n    self.pool.add(tx, self.coins())")
a("W", "branches exchanged", ("dropped(old, self.chain.tip)", "dropped(self.chain.tip, old)"))
a("W", "coins of the old tip", ("self.pool.clean(self.coins())\n        for", "self.pool.clean(self.chain.entries[old].coins)\n        for"))
a("C", "coins once", "coins, new = self.coins(), self.chain.tip\nself.pool.clean(coins)\nfor lost in self.chain.dropped(old, new):\n    try:\n        self.pool.add(lost, coins)\n    except Invalid:\n        continue")

a = _for("node.py", "Node.accept", 46)
a("W", "no refresh", ("if self.chain.tip != old:\n            self.refresh(old)\n        ", ""))
a("W", "always refresh", ("if self.chain.tip != old:\n            self.refresh(old)", "self.refresh(old)"))
a("W", "refresh with the new tip", ("self.refresh(old)", "self.refresh(self.chain.tip)"))
a("W", "tells only if the tip changed", ("self.refresh(old)\n        self.tell(", "self.refresh(old)\n            self.tell("))
a("W", "tells before the check", "self.tell('block', block, but=sender)\nold = self.chain.tip\ntry:\n    self.chain.add(block)\nexcept Invalid:\n    return False\nif self.chain.tip != old:\n    self.refresh(old)\nreturn True")
a("W", "tells the sender too", (", but=sender", ""))
a("W", "nothing returned", ("return True", "return None"))
a("W", "true only for a new tip", ("return True", "return self.chain.tip != old"))
a("W", "None for a wrong one", ("return False", "return None"))
a("W", "old tip read too late", "try:\n    self.chain.add(block)\nexcept Invalid:\n    return False\nold = self.chain.tip\nif self.chain.tip != old:\n    self.refresh(old)\nself.tell('block', block, but=sender)\nreturn True")
a("C", "tells first, after the check", "before = self.chain.tip\ntry:\n    self.chain.add(block)\nexcept Invalid:\n    return False\nself.tell('block', block, sender)\nif before != self.chain.tip:\n    self.refresh(before)\nreturn True")

a = _for("node.py", "Node.on_block", 47)
a("W", "known ones again", ("if name in self.chain.entries:\n            return\n        ", ""))
a("W", "a missing parent: thrown away", ("self.waiting.setdefault(parent, []).append(block)\n            ", ""))
a("W", "a missing parent: nobody is asked", ("self.network.send(self.name, sender, \"want\", parent)", "pass"))
a("W", "asks everybody", ("self.network.send(self.name, sender, \"want\", parent)", "self.tell(\"want\", parent)"))
a("W", "asks for the block itself", ("\"want\", parent)", "\"want\", name)"))
a("W", "only the last one waits", ("self.waiting.setdefault(parent, []).append(block)", "self.waiting[parent] = [block]"))
a("W", "waits under its own name", ("setdefault(parent, [])", "setdefault(name, [])"))
a("W", "asks only once for each parent", ("self.network.send(self.name, sender, \"want\", parent)", "len(self.waiting[parent]) == 1 and self.network.send(self.name, sender, \"want\", parent)"))
a("W", "those that wait are forgotten", ("elif self.accept(sender, block):\n            for child in self.waiting.pop(name, []):\n                self.on_block(sender, child)", "else:\n            self.accept(sender, block)"))
a("W", "only the first one that waits", ("self.waiting.pop(name, []):", "self.waiting.pop(name, [])[:1]:"))
a("W", "they stay in the list", ("self.waiting.pop(name, [])", "self.waiting.get(name, [])"))
a("W", "accepts them, but not those behind them", ("self.on_block(sender, child)", "self.accept(sender, child)"))
a("W", "goes on after a wrong block", ("elif self.accept(sender, block):", "elif self.accept(sender, block) or True:"))
a("C", "with a list of things to do", "todo = [block]\nwhile todo:\n    block = todo.pop(0)\n    name, parent = block_id(block.header), block.header.parent\n    if name in self.chain.entries:\n        continue\n    if parent not in self.chain.entries:\n        self.waiting.setdefault(parent, []).append(block)\n        self.network.send(self.name, sender, 'want', parent)\n    elif self.accept(sender, block):\n        todo += self.waiting.pop(name, [])")

a = _for("node.py", "Node.found", 48)
a("W", "the time is not moved", ("time = max(time, tip.block.header.time + 1)\n        ", ""))
a("W", "always one second after the tip", ("max(time, tip.block.header.time + 1)", "tip.block.header.time + 1"))
a("W", "may have the same time", ("tip.block.header.time + 1)", "tip.block.header.time)"))
a("W", "height of the tip", ("tip.height + 1", "tip.height"))
a("W", "an empty block", ("self.pool.pick(coins, MOST)", "[]"))
a("W", "all payments", ("self.pool.pick(coins, MOST)", "list(self.pool.txs.values())"))
a("W", "the same target as the tip", ("self.next_target()", "tip.block.header.target"))
a("W", "pays the name", ("coins, self.owner)", "coins, self.name)"))
a("W", "tells nobody", ("self.on_block(self.name, block)", "self.chain.add(block)"))
a("W", "without a sender", ("self.on_block(self.name, block)", "self.on_block(None, block)"))
a("W", "not checked", ("self.on_block(self.name, block)", "self.tell(\"block\", block)"))
a("C", "step by step", "parent = self.chain.tip\nentry = self.chain.entries[parent]\nif time <= entry.block.header.time:\n    time = entry.block.header.time + 1\ntxs = self.pool.pick(entry.coins, MOST)\nself.on_block(self.name, make_block(parent, 1 + entry.height, time, self.chain.target_after(parent), txs, entry.coins, self.owner))")

a = _for("attack.py", "catch_up", 49)
a("W", "share alone", ("(share / rest) ** behind", "share ** behind"))
a("W", "one step only", ("(share / rest) ** behind", "share / rest"))
a("W", "half is not enough", ("share >= rest", "share > 0.6"))
a("W", "not behind forgotten", (" or behind <= 0", ""))
a("W", "turned around", ("(share / rest) ** behind", "min(1, (rest / share) ** behind) if share else 0"))
a("W", "1 less", ("(share / rest) ** behind", "1 - (share / rest) ** behind"))
a("C", "with min", "if behind <= 0 or share >= 0.5:\n    return 1.0\nreturn min(1.0, share / (1 - share)) ** behind")

a = _for("attack.py", "risk", 50)
a("W", "one block fewer to make up", ("z + 1 - k))", "z - k))"))
a("W", "the safe chance", ("return 1 - safe", "return safe"))
a("W", "k = 0 forgotten", ("range(z + 1)", "range(1, z + 1)"))
a("W", "k up to z - 1", ("range(z + 1)", "range(z)"))
a("W", "the thief waits first", "return catch_up(share, confirmations + 1)")
a("W", "chance not carried on", ("chance *= share", "chance = rest ** z * share"))
a("W", "k already one more", ("(z + k) / (k + 1)", "(z + k + 1) / (k + 1)"))
a("W", "Poisson, as in the paper", "from math import exp, factorial\nz, rest = confirmations, 1 - share\nif share >= rest:\n    return 1.0\nl = z * share / rest\nreturn 1 - sum(exp(-l) * l ** k / factorial(k) * (1 - catch_up(share, z - k)) for k in range(min(z, 100) + 1))")
a("W", "large factorials", "from math import factorial\nz, rest = confirmations, 1 - share\nreturn 1 - sum(factorial(z + k - 1) / factorial(k) / factorial(z - 1) * rest ** z * share ** k * (1 - catch_up(share, z + 1 - k)) for k in range(z + 1))")
a("C", "adds up the danger", "z, q = confirmations, share\np = 1 - q\nchance, bad, left = p ** z, 0.0, 1.0\nfor k in range(z + 1):\n    bad += chance * catch_up(q, z + 1 - k)\n    left -= chance\n    chance = chance * q * (z + k) / (k + 1)\nreturn bad + left")

a = _for("attack.py", "wait_for", 51)
a("W", "from 0", ("z = 1", "z = 0"))
a("W", "one too few", ("return z", "return max(1, z - 1)"))
a("W", "one too many", ("return z", "return z + 1"))
a("W", "above the limit", (">= limit", "<= limit"))
a("W", "0 for half", ("return None", "return 0"))
a("W", "in steps of 2", ("z += 1", "z += 2"))
a("W", "always 6", ("z = 1\n    while risk(share, z) >= limit:\n        z += 1\n    return z", "return 6"))
a("W", "from 2", ("z = 1", "z = 2"))
a("C", "with count", "from itertools import count\nif not share < 0.5:\n    return None\nreturn next(z for z in count(1) if risk(share, z) < limit)")

a = _for("attack.py", "race", 52)
a("W", "wins when he has as many", "honest = his = 0\nwhile honest < confirmations or honest - 50 < his < honest:\n    if random.random() < share:\n        his += 1\n    else:\n        honest += 1\nreturn his >= honest")
a("W", "does not wait for the confirmations", ("honest < confirmations or honest - 50 < his <= honest", "honest - 50 < his <= honest"))
a("W", "stops at the confirmations", ("honest < confirmations or honest - 50 < his <= honest", "honest < confirmations"))
a("W", "chances exchanged", ("random.random() < share", "random.random() >= share"))
a("W", "gives up at 5", ("honest - 50", "honest - 5"))
a("W", "gives up too late", ("honest - 50", "honest - 60"))
a("W", "gives up at 49", ("honest - 50", "honest - 49"))
a("W", "own dice", ("random.random()", "__import__('random').random()"))
a("W", "always half", ("< share", "< 0.5"))
a("C", "with the lead", "lead, others = 0, 0\nwhile True:\n    if others >= confirmations and lead > 0:\n        return True\n    if others >= confirmations and lead <= -50:\n        return False\n    if random.random() < share:\n        lead += 1\n    else:\n        lead -= 1\n        others += 1")

# From a reviewer who got these past the checks. They are caught now.
V += [('W',
  "type() in place of isinstance: a Coin is no tuple. Differs: encode(Coin(5, 'ann'))",
  'hashes.py',
  'encode',
  1,
  ('isinstance(value, (list, tuple))', 'type(value) in (list, tuple)')),
 ('W', "spaces at the ends are cut. Differs: encode('pay ')", 'hashes.py', 'encode', 1, ('str(value).encode()', 'str(value).strip().encode()')),
 ('W',
  "length in 2 bytes, two zeros before. Differs: encode('a' * 70000)",
  'hashes.py',
  'encode',
  1,
  ('len(body).to_bytes(4, "big")', 'bytes([0, 0, len(body) // 256 % 256, len(body) % 256])')),
 ('W',
  'as a number: zeros in front are lost. Differs: a value whose digest begins with 0 (1 of 16)',
  'hashes.py',
  'digest',
  2,
  ('sha256(encode(value)).hexdigest()', 'f\'{int.from_bytes(sha256(encode(value)).digest(), "big"):x}\'')),
 ('W',
  "finds the partner with index(). Differs: level_up(['a','b','a'])",
  'hashes.py',
  'level_up',
  3,
  'row = []\n'
  'for x in ids:\n'
  '    i = ids.index(x)\n'
  '    if i % 2 == 0:\n'
  '        row.append(digest(ids[i:i + 2]) if i + 1 < len(ids) else x)\n'
  'return row'),
 ('W',
  "dict of pairs. Differs: level_up(['a','b','a','c'])",
  'hashes.py',
  'level_up',
  3,
  ('zip(ids[::2], ids[1::2])]', 'dict(zip(ids[::2], ids[1::2])).items()]')),
 ('W', '4 rows at most. Differs: 17 or more ids', 'hashes.py', 'merkle_root', 4, ('while len(ids) > 1:', 'for _ in range(4):')),
 ('W', '4 rows at most. Differs: 17 or more ids', 'hashes.py', 'proof', 5, ('while len(ids) > 1:', 'for _ in range(4):')),
 ('W',
  "partner compared by name. Differs: proof(['a','a','b'], 0)",
  'hashes.py',
  'proof',
  5,
  ('partner < len(ids)', 'partner < len(ids) and ids[partner] != ids[index]')),
 ('W',
  "stops as soon as it is at the root. Differs: check_proof('r', [('left','x')], 'r')",
  'hashes.py',
  'check_proof',
  6,
  ('for side, partner in partners:\n', 'for side, partner in partners:\n        if id == root:\n            return True\n')),
 ('W', '4 partners at most. Differs: a correct proof with 5 partners', 'hashes.py', 'check_proof', 6, ('in partners:', 'in partners[:4]:')),
 ('W', 'limits with N. Differs: a point with N <= x < P', 'keys.py', 'on_curve', 7, ('0 <= x < P and 0 <= y < P', '0 <= x < N and 0 <= y < N')),
 ('W', 'is in place of ==. Differs: slope((5,2), tuple([5,2])): equal, not the same object', 'keys.py', 'slope', 8, ('a == b', 'a is b')),
 ('W', 'is in place of ==. Differs: add(G, tuple(list(G)))', 'keys.py', 'add', 9, ('a[1] != b[1]', 'a is not b')),
 ('W',
  'mirrored y is enough. Differs: add(G, (b*x, P-y)) with b*b*b = 1 mod P: another x',
  'keys.py',
  'add',
  9,
  ('a[0] == b[0] and a[1] != b[1]', '(a[1] + b[1]) % P == 0')),
 ('W', '256 rounds. Differs: times(2**256 + 3, G)', 'keys.py', 'times', 10, ('while number:', 'for _ in range(256):')),
 ('W',
  'keeps results by the number alone. Differs: times(7, G), then times(7, 2*G)',
  'keys.py',
  'times',
  10,
  "known = times.__dict__.setdefault('known', {})\n"
  'if number not in known:\n'
  '    total, n, p = None, number, point\n'
  '    while n:\n'
  '        if n % 2:\n'
  '            total = add(total, p)\n'
  '        p, n = add(p, p), n // 2\n'
  '    known[number] = total\n'
  'return known[number]'),
 ('W',
  'only x is compared. Differs: signature (point, N - s)',
  'keys.py',
  'verify',
  13,
  'point, s = signature\n'
  'if not on_curve(point):\n'
  '    return False\n'
  'left, right = times(s, G), add(point, times(challenge(point, owner, message), owner))\n'
  'return left is not None and right is not None and left[0] == right[0]'),
 ('W',
  'None in place of False. Differs: point (1, 1)',
  'keys.py',
  'verify',
  13,
  'point, s = signature\nif on_curve(point):\n    return times(s, G) == add(point, times(challenge(point, owner, message), owner))'),
 ('W',
  "sorted spends. Differs: spends in the order ('u',3), ('t',0)",
  'money.py',
  'tx_id',
  15,
  ('for spend in tx.spends]', 'for spend in sorted(tx.spends, key=lambda s: s[:2])]')),
 ('W',
  'always one coin. Differs: amount 0',
  'money.py',
  'choose',
  16,
  'mine = sorted((p for p in coins if coins[p].owner == owner), key=lambda p: -coins[p].amount)\n'
  'if not mine:\n'
  '    raise Invalid("")\n'
  'chosen = [mine.pop(0)]\n'
  'while sum(coins[p].amount for p in chosen) < amount:\n'
  '    if not mine:\n'
  '        raise Invalid("")\n'
  '    chosen.append(mine.pop(0))\n'
  'return chosen'),
 ('W',
  'owner compared with is. Differs: an equal owner that is another object, as public() gives',
  'money.py',
  'choose',
  16,
  ('coins[place].owner == owner', 'coins[place].owner is owner')),
 ('W',
  'old signatures stay. Differs: a transaction that has an old signature',
  'money.py',
  'sign_tx',
  17,
  ('spend._replace(signature=signature) for', 'spend if spend.signature else spend._replace(signature=signature) for')),
 ('W', 'change of 1 is lost. Differs: coin 80, amount 78, fee 1', 'money.py', 'pay', 18, ('if change:', 'if change > 1:')),
 ('W', 'change up to the fee is lost. Differs: coin 80, amount 70, fee 6', 'money.py', 'pay', 18, ('if change:', 'if change > fee:')),
 ('W',
  'amounts and change in one coin if I pay myself. Differs: to = my own key',
  'money.py',
  'pay',
  18,
  ('if change:', 'if to == me:\n        made = [Coin(amount + change, me)]\n    elif change:')),
 ('W',
  'set of amounts of old coins. Differs: two spent coins of 5',
  'money.py',
  'fee',
  19,
  ('sum(coins[spend[:2]].amount for spend in tx.spends)', 'sum({coins[spend[:2]].amount for spend in tx.spends})')),
 ('W',
  'set of amounts of new coins. Differs: two new coins of 4',
  'money.py',
  'fee',
  19,
  ('sum(coin.amount for coin in tx.coins)', 'sum({coin.amount for coin in tx.coins})')),
 ('W',
  'index is the place in the list. Differs: coins of two transactions',
  'money.py',
  'fee',
  19,
  ('coins[spend[:2]]', 'list(coins.values())[spend.index]')),
 ('W',
  'twice only if the signature is the same too. Differs: one coin twice, second signature (point, s + N): both verify, money from nothing',
  'money.py',
  'check_spends',
  20,
  ('len(set(places)) < len(places)', 'len(set(tx.spends)) < len(tx.spends)')),
 ('W',
  'one signature for each owner. Differs: second coin of the same owner with signature (G, 5)',
  'money.py',
  'check_spends',
  20,
  ('    for spend in tx.spends:\n        if spend[:2] not in coins:',
   '    done = set()\n'
   '    for spend in tx.spends:\n'
   '        if spend.signature is not None and spend[:2] in coins and coins[spend[:2]].owner in done:\n'
   '            continue\n'
   '        done.add(coins[spend[:2]].owner if spend[:2] in coins else None)\n'
   '        if spend[:2] not in coins:')),
 ('W',
  'only neighbours are compared. Differs: coins t0, t1, t0',
  'money.py',
  'check_spends',
  20,
  ('len(set(places)) < len(places)', 'any(a == b for a, b in zip(places, places[1:]))')),
 ('W',
  'only the first place twice. Differs: coins t0, t1, t1',
  'money.py',
  'check_spends',
  20,
  ('len(set(places)) < len(places)', 'places.count(places[0]) > 1')),
 ('W', 'only the last coin. Differs: new coins [-930, 1000]', 'money.py', 'check_amounts', 21, ('in tx.coins)', 'in tx.coins[-1:])')),
 ('W',
  'removes equal coins. Differs: two equal coins, one spent',
  'money.py',
  'apply_tx',
  22,
  ('    after = dict(coins)\n    for spend in tx.spends:\n        del after[spend[:2]]\n',
   '    gone = [coins[s[:2]] for s in tx.spends]\n    after = {p: c for p, c in coins.items() if c not in gone}\n')),
 ('W',
  "only the index is compared. Differs: coins ('t',0) and ('u',0)",
  'money.py',
  'apply_tx',
  22,
  ('    after = dict(coins)\n    for spend in tx.spends:\n        del after[spend[:2]]\n',
   '    gone = [s.index for s in tx.spends]\n    after = {p: c for p, c in coins.items() if p[1] not in gone}\n')),
 ('W',
  '1000 tries. Differs: target 2**243',
  'blocks.py',
  'mine',
  24,
  ('while not enough_work(header):\n        header = header._replace(nonce=header.nonce + 1)',
   'for _ in range(1000):\n        if enough_work(header):\n            break\n        header = header._replace(nonce=header.nonce + 1)')),
 ('W', 'round. Differs: target 3 * 2**253', 'blocks.py', 'work', 25, ('2 ** 256 // target', 'round(2 ** 256 / target)')),
 ('W', 'int of a decimal. Differs: target 2**80 + 1', 'blocks.py', 'work', 25, ('2 ** 256 // target', 'int(2 ** 256 / target)')),
 ('W',
  '0 seconds: no change. Differs: seconds 0',
  'blocks.py',
  'next_target',
  26,
  ('planned = WINDOW * SPACING', 'planned = WINDOW * SPACING\n    if not seconds:\n        return target')),
 ('W',
  'rounded. Differs: next_target(1001, 601)',
  'blocks.py',
  'next_target',
  26,
  ('target * seconds // planned', '(target * seconds + planned // 2) // planned')),
 ('W',
  'EASIEST only when easier than planned. Differs: next_target(EASIEST, 2400)',
  'blocks.py',
  'next_target',
  26,
  ('min(EASIEST, target * seconds // planned)', 'min(EASIEST, target * seconds // planned) if seconds != planned * 4 else target * 4')),
 ('W',
  'no coin if there is nothing to pay. Differs: amount 0',
  'blocks.py',
  'first_tx',
  28,
  ('(Coin(amount, owner),)', '(Coin(amount, owner),) if amount else ()')),
 ('W',
  'a fee of 0 stops it. Differs: a payment with fee 0 before another',
  'blocks.py',
  'run_txs',
  30,
  ('fees += fee(tx, coins)', 'if not fee(tx, coins):\n            break\n        fees += fee(tx, coins)')),
 ('W', 'the same payment twice is skipped. Differs: [tx, tx]', 'blocks.py', 'run_txs', 30, ('for tx in txs:', 'for tx in dict.fromkeys(txs):')),
 ('W',
  'sorted by fee. Differs: sorted by number of spends: a payment with 2 coins, then one that uses its new coin',
  'blocks.py',
  'run_txs',
  30,
  ('for tx in txs:', 'for tx in sorted(txs, key=lambda t: len(t.spends)):')),
 ('W',
  'fees with the coins of the beginning. Differs: the second payment uses a coin of the first',
  'blocks.py',
  'make_block',
  31,
  ('_, fees = run_txs(txs, coins)', 'fees = sum(fee(tx, coins) for tx in txs)')),
 ('W', 'sorted by name. Differs: payments for t1, then t0', 'blocks.py', 'make_block', 31, ('*txs)\n', '*sorted(txs))\n')),
 ('W',
  'two of one kind only once. Differs: three payments: the third is lost',
  'blocks.py',
  'make_block',
  31,
  ('*txs)\n', '*dict.fromkeys(txs[:2]))\n')),
 ('W',
  "number somewhere in the note. Differs: note 'block 13' at height 3",
  'blocks.py',
  'check_first',
  29,
  ('first.note != f"block {height}"', 'str(height) not in first.note')),
 ('W',
  "note begins like it. Differs: note 'block 31' at height 3",
  'blocks.py',
  'check_first',
  29,
  ('first.note != f"block {height}"', "not first.note.startswith(f'block {height}')")),
 ('W',
  '5 blocks at most. Differs: a line of 8 blocks',
  'chain.py',
  'Chain.line',
  33,
  ('while self.entries[name].height > 0:', 'while self.entries[name].height > 0 and len(names) < 5:')),
 ('W',
  'parent height by one search. Differs: sorted(names): names that are not in alphabetical order',
  'chain.py',
  'Chain.line',
  33,
  ('return names[::-1]', 'return sorted(names)')),
 ('W',
  'any block with that height. Differs: a fork before height 10, parent at 20 on the second branch',
  'chain.py',
  'Chain.target_after',
  34,
  ('start = self.entries[self.line(parent)[-1 - WINDOW]].block.header.time',
   'start = next(e for e in self.entries.values() if e.height == entry.height - WINDOW).block.header.time')),
 ('W',
  'place in entries. Differs: a fork before height 10, parent at 20 on the second branch',
  'chain.py',
  'Chain.target_after',
  34,
  ('self.line(parent)[-1 - WINDOW]', 'list(self.entries)[entry.height - WINDOW]')),
 ('W',
  'multiple of 10 at 20 only. Differs: parent at height 30',
  'chain.py',
  'Chain.target_after',
  34,
  ('entry.height % WINDOW:', 'entry.height % WINDOW or entry.height > 2 * WINDOW:')),
 ('W',
  'compares the work, not the target. Differs: a target of EASIEST - 1',
  'chain.py',
  'Chain.check_header',
  35,
  ('header.target != self.target_after(header.parent)', 'work(header.target) != work(self.target_after(header.parent))')),
 ('W',
  'at most a day later. Differs: 90000 seconds after the parent',
  'chain.py',
  'Chain.check_header',
  35,
  ('header.time <= self', 'header.time > self.entries[header.parent].block.header.time + 86400 or header.time <= self')),
 ('W',
  'the losing branch is thrown away. Differs: after a change of branch the old block is gone',
  'chain.py',
  'Chain.add',
  36,
  ('            self.tip = name',
   '            self.tip = name\n'
   '            keep = set(self.line(name))\n'
   '            self.entries = {n: e for n, e in self.entries.items() if n in keep}')),
 ('W',
  'only one more level of branches. Differs: tip with work 20, new block with work 32',
  'chain.py',
  'Chain.add',
  36,
  ('if self.entries[name].work > self.entries[self.tip].work:',
   'if self.entries[name].work - self.entries[self.tip].work == work(block.header.target):')),
 ('W', '6 are enough. Differs: a payment 8 deep', 'chain.py', 'Chain.confirmations', 37, ('return depth', 'return min(depth, 6)')),
 ('W',
  'looks only 6 deep. Differs: a payment 8 deep',
  'chain.py',
  'Chain.confirmations',
  37,
  ('reversed(self.line(self.tip)), 1)', 'reversed(self.line(self.tip)[-6:]), 1)')),
 ('W',
  'compares with signatures. Differs: the same payment with signature s + N on the other branch',
  'chain.py',
  'Chain.dropped',
  38,
  ('again = {tx_id(tx) for name in stay for tx in self.entries[name].block.txs}\n'
   '        return [tx for block in gone for tx in block.txs[1:] if tx_id(tx) not in again]',
   'again = {tx for name in stay for tx in self.entries[name].block.txs}\n'
   '        return [tx for block in gone for tx in block.txs[1:] if tx not in again]')),
 ('W',
  'compares the notes. Differs: two payments with an empty note',
  'chain.py',
  'Chain.dropped',
  38,
  ('again = {tx_id(tx) for name in stay for tx in self.entries[name].block.txs}\n'
   '        return [tx for block in gone for tx in block.txs[1:] if tx_id(tx) not in again]',
   'again = {tx.note for name in stay for tx in self.entries[name].block.txs}\n'
   '        return [tx for block in gone for tx in block.txs[1:] if tx.note not in again]')),
 ('W',
  "text joined. Differs: ('t1', 1) and ('t', 11)",
  'pool.py',
  'Pool.rivals',
  39,
  ('{spend[:2] for spend in tx.spends}\n        return [name for name, other in self.txs.items()\n                if any(spend[:2] in wanted',
   "{f'{spend.tx}{spend.index}' for spend in tx.spends}\n"
   '        return [name for name, other in self.txs.items()\n'
   "                if any(f'{spend.tx}{spend.index}' in wanted")),
 ('W', 'at most two coins. Differs: a waiting payment with 3 coins', 'pool.py', 'Pool.rivals', 39, ('in other.spends)', 'in other.spends[:2])')),
 ('W',
  'coins of waiting payments count too. Differs: a payment with a coin of a waiting one',
  'pool.py',
  'Pool.add',
  40,
  ('check_spends(tx, coins)\n        check_amounts(tx, coins)',
   'coins = {**coins, **{(n, i): c for n, t in self.txs.items() for i, c in enumerate(t.coins)}}\n'
   '        check_spends(tx, coins)\n'
   '        check_amounts(tx, coins)')),
 ('W',
  'more than each rival and one more. Differs: rivals with fees 5 and 5, new fee 7',
  'pool.py',
  'Pool.add',
  40,
  ('fee(tx, coins) <= sum(fee(self.txs[name], coins) for name in rivals)',
   'fee(tx, coins) <= max(fee(self.txs[name], coins) for name in rivals) + len(rivals) - 1')),
 ('W',
  'a fee of 0 is refused. Differs: a payment without a fee',
  'pool.py',
  'Pool.add',
  40,
  ('rivals = self.rivals(tx)\n', "rivals = self.rivals(tx)\n        if not fee(tx, coins):\n            raise Invalid('no fee')\n")),
 ('W',
  'a rival with fee 0 must stay. Differs: a rival with fee 0, new fee 10',
  'pool.py',
  'Pool.add',
  40,
  ('if rivals and fee(tx, coins) <= sum(fee(self.txs[name], coins) for name in rivals):',
   'if rivals and not 0 < sum(fee(self.txs[name], coins) for name in rivals) < fee(tx, coins):')),
 ('W',
  'equal fees: only one. Differs: two payments with fee 10',
  'pool.py',
  'Pool.pick',
  41,
  'best = {fee(tx, coins): tx for tx in self.txs.values()}\nreturn [best[f] for f in sorted(best, reverse=True)][:most]'),
 ('W',
  'only the first coins. Differs: fee 1 with change, and fee 10',
  'pool.py',
  'Pool.pick',
  41,
  ('-fee(tx, coins)', 'tx.coins[0].amount - coins[tx.spends[0][:2]].amount')),
 ('W',
  'without a fee it never goes. Differs: a fee of 0',
  'pool.py',
  'Pool.pick',
  41,
  ('sorted(self.txs.values()', 'sorted((t for t in self.txs.values() if fee(t, coins))')),
 ('W',
  'fee for each coin. Differs: fee 12 with 2 coins, fee 7 with 1',
  'pool.py',
  'Pool.pick',
  41,
  ('-fee(tx, coins)', '-fee(tx, coins) / len(tx.spends)')),
 ('W',
  "only the index. Differs: uses ('t',0), only ('u',0) exists",
  'pool.py',
  'Pool.clean',
  42,
  ('spend[:2] in coins', 'spend.index in [i for _, i in coins]')),
 ('W', 'at most two coins. Differs: three coins, the third is gone', 'pool.py', 'Pool.clean', 42, ('in tx.spends)}', 'in tx.spends[:2])}')),
 ('W', 'is not. Differs: but is an equal text, not the same object', 'node.py', 'Node.tell', 43, ('other != but', 'other is not but')),
 ('W', 'part of the name. Differs: neighbours ann and anna, but=anna', 'node.py', 'Node.tell', 43, ('other != but', "other not in (but or '')")),
 ('W', '3 neighbours at most. Differs: 5 neighbours', 'node.py', 'Node.tell', 43, ('neighbours(self.name):', 'neighbours(self.name)[:3]:')),
 ('W',
  'any rival is refused. Differs: a rival arrives that pays more',
  'node.py',
  'Node.on_tx',
  44,
  ('return\n        try', 'return\n        if self.pool.rivals(tx):\n            return\n        try')),
 ('W',
  'told only if the pool grows. Differs: a rival arrives that pays more',
  'node.py',
  'Node.on_tx',
  44,
  ('try:\n            self.pool.add(tx, self.coins())\n        except Invalid:\n            return\n        self',
   'size = len(self.pool.txs)\n'
   '        try:\n'
   '            self.pool.add(tx, self.coins())\n'
   '        except Invalid:\n'
   '            return\n'
   '        if len(self.pool.txs) > size:\n'
   '            self')),
 ('W',
  'the pool begins empty. Differs: a payment waits, and an empty block arrives',
  'node.py',
  'Node.refresh',
  45,
  ('self.pool.clean(self.coins())', 'self.pool.txs = {}')),
 ('W',
  'cleaned at the end. Differs: a waiting payment with one coin that is there and one of the old branch',
  'node.py',
  'Node.refresh',
  45,
  'for tx in self.chain.dropped(old, self.chain.tip):\n'
  '    try:\n'
  '        self.pool.add(tx, self.coins())\n'
  '    except Invalid:\n'
  '        pass\n'
  'self.pool.clean(self.coins())'),
 ('W',
  'cleaned only if nothing was lost. Differs: other branch: one payment is lost, and a waiting one used a coin of the old branch',
  'node.py',
  'Node.refresh',
  45,
  ('self.pool.clean(self.coins())\n        for tx in self.chain.dropped(old, self.chain.tip):',
   'lost = self.chain.dropped(old, self.chain.tip)\n        if not lost:\n            self.pool.clean(self.coins())\n        for tx in lost:')),
 ('W',
  'refresh with the parent. Differs: the tip goes to another branch: the lost payment should wait again',
  'node.py',
  'Node.accept',
  46,
  ('self.refresh(old)', 'self.refresh(block.header.parent)')),
 ('W',
  'refresh only for one block more. Differs: the tip goes to another branch: the lost payment should wait again',
  'node.py',
  'Node.accept',
  46,
  ('if self.chain.tip != old:', 'if self.chain.tip != old and block.header.parent == old:')),
 ('W',
  'waiting forgotten after a wrong block. Differs: child; its parent with a payment taken out (same name); then the right parent',
  'node.py',
  'Node.on_block',
  47,
  ('elif self.accept(sender, block):\n            for child in self.waiting.pop(name, []):\n                self.on_block(sender, child)',
   'else:\n'
   '            good = self.accept(sender, block)\n'
   '            for child in self.waiting.pop(name, []):\n'
   '                if good:\n'
   '                    self.on_block(sender, child)')),
 ('W',
  'height from the number of known blocks. Differs: a second branch exists',
  'node.py',
  'Node.found',
  48,
  ('tip.height + 1', 'len(self.chain.entries)')),
 ('W',
  'payments taken before the check. Differs: more than MOST payments wait: the others are lost',
  'node.py',
  'Node.found',
  48,
  ('self.on_block(self.name, block)', 'self.pool.txs = {}\n        self.on_block(self.name, block)')),
 ('W',
  'time is counted from the tip. Differs: time is before the tip',
  'node.py',
  'Node.found',
  48,
  ('max(time, tip.block.header.time + 1)', 'time if time != tip.block.header.time else time + 1')),
 ('W',
  'at least a little. Differs: catch_up(0.45, 40)',
  'attack.py',
  'catch_up',
  49,
  ('(share / rest) ** behind', '(share / rest) ** min(behind, 20)')),
 ('W',
  '100 at most. Differs: wait_for(0.45, 0.001) = 530',
  'attack.py',
  'wait_for',
  51,
  ('z = 1\n    while risk(share, z) >= limit:\n        z += 1\n    return z',
   'for z in range(1, 101):\n        if risk(share, z) < limit:\n            return z')),
 ('W',
  'not more than 50. Differs: wait_for(0.45, 0.001) = 530',
  'attack.py',
  'wait_for',
  51,
  ('while risk(share, z) >= limit:', 'while risk(share, z) >= limit and z < 50:')),
 ('W',
  '1000 blocks at most. Differs: a race of more than 1000 blocks',
  'attack.py',
  'race',
  52,
  'honest = his = 0\n'
  'for _ in range(1000):\n'
  '    if honest >= confirmations and not honest - 50 < his <= honest:\n'
  '        break\n'
  '    if random.random() < share:\n'
  '        his += 1\n'
  '    else:\n'
  '        honest += 1\n'
  'return his > honest'),
 ('C', 'by name', 'node.py', 'Node.refresh', 45, ('self.chain.dropped(old, self.chain.tip)', 'self.chain.dropped(old=old, new=self.chain.tip)')),
 ('W', 'any s', 'keys.py', 'verify', 13, ('0 <= s < N and ', '')),
 ('W', 'only s below N', 'keys.py', 'verify', 13, ('0 <= s < N', 's < N'))]
