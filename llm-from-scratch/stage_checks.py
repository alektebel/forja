"""One acceptance check per stage.

A check may use what earlier stages built, but it only judges the behaviour its own
stage names. Expected values are written out or computed here, never by your code.
"""

import math


def _close(got, want, tol=1e-9):
    return len(got) == len(want) and all(abs(a - b) <= tol for a, b in zip(got, want))


def _short(values):
    return [round(float(x), 4) for x in values]


# --- tokenizer.py ---------------------------------------------------------------

def s01():
    from tokenizer import text_to_ids
    got = text_to_ids("hi")
    assert got == [104, 105], f"'hi' is the bytes 104 and 105; got {got!r}"
    got = text_to_ids("é")
    assert got == [195, 169], (
        f"'é' takes two bytes in UTF-8, 195 and 169; got {got!r}. "
        "One number per character is a different vocabulary, with no upper limit.")
    assert text_to_ids("") == [], "Empty text has no ids."


def s02():
    from tokenizer import count_pairs
    got = count_pairs([1, 2, 1, 2, 3])
    assert got == {(1, 2): 2, (2, 1): 1, (2, 3): 1}, f"Count every neighbour pair; got {got!r}"
    got = count_pairs([5, 5, 5])
    assert got == {(5, 5): 2}, (
        f"[5, 5, 5] has two neighbour pairs, positions 0-1 and 1-2; got {got!r}")
    assert count_pairs([7]) == {}, "A single id has no neighbour."


def s03():
    from tokenizer import best_pair
    assert best_pair({(9, 9): 5, (1, 1): 2}) == (9, 9), "The highest count wins."
    for counts in ({(4, 1): 3, (2, 8): 3}, {(2, 8): 3, (4, 1): 3}):
        got = best_pair(counts)
        assert got == (2, 8), (
            f"(4, 1) and (2, 8) tie at 3, so the smaller pair (2, 8) wins, "
            f"whatever the dict order; got {got!r}")
    got = best_pair({(2, 8): 3, (2, 3): 3})
    assert got == (2, 3), f"(2, 8) and (2, 3) tie: compare the second id too; got {got!r}"
    assert best_pair({}) is None, "With no pairs, return None."


def s04():
    from tokenizer import merge
    got = merge([1, 2, 3, 1, 2], (1, 2), 256)
    assert got == [256, 3, 256], f"Replace every (1, 2) and skip BOTH of its ids; got {got!r}"
    got = merge([1, 3, 1, 2], (1, 2), 256)
    assert got == [1, 3, 256], f"(1, 3) is not the pair (1, 2): both ids must match; got {got!r}"
    got = merge([5, 5, 5], (5, 5), 256)
    assert got == [256, 5], (
        f"Once two ids are merged they are used up: [5, 5, 5] -> [256, 5]; got {got!r}")
    ids = [1, 2]
    merge(ids, (1, 2), 256)
    assert ids == [1, 2], "Return a new list; the one you were given must not change."


def s05():
    from tokenizer import train_bpe
    got = train_bpe("ababab", 1)
    assert got == {(97, 98): 256}, f"'ab' is the most common pair and gets id 256; got {got!r}"
    got = train_bpe("ababab", 2)
    assert got == {(97, 98): 256, (256, 256): 257}, (
        f"The second merge must look at the text AFTER the first one, "
        f"[256, 256, 256], so it joins 256 with 256; got {got!r}")
    got = train_bpe("cdab", 1)
    assert got == {(97, 98): 256}, (
        f"All pairs of 'cdab' appear once, and best_pair breaks that tie: 'ab'; got {got!r}")
    got = train_bpe("ab", 50)
    assert got == {(97, 98): 256}, f"After 'ab' becomes one token no pairs are left: stop; got {got!r}"


def s06():
    from tokenizer import encode
    got = encode("aba", {(98, 97): 256, (97, 98): 257})
    assert got == [97, 256], (
        f"'aba' holds both known pairs. (98, 97) has the lower id, so it goes first even "
        f"though it is further right: [97, 256]; got {got!r}")
    got = encode("aba", {(97, 98): 257, (98, 97): 256})
    assert got == [97, 256], f"The lowest id goes first, whatever the dict order; got {got!r}"
    got = encode("abab", {(97, 98): 256, (256, 256): 257})
    assert got == [257], f"A merge can create a new known pair: keep going to [257]; got {got!r}"
    assert encode("xyz", {(97, 98): 256}) == [120, 121, 122], "Unknown pairs stay as bytes."


def s07():
    from tokenizer import expand
    merges = {(97, 98): 256, (256, 99): 257}
    assert expand(97, merges) == b"a", "Ids below 256 are a single byte."
    assert expand(256, merges) == b"ab", "256 stands for its two halves, in order."
    got = expand(257, merges)
    assert expand(258, {**merges, (256, 257): 258}) == b"ababc", (
        "Either half can be a merge: open the right one as well as the left.")
    assert got == b"abc", f"Half of 257 is itself a merge and must be opened too; got {got!r}"


def s08():
    from tokenizer import decode
    merges = {(97, 98): 256}
    assert decode([256, 99], merges) == "abc", "Join the bytes of every id."
    got = decode([195, 169], merges)
    assert got == "é", (
        f"'é' is split over two ids here. Join ALL the bytes first, then decode once; got {got!r}")
    got = decode([97, 195], merges)
    assert got == "a\ufffd", (
        f"A model can emit half a character. Show U+FFFD instead of crashing; got {got!r}")


# --- sampling.py ----------------------------------------------------------------

def s09():
    from sampling import softmax
    got = softmax([0.0, math.log(3.0)])
    assert _close(got, [0.25, 0.75]), f"softmax([0, ln 3]) is [0.25, 0.75]; got {got!r}"
    try:
        got = softmax([1000.0, 1000.0 + math.log(3.0)])
    except OverflowError:
        raise AssertionError(
            "exp(1000) does not fit in a float. Only differences between scores matter, "
            "so shift them all before exp.") from None
    assert _close(got, [0.25, 0.75]), f"Adding 1000 to every score must change nothing; got {got!r}"
    try:
        got = softmax([0.0, 1000.0])
    except OverflowError:
        raise AssertionError("[0, 1000] still overflows: shift by the LARGEST score.") from None
    assert _close(got, [0.0, 1.0]), f"[0, 1000] is all but certain; got {got!r}"
    try:
        got = softmax([-1000.0, -1000.0 + math.log(3.0)])
    except ZeroDivisionError:
        raise AssertionError("Two scores near -1000 give 0 / 0: subtract the largest score, "
                             "even when it is negative.") from None
    assert _close(got, [0.25, 0.75]), f"Only differences between scores matter; got {got!r}"
    assert softmax([0.0, float("-inf")]) == [1.0, 0.0], "A score of -inf gets probability 0."


def s10():
    from sampling import greedy
    assert greedy([-5.0, -1.0, -3.0]) == 1, "Return the index of the largest score."
    got = greedy([1.0, 7.0, 7.0])
    assert got == 1, f"On a tie, take the first; got {got!r}"


def s11():
    from sampling import apply_temperature
    got = apply_temperature([2.0, 1.0, -1.0], 0.5)
    assert got == [4.0, 2.0, -2.0], f"Divide by 0.5, so the gaps double; got {got!r}"
    for bad in (0, -1.0):
        try:
            apply_temperature([1.0], bad)
        except ValueError:
            continue
        except ZeroDivisionError:
            pass
        raise AssertionError(f"temperature {bad} has no meaning here: raise ValueError")


def s12():
    from sampling import top_k
    no = float("-inf")
    logits = [1.0, 4.0, 3.0, 2.0]
    got = top_k(logits, 2)
    assert got == [no, 4.0, 3.0, no], f"Keep the two best where they are, drop the rest; got {got!r}"
    assert logits == [1.0, 4.0, 3.0, 2.0], "Return a new list; leave the one you were given."
    got = top_k([5.0, 5.0, 5.0], 2)
    assert got == [5.0, 5.0, no], (
        f"Three tie for two places: exactly two stay, the first two; got {got!r}")
    assert top_k([1.0, 2.0], 9) == [1.0, 2.0], "With k above the length, nothing is dropped."


def s13():
    from sampling import top_p
    no = float("-inf")
    logits = [math.log(x) for x in (0.05, 0.5, 0.15, 0.3)]
    before = list(logits)
    got = top_p(logits, 0.9)
    assert logits == before, "Return a new list; leave the one you were given."
    assert not any(_close([x], [math.exp(y)]) for x, y in zip(got, logits)), (
        f"Return the scores you were given, not their probabilities; got {got!r}")
    assert got == [no] + logits[1:], (
        f"Largest first: 0.5, 0.8, 0.95. The token that crosses 0.9 is part of the set, and "
        f"0.05 is not; got {got!r}")
    got = top_p([0.0, 0.0], 0.5)
    assert not any(0 < x < 1 for x in got), (
        f"Return the scores you were given, not the probabilities; got {got!r}")
    assert got == [0.0, no], (
        f"Two equal tokens: the smaller index goes first, and it alone reaches 0.5, which is "
        f"'at least p'. So only token 0 stays; got {got!r}")
    got = top_p([5.0] * 4, 0.7)
    assert got == [5.0, 5.0, 5.0, no], (
        f"Four equal scores are 0.25 each, so three make 0.75, enough for 0.7. Add up probabilities, not "
        f"exp(score); got {got!r}")
    assert top_p([3.0, 0.0], 0.01) == [3.0, no], "The best token always stays."


def s14():
    from sampling import draw
    probs = [0.25, 0.25, 0.5]
    got = [draw(probs, r) for r in (0.0, 0.2, 0.25, 0.49, 0.5, 0.99)]
    assert got == [0, 0, 1, 1, 2, 2], (
        f"Slices are [0, .25), [.25, .5), [.5, 1): an edge belongs to the slice it "
        f"opens; got {got!r}")
    got = draw([0.0, 1.0], 0.0)
    assert got == 1, f"A token with probability 0 can never come out, even at r = 0; got {got!r}"
    got = draw([0.5, 0.4999999, 0.0], 0.99999999)
    assert got == 1, (
        f"Rounding can leave the sum just under r. Fall back to the last token whose "
        f"probability is above 0; got {got!r}")


class _Dice:
    """Stands in for random.Random: hands out fixed numbers and counts the calls."""

    def __init__(self, *rolls):
        self.rolls, self.used = list(rolls), 0

    def random(self):
        self.used += 1
        return self.rolls[(self.used - 1) % len(self.rolls)]


def s15():
    from sampling import sample
    even = [0.0, 0.0, 0.0, 0.0]
    got = [sample(even, _Dice(r)) for r in (0.1, 0.3, 0.6, 0.9)]
    assert got == [0, 1, 2, 3], f"Four equal tokens: rng.random() decides which one; got {got!r}"
    got = sample(even, _Dice(0.9), k=2)
    assert got == 1, f"With k=2 only tokens 0 and 1 are left, so r=0.9 gives 1; got {got!r}"
    got = sample(even, _Dice(0.9), p=0.5)
    assert got == 1, f"With p=0.5 only tokens 0 and 1 are left, so r=0.9 gives 1; got {got!r}"
    got = sample([math.log(3.0), 0.0], _Dice(0.7), temperature=0.1)
    assert got == 0, f"A low temperature makes the favourite nearly certain; got {got!r}"
    # At temperature 2 the favourite alone holds less than 0.6; at temperature 1, more.
    got = sample([math.log(3.0), 0.0], _Dice(0.99), temperature=2.0, p=0.7)
    assert got == 1, (
        f"Temperature comes BEFORE top-p: it flattens 0.75/0.25 to 0.63/0.37, so both "
        f"tokens are needed to reach 0.7; got {got!r}")
    got = sample([math.log(x) for x in (0.4, 0.3, 0.2, 0.1)], _Dice(0.99), k=2, p=0.5)
    assert got == 0, (
        f"top-k comes BEFORE top-p: with two tokens left, the first has 0.57 and is enough "
        f"for p=0.5; got {got!r}")
    got = sample([0.0, 0.0], _Dice(0.9), p=0.0)
    assert got == 0, f"p=0.0 is a filter too (only the best token stays), not 'no filter'; got {got!r}"
    dice = _Dice(0.1, 0.9)
    sample(even, dice)
    assert dice.used == 1, f"One token costs one rng.random(); you called it {dice.used} times"
    assert sample([1.0, 9.0], _Dice(0.0), temperature=0) == 1, "Temperature 0 is greedy."


# --- bigram.py ------------------------------------------------------------------

def s16():
    from bigram import count_next
    got = count_next([0, 1, 0, 1, 2], 3)
    assert got == [[0, 2, 0], [1, 0, 1], [0, 0, 0]], (
        f"Row = the token, column = what came next. 1 follows 0 twice; got {got!r}")


def s17():
    from bigram import bigram_logits
    table = [[0, 7], [1, 0]]
    got = bigram_logits(table, [1, 1, 0])
    assert _close(got, [0.0, math.log(8.0)]), (
        f"The last id is 0, so read row 0 and return log(count + 1); got {got!r}")


def s18():
    from bigram import generate
    seen = []

    def model(ids):
        seen.append(list(ids))
        return [float(len(ids))]

    prompt = [5, 6]
    got = generate(model, prompt, 3, lambda logits: int(logits[0]) * 10)
    assert got == [5, 6, 20, 30, 40], (
        f"Return the prompt plus three new tokens, each added before the next is "
        f"chosen; got {got!r}")
    assert seen == [[5, 6], [5, 6, 20], [5, 6, 20, 30]], (
        f"The model must see ALL the text so far, not only the last id, and be called once per "
        f"new token; it got {seen!r}")
    assert prompt == [5, 6], "Work on a copy: the caller's prompt must not grow."


# --- attention.py ---------------------------------------------------------------

def s19():
    from attention import scores
    got = scores([1.0, 2.0, 0.0, 1.0], [[2.0, 1.0, 9.0, 0.0], [0.0, 0.0, 9.0, 0.0]])
    assert _close(got, [2.0, 0.0]), (
        f"The first dot product is 4 and d is 4, so the score is 4 / sqrt(4) = 2; got {got!r}")


def s20():
    from attention import mask_future
    no = float("-inf")
    rows = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]
    got = mask_future(rows)
    assert got == [[1.0, no, no], [4.0, 5.0, no], [7.0, 8.0, 9.0]], (
        f"Token i sees itself and everything before it. Later scores are -inf, not 0: "
        f"0 is still a fair score to softmax; got {got!r}")
    assert rows[0] == [1.0, 2.0, 3.0], "Return new rows; leave the ones you were given."


def s21():
    from attention import mix
    got = mix([0.25, 0.75], [[4.0, 0.0, 8.0], [0.0, 4.0, 8.0]])
    assert _close(got, [1.0, 3.0, 8.0]), (
        f"Take 0.25 of the first row plus 0.75 of the second, column by column; got {got!r}")


def s22():
    from attention import attention
    big = math.log(3.0) * math.sqrt(2.0)
    Q = [[1.0, 0.0], [1.0, 0.0], [0.0, 0.0]]
    K = [[0.0, 0.0], [big, 0.0], [50.0, 0.0]]
    V = [[4.0], [8.0], [600.0]]
    got = attention(Q, K, V)
    assert _close(got[0], [4.0]), f"Token 0 can only see itself, so it returns 4; got {got[0]!r}"
    assert _close(got[1], [7.0]), (
        f"Token 1 scores 0 and ln 3, so it mixes 4 and 8 as 1/4 and 3/4: 7. A huge number "
        f"means it saw token 2; got {got[1]!r}")
    assert _close(got[2], [204.0]), f"Token 2 scores all three equally: the plain mean; got {got[2]!r}"


# --- rope.py --------------------------------------------------------------------

def s23():
    from rope import angles
    got = angles(3, 4, base=100.0)
    assert _close(got, [3.0, 0.3]), (
        f"Two pairs: 3 * 100**0 = 3 and 3 * 100**(-2/4) = 0.3; got {got!r}")
    got = angles(1, 8)
    assert _close(got, [1.0, 0.1, 0.01, 0.001]), (
        f"Four pairs, and i is divided by the size, here 8; got {got!r}")
    assert _close(angles(0, 6), [0.0] * 3), "At position 0 nothing turns."


def s24():
    from rope import rotate
    vec = [1.0, 0.0]
    got = rotate(vec, 1)
    assert vec == [1.0, 0.0], "Return a new list; leave the one you were given."
    assert _close(got, [math.cos(1.0), math.sin(1.0)]), (
        f"At position 1 the first pair turns by 1 radian, counter-clockwise: "
        f"(1, 0) -> (cos 1, sin 1) = (0.5403..., 0.8414...), not rounded; got {got!r}")
    got = rotate([1.0, 0.0], 3)
    assert _close(got, [math.cos(3.0), math.sin(3.0)]), (
        f"At position 3 it turns by 3 radians: angles(pos, ...) already has the position in "
        f"it, use it once; got {got!r}")
    got = rotate([0.0, 1.0, 2.0, 0.0], 1)
    want = [-math.sin(1.0), math.cos(1.0), 2 * math.cos(0.01), 2 * math.sin(0.01)]
    assert _close(got, want), (
        f"Pairs are neighbours, (0, 1) and (2, 3), and each has its own angle; got {_short(got)}")


# --- model.py -------------------------------------------------------------------

def _tensor(shape, seed=0):
    import numpy as np
    from engine import Tensor
    return Tensor(np.random.default_rng(seed).normal(size=shape))


def _same(got, want, tol=1e-9):
    import numpy as np
    got = getattr(got, "data", got)
    return np.shape(got) == np.shape(want) and bool(np.allclose(got, want, rtol=0, atol=tol))


def _shape(x):
    return getattr(x, "shape", type(x).__name__)


def _learns(call, *inputs):
    """Does the output of `call` pass the right gradient to every input Tensor?"""
    import numpy as np
    out = call()
    if not hasattr(out, "backward"):
        return "Return a Tensor, not an array or a float: the model learns through it."
    weight = np.random.default_rng(0).normal(size=out.shape)
    for t in inputs:
        t.grad = None
    (out * weight).sum().backward()
    for t in inputs:
        flat = t.data.reshape(-1)
        for i in range(0, flat.size, max(1, flat.size // 12)):
            keep = flat[i]
            flat[i] = keep + 1e-5
            up = float((call().data * weight).sum())
            flat[i] = keep - 1e-5
            down = float((call().data * weight).sum())
            flat[i] = keep
            if t.grad is None or abs((up - down) / 2e-5 - t.grad.reshape(-1)[i]) > 1e-5:
                return ("The numbers are right, but the model cannot learn through them. Use "
                        "Tensors all the way: no .data and no np. functions on the path.")
    return ""


def s25():
    import numpy as np
    from engine import Tensor
    from model import embed
    table = Tensor([[0.0, 1.0], [2.0, 3.0], [4.0, 5.0]])
    got = embed(table, np.array([[2, 0]]))
    assert _shape(got) == (1, 2, 2), f"(1, 2) ids and 2 numbers per row give (1, 2, 2); got {_shape(got)}"
    assert _same(got, [[[4.0, 5.0], [0.0, 1.0]]]), "Id 2 becomes row 2 and id 0 becomes row 0."
    got.sum().backward()
    assert table.grad is not None and _same(table.grad, [[1.0, 1.0], [0.0, 0.0], [1.0, 1.0]]), (
        "Index the Tensor itself, not table.data, or the table can never learn.")


def s26():
    import numpy as np
    from engine import Tensor
    from model import rmsnorm
    got = rmsnorm(Tensor([[[3.0, 4.0], [30.0, 40.0]]]), Tensor([1.0, 2.0]), eps=0.0)
    root = math.sqrt(12.5)
    want = [3.0 / root, 8.0 / root]
    assert _same(got, [[want, want]]), (
        f"Each token is divided by its OWN root mean square (sqrt(12.5) and ten times that), "
        f"then multiplied by gain [1, 2]; got {getattr(got, 'data', got)}")
    zero = rmsnorm(Tensor(np.zeros((1, 1, 2))), Tensor([1.0, 1.0]))
    assert _same(zero, np.zeros((1, 1, 2))), "An all-zero token must stay 0, not become nan: use eps."
    got = rmsnorm(Tensor([[[1.0, 1.0]]]), Tensor([1.0, 1.0]), eps=3.0)
    assert _same(got, [[[0.5, 0.5]]]), "eps goes inside the root: 1 / sqrt(1 + 3) = 0.5."
    x, gain = _tensor((2, 2, 3), 1), _tensor((3,), 2)
    problem = _learns(lambda: rmsnorm(x, gain), x, gain)
    assert not problem, problem


def s27():
    import numpy as np
    from engine import Tensor
    from model import split_heads
    got = split_heads(Tensor(np.arange(24.0).reshape(1, 3, 8)), 2)
    assert _shape(got) == (1, 2, 3, 4), f"(B, T, C) = (1, 3, 8) with 2 heads gives (1, 2, 3, 4); got {_shape(got)}"
    assert _same(got, np.arange(24.0).reshape(1, 3, 2, 4).swapaxes(1, 2)), (
        "Head 0 holds the first half of EVERY token. Reshaping straight to the final "
        f"shape mixes tokens up; got {got.data.tolist()}")
    x = _tensor((1, 2, 4), 1)
    problem = _learns(lambda: split_heads(x, 2), x)
    assert not problem, problem


def s28():
    import numpy as np
    from engine import Tensor
    from model import merge_heads
    x = Tensor([[[[0.0, 1], [4, 5], [8, 9]], [[2, 3], [6, 7], [10, 11]]]])
    got = merge_heads(x)
    assert _shape(got) == (1, 3, 4), f"(1, 2, 3, 2) goes back to (1, 3, 4); got {_shape(got)}"
    assert _same(got, np.arange(12.0).reshape(1, 3, 4)), (
        f"Each token's pieces must sit side by side again; got {got.data.tolist()}")
    problem = _learns(lambda: merge_heads(x), x)
    assert not problem, problem


def _reference_attend(q, k, v):
    import numpy as np
    s = q @ np.swapaxes(k, -1, -2) / math.sqrt(q.shape[-1])
    extra = k.shape[-2] - q.shape[-2]
    for i in range(q.shape[-2]):
        s[..., i, i + extra + 1:] = -np.inf
    e = np.exp(s - s.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True) @ v


def s29():
    import numpy as np
    from engine import Tensor
    from model import attend
    q, k, v = (_tensor((2, 2, 4, 3), seed) for seed in (1, 2, 3))
    got = attend(q, k, v)
    assert _shape(got) == (2, 2, 4, 3), f"One output per query: (2, 2, 4, 3); got {_shape(got)}"
    later = v.data.copy()
    later[:, :, -1] += 100.0
    assert _same(attend(q, k, Tensor(later)).data[:, :, :-1], got.data[:, :, :-1]), (
        "Changing the last token changed earlier ones: the causal mask is not working.")
    assert _same(got, _reference_attend(q.data, k.data, v.data)), (
        "The mask works but the values are off. Check the division by sqrt(q.shape[-1]) "
        "and that softmax runs after the mask.")
    problem = _learns(lambda: attend(q, k, v), q, k, v)
    assert not problem, problem
    few = Tensor(q.data[:, :, :2])
    try:
        got = attend(few, k, v)
    except ValueError as error:
        raise AssertionError(f"2 queries and 4 keys must work too: causal_mask needs both "
                             f"numbers, queries first ({error})") from None
    assert _same(got, _reference_attend(few.data, k.data, v.data)), (
        "With 2 queries and 4 keys, the queries are the NEWEST tokens. Give causal_mask the "
        "number of queries, then the number of keys.")


def _weights(width=8, seed=5):
    from engine import Config, init_params
    return init_params(Config(vocab=11, width=width, heads=2, layers=1), seed)["blocks"][0]


def _reference_self_attention(x, w, heads):
    import numpy as np
    B, T, C = x.shape
    size = C // heads
    out = np.zeros((B, T, C))
    turn = np.arange(T)[:, None] * 10000.0 ** (-np.arange(0, size, 2) / size)

    def spin(a):
        z = (a[..., 0::2] + 1j * a[..., 1::2]) * np.exp(1j * turn)
        return np.stack([z.real, z.imag], -1).reshape(a.shape)

    for h in range(heads):
        part = slice(h * size, (h + 1) * size)
        q, k, v = ((x @ w[n].data)[..., part] for n in ("query", "key", "value"))
        out[..., part] = _reference_attend(spin(q), spin(k), v)
    return out @ w["out"].data


def s30():
    from model import self_attention
    x, w = _tensor((2, 5, 8), 6), _weights()
    got = self_attention(x, w, 2)
    assert _shape(got) == (2, 5, 8), f"Output keeps the input's shape (2, 5, 8); got {_shape(got)}"
    assert _same(got, _reference_self_attention(x.data, w, 2)), (
        "The values are off. In order: project, split into heads, rope on queries and "
        "keys (not on values), attend, merge heads, project with w['out'].")
    problem = _learns(lambda: self_attention(x, w, 2), x, *(w[n] for n in ("query", "key", "value", "out")))
    assert not problem, problem


def s31():
    from model import feedforward
    x, w = _tensor((1, 3, 8), 7), _weights()
    up, gate = x.data @ w["up"].data, x.data @ w["gate"].data
    want = up * gate / (1.0 + 2.718281828459045 ** -gate) @ w["down"].data
    assert _same(feedforward(x, w), want), (
        "Multiply (x @ up) by silu(x @ gate), number by number, then project with "
        "'down'. silu goes on the gate only.")
    problem = _learns(lambda: feedforward(x, w), x, w["up"], w["gate"], w["down"])
    assert not problem, problem


def s32():
    import numpy as np
    from engine import Tensor
    from model import block
    x, w = _tensor((1, 3, 8), 8), _weights()
    w["norm1"], w["norm2"] = Tensor(np.full(8, 2.0)), Tensor(np.full(8, 3.0))
    seen = []

    def attention(y):
        seen.append(y.data)
        return y * 0.5

    got = block(x, w, attention)
    rms = np.sqrt((x.data ** 2).mean(-1, keepdims=True) + 1e-6)
    assert len(seen) == 1, f"Call attention exactly once; it was called {len(seen)} times"
    assert _same(seen[0], x.data / rms * 2.0), (
        "Attention must read x after rmsnorm with w['norm1'], not x itself.")
    mid = x.data + seen[0] * 0.5
    y = mid / np.sqrt((mid ** 2).mean(-1, keepdims=True) + 1e-6) * 3.0
    gate = y @ w["gate"].data
    want = mid + (y @ w["up"].data) * gate / (1 + np.exp(-gate)) @ w["down"].data
    assert _same(got, want), (
        "The values are off. Each step ADDS to x, and feedforward reads the result of the "
        "attention step, normalised with w['norm2'].")
    problem = _learns(lambda: block(x, w, lambda y: y * 0.5), x, w["norm1"], w["norm2"])
    assert not problem, problem


def _tiny(layers=2, context=12):
    from engine import Config, init_params
    cfg = Config(vocab=11, width=8, heads=2, layers=layers, context=context)
    params = init_params(cfg, seed=3)
    norms = [params["norm"]] + [w[n] for w in params["blocks"] for n in ("norm1", "norm2")]
    for i, gain in enumerate(norms):            # all different, so a mix-up shows
        gain.data = 1.0 + 0.5 * _tensor(gain.shape, 20 + i).data
    return cfg, params


def _reference_forward(params, cfg, ids):
    import numpy as np
    norm = lambda x: x / np.sqrt((x ** 2).mean(-1, keepdims=True) + 1e-6)
    x = params["embed"].data[ids]
    for w in params["blocks"]:
        x = x + _reference_self_attention(norm(x) * w["norm1"].data, w, cfg.heads)
        y = norm(x) * w["norm2"].data
        gate = y @ w["gate"].data
        x = x + (y @ w["up"].data) * gate / (1 + np.exp(-gate)) @ w["down"].data
    return norm(x) * params["norm"].data @ params["embed"].data.T


def s33():
    import numpy as np
    from model import forward
    cfg, params = _tiny()
    ids = np.array([[1, 2, 3, 4], [4, 3, 2, 10]])
    got = forward(params, cfg, ids)
    assert _shape(got) == (2, 4, 11), f"One score per vocabulary token, (2, 4, 11); got {_shape(got)}"
    assert _same(got, _reference_forward(params, cfg, ids)), (
        "The values are off. Embed, go through EVERY block, rmsnorm with params['norm'], "
        "then multiply by the embedding table with its axes swapped.")
    problem = _learns(lambda: forward(params, cfg, ids), params["embed"], params["norm"],
                      params["blocks"][0]["query"], params["blocks"][1]["down"])
    assert not problem, problem


# --- train.py -------------------------------------------------------------------

def s34():
    from train import batch
    import numpy as np
    x, y = batch(list(range(100, 120)), [0, 7], 4)
    for name, part in (("x", x), ("y", y)):
        assert isinstance(part, np.ndarray) and part.dtype.kind in "iu", (
            f"{name} must be a NumPy array of ints (they are used as indexes); got "
            f"{type(part).__name__} of {getattr(part, 'dtype', '?')}")
    assert _same(x, [[100, 101, 102, 103], [107, 108, 109, 110]]), (
        f"x holds one window of 4 ids per start; got {getattr(x, 'tolist', lambda: x)()}")
    assert _same(y, [[101, 102, 103, 104], [108, 109, 110, 111]]), (
        f"y is the same window one step later: the answer for each position; got "
        f"{getattr(y, 'tolist', lambda: y)()}")


def s35():
    import numpy as np
    from engine import Tensor
    from train import cross_entropy
    logits = Tensor(np.log([[[0.5, 0.25, 0.25], [0.125, 0.125, 0.75]]]))
    got = cross_entropy(logits, np.array([[0, 1]]))
    assert isinstance(got, Tensor), f"Return a Tensor, or nothing can learn from it; got {type(got).__name__}"
    got = float(got.data)
    want = (math.log(2) + math.log(8)) / 2
    assert abs(got - want) < 1e-9, (
        f"The right tokens got 1/2 and 1/8: mean surprise (ln 2 + ln 8) / 2 = {want:.4f}; got "
        f"{got:.4f}. Take one number per position, only the right token's.")
    logits, targets = _tensor((2, 3, 4), 1), np.array([[0, 1, 2], [3, 3, 0]])
    e = np.exp(logits.data)
    want = float(np.mean([-np.log(e[b, t, targets[b, t]] / e[b, t].sum()) for b in range(2) for t in range(3)]))
    try:
        got = float(cross_entropy(logits, targets).data)
    except (IndexError, ValueError) as error:
        raise AssertionError(f"Two texts of three tokens do not work: the text index needs "
                             f"shape (2, 1) to match the targets' (2, 3) ({error})") from None
    assert abs(got - want) < 1e-9, (
        f"With two texts of three tokens, all six positions count: {want:.4f}; got {got:.4f}")
    problem = _learns(lambda: cross_entropy(logits, targets), logits)
    assert not problem, problem
    got = float(cross_entropy(Tensor(np.zeros((1, 1, 320))), np.array([[7]])).data)
    assert abs(got - math.log(320)) < 1e-9, f"No idea among 320 tokens is ln 320 = 5.768; got {got:.4f}"
    got = float(cross_entropy(Tensor([[[0.0, 2000.0]]]), np.array([[0]])).data)
    assert abs(got - 2000.0) < 1e-6, (
        f"A confident mistake must cost 2000, not inf: use log_softmax, not log(softmax); got {got}")


def s36():
    from train import warmup
    got = [warmup(step, 0.8, 4) for step in (1, 2, 4, 5, 100)]
    assert _close(got, [0.2, 0.4, 0.8, 0.8, 0.8]), (
        f"With 4 warm-up steps, step 1 is already a quarter of the way, step 4 arrives, and "
        f"the rate then stays; got {_short(got)}")


def s37():
    import numpy as np
    from train import clip
    grads = [np.array([3.0]), np.array([[4.0]])]
    got = clip(grads, 1.0)
    assert len(got) == 2 and _same(got[0], [0.6], 1e-6) and _same(got[1], [[0.8]], 1e-6), (
        f"Together the arrays have length sqrt(9 + 16) = 5, so divide BOTH by 5; got {got!r}")
    assert _same(grads[0], [3.0]), "Return new arrays; do not change the ones you were given."
    got = clip(grads, 2.0)
    assert _same(got[0], [1.2], 1e-6) and _same(got[1], [[1.6]], 1e-6), (
        f"With limit 2 the joint length must become 2, not 1; got {got!r}")
    got = clip([np.array([2.0, -4.0]), np.array([[5.0, 6.0], [0.0, 0.0]])], 1.0)
    assert _same(got[0], [2 / 9, -4 / 9], 1e-6) and _same(got[1], [[5 / 9, 6 / 9], [0, 0]], 1e-6), (
        f"Square every NUMBER, then add: 4 + 16 + 25 + 36 = 81, so the length is 9; got {got!r}")
    got = clip(grads, 10.0)
    assert _same(got[0], [3.0]) and _same(got[1], [[4.0]]), (
        f"Length 5 is under the limit of 10: leave it, do not stretch it; got {got!r}")


def s38():
    import numpy as np
    from train import adam
    grad = np.array([0.001, -100.0])
    direction, m, v = adam(grad, np.zeros(2), np.zeros(2), 1)
    assert _same(m, 0.1 * grad) and _same(v, 0.01 * grad ** 2), (
        f"From zero, new m is 0.1 * grad and new v is 0.01 * grad ** 2. Return these, not the "
        f"values divided by 1 - b ** t; got m {m!r}, v {v!r}")
    assert _same(direction, 0.001 / (0.001 + 1e-8) * np.array([1.0, 0.0])
                 + 100 / (100 + 1e-8) * np.array([0.0, -1.0])), (
        f"m and v are right. On step 1 a tiny and a huge gradient both give a step of almost "
        f"exactly 1. Divide m by 1 - b1 ** t and v by 1 - b2 ** t, take the root of v, and "
        f"add eps to that root first, then divide by the sum (use brackets); got {direction!r}")
    still, _, _ = adam(np.zeros(1), np.zeros(1), np.zeros(1), 1)
    assert _same(still, [0.0]), f"A gradient of 0 gives no step: add eps, or it is 0 / 0; got {still!r}"
    direction, m, v = adam(np.array([0.0]), np.array([0.1]), np.array([0.01]), 2)
    want = (0.09 / 0.19) / math.sqrt(0.0099 / (1 - 0.99 ** 2))
    assert _same(direction, [want], 1e-6), (
        f"Step 2 must continue from the averages it was given and use t = 2: "
        f"{want:.4f}; got {_short(direction)}")


def s39():
    import numpy as np
    from train import decay
    got = decay(np.array([[10.0, -10.0]]), 0.5, 0.2)
    assert _same(got, [[9.0, -9.0]]), f"Remove 0.5 * 0.2 = 10% of each weight; got {got!r}"
    got = decay(np.array([10.0]), 0.5, 0.2)
    assert _same(got, [10.0]), f"Norm gains are vectors and must not decay; got {got!r}"


def _reference_loss(params, cfg, x, y):
    import numpy as np
    e = _reference_forward(params, cfg, x)
    return float(np.mean([np.log(np.exp(e[b, i]).sum()) - e[b, i, y[b, i]]
                          for b in range(x.shape[0]) for i in range(x.shape[1])]))


def _reference_gradient(params, cfg, x, y, t, i):
    flat = t.data.reshape(-1)
    keep = flat[i]
    flat[i] = keep + 1e-5
    up = _reference_loss(params, cfg, x, y)
    flat[i] = keep - 1e-5
    down = _reference_loss(params, cfg, x, y)
    flat[i] = keep
    return (up - down) / 2e-5


_X, _Y = [[1, 2, 3, 4], [5, 6, 7, 8]], [[2, 3, 4, 5], [6, 7, 8, 9]]


def s40():
    import numpy as np
    from engine import leaves
    from train import gradients
    cfg, params = _tiny()
    x, y = np.array(_X), np.array(_Y)
    before = [t.data.copy() for _, t in leaves(params)]
    want = _reference_loss(params, cfg, x, y)
    loss, grads = gradients(params, cfg, x, y)
    assert isinstance(loss, float) and abs(loss - want) < 1e-9, (
        f"The loss comes first, as a float: {want:.4f}; got {loss!r}")
    assert isinstance(grads, (list, tuple)) and len(grads) == len(before), (
        f"Then one gradient per weight, {len(before)} in all, in the order of leaves(params)")
    assert all(g is not None for g in grads), (
        "Some gradients are None. Call loss.backward() first, then read each .grad.")
    grads = [np.array(g) for g in grads]
    for (name, t), grad in zip(leaves(params), grads):
        i = int(np.abs(grad).argmax())
        assert abs(_reference_gradient(params, cfg, x, y, t, i) - grad.reshape(-1)[i]) < 1e-5, (
            f"The gradient of {name} is wrong")
    _, again = gradients(params, cfg, x, y)
    assert all(_same(a, b) for a, b in zip(grads, again)), (
        "The second call gave other gradients. backward() ADDS to .grad: clear it first.")
    assert all(np.array_equal(a, t.data) for a, (_, t) in zip(before, leaves(params))), (
        "Only measure here. The weights change in the next stage.")


def s41():
    import numpy as np
    from engine import leaves
    from train import new_state, train_step
    cfg, params = _tiny()
    state = new_state(params)
    x, y = np.array(_X), np.array(_Y)
    before = {n: t.data.copy() for n, t in leaves(params)}
    want = _reference_loss(params, cfg, x, y)
    with np.errstate(divide="ignore", invalid="ignore"):
        first = train_step(params, cfg, state, x, y, 0.01)
    assert all(np.isfinite(t.data).all() for _, t in leaves(params)), (
        "Division by zero in adam: its step number starts at 1, so add 1 to state['t'] before "
        "you call it.")
    assert state["t"] == 1, f"One step done, so state['t'] must be 1; it is {state['t']}"
    assert isinstance(first, float) and abs(first - want) < 1e-9, (
        f"Return the loss from before the update: {want:.4f}; got {first!r}")
    still = [n for n, t in leaves(params) if np.array_equal(before[n], t.data)]
    assert not still, f"Every weight must move; these did not: {still}"
    length = math.sqrt(sum(float(((m * 10) ** 2).sum()) for m in state["m"].values()))
    assert abs(length - 1.0) < 1e-5, (
        f"Clip all gradients to a joint length of 1.0 before Adam, and store the new m in "
        f"state['m'][name]; the averages say Adam saw length {length:.2f}")
    for name, t in leaves(params):
        grad = state["m"][name] * 10            # after one step, m is a tenth of the gradient
        shrink = 1 - 0.01 * 0.01 if t.data.ndim > 1 else 1.0
        want = before[name] * shrink - 0.01 * grad / (np.abs(grad) + 1e-8)
        assert _same(t.data, want), (
            f"{name} moved to the wrong place. It should be decay(data, lr, 0.01) MINUS lr "
            "times Adam's direction.")
        assert _same(state["v"][name], 0.01 * grad ** 2), "Store the new v in state['v'][name] too."
    old = {n: (t.data.copy(), state["m"][n].copy(), state["v"][n].copy()) for n, t in leaves(params)}
    train_step(params, cfg, state, x, y, 0.01)
    for name, t in leaves(params):
        data, m, v = old[name]
        grad = (state["m"][name] - 0.9 * m) * 10
        v = 0.99 * v + 0.01 * grad ** 2
        direction = state["m"][name] / (1 - 0.9 ** 2) / (np.sqrt(v / (1 - 0.99 ** 2)) + 1e-8)
        shrink = 1 - 0.01 * 0.01 if t.data.ndim > 1 else 1.0
        assert _same(t.data, data * shrink - 0.01 * direction, 1e-7), (
            f"Step 1 was right and step 2 moved {name} to the wrong place. Give adam the "
            f"stored m and v, and state['t'] as the step number.")
    for _ in range(29):
        last = train_step(params, cfg, state, x, y, 0.01)
    assert state["t"] == 31, f"After 31 steps state['t'] must be 31; it is {state['t']}"
    assert last < first / 2, f"30 steps on the same text must halve its loss: {first:.3f} -> {last:.3f}"


def s42():
    import numpy as np
    from engine import leaves
    from train import evaluate
    cfg, params = _tiny()
    ids = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1, 2, 3]
    before = [t.data.copy() for _, t in leaves(params)]
    for count, starts in ((9, [0, 4]), (8, [0]), (13, [0, 4, 8])):
        x = np.array([ids[s:s + 4] for s in starts])
        y = np.array([ids[s + 1:s + 5] for s in starts])
        want = _reference_loss(params, cfg, x, y)
        try:
            got = evaluate(params, cfg, ids[:count], 4)
        except ValueError as error:
            raise AssertionError(f"{count} ids and windows of 4: the last window has no answer "
                                 f"for its last token, so leave it out ({error})") from None
        assert isinstance(got, float) and abs(got - want) < 1e-9, (
            f"{count} ids and windows of 4: the windows with all their answers start at "
            f"{starts}, with loss {want:.4f}; got {got!r}")
    assert all(np.array_equal(a, t.data) for a, (_, t) in zip(before, leaves(params))), (
        "Evaluating must not train: the weights changed.")


_COURSE = {}


def _data():
    """The real corpus, tokenized by the learner's own BPE. Computed once."""
    if "ids" not in _COURSE:
        import corpus
        from tokenizer import encode, train_bpe
        merges = train_bpe(corpus.TRAIN_TEXT, 64)
        _COURSE.update(ids=encode(corpus.TRAIN_TEXT, merges), val=encode(corpus.VAL_TEXT, merges))
    return _COURSE["ids"], _COURSE["val"]


def _bigram_loss(ids, val, vocab=320):
    counts = {}
    for a, b in zip(ids, ids[1:]):
        counts.setdefault(a, {}).setdefault(b, 0)
        counts[a][b] += 1
    total = 0.0
    for a, b in zip(val, val[1:]):
        row = counts.get(a, {})
        total -= math.log((row.get(b, 0) + 1) / (sum(row.values()) + vocab))
    return total / (len(val) - 1)


def s43():
    from random import Random
    import numpy as np
    from engine import Config, init_params, leaves
    from train import batch, evaluate, new_state, train, train_step, warmup
    cfg, params = _tiny()
    ids = [(i * i) % 11 for i in range(20)]
    got = train(params, cfg, ids, 3, lr=0.02, size=2, seed=5)
    cfg2, params2 = _tiny()
    rng, state, want = Random(5), new_state(params2), []
    for step in (1, 2, 3):
        x, y = batch(ids, [rng.randrange(20 - cfg.context) for _ in range(2)], cfg.context)
        want.append(train_step(params2, cfg2, state, x, y, warmup(step, 0.02, 20)))
    assert isinstance(got, list) and _close(got, want), (
        f"Three steps with seed 5 should give losses {_short(want)}; got {got!r}. Create "
        "Random(seed) and the state once, use rng.randrange(len(ids) - cfg.context), and "
        "count steps from 1 for the 20-step warm-up.")
    ids, val = _data()
    cfg = Config(vocab=320)
    params = init_params(cfg)
    train(params, cfg, ids, 600)
    loss, bar = evaluate(params, cfg, val, cfg.context), _bigram_loss(ids, val)
    assert loss < bar / 2, (
        f"On unseen text your transformer scores {loss:.3f} and counting pairs scores {bar:.3f}. "
        "Looking further back should win clearly.")
    right = _recall(params, cfg)
    # Measured: 30 of 30, also when the starting weights are nudged by rounding noise.
    assert right >= 20, (
        f"Asked what someone STILL has, your model remembers the right colour and toy in "
        f"{right} of 30 new scenes. A guess gets about 2. It is not looking back.")


def _recall(params, cfg):
    """In how many unseen scenes does the model repeat what the first sentence said?"""
    import corpus
    import numpy as np
    from model import forward
    from tokenizer import decode, encode, train_bpe
    merges, right = train_bpe(corpus.TRAIN_TEXT, 64), 0
    for scene in corpus.VAL_TEXT.splitlines():
        start, answer = scene.split(" still has the ")
        ids = encode(start + " still has the ", merges)
        said = len(ids)
        while len(ids) < min(cfg.context, said + 8):
            ids.append(int(forward(params, cfg, np.array([ids])).data[0, -1].argmax()))
        right += decode(ids[said:], merges).startswith(answer)
    return right


# --- generate.py ----------------------------------------------------------------

def s44():
    import numpy as np
    from generate import next_logits
    cfg, params = _tiny(context=4)
    got = next_logits(params, cfg, [1, 2, 3])
    want = _reference_forward(params, cfg, np.array([[1, 2, 3]]))[0, -1]
    assert isinstance(got, list) and _close(got, want), (
        "Return the scores at the LAST position, as a plain list of floats.")
    got = next_logits(params, cfg, [9, 9, 1, 2, 3, 4])
    want = _reference_forward(params, cfg, np.array([[1, 2, 3, 4]]))[0, -1]
    assert _close(got, want), "Six ids do not fit in a context of 4: keep the NEWEST four."


def s45():
    from engine import Tensor
    from generate import KVCache
    k, v = _tensor((1, 2, 5, 3), 1), _tensor((1, 2, 5, 3), 2)
    cache, other = KVCache(), KVCache()
    got_k, got_v = cache.append(k[:, :, :3], v[:, :, :3])
    assert _same(got_k, k.data[:, :, :3]) and _same(got_v, v.data[:, :, :3]), (
        "The first append returns just what it was given: keys, then values.")
    got_k, got_v = cache.append(k[:, :, 3:], v[:, :, 3:])
    for name, got in (("keys", got_k), ("values", got_v)):
        assert _shape(got) == (1, 2, 5, 3), (
            f"3 tokens and then 2 make 5, joined along time: the {name} should be "
            f"(1, 2, 5, 3); got {_shape(got)}")
    assert _same(got_k, k.data) and _same(got_v, v.data), (
        "The shape is right, the order is not: old tokens first, then new; keys, then values.")
    assert isinstance(got_k, Tensor) and isinstance(got_v, Tensor), "Return Tensors, not arrays."
    assert len(cache) == 5, f"Five tokens are stored, but len(cache) is {len(cache)}"
    assert len(other) == 0, "Two caches must not share storage: every layer has its own."


def s46():
    import numpy as np
    from generate import KVCache, cached_attention
    x, w = _tensor((1, 6, 8), 9), _weights()
    want = _reference_self_attention(x.data, w, 2)
    cache = KVCache()
    first = cached_attention(x[:, :3], w, 2, cache)
    assert _same(first, want[:, :3]), (
        "Three tokens into an empty cache must give what self_attention gives. They start at "
        "position 0: read len(cache) BEFORE you append. If that is right, compare with "
        "self_attention: values are not rotated, and w['out'] comes last.")
    for i in (3, 4, 5):
        got = cached_attention(x[:, i:i + 1], w, 2, cache)
        assert _same(got, want[:, i:i + 1]), (
            f"Token {i} alone, with the cache, must match token {i} of the full pass. Its "
            f"position is {i}, not 0 (tell rope where to start), and it must attend to all the "
            f"keys and values that append returns.")
    cache = KVCache()
    cached_attention(x[:, :3], w, 2, cache)
    assert _same(cached_attention(x[:, 3:], w, 2, cache), want[:, 3:]), (
        "Three tokens and then three more at once must also match the full pass.")
    assert len(cache) == 6, f"The cache should now hold 6 tokens; it holds {len(cache)}"


def s47():
    import numpy as np
    from generate import KVCache, cached_logits
    cfg, params = _tiny()
    full = _reference_forward(params, cfg, np.array([[1, 2, 3, 4]]))[0]
    caches = [KVCache() for _ in range(cfg.layers)]
    got = cached_logits(params, cfg, [1, 2, 3], caches)
    assert isinstance(got, list) and _close(got, full[2]), (
        "Reading [1, 2, 3] with empty caches must match forward at the last token, as a list "
        "of floats. Pair each block with ITS OWN cache, and finish with params['norm'].")
    got = cached_logits(params, cfg, [4], caches)
    assert _close(got, full[3]), (
        "Then reading [4] alone must give the scores for [1, 2, 3, 4].")


def s48():
    import generate as g
    from bigram import generate
    from engine import WORK
    cfg, params = _tiny(context=40)
    prompt = [1, 2, 3]

    def picker(seen):
        """Notes the scores it is shown and answers with a varied, fixed sequence."""
        def pick(logits):
            seen.append(logits)
            return (len(seen) * len(seen)) % 11
        return pick

    slow_seen, fast_seen, reads = [], [], []
    start = WORK[0]
    want = generate(lambda ids: g.next_logits(params, cfg, ids), prompt, 37, picker(slow_seen))
    slow = WORK[0] - start
    real = g.cached_logits

    def counted(params, cfg, new_ids, caches):
        reads.append(len(new_ids))
        return real(params, cfg, new_ids, caches)

    g.cached_logits = counted
    try:
        start = WORK[0]
        got = g.generate_cached(params, cfg, prompt, 37, picker(fast_seen))
        fast = WORK[0] - start
    finally:
        g.cached_logits = real
    assert got == want, f"The cached text must equal the slow text; got {got!r}, want {want!r}"
    assert prompt == [1, 2, 3], "Work on a copy: the caller's prompt must not grow."
    # Measured: the reference does 22x less.
    assert fast * 15 < slow, (
        f"Only {slow / fast:.1f}x less work. After the prompt, feed the model ONLY the newest token.")
    for i, (a, b) in enumerate(zip(fast_seen, slow_seen)):
        assert _close(a, b), (
            f"The scores for new token {i + 1} differ from the slow way. Make one KVCache per "
            "layer, each a separate object, once before the loop.")
    # 40 if it also reads the last token. Wasteful, but the page does not forbid it.
    assert sum(reads) in (39, 40), (
        f"3 prompt tokens and 36 new ones make 39 to read, each once; your calls read {reads}")
    try:
        g.generate_cached(params, cfg, prompt, 38, picker([]))
    except ValueError:
        return
    raise AssertionError("3 + 38 tokens do not fit in a context of 40: raise ValueError")


# --- clean.py -------------------------------------------------------------------

def s49():
    from clean import drop_lines
    page = "Home\nWe use cookies on this site.\nCats sleep most of the day\nPlease enable JavaScript to go on."
    got = drop_lines(page)
    assert got == "Cats sleep most of the day", (
        f"Only 'Cats sleep most of the day' belongs to the page: 'Home' has fewer than 3 words, the "
        f"others name cookies and JavaScript (in clean.NOTES, not web.NOTES). Got {got!r}")
    got = drop_lines("one two three\none two\nRead our Privacy Policy first.\nthe end is near")
    assert got == "one two three\nthe end is near", (
        f"3 words are enough; 'Privacy Policy' is a note too: compare line.lower(), the case of "
        f"letters does not matter. Got {got!r}")
    assert drop_lines("ok") == "", "Nothing is left: return the empty text."


def s50():
    from clean import is_list
    assert is_list("Home\nAbout\nHome\nThis is a sentence that is long enough to count."), (
        "3 of 4 lines are shorter than 30 characters: it is a list.")
    long = "x" * 40
    prose = "\n".join([long + "."] * 3 + [long] * 22)
    assert is_list(prose), "3 of 25 lines end a sentence. That is 0.12, which is a list."
    prose = "\n".join([long + "."] * 4 + [long] * 21)
    assert not is_list(prose), "4 of 25 lines end a sentence. That is more than 0.12: not a list."
    assert not is_list("\n".join(["short."] * 66 + [long + "!"] * 34)), "66 of 100 short lines are not enough."
    assert is_list("\n".join(["short."] * 67 + [long + "?"] * 33)), "67 of 100 short lines are a list."
    assert not is_list("\n".join(["y" * 29 + "."] * 3)), (
        "Three lines of exactly 30 characters: none is short, only those under 30 are.")
    assert not is_list("\n".join(["a short line ends here." + " " * 8] * 10)), (
        "The length is that of the line as it is, spaces included: 31 characters are not short.")
    assert not is_list("\n".join(["this line ends a sentence, and then spaces.  "] * 10)), (
        "Spaces after the full stop do not matter: the line still ends a sentence.")
    assert not is_list("\n".join(["does this long line end a sentence too?", "yes, and so does this one, look at it!"] * 5)), (
        "A question mark and an exclamation mark end a sentence too.")


def s51():
    from clean import repeated_lines
    for text, want in (("a\nb\na", 1 / 3), ("abc\nx\nabc", 3 / 7), ("ab\nab\nab", 4 / 6), ("", 0.0)):
        got = repeated_lines(text)
        assert abs(got - want) < 1e-12, (
            f"{text!r}: {want:.4f} of the characters are in lines that were there before; got {got!r}. "
            "Divide by the characters of all lines, without the line breaks, and count every copy "
            "after the first.")


def s52():
    from clean import repeated_words
    got = repeated_words("a b c a b c a b c", 3)
    assert abs(got - 6 / 9) < 1e-12, (
        f"'a b c' comes back twice: 6 of 9 words; got {got!r}. After a hit, jump over the whole "
        "group, or one word is counted in several groups.")
    got = repeated_words("x a b x a b", 2)
    assert abs(got - 2 / 6) < 1e-12, f"'x a' and 'a b' are new, then 'x a' comes again: 2 of 6; got {got!r}"
    assert repeated_words("a b", 3) == 0 and repeated_words("", 5) == 0, "Too few words: 0."
    got = repeated_words("a b\na b", 2)
    assert abs(got - 2 / 4) < 1e-12, f"Lines do not matter, only words: 2 of 4; got {got!r}"


def _tidy_pages():
    say = ["mia has the red kite, and she likes it.", "leo is in the park, under the old tree.",
           "mia still has the red kite, of course.", "zoe has the blue drum from her mother.",
           "tom is in the attic, with all the boxes.", "zoe still has the blue drum, it is loud."]
    story = "\n".join(say)
    return say, story


def s53():
    from clean import tidy
    say, story = _tidy_pages()
    got = tidy("Home\n" + story + "\nWe use cookies here.")
    assert got == story, f"A good page loses its menu and its note, and stays. Got {got!r}"
    assert tidy(story + "\nfunction f() { return 1; }") is None, "A page with '{' is code: None."
    assert tidy("\n".join(say[:4])) is None, "4 sentences are not enough: None."
    assert tidy("\n".join(f"the {c} kite." for c in "abcdefgh")) is None, "A list of short lines: None."
    again = "\n".join(say[:3] + say[:3] + ["and that is the end of the story now."])
    assert tidy(again) is None, "A page whose lines come twice: None."
    echo = "\n".join(line for pair in zip(say[:5], ["yes it is so."] * 5) for line in pair)
    assert tidy(echo) is None, (
        "'yes it is so.' comes five times, between other lines. More than 0.1 of the characters "
        "are in repeated lines: None.")
    spam = "\n".join(["buy the best red kite here today. " * 4, "it is the very best kite that there is.",
                      "come and see it, because it costs so little.", "and there are no more questions, please."])
    assert tidy(spam) is None, "A page that says the same five words again and again: None."
    menu = "\n".join(["Home", "About us", "Log in", "Share it", "Top 10", "Next page", "Contact us", "Help me",
                      "The shop", "All news", "Our blog", "Find jobs", "Press room"])
    assert tidy(menu + "\n" + story) == story, (
        "With its menu the page is a list, without it it is not. Drop the lines first, then ask is_list.")
    notes = "\n".join(say[:4]) + "\nWe use cookies here. Really. Yes.\nPlease enable JavaScript. Now. Thanks."
    assert tidy(notes) is None, (
        "All the full stops but 4 are in lines that go. Count . ! ? in the text after dropping lines.")
    asks = "\n".join(say[:4] + ["is it so, then?", "it is so!"])
    assert tidy(asks) == asks, "A ? and a ! end sentences too: 6 of them, the page stays."
    five = "the old red kite of mia"
    echo = "\n".join(f"{line[:-1]}, and {five} is there." for line in say)
    assert tidy(echo) is None, (
        "The same 6 words come in every line: more than 0.15 of the words are repeated groups of 5. "
        "Groups of 5 words, not 13.")
    got = tidy("Log in\n" + story + "\n" + "{x}")
    assert got is None, "Look for '{' in the whole page, before you drop any line."


# --- copies.py ------------------------------------------------------------------

def s54():
    import math
    from copies import bloom_shape
    for count, error, want in ((1000, 0.01, (9593, 7)), (10, 0.5, (15, 1)), (5, 0.1, (25, 4))):
        got = bloom_shape(count, error)
        assert tuple(got) == want, (
            f"bloom_shape({count}, {error}) should be {want}; got {got!r}. marks is "
            "-ln(error) / ln(2), rounded up FIRST; then the bits, computed with that whole number of "
            "marks, rounded up.")


def _bloom(count=50):
    from copies import Bloom
    return Bloom(count)


def s55():
    bloom = _bloom()
    bloom.add(("a", "b"))
    places = set(bloom.places(("a", "b")))
    ones = {i for i, bit in enumerate(bloom.memory) if bit}
    assert ones == places, f"After one add, exactly the places of that thing are 1: {sorted(places)}; got {sorted(ones)}"
    bloom.add(("a", "b"))
    assert {i for i, bit in enumerate(bloom.memory) if bit} == places, "Adding it again changes nothing."
    assert set(bloom.memory) <= {0, 1}, "Each place is 0 or 1, not a count."


def s56():
    bloom = _bloom()
    assert ("x",) not in bloom, "An empty filter knows nothing."
    bloom.add(("x",))
    assert ("x",) in bloom, "What was added is in."
    other = next(thing for thing in ((str(i),) for i in range(100)) if bloom.places(thing)[0] not in bloom.places(("x",)))
    bloom.memory[bloom.places(other)[0]] = 1
    assert other not in bloom, "One of its places is 1, the others are not: it is not in. ALL places must be 1."


def s57():
    from copies import fresh_lines
    seen = set()
    got = fresh_lines("a b c d\nx y", seen, n=3)
    assert got == "a b c d\nx y", f"Nothing was seen: everything stays; got {got!r}"
    assert seen == {("a", "b", "c"), ("b", "c", "d")}, (
        f"The groups of the lines that stay go into seen, as tuples; a line shorter than n adds none. Got {seen!r}")
    got = fresh_lines("a b c d\nnew one here\na b c x", seen, n=3)
    assert got == "new one here\na b c x", (
        f"'a b c d' was seen: it goes. 'a b c x' has 1 of 2 groups seen, 0.5, which is not more "
        f"than the limit: it stays. Got {got!r}")
    got = fresh_lines("p q r\np q r", set(), n=3)
    assert got == "p q r", f"A line that comes twice in one text is gone the second time; got {got!r}"
    seen = {("a", "b", "c"), ("b", "c", "d")}
    got = fresh_lines("a b c d z\nc d z", seen, n=3)
    assert got == "c d z", (
        f"'a b c d z' is a copy and goes; its groups are NOT remembered, so 'c d z' is new and stays. Got {got!r}")
    got = fresh_lines("p q r p q r p q r", set(), n=3)
    assert got == "p q r p q r p q r", (
        f"Look up all groups of a line first, then add them: a line does not copy itself. Got {got!r}")


def s58():
    from copies import drop_copies
    from web import Page
    a = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen."
    b = "a b c d e f g h i j k l m n o p."
    pages = [Page("1", "x", a), Page("1", "y", a + "\n" + b), Page("2", "z", a)]
    got = drop_copies(pages)
    assert [(p.dump, p.url, p.text) for p in got] == [("1", "x", a), ("1", "y", b), ("2", "z", a)], (
        f"In dump 1, y loses its copy of x. Dump 2 starts again, so z stays. Got {got!r}")
    got = drop_copies(pages, forget=False)
    assert [p.url for p in got] == ["x", "y"], f"Without forgetting, z is a copy and is gone; got {got!r}"
    assert pages[1].text == a + "\n" + b, "Make new pages with _replace; do not change the old ones."


def s59():
    from copies import sort_pieces
    got = sort_pieces([3, 1, 3, 1, 2], 2)
    assert list(got) == [3, 1, 0, 2], (
        f"The pieces are [3,1] [1,3] [3,1] [1,2] at 0 to 3. Sorted: [1,2] at 3, [1,3] at 1, then "
        f"[3,1] at 0 and at 2. Got {got!r}")
    got = sort_pieces([2, 1], 2)
    assert list(got) == [0], f"Only one piece of 2 fits in 2 ids; got {got!r}. A shorter ending is no piece."


def s60():
    from copies import repeats
    got = repeats([1, 2, 1, 2, 1, 2], 2)
    assert list(got) == [2, 3, 4], f"[1,2] is at 0, 2, 4 and [2,1] at 1, 3. All but the first of each: [2, 3, 4]; got {got!r}"
    got = repeats([9, 9, 8, 7, 9, 9], 2)
    assert list(got) == [4], f"[9, 9] is at 0 and at 4; got {got!r}"
    assert list(repeats([1, 2, 3], 2)) == [], "No piece comes twice."


def s61():
    from copies import cut_repeats
    got = cut_repeats([1, 2, 3, 9, 1, 2, 3], 3)
    assert got == [1, 2, 3, 9], f"[1, 2, 3] comes again at 4: ids 4, 5 and 6 go; got {got!r}"
    got = cut_repeats([5, 5, 5, 5], 2)
    assert got == [5], f"[5, 5] at 1 and at 2 were there before: 1, 2 and 3 go; got {got!r}"


def s62():
    from copies import edits
    for a, b, want in (("kitten", "sitting", 3), ("", "ab", 2), ("ab", "", 2), ("same", "same", 0),
                       (["a", "b", "c"], ["a", "c"], 1), ("ab", "ba", 2)):
        got = edits(a, b)
        why = " Row 0 is 0, 1, ..., len(b): from nothing to b[:j] takes j changes." if not a else (
            " Row i starts with i: from a[:i] to nothing takes i changes." if not b else "")
        assert got == want, f"edits({a!r}, {b!r}) is {want}; got {got!r}.{why}"


def s63():
    from copies import clean_split
    test = ["flights from canada to basel in may"]
    line = "flights from usa to basel in april"
    assert clean_split([line], test) == [line], "2 changes in 7 words: 5/7 alike, not more than 0.9. It stays."
    assert clean_split([line], test, 0.7) == [], "5/7 is more than 0.7: it goes."
    nine = "a b c d e f g h i"
    assert clean_split([nine + " j"], [nine], 0.895) == [], (
        "One word more in 10: 0.9 alike, more than 0.895. Divide by the LONGER one, not by 9.")
    assert clean_split([nine], [nine + " j"], 0.895) == [], (
        "A training line of 9 words and a test line of 10: divide by the longer one, whichever it is.")
    assert clean_split(["mia has the red kite."], ["mia has the red kites."]) == ["mia has the red kite."], (
        "1 of 5 words differs: 0.8 alike, it stays. Compare words (line.split()), not characters.")
    assert clean_split([""], ["a b"]) == [""] and clean_split([""], [""]) == [], (
        "An empty line is 0 alike with 'a b', and the same as an empty test line.")
    ten = "a b c d e f g h i j"
    assert clean_split(["a b c d e f g h i x"], [ten]) == ["a b c d e f g h i x"], (
        "1 change in 10 words is exactly 0.9 alike, not more. It stays.")
    lines = ["mia has the kite.", "a b c d e f g h i j", "leo is here."]
    got = clean_split(lines, [ten, "nothing like it"])
    assert got == [lines[0], lines[2]], f"The same line as one in the test goes, the others stay in order; got {got!r}"


# --- judge.py -------------------------------------------------------------------

def s64():
    from judge import features
    got = features("a b c")
    assert list(got) == ["a", "b", "c", "a b", "b c"], f"Words first, then neighbours; got {got!r}"
    assert list(features("")) == [] and list(features("one")) == ["one"], "No words, no features."


def s65():
    import math
    from judge import grade
    got = grade({"a": 2.0, "z": 9.0}, ["a", "b"])
    assert abs(got - 1 / (1 + math.exp(-1.0))) < 1e-12, (
        f"Mean of 2 (a) and 0 (b, unknown) is 1, and sigmoid(1) is 0.731; got {got!r}. "
        "Only the features of this text count.")
    assert abs(grade({}, []) - 0.5) < 1e-12, "No features: the mean is 0, the grade 0.5."
    got = grade({"lol": -3.0, "a": 1.0}, ["lol", "lol", "a"])
    assert abs(got - 1 / (1 + math.exp(5 / 3))) < 1e-12, (
        f"'lol' is there twice, so it counts twice: (-3 - 3 + 1) / 3; got {got!r}")


def s66():
    from judge import nudge
    weights = {}
    assert nudge(weights, ["a", "a", "b"], 1, 3.0) is None, "Change the dict you are given, and return nothing."
    assert weights == {"a": 1.0, "b": 0.5}, (
        f"The grade was 0.5, the miss 1 - 0.5. Each feature gets lr * miss / 3 = 0.5, and 'a' comes "
        f"twice. Compute the miss once, before any weight changes. Got {weights!r}")
    nudge(weights, ["a"], 0, 1.0)
    assert weights["a"] < 1.0, "If the text is bad (0), its weights go down."


def s67():
    from judge import features, nudge, study
    graded = [("a b", 1), ("c d", 0), ("a c", 1)]
    want = {}
    for _ in range(3):
        for text, good in graded:
            nudge(want, features(text), good, 2.0)
    assert study(graded, 1, 1.0) != study(graded, 1, 2.0), "Pass lr on to nudge."
    got = study(graded, 3, 2.0)
    assert got == want, f"Read every pair, in order, 3 times, nudging the same weights; got {got!r}"
    assert study(graded, 1, 2.0) is not study(graded, 1, 2.0), "Each call starts with new, empty weights."
    assert study(graded, 0, 2.0) == {}, "0 rounds: empty weights."


def s68():
    from judge import f1
    got = f1([1, 1, 1, 0, 0], [1, 1, 0, 1, 0])
    assert abs(got - 2 / 3) < 1e-12, f"2 hits, 3 good, 3 called good: 4 / 6; got {got!r}"
    try:
        nothing = f1([0, 0], [0, 0])
    except ZeroDivisionError:
        raise AssertionError("Nothing good, nothing called good: both sums are 0. Return 0, do not divide.")
    assert nothing == 0, "Nothing good, nothing called good: 0."
    assert f1([1, 0], [1, 0]) == 1, "All right: 1."
    got = f1([1, 0], [1, 1])
    assert abs(got - 2 / 3) < 1e-12, f"1 hit, 1 good, 2 called good: 2 / 3; got {got!r}"


def s69():
    from judge import best
    got = best(list("abcd"), [0.1, 0.9, 0.5, 0.9], 0.5)
    assert list(got) == ["b", "d"], f"Half of 4 is 2: b and d have the best grades; got {got!r}"
    got = best(list("abc"), [0.8, 0.1, 0.9], 0.67)
    assert list(got) == ["a", "c"], f"0.67 * 3 is 2.01, so 2, in their old order; got {got!r}"
    got = best(list("abc"), [0.5, 0.5, 0.5], 0.4)
    assert list(got) == ["a"], f"Equal grades: the earlier one wins; got {got!r}"
    got = best(list("abc"), [0.1, 0.9, 0.5], 0.5)
    assert list(got) == ["b"], f"0.5 * 3 is 1.5: int() makes it 1; got {got!r}"


# --- refine.py ------------------------------------------------------------------

def s70():
    from clean import tidy
    from copies import clean_split, drop_copies
    from judge import best, features, grade
    from refine import refine
    from web import Page, pages
    import corpus
    test = corpus.VAL_TEXT.splitlines()
    found = pages()[:120] + [Page("x", "answers", "Home\n" + "\n".join(test[:8]))]
    weights = {"has": 1.0, "still": 2.0, "lol": -3.0, "Home": -9.0}
    tidied = [p for p in found if tidy(p.text)]
    top = max(tidied, key=lambda p: grade(weights, features(tidy(p.text))))
    found.append(top._replace(dump="x", url="again"))            # last year's page, in a new dump
    def way(first_best=False, forget=True, limit=0.9):
        pages = [p._replace(text=tidy(p.text)) for p in found if tidy(p.text)]
        keep = lambda ps: best(ps, [grade(weights, features(p.text)) for p in ps], 0.5)
        pages = drop_copies(keep(pages), forget) if first_best else keep(drop_copies(pages, forget))
        return "\n".join(clean_split([line for p in pages for line in p.text.split("\n")], test, limit))
    got = refine(found, weights, 0.5, test)
    assert isinstance(got, str), f"Return one text; got {type(got).__name__}"
    for wrong, why in ((way(first_best=True), "Drop copies BEFORE the judge, as FineWeb and DCLM do."),
                       (way(forget=False), "drop_copies with its default: a new filter for each dump."),
                       (way(limit=0.5), "clean_split with its default limit, 0.9.")):
        assert got != wrong or wrong == way(), why
    assert got == way(), (
        "Tidy, drop the copies, keep the best half by grade, then remove the lines near the test, "
        "in this order. Your text is different.")


def s71():
    from engine import Config, init_params
    from refine import try_out
    from train import evaluate, train
    ids = [(i * 7) % 40 for i in range(300)]
    test = [(i * 5) % 40 for i in range(120)]
    want = []
    for seed in (3, 4):
        cfg = Config(vocab=40, context=8)
        params = init_params(cfg, seed)
        train(params, cfg, ids, 4, seed=seed)
        want.append(evaluate(params, cfg, test, cfg.context))
    got = try_out(ids, test, Config(vocab=40, context=8), 4, (3, 4))
    assert abs(got - sum(want) / 2) < 1e-9, (
        f"With seeds 3 and 4, the mean loss is {sum(want) / 2:.6f}; got {got!r}. Each seed gives "
        "init_params and train their seed, and every model starts new.")


# --- heads.py -------------------------------------------------------------------

def _heads_weights(kind, seed=0, **more):
    from engine import Config
    from heads import weights
    return weights(Config(vocab=11, width=8, heads=4, layers=1), kind, seed=seed, **more)["blocks"][0]


def _masked(q, k, v, hide):
    """Plain attention on arrays (.., T, S), with True in `hide` where a query may not look."""
    import numpy as np
    s = np.where(hide, -np.inf, q @ np.swapaxes(k, -1, -2) / np.sqrt(q.shape[-1]))
    p = np.exp(s - s.max(-1, keepdims=True))
    return p / p.sum(-1, keepdims=True) @ v


def _spin(a, start=0):
    import numpy as np
    size = a.shape[-1]
    turn = np.arange(start, start + a.shape[-2])[:, None] * 10000.0 ** (-np.arange(0, size, 2) / size)
    z = (a[..., 0::2] + 1j * a[..., 1::2]) * np.exp(1j * turn)
    return np.stack([z.real, z.imag], -1).reshape(a.shape)


def _split(a, heads):
    B, T, C = a.shape
    return a.reshape(B, T, heads, C // heads).transpose(0, 2, 1, 3)


def _merge(a):
    B, H, T, S = a.shape
    return a.transpose(0, 2, 1, 3).reshape(B, T, H * S)


def s72():
    import numpy as np
    from heads import repeat_heads
    k = _tensor((1, 2, 3, 2), 1)
    got = repeat_heads(k, 4)
    assert _shape(got) == (1, 4, 3, 2), f"2 key heads for 4 query heads: (1, 4, 3, 2); got {_shape(got)}"
    assert _same(got, k.data[:, [0, 0, 1, 1]]), (
        "Heads 0 and 1 use key head 0, heads 2 and 3 use key head 1. [0, 1, 0, 1] is np.tile; "
        "you want np.repeat's order.")
    assert _same(repeat_heads(k, 2), k.data), "With as many key heads as query heads, nothing changes."
    problem = _learns(lambda: repeat_heads(k, 4), k)
    assert not problem, problem


def s73():
    import numpy as np
    from heads import grouped_attention
    x = _tensor((2, 5, 8), 6)
    for kind, groups in (("mha", 4), ("gqa", 2), ("mqa", 1)):
        w = _heads_weights(kind, groups=2)
        got = grouped_attention(x, w, 4)
        assert _shape(got) == (2, 5, 8), f"{kind}: the output keeps the shape (2, 5, 8); got {_shape(got)}"
        full = dict(w)
        index = np.concatenate([np.arange(2) + 2 * (h // (4 // groups)) for h in range(4)])
        full["key"], full["value"] = (type(w["key"])(w[n].data[:, index]) for n in ("key", "value"))
        assert _same(got, _reference_self_attention(x.data, full, 4)), (
            f"{kind} with {groups} key heads: the values are off. Work out how many key heads "
            "there are from w['key'], split keys and values into that many, then repeat them.")
    w = _heads_weights("gqa", groups=2)
    problem = _learns(lambda: grouped_attention(x, w, 4), x, w["key"], w["value"])
    assert not problem, problem


def s74():
    import numpy as np
    from heads import mean_pool
    rng = np.random.default_rng(3)
    w = {n: rng.normal(size=(8, 8)) for n in ("query", "key", "value", "out")}
    got = mean_pool(w, 4, 2)
    want = lambda a: np.concatenate([(a[:, 0:2] + a[:, 2:4]) / 2, (a[:, 4:6] + a[:, 6:8]) / 2], 1)
    for name in ("key", "value"):
        assert np.shape(got[name]) == (8, 4), f"4 heads of 2 into 2 groups: {name} is (8, 4); got {np.shape(got[name])}"
        assert np.allclose(got[name], want(w[name])), (
            f"{name}: group 0 is the mean of heads 0 and 1 (columns 0-3), group 1 of heads 2 and 3.")
    assert got["query"] is w["query"] and got["out"] is w["out"], "Queries and output stay as they are."
    assert w["key"].shape == (8, 8), "Return a new dict; do not change the old one."
    assert np.allclose(mean_pool(w, 4, 4)["key"], w["key"]), "As many groups as heads: nothing changes."


def s75():
    import numpy as np
    from heads import latent
    x, w = _tensor((2, 5, 8), 7), _heads_weights("mla", latent=6, turn=4)
    w["latent_norm"].data = np.linspace(0.5, 1.5, 6)
    c, turned = latent(x, w)
    raw = x.data @ w["compress"].data
    want = raw / np.sqrt((raw ** 2).mean(-1, keepdims=True) + 1e-6) * w["latent_norm"].data
    assert _shape(c) == (2, 5, 6) and _same(c, want), "The latent is rmsnorm(x @ w['compress'], w['latent_norm'])."
    assert _shape(turned) == (2, 1, 5, 4), (
        f"The turned key is ONE head for everybody: (B, 1, T, 4); got {_shape(turned)}")
    assert _same(turned, _spin((x.data @ w["key_turn"].data)[:, None])), "Turn x @ w['key_turn'] with rope."
    problem = _learns(lambda: latent(x, w)[0], x, w["compress"])
    assert not problem, problem


def s76():
    import numpy as np
    from heads import latent_attention
    x, w = _tensor((2, 5, 8), 8), _heads_weights("mla", latent=6, turn=4)
    got = latent_attention(x, w, 4)
    raw = x.data @ w["compress"].data
    c = raw / np.sqrt((raw ** 2).mean(-1, keepdims=True) + 1e-6)
    turned = _spin((x.data @ w["key_turn"].data)[:, None])
    q = np.concatenate([_split(x.data @ w["query"].data, 4), _spin(_split(x.data @ w["query_turn"].data, 4))], -1)
    k = np.concatenate([_split(c @ w["up_key"].data, 4), np.repeat(turned, 4, 1)], -1)
    hide = np.triu(np.ones((5, 5), bool), 1)
    want = _merge(_masked(q, k, _split(c @ w["up_value"].data, 4), hide)) @ w["out"].data
    assert _shape(got) == (2, 5, 8), f"The output keeps the shape (2, 5, 8); got {_shape(got)}"
    assert _same(got, want), (
        "The values are off. Each head's score is q . k (from the latent) plus q_turned . turned "
        "(shared), divided by sqrt(2 + 4): the sizes of both parts. Values are not turned.")
    problem = _learns(lambda: latent_attention(x, w, 4), x, w["up_key"], w["key_turn"], w["query_turn"])
    assert not problem, problem


def s77():
    import numpy as np
    from heads import absorb
    rng = np.random.default_rng(4)
    q, up_key, c = rng.normal(size=(2, 3, 5, 4)), rng.normal(size=(6, 12)), rng.normal(size=(2, 7, 6))
    got = absorb(q, up_key, 3)
    assert np.shape(got) == (2, 3, 5, 6), f"(B, H, T, S) -> (B, H, T, L): (2, 3, 5, 6); got {np.shape(got)}"
    k = np.stack([c @ up_key[:, h * 4:(h + 1) * 4] for h in range(3)], 1)
    assert np.allclose(got @ np.swapaxes(c, -1, -2)[:, None], q @ np.swapaxes(k, -1, -2)), (
        "absorb(q) @ latent.T must equal q @ k.T, where head h's k is latent @ up_key[:, 4h:4h + 4].")


def _index(x, w):
    import numpy as np
    B, T, _ = x.shape
    k, weight = x @ w["index_key"], x @ w["index_weight"]
    q = (x @ w["index_query"]).reshape(B, T, weight.shape[-1], k.shape[-1])
    out = np.zeros((B, T, T))
    for b in range(B):
        for t in range(T):
            for s in range(T):
                out[b, t, s] = sum(weight[b, t, j] * max(0.0, q[b, t, j] @ k[b, s]) for j in range(weight.shape[-1]))
    return out


def s78():
    import numpy as np
    from heads import index_scores
    w = {n: t.data for n, t in _heads_weights("dsa").items()}
    x = _tensor((2, 5, 8), 9).data
    got = index_scores(x, w)
    assert np.shape(got) == (2, 5, 5), f"One score for each query and key: (2, 5, 5); got {np.shape(got)}"
    assert np.allclose(got, _index(x, w)), (
        "4 index heads of 8: relu of each head's dot product FIRST, then weigh the heads and add. "
        "The key has no heads.")


def s79():
    import numpy as np
    from heads import keep_best
    scores = np.array([[[0, 9, 9, 9], [5, 1, 9, 9], [1, 3, 2, 9], [4, 4, 1, 4]]], dtype=float)
    got = keep_best(scores, 2)
    want = np.array([[[0, 1, 1, 1], [0, 0, 1, 1], [1, 0, 0, 1], [0, 0, 1, 1]]], dtype=bool)
    assert np.shape(got) == (1, 4, 4) and np.array_equal(got, want), (
        f"True where a query may NOT look. Query 0 sees only key 0. Query 2 keeps 3 and 2, its best "
        f"two of the past. Query 3: three keys score 4, the two earliest win. Got\n{np.asarray(got, int)}")
    assert not keep_best(scores, 4)[0][np.tril_indices(4)].any(), "With k = 4, every past key stays."


def s80():
    import numpy as np
    from heads import sparse_attention
    from model import self_attention
    x, w = _tensor((2, 6, 8), 10), _heads_weights("dsa")
    assert _same(sparse_attention(x, w, 4, 6), self_attention(x, w, 4).data), (
        "With k as large as the text, this is plain self_attention.")
    got = sparse_attention(x, w, 4, 2)
    index = _index(x.data, {n: t.data for n, t in w.items()})
    future = np.triu(np.ones((6, 6), bool), 1)
    hide = np.ones((2, 6, 6), bool)
    for b in range(2):
        for i in range(6):
            past = sorted(range(i + 1), key=lambda j: (-index[b, i, j], j))[:2]
            hide[b, i, past] = False
    q, k, v = (_split(x.data @ w[n].data, 4) for n in ("query", "key", "value"))
    want = _merge(_masked(_spin(q), _spin(k), v, hide[:, None] | future)) @ w["out"].data
    assert _same(got, want), (
        "With k = 2 the values are off. Every head of a token looks at the same 2 keys: those "
        "its indexer likes best. The indexer reads x.data, and the mask goes in before the softmax.")


def s81():
    import numpy as np
    from heads import window_mask
    got = window_mask(3, 5, 2)
    want = np.array([[1, 0, 0, 1, 1], [1, 1, 0, 0, 1], [1, 1, 1, 0, 0]], dtype=bool)
    assert np.array_equal(got, want), (
        f"3 newest queries (positions 2, 3, 4) of 5 keys, width 2: each sees itself and one before. "
        f"Got\n{np.asarray(got, int)}")
    from engine import causal_mask
    assert np.array_equal(window_mask(4, 4, 9), causal_mask(4, 4)), "A wide window is the causal mask."
    assert np.array_equal(window_mask(3, 3, 1), ~np.eye(3, dtype=bool)), "Width 1: each token sees only itself."


def s82():
    import numpy as np
    from heads import window_attention
    from model import self_attention
    x, w = _tensor((2, 6, 8), 11), _weights()
    assert _same(window_attention(x, w, 2, 6), self_attention(x, w, 2).data), "A window of 6 on 6 tokens is plain attention."
    got = window_attention(x, w, 2, 1)
    assert _same(got, (x.data @ w["value"].data) @ w["out"].data), (
        "With width 1, a token sees only itself, so it gets its own value.")
    problem = _learns(lambda: window_attention(x, w, 2, 3), x, w["query"])
    assert not problem, problem


def _tile(q, k, v, first_q, first_k):
    import numpy as np
    late = np.arange(first_k, first_k + len(k)) > np.arange(first_q, first_q + len(q))[:, None]
    s = np.where(late, -np.inf, q @ k.T / np.sqrt(q.shape[-1]))
    m = s.max(-1, keepdims=True)
    p = np.exp(s - m)
    return m, p.sum(-1, keepdims=True), p @ v


def s83():
    import numpy as np
    from heads import tile
    rng = np.random.default_rng(5)
    q, k, v = rng.normal(size=(3, 4)), rng.normal(size=(2, 4)), rng.normal(size=(2, 5))
    for first_q, first_k, why in ((5, 0, "all keys are older"), (3, 3, "keys at 3 and 4, queries at 3 to 5")):
        got = tile(q, k, v, first_q, first_k)
        want = _tile(q, k, v, first_q, first_k)
        assert isinstance(got, tuple) and len(got) == 3, "Return (m, l, o)."
        for name, a, b in zip("mlo", got, want):
            assert np.shape(a) == np.shape(b) and np.allclose(a, b), (
                f"{why}: {name} should be {np.round(b, 3).tolist()}; got {np.round(a, 3).tolist()}. "
                "m and l keep their last axis: (queries, 1).")


def s84():
    import numpy as np
    from heads import merge
    rng = np.random.default_rng(6)
    q, k, v = rng.normal(size=(3, 4)), rng.normal(size=(6, 4)) * 3, rng.normal(size=(6, 2))
    whole = _tile(q, k, v, 10, 0)
    a, b = _tile(q, k[:2], v[:2], 10, 0), _tile(q, k[2:], v[2:], 10, 2)
    for x, y in ((a, b), (b, a)):
        got = merge(x, y)
        for name, g, w in zip("mlo", got, whole):
            assert np.allclose(g, w), (
                f"{name} is off. Both sums must be measured from the same best score: multiply each "
                "by exp(its m - the new m) before you add.")


def s85():
    import numpy as np
    import heads
    from engine import causal_mask
    rng = np.random.default_rng(7)
    q, k, v = rng.normal(size=(10, 4)), rng.normal(size=(10, 4)), rng.normal(size=(10, 3))
    want = _masked(q, k, v, causal_mask(10, 10))
    real, calls = heads.tile, []
    heads.tile = lambda q, k, v, a, b: (calls.append((len(q), len(k), a, b)), real(q, k, v, a, b))[1]
    try:
        for size in (1, 3, 4, 10):
            calls.clear()
            got = heads.tiled(q, k, v, size)
            assert np.shape(got) == (10, 3) and np.allclose(got, want), (
                f"Tiles of {size}: the result is not causal attention. Divide by l only at the end.")
            assert all(a <= size and b <= size for a, b, _, _ in calls), f"A tile was larger than {size} x {size}: {calls}"
            tiles = sum(i // size + 1 for i in range(0, 10, size))
            assert len(calls) == tiles, (
                f"Tiles of {size}: {tiles} tiles are needed, those on or below the diagonal; you computed "
                f"{len(calls)}. A tile of keys that all come after the queries is not needed.")
    finally:
        heads.tile = real


def s86():
    import numpy as np
    from heads import forward_with
    from model import self_attention
    cfg, params = _tiny()
    ids = np.array([[1, 2, 3, 4]])
    got = forward_with(params, cfg, ids, self_attention)
    assert _same(got, _reference_forward(params, cfg, ids)), "With self_attention it must be model.forward."
    seen = []

    def spy(y, w, heads):
        seen.append((id(w), heads))
        return self_attention(y, w, heads)
    forward_with(params, cfg, ids, spy)
    assert seen == [(id(w), cfg.heads) for w in params["blocks"]], (
        "Each block must call attention with ITS OWN weights. A lambda in a loop sees the last w, "
        "unless you give it w=w.")


# --- tune.py --------------------------------------------------------------------

def _log_softmax(a):
    import numpy as np
    top = a - a.max(-1, keepdims=True)
    return top - np.log(np.exp(top).sum(-1, keepdims=True))


def _ref_logprobs(params, cfg, x, y):
    import numpy as np
    logp = _log_softmax(_reference_forward(params, cfg, x))
    return np.take_along_axis(logp, y[..., None], -1)[..., 0]


def _ref_batch(pairs):
    import numpy as np
    rows = [(p + a, [0] * len(p) + [1] * len(a)) for p, a in pairs]
    width = max(len(ids) for ids, _ in rows) - 1
    fill = lambda xs: xs + [0] * (width - len(xs))
    x = np.array([fill(ids[:-1]) for ids, _ in rows])
    y = np.array([fill(ids[1:]) for ids, _ in rows])
    m = np.array([fill(mask[1:]) for _, mask in rows])
    return x, y, m


def _copy(params):
    import copy
    return copy.deepcopy(params)


def _flat(params):
    import numpy as np
    from engine import leaves
    return np.concatenate([t.data.reshape(-1) for _, t in leaves(params)])


def s87():
    from tune import join
    prompt, answer = [4, 5], [6, 7, 8]
    got = join(prompt, answer)
    assert isinstance(got, tuple) and len(got) == 2, f"Return (ids, mask); got {got!r}"
    ids, mask = got
    assert list(ids) == [4, 5, 6, 7, 8], f"The prompt, then the answer; got {ids!r}"
    assert list(mask) == [0, 0, 1, 1, 1], f"0 for each prompt token, 1 for each answer token; got {mask!r}"
    assert prompt == [4, 5] and answer == [6, 7, 8], "Make a new list: the prompt list must not change."
    assert list(join([1], [])[1]) == [0], "No answer: nothing to learn, all 0."


def s88():
    from tune import shift
    got = shift([5, 6, 7, 8], [0, 0, 1, 1])
    assert isinstance(got, tuple) and len(got) == 3, f"Return (inputs, targets, mask); got {got!r}"
    x, y, m = got
    assert list(x) == [5, 6, 7] and list(y) == [6, 7, 8], (
        f"Each input is followed by its target: inputs [5, 6, 7], targets [6, 7, 8]; got {x!r}, {y!r}")
    assert list(m) == [0, 1, 1], (
        f"The mask belongs to the TARGET: 6 is prompt (0), 7 and 8 are answer (1). Got {m!r}")


def s89():
    import numpy as np
    from tune import pad
    got = pad([([1, 2, 3], [2, 3, 4], [0, 1, 1]), ([5], [6], [1])])
    assert isinstance(got, tuple) and len(got) == 3, f"Return three arrays; got {type(got).__name__}"
    x, y, m = got
    for name, a, want in (("inputs", x, [[1, 2, 3], [5, 0, 0]]), ("targets", y, [[2, 3, 4], [6, 0, 0]]),
                          ("mask", m, [[0, 1, 1], [1, 0, 0]])):
        assert isinstance(a, np.ndarray) and a.dtype.kind in "iu", f"{name}: an int array, not {type(a).__name__}"
        assert a.tolist() == want, f"{name} should be {want}; got {a.tolist()}. Pad with 0 at the END."


def s90():
    import numpy as np
    from tune import token_logprobs
    logits, y = _tensor((2, 3, 5), 30), np.array([[0, 4, 2], [1, 1, 3]])
    got = token_logprobs(logits, y)
    want = np.take_along_axis(_log_softmax(logits.data), y[..., None], -1)[..., 0]
    assert _shape(got) == (2, 3), f"One number per target: (2, 3); got {_shape(got)}"
    assert _same(got, want), "The values are off: log_softmax over the last axis, then pick each target's entry."
    problem = _learns(lambda: token_logprobs(logits, y), logits)
    assert not problem, problem


def s91():
    import numpy as np
    from tune import masked_loss
    logits, y = _tensor((2, 3, 5), 31), np.array([[0, 4, 2], [1, 1, 3]])
    m = np.array([[0, 1, 1], [1, 0, 0]])
    lp = np.take_along_axis(_log_softmax(logits.data), y[..., None], -1)[..., 0]
    got = masked_loss(logits, y, m)
    want = -(lp * m).sum() / 3
    assert _same(got, want), (
        f"-(sum of log p where the mask is 1) / 3, the count of 1s: {want:.5f}; got "
        f"{float(getattr(got, 'data', got)):.5f}. Divide by the mask's sum, not by all 6 tokens.")
    problem = _learns(lambda: masked_loss(logits, y, m), logits)
    assert not problem, problem


def s92():
    import numpy as np
    from engine import leaves
    from model import forward
    from train import cross_entropy, new_state, train_step
    from tune import apply
    cfg, params = _tiny()
    x, y = np.array([[1, 2, 3, 4]]), np.array([[2, 3, 4, 5]])
    mine, theirs = _copy(params), _copy(params)
    s1, s2 = new_state(mine), new_state(theirs)
    for _ in range(2):
        got = apply(mine, s1, cross_entropy(forward(mine, cfg, x), y), 0.05)
        want = train_step(theirs, cfg, s2, x, y, 0.05)
    assert isinstance(got, float) and abs(got - want) < 1e-12, f"Return the loss as a float: {want:.6f}; got {got!r}"
    assert s1["t"] == 2, f"state['t'] counts the steps: 2; got {s1['t']}"
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "Two steps of apply must give the weights of two train_steps: backward, clip at 1, Adam, decay 0.01.")
    assert all(t.grad is None for _, t in leaves(mine)), "Set every .grad back to None, or the next step adds to it."
    only = _copy(params)
    try:
        apply(only, new_state(only), (only["norm"] * 1.0).sum(), 0.05)
    except TypeError:
        raise AssertionError("A weight the loss never touched has .grad None. Use zeros of its shape.")
    assert np.allclose(only["embed"].data, params["embed"].data * (1 - 0.05 * 0.01)), (
        "A weight the loss never touched has no .grad: treat it as zeros. It only decays.")


def s93():
    from tune import batch_of
    got = batch_of([([1, 2], [3, 4]), ([5], [6])])
    want = _ref_batch([([1, 2], [3, 4]), ([5], [6])])
    assert isinstance(got, tuple) and len(got) == 3, f"Return (inputs, targets, mask); got {got!r}"
    for name, a, b in zip(("inputs", "targets", "mask"), got, want):
        assert a.tolist() == b.tolist(), f"{name} should be {b.tolist()}; got {a.tolist()}. join, shift, then pad."


def s94():
    from random import Random
    import numpy as np
    from model import forward
    from train import new_state
    from tune import apply, batch_of, masked_loss, sft
    cfg, params = _tiny()
    pairs = [([1, 2], [3, 4]), ([5], [6, 2]), ([7, 8, 9], [1])]
    mine, theirs = _copy(params), _copy(params)
    got = sft(mine, cfg, pairs, 3, lr=0.05, size=2, seed=4)
    rng, state, want = Random(4), new_state(theirs), []
    for _ in range(3):
        x, y, m = batch_of([rng.choice(pairs) for _ in range(2)])
        want.append(apply(theirs, state, masked_loss(forward(theirs, cfg, x), y, m), 0.05))
    assert isinstance(got, list) and np.allclose(got, want), f"The losses of the 3 steps should be {np.round(want, 4).tolist()}; got {got!r}"
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "The weights differ: one Adam state for all steps, `size` pairs drawn with rng.choice, in order.")


def _answers(table):
    """A pretend next_logits: the next token is table[(prompt, so far)], else 0."""
    def next_logits(params, cfg, ids):
        scores = [0.0] * 11
        scores[table.get(tuple(ids), 0)] = 1.0
        return scores
    return next_logits


def _patched(module, name, value, run):
    import importlib
    mod = importlib.import_module(module)
    old = getattr(mod, name)
    setattr(mod, name, value)
    try:
        return run()
    finally:
        setattr(mod, name, old)


def s95():
    import generate
    import tune
    table = {(1,): 5, (1, 5): 6, (1, 5, 6): 2, (3,): 7}
    fake = _answers(table)
    run = lambda prompt, most=4: _patched("generate", "next_logits", fake,
                                          lambda: _patched("tune", "next_logits", fake,
                                                           lambda: tune.reply(None, None, prompt, 2, most)))
    got = run([1])
    assert list(got) == [5, 6, 2], f"The best token each time, and stop after the stop token 2: [5, 6, 2]; got {got!r}"
    got = run([3])
    assert list(got) == [7, 0, 0, 0], f"No stop token comes: stop at `most`, 4 tokens; got {got!r}"
    got = run([1], most=2)
    assert list(got) == [5, 6], f"most=2: two tokens at most; got {got!r}"
    assert generate.next_logits is not fake


def s96():
    import tune
    said = {(1,): [4, 2], (2,): [5, 2], (3,): [9]}
    fake = lambda params, cfg, prompt, stop, most=4: said[tuple(prompt)]
    pairs = [([1], [4, 2]), ([2], [5]), ([3], [9])]
    got = _patched("tune", "reply", fake, lambda: tune.accuracy(None, None, pairs, 2))
    assert abs(got - 2 / 3) < 1e-12, (
        f"[4, 2] is right; [5, 2] is not [5]; [9] is right: 2 of 3. Compare the whole answer; got {got!r}")


# --- prefer.py ------------------------------------------------------------------

def s97():
    import numpy as np
    from prefer import seq_logprob
    cfg, params = _tiny()
    pairs = [([1, 2], [3, 4]), ([5], [6])]
    got = seq_logprob(params, cfg, pairs)
    x, y, m = _ref_batch(pairs)
    want = (_ref_logprobs(params, cfg, x, y) * m).sum(1)
    assert _shape(got) == (2,), f"One number per answer: (2,); got {_shape(got)}"
    assert _same(got, want), (
        "The sum of log p over the ANSWER tokens only: the prompt and the padding do not count.")
    problem = _learns(lambda: seq_logprob(params, cfg, pairs), params["embed"])
    assert not problem, problem


def s98():
    import numpy as np
    from prefer import bradley_terry
    good, bad = _tensor((4,), 32), _tensor((4,), 33)
    got = bradley_terry(good, bad)
    want = np.log1p(np.exp(-(good.data - bad.data))).mean()
    assert _same(got, want), f"Mean of -log sigmoid(good - bad): {want:.5f}; got {float(getattr(got, 'data', got)):.5f}"
    from engine import Tensor
    assert float(bradley_terry(Tensor([9.0]), Tensor([0.0])).data) < 0.001, "When good scores far higher, the loss is near 0."
    problem = _learns(lambda: bradley_terry(good, bad), good, bad)
    assert not problem, problem


def s99():
    import numpy as np
    from prefer import dpo_loss
    chosen, rejected = _tensor((3,), 34), _tensor((3,), 35)
    ref_c, ref_r = np.array([0.5, -1.0, 0.2]), np.array([0.1, 0.3, -0.4])
    got = dpo_loss(chosen, rejected, ref_c, ref_r, 0.5)
    margin = 0.5 * ((chosen.data - ref_c) - (rejected.data - ref_r))
    want = np.log1p(np.exp(-margin)).mean()
    assert _same(got, want), (
        f"The reward of an answer is beta * (log pi - log pi_ref). Then Bradley-Terry: {want:.5f}; "
        f"got {float(getattr(got, 'data', got)):.5f}")
    problem = _learns(lambda: dpo_loss(chosen, rejected, ref_c, ref_r, 0.5), chosen, rejected)
    assert not problem, problem


def s100():
    import prefer
    said = {(1,): [4, 2], (2,): [7, 2], (3,): [9, 2], (4,): [1]}
    fake = lambda params, cfg, prompt, stop, most=4: said[tuple(prompt)]
    pairs = [([1], [4, 2]), ([2], [5, 2]), ([3], [9, 2]), ([4], [8, 2])]
    got = _patched("prefer", "reply", fake, lambda: prefer.wrong_pairs(None, None, pairs, 2))
    want = [([2], [5, 2], [7, 2]), ([4], [8, 2], [1])]
    assert [tuple(map(list, g)) for g in got] == [tuple(w) for w in want], (
        f"Only the pairs it gets wrong, in order, as (prompt, right answer, its answer): {want}; got {got!r}")


def s101():
    import numpy as np
    from engine import Tensor
    from prefer import with_nll
    loss, chosen = Tensor(0.7), _tensor((3,), 36)
    got = with_nll(loss, chosen, 6, 2.0)
    want = 0.7 - 2.0 * chosen.data.sum() / 6
    assert _same(got, want), (
        f"loss + alpha * (-sum of the chosen log probs / tokens): {want:.5f}; got {float(getattr(got, 'data', got)):.5f}")
    assert _same(with_nll(loss, chosen, 6, 0.0), 0.7), "alpha 0: the loss as it was."
    problem = _learns(lambda: with_nll(loss, chosen, 6, 2.0), chosen)
    assert not problem, problem


def s102():
    from random import Random
    import numpy as np
    from engine import leaves
    from prefer import dpo, dpo_loss, seq_logprob, with_nll
    from train import new_state
    from tune import apply
    cfg, params = _tiny()
    ref = _copy(params)
    triples = [([1, 2], [3, 2], [4, 2]), ([5], [6, 2], [6, 6, 2]), ([7], [8, 2], [9])]
    mine, theirs = _copy(params), _copy(params)
    got = dpo(mine, ref, cfg, triples, 3, lr=0.05, beta=0.5, alpha=0.5, size=2, seed=2)
    rng, state, want = Random(2), new_state(theirs), []
    for _ in range(3):
        some = [rng.choice(triples) for _ in range(2)]
        good, bad = [(p, a) for p, a, _ in some], [(p, s) for p, _, s in some]
        chosen = seq_logprob(theirs, cfg, good)
        loss = dpo_loss(chosen, seq_logprob(theirs, cfg, bad), seq_logprob(ref, cfg, good).data,
                        seq_logprob(ref, cfg, bad).data, 0.5)
        want.append(apply(theirs, state, with_nll(loss, chosen, sum(len(a) for _, a in good), 0.5), 0.05))
    assert np.allclose(_flat(ref), _flat(params)), "ref must never change."
    assert all(t.grad is None for _, t in leaves(ref)), (
        "ref got gradients: take its log probs as arrays (.data). It is fixed, it does not learn.")
    assert isinstance(got, list) and np.allclose(got, want), f"The 3 losses should be {np.round(want, 4).tolist()}; got {got!r}"
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "The weights differ. Each step: `size` triples by rng.choice, chosen and rejected, ref's "
        "as arrays, dpo_loss, with_nll on the chosen with the count of chosen answer tokens, apply.")


# --- reinforce.py ---------------------------------------------------------------

def s103():
    from reinforce import reward
    for prompt, answer, want, why in (("3+4=", "7.", 1.0, "right"), ("12+9=", "21.", 1.0, "two digits"),
                                      ("3+4=", "7", 0.0, "no full stop"), ("3+4=", "8.", 0.0, "wrong"),
                                      ("3+4=", "07.", 0.0, "not the exact text"), ("3+4=", "7..", 0.0, "more after it"),
                                      ("3+4=", " 7.", 0.0, "a space before it")):
        got = reward(prompt, answer)
        assert got == want, f"reward({prompt!r}, {answer!r}) is {want} ({why}); got {got!r}"


def s104():
    from reinforce import advantages
    got = advantages([1, 0, 1, 0, 1, 0, 0, 0])
    want = [1.2910, -0.7746, 1.2910, -0.7746, 1.2910, -0.7746, -0.7746, -0.7746]
    assert len(got) == 8 and all(abs(g - w) < 1e-4 for g, w in zip(got, want)), (
        f"(r - mean) / std, with the std of the whole group (divide by n, not n - 1): "
        f"{[round(w, 2) for w in want]}; got {[round(g, 2) for g in got]}")
    try:
        same = list(advantages([1, 1, 1])), list(advantages([0, 0]))
    except ZeroDivisionError:
        raise AssertionError("All rewards the same: the std is 0. Return all 0, do not divide.")
    assert same == ([0, 0, 0], [0, 0]), (
        "All the same: no answer was better than another. All 0, and no division by 0.")
    assert [round(a, 9) for a in advantages([2, 4])] == [-1, 1], "[2, 4]: mean 3, std 1."


def s105():
    import generate
    import reinforce
    from random import Random
    seen = []

    def fake_sample(logits, rng, temperature=1.0, **_):
        seen.append((rng, temperature))
        return [5, 6, 2, 9][len(seen) - 1] if len(seen) <= 4 else 7
    fake = _answers({})
    rng = Random(0)

    def run(most):
        seen.clear()
        return _patched("reinforce", "sample", fake_sample, lambda: _patched(
            "reinforce", "next_logits", fake, lambda: reinforce.sample_answer(None, None, [1], 2, rng, 0.7, most)))
    got = run(4)
    assert list(got) == [5, 6, 2], f"Draw with sample() until the stop token 2: [5, 6, 2]; got {got!r}"
    assert all(r is rng and t == 0.7 for r, t in seen), "Give sample() the rng and the temperature you were given."
    got = run(2)
    assert list(got) == [5, 6], f"most=2: two tokens at most; got {got!r}"
    assert generate.next_logits is not fake


def s106():
    import numpy as np
    from engine import Tensor
    from reinforce import clipped
    old = np.zeros(4)
    logp = Tensor(np.log([1.5, 0.5, 1.1, 1.5]))
    adv = np.array([1.0, -1.0, 2.0, -1.0])
    got = clipped(logp, old, adv)
    want = [1.2, -0.8, 2.2, -1.5]
    assert _same(got, want, 1e-9), (
        f"ratio 1.5 with A = 1 is cut at 1.2; ratio 0.5 with A = -1 at 0.8; ratio 1.1 stays; "
        f"ratio 1.5 with A = -1 is NOT cut (min keeps the worse). {want}; got "
        f"{np.round(getattr(got, 'data', got), 4).tolist()}")
    grad_at = Tensor(np.log([1.1, 1.5, 1.5]))
    problem = _learns(lambda: clipped(grad_at, np.zeros(3), np.array([1.0, 1.0, -1.0])), grad_at)
    assert not problem, problem


def s107():
    import numpy as np
    from engine import Tensor
    from reinforce import kl
    logp = Tensor([-1.0, -2.0, -0.5])
    ref = np.array([-1.0, -1.0, -2.0])
    got = kl(logp, ref)
    gap = ref - logp.data
    want = np.exp(gap) - gap - 1
    assert _same(got, want), f"e^(ref - logp) - (ref - logp) - 1: {np.round(want, 4).tolist()}; got {np.round(getattr(got, 'data', got), 4).tolist()}"
    assert _same(got.data[0], 0.0) and (got.data >= 0).all(), "It is 0 when they agree, and never below 0."
    problem = _learns(lambda: kl(logp, ref), logp)
    assert not problem, problem


def s108():
    import numpy as np
    from reinforce import grpo_loss
    logp = _tensor((2, 3), 37)
    old, ref = logp.data + 0.05, logp.data - 0.1
    adv = np.array([[1.5], [-0.5]])
    mask = np.array([[1, 1, 0], [1, 0, 0]])
    got = grpo_loss(logp, old, ref, adv, mask, beta=0.1)
    ratio = np.exp(logp.data - old)
    gain = np.minimum(ratio * adv, np.clip(ratio, 0.8, 1.2) * adv)
    gap = ref - logp.data
    gain = (gain - 0.1 * (np.exp(gap) - gap - 1)) * mask
    want = -(gain.sum(1) / mask.sum(1)).mean()
    assert _same(got, want), (
        f"Per answer, the mean over ITS tokens (mask), then the mean over answers, with a minus: "
        f"{want:.6f}; got {float(getattr(got, 'data', got)):.6f}")
    problem = _learns(lambda: grpo_loss(logp, old, ref, adv, mask, beta=0.1), logp)
    assert not problem, problem


def s109():
    import numpy as np
    from reinforce import group_batch
    cfg, params = _tiny()
    ref = _copy(params)
    ref["embed"].data = ref["embed"].data * 1.5
    answers = [[3, 4, 2], [5]]
    got = group_batch(params, ref, cfg, [1, 2], answers)
    assert isinstance(got, tuple) and len(got) == 5, f"Return (x, y, m, old, ref); got {type(got).__name__}"
    x, y, m, old, ref_lp = got
    wx, wy, wm = _ref_batch([([1, 2], a) for a in answers])
    assert x.tolist() == wx.tolist() and y.tolist() == wy.tolist() and m.tolist() == wm.tolist(), (
        "x, y, m: the batch of (prompt, answer) for each answer.")
    for name, a, p in (("old", old, params), ("ref", ref_lp, ref)):
        assert isinstance(a, np.ndarray), f"{name} must be an array (.data): it is fixed, nothing learns through it"
        assert np.allclose(a, _ref_logprobs(p, cfg, wx, wy)), f"{name}: the log probs of {'params' if name == 'old' else 'ref'} for each target."


def s110():
    from random import Random
    import numpy as np
    from model import forward
    from reinforce import advantages, grpo, grpo_loss, group_batch, sample_answer
    from train import new_state
    from tune import apply, token_logprobs
    cfg, params = _tiny()
    ref = _copy(params)
    prompts = [[1, 2], [3], [4, 5]]
    score = lambda prompt, answer: float(answer[0] % 2)
    mine, theirs = _copy(params), _copy(params)
    got = grpo(mine, ref, cfg, prompts, score, 3, 2, group=4, inner=2, lr=0.05, seed=3)
    rng, state, want = Random(3), new_state(theirs), []
    for _ in range(3):
        prompt = rng.choice(prompts)
        answers = [sample_answer(theirs, cfg, prompt, 2, rng) for _ in range(4)]
        rewards = [score(prompt, a) for a in answers]
        x, y, m, old, ref_lp = group_batch(theirs, ref, cfg, prompt, answers)
        adv = np.array(advantages(rewards))[:, None]
        for _ in range(2):
            apply(theirs, state, grpo_loss(token_logprobs(forward(theirs, cfg, x), y), old, ref_lp, adv, m), 0.05)
        want.append(sum(rewards) / 4)
    assert any(0 < w < 1 for w in want), "the check itself needs groups with different rewards"
    assert isinstance(got, list) and np.allclose(got, want), f"The mean reward of each step: {want}; got {got!r}"
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "The weights differ. Each step: rng.choice a prompt, `group` answers with sample_answer and the "
        "same rng, their scores, group_batch ONCE (old stays fixed), then `inner` updates.")
    assert np.allclose(_flat(ref), _flat(params)), "ref must never change."


# --- whole.py -------------------------------------------------------------------

def _merges():
    import corpus
    from tokenizer import train_bpe
    return train_bpe(corpus.TRAIN_TEXT[:3000], 20)


def s111():
    import corpus
    import web
    import whole
    from judge import study
    from refine import refine
    from tokenizer import encode
    merges, test = _merges(), corpus.VAL_TEXT.splitlines()[:5]
    few = web.pages()[:150]
    got = _patched("web", "pages", lambda seed=0: few, lambda: whole.web_ids(merges, test, 0.5))
    want = encode(refine(few, study(web.GRADED), 0.5, test), merges)
    assert list(got) == want, (
        "The ids of refine(web.pages(), study(web.GRADED), share, test), encoded with merges.")


def s112():
    import numpy as np
    from engine import init_params
    from train import train
    from whole import pretrain
    cfg, _ = _tiny()
    ids = [(i * 7) % 11 for i in range(80)]
    got = pretrain(ids, cfg, 3, seed=2)
    want = init_params(cfg, 2)
    train(want, cfg, ids, 3, seed=2)
    assert isinstance(got, dict) and "embed" in got, "Return the weights."
    assert np.allclose(_flat(got), _flat(want)), "New weights with init_params(cfg, seed), then train with the same seed."


def s113():
    from random import Random
    from whole import replay
    ids = list(range(100, 160))
    got = replay(ids, 4, 5, seed=3)
    rng, want = Random(3), []
    for _ in range(4):
        s = rng.randrange(len(ids) - 5 - 1)
        want.append(([ids[s]], ids[s + 1:s + 6]))
    assert [(list(p), list(a)) for p, a in got] == want, (
        f"Each piece: start = rng.randrange(len(ids) - length - 1); prompt [ids[start]], answer the next "
        f"`length` ids. Got {got!r}")
    assert all(len(a) == 5 for _, a in replay(list(range(7)), 20, 5)), "Every answer has exactly `length` ids."


def s114():
    import numpy as np
    import whole
    from tokenizer import encode
    cfg, params = _tiny()
    merges = {}
    sums = [(encode("3+4=", merges), encode("7.", merges))]
    old = [([1], [2, 3])]
    seen = {}

    def fake_sft(p, c, pairs, steps, **_):
        seen["sft"] = (p, list(pairs), steps)
        p["norm"].data = p["norm"].data + 1.0

    def fake_grpo(p, ref, c, prompts, score, steps, stop, **_):
        seen["grpo"] = (p, ref, prompts, score, steps, stop)
        seen["ref_same"] = np.allclose(_flat(ref), _flat(p)) and ref is not p
    before = _flat(params).copy()
    got = _patched("whole", "sft", fake_sft, lambda: _patched(
        "whole", "grpo", fake_grpo, lambda: whole.post_train(params, cfg, sums, merges, 46, 7, 9, old)))
    assert np.allclose(_flat(params), before), "Work on a copy: the pretrained model must stay as it was."
    assert "sft" in seen and seen["sft"][0] is got, "sft the copy you return."
    assert seen["sft"][1] == sums + old and seen["sft"][2] == 7, "sft on the sums AND the replayed pairs, for sft_steps."
    p, ref, prompts, score, steps, stop = seen["grpo"]
    assert p is got and seen["ref_same"], "grpo the same copy, with ref a copy of it made AFTER sft."
    assert [list(q) for q in prompts] == [sums[0][0]] and steps == 9 and stop == 46, (
        "grpo on the prompts of the sums, for rl_steps, with the stop token.")
    try:
        right, wrong = score(sums[0][0], sums[0][1]), score(sums[0][0], encode("8.", merges))
    except (ValueError, TypeError) as error:
        raise AssertionError(f"score(prompt ids, answer ids) must decode both to text for reward(): {error}")
    assert right == 1.0 and wrong == 0.0, "score(prompt ids, answer ids) is reward() of the two, decoded to text."


def s115():
    import numpy as np
    from train import evaluate
    from tune import accuracy
    from whole import scorecard
    cfg, params = _tiny()
    val = [(i * 3) % 11 for i in range(40)]
    sums = [([1, 2], [3, 4]), ([5], [6])]
    got = scorecard(params, cfg, val, sums, 4)
    want = {"loss": evaluate(params, cfg, val, cfg.context), "sums": accuracy(params, cfg, sums, 4)}
    assert isinstance(got, dict) and set(got) == {"loss", "sums"}, f"A dict with 'loss' and 'sums'; got {got!r}"
    assert np.isclose(got["loss"], want["loss"]) and got["sums"] == want["sums"], (
        "loss: evaluate on val with cfg.context; sums: accuracy with the stop token.")


def s116():
    import whole
    calls = []
    fakes = {
        "web_ids": lambda merges, test, share=0.45: calls.append(("web_ids", test)) or [5, 6, 7],
        "pretrain": lambda ids, cfg, steps, seed=0: calls.append(("pretrain", ids, steps)) or "base",
        "replay": lambda ids, count, length, seed=0: calls.append(("replay", ids, count, length)) or ["old"],
        "post_train": lambda p, cfg, sums, merges, stop, a, b, old=(): calls.append(("post", p, a, b, list(old))) or "tuned",
        "scorecard": lambda p, cfg, val, sums, stop: (p, list(val)),
    }

    def run(names):
        if not names:
            return whole.end_to_end("cfg", {}, "ab\ncd", ["sum"], 9, (1, 2, 3), 4)
        return _patched("whole", names[0], fakes[names[0]], lambda: run(names[1:]))
    got = run(list(fakes))
    want_val = [97, 98, 10, 99, 100]
    assert got == (("base", want_val), ("tuned", want_val)), (
        f"Return the scorecards of the pretrained and of the tuned model, on val_text encoded; got {got!r}")
    assert ("web_ids", ["ab", "cd"]) in calls, "web_ids must keep out the lines of val_text."
    assert ("pretrain", [5, 6, 7], 1) in calls, "pretrain on the web ids for steps[0]."
    assert ("replay", [5, 6, 7], 4, 40) in calls, "replay `keep` pieces of 40 tokens of the web ids."
    assert ("post", "base", 2, 3, ["old"]) in calls, "post_train the base, steps[1] and steps[2], with the replayed pairs."


# --- experts.py -----------------------------------------------------------------

def _moe(experts=3):
    import experts as ex
    cfg, _ = _tiny()
    return cfg, ex.weights(cfg, experts, seed=5)


def s117():
    import numpy as np
    from experts import train_on
    from model import forward
    from train import cross_entropy, train
    cfg, params = _tiny()
    ids = [(i * 5 + i // 3) % 11 for i in range(90)]
    mine, theirs = _copy(params), _copy(params)
    got = train_on(mine, cfg, ids, 4, lambda p, x, y: cross_entropy(forward(p, cfg, x), y), lr=0.02, size=3, seed=6)
    want = train(theirs, cfg, ids, 4, lr=0.02, size=3, seed=6)
    assert isinstance(got, list) and np.allclose(got, want), (
        f"With the loss of train(), train_on must give train()'s losses: {np.round(want, 4).tolist()}; got {got!r}")
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "Same losses, other weights: the same starts (Random(seed)), warmup(step, lr, 20), one state, apply.")
    seen = []
    train_on(_copy(params), cfg, ids, 1, lambda p, x, y: seen.append((x, y)) or (p["norm"] * 1.0).sum())
    assert seen and seen[0][0].shape == (8, cfg.context), "loss_of gets (params, x, y): `size` windows of cfg.context."


def s118():
    import numpy as np
    from experts import top_k
    scores = np.array([[[0.1, 0.9, 0.5, 0.2], [3.0, 1.0, 3.0, 2.0]]])
    got = top_k(scores, 2)
    want = [[[False, True, True, False], [True, False, True, False]]]
    assert isinstance(got, np.ndarray) and got.dtype == bool, f"A bool array; got {type(got).__name__}"
    assert got.tolist() == want, f"The 2 best of each token: {want}; got {got.tolist()}. On a tie, the first."
    assert top_k(scores, 1).sum() == 2 and top_k(scores, 4).all(), "Exactly k per token."
    assert top_k(np.array([[[0.0, 2.0, 2.0, 2.0]]]), 2).tolist() == [[[False, True, True, False]]], (
        "On a tie, the first ones: argsort with kind='stable'.")


def s119():
    import numpy as np
    from experts import gates
    logits = _tensor((1, 2, 4), 40)
    chosen = np.array([[[True, False, True, False], [False, False, False, True]]])
    got = gates(logits, chosen)
    e = np.where(chosen, np.exp(logits.data), 0.0)
    want = e / e.sum(-1, keepdims=True)
    assert _same(got, want), (
        f"softmax over the chosen only, 0 elsewhere: {np.round(want, 3).tolist()}; got "
        f"{np.round(getattr(got, 'data', got), 3).tolist()}")
    problem = _learns(lambda: gates(logits, chosen), logits)
    assert not problem, problem


def s120():
    import numpy as np
    import experts as ex
    from model import feedforward
    cfg, params = _moe()
    w = params["blocks"][0]
    x = _tensor((1, 3, cfg.width), 41)
    got = ex.expert(x, w, 2)
    want = feedforward(x, {name: w[name].data[2] for name in ("up", "gate", "down")})
    assert _same(got, want.data), "Expert 2 is feedforward with up[2], gate[2] and down[2]."
    problem = _learns(lambda: ex.expert(x, w, 1), w["up"], x)
    assert not problem, problem


def s121():
    import numpy as np
    import experts as ex
    cfg, params = _moe()
    w = params["blocks"][0]
    x = _tensor((1, 3, cfg.width), 42)
    g = _tensor((1, 3, 3), 43)
    got = ex.mixture(x, w, g)
    want = sum(ex.expert(x, w, e).data * g.data[..., e:e + 1] for e in range(3))
    assert _same(got, want), "Sum over ALL experts of expert(x, w, e) * g[..., e:e + 1]."
    problem = _learns(lambda: ex.mixture(x, w, g), g, w["down"])
    assert not problem, problem


def s122():
    import numpy as np
    from experts import load
    chosen = np.array([[[True, False, False], [True, False, False]], [[False, True, False], [True, False, False]]])
    got = load(chosen)
    assert np.allclose(got, [0.75, 0.25, 0.0]), f"3 of 4 choices went to expert 0: [0.75, 0.25, 0]; got {got!r}"
    two = np.array([[[True, True, False], [True, False, True]]])
    assert np.allclose(load(two), [0.5, 0.25, 0.25]), "With k = 2, divide by all the choices, 4, not by the tokens."


def s123():
    import numpy as np
    from experts import balance_loss, top_k
    logits = _tensor((2, 3, 4), 44)
    chosen = top_k(logits.data, 1)
    got = balance_loss(logits, chosen)
    p = np.exp(logits.data) / np.exp(logits.data).sum(-1, keepdims=True)
    f = chosen.reshape(-1, 4).sum(0) / chosen.sum()
    want = 4 * (p.reshape(-1, 4).mean(0) * f).sum()
    assert _same(got, want), f"E * sum of load * mean probability: {want:.5f}; got {float(getattr(got, 'data', got)):.5f}"
    from engine import Tensor
    even = balance_loss(Tensor(np.zeros((1, 4, 4))), np.eye(4, dtype=bool)[None])
    assert _same(even, 1.0), "Perfectly even: the loss is 1, its smallest."
    problem = _learns(lambda: balance_loss(logits, chosen), logits)
    assert not problem, problem


def s124():
    import numpy as np
    from experts import route
    cfg, params = _moe()
    w = params["blocks"][0]
    x = _tensor((1, 4, cfg.width), 45)
    logits, chosen = route(x, w, 1, np.zeros(3))
    assert _same(logits, x.data @ w["router"].data), "The logits are x @ w['router']."
    best = logits.data.argmax(-1)
    bias = np.zeros(3)
    bias[(best[0, 0] + 1) % 3] = 100.0
    moved_logits, moved = route(x, w, 1, bias)
    assert moved.sum() == 4 and moved[..., (best[0, 0] + 1) % 3].all(), "The choice is made on logits + bias."
    assert _same(moved_logits, logits.data), "The bias moves the choice only: return the logits without it."
    assert isinstance(moved_logits, __import__("engine").Tensor), "The logits stay a Tensor: the router learns through the gates."


def s125():
    import numpy as np
    from experts import nudge
    got = nudge(np.array([0.0, 0.5, 0.0, 0.0]), np.array([0.5, 0.25, 0.25, 0.0]), 0.1)
    assert np.allclose(got, [-0.1, 0.5, 0.0, 0.1]), (
        "Mean share 0.25: above it goes down by rate, below it goes up by rate, exactly at it stays. "
        f"[-0.1, 0.5, 0, 0.1]; got {got!r}")


def s126():
    import numpy as np
    import experts as ex
    from model import embed, rmsnorm, self_attention
    cfg, params = _moe()
    ids = np.array([[1, 4, 2, 7, 3]])
    biases = [np.zeros(3), np.array([0.0, 5.0, 0.0])]
    seen = []
    got = ex.moe_forward(params, cfg, ids, 1, biases, seen)
    x, want_seen = embed(params["embed"], ids), []
    for w, bias in zip(params["blocks"], biases):
        x = x + self_attention(rmsnorm(x, w["norm1"]), w, cfg.heads)
        h = rmsnorm(x, w["norm2"])
        logits, chosen = ex.route(h, w, 1, bias)
        want_seen.append((logits, chosen))
        x = x + ex.mixture(h, w, ex.gates(logits, chosen))
    want = rmsnorm(x, params["norm"]) @ params["embed"].swap()
    assert _shape(got) == (1, 5, 11), f"Scores (1, 5, vocab); got {_shape(got)}"
    assert len(seen) == 2 and all(s[1].tolist() == w[1].tolist() and _same(s[0], w[0].data)
                                  for s, w in zip(seen, want_seen)), (
        "seen gets (logits, chosen) of each layer, in order, with each layer's own bias.")
    assert _same(got, want.data), "Each block: x + attention, then x + the mixture of the normalised x."
    problem = _learns(lambda: ex.moe_forward(params, cfg, ids, 1, biases, []), params["blocks"][1]["router"])
    assert not problem, problem


# --- ahead.py -------------------------------------------------------------------

def _ahead():
    import ahead
    cfg, _ = _tiny()
    return cfg, ahead.weights(cfg, seed=3)


def s127():
    import numpy as np
    from ahead import hidden
    from model import rmsnorm
    cfg, params = _ahead()
    ids = np.array([[1, 2, 3, 4], [5, 6, 7, 8]])
    got = hidden(params, cfg, ids)
    assert _shape(got) == (2, 4, cfg.width), f"(B, T, C) = (2, 4, {cfg.width}); got {_shape(got)}"
    full = rmsnorm(got, params["norm"]) @ params["embed"].swap()
    assert _same(full, _reference_forward(params, cfg, ids)), (
        "rmsnorm(hidden, norm) @ embed.T must be forward(): stop before the final norm, after ALL blocks.")
    problem = _learns(lambda: hidden(params, cfg, ids).sum(), params["blocks"][0]["query"])
    assert not problem, problem


def s128():
    import numpy as np
    from ahead import scores
    cfg, params = _ahead()
    x = _tensor((1, 3, cfg.width), 46)
    got = scores(params, x)
    d = x.data / np.sqrt((x.data ** 2).mean(-1, keepdims=True) + 1e-6) * params["norm"].data
    assert _same(got, d @ params["embed"].data.T), "rmsnorm with params['norm'], then @ embed.T."


def s129():
    import numpy as np
    from ahead import look_ahead
    from model import block, embed, rmsnorm, self_attention
    cfg, params = _ahead()
    params["ahead"][0]["norm_h"].data = np.linspace(0.5, 1.5, cfg.width)
    params["ahead"][0]["norm_t"].data = np.linspace(2.0, 0.2, cfg.width)
    h, nxt = _tensor((1, 3, cfg.width), 47), np.array([[4, 5, 6]])
    got = look_ahead(params, cfg, h, nxt)
    w = params["ahead"][0]
    mixed = (rmsnorm(h, w["norm_h"]) @ w["from_hidden"]
             + rmsnorm(embed(params["embed"], nxt), w["norm_t"]) @ w["from_token"])
    want = block(mixed, w, lambda y: self_attention(y, w, cfg.heads))
    assert _shape(got) == (1, 3, cfg.width), f"(1, 3, C); got {_shape(got)}"
    assert _same(got, want.data), (
        "rmsnorm(h, norm_h) @ from_hidden + rmsnorm(embed(next), norm_t) @ from_token, then one block with "
        "params['ahead'][0].")
    problem = _learns(lambda: look_ahead(params, cfg, h, nxt).sum(), h, w["from_token"])
    assert not problem, problem


def s130():
    import numpy as np
    from ahead import hidden, look_ahead, mtp_loss, scores
    from train import cross_entropy
    cfg, params = _ahead()
    x, y = np.array([[1, 2, 3, 4, 5]]), np.array([[2, 3, 4, 5, 6]])
    got = mtp_loss(params, cfg, x, y, 0.3)
    h = hidden(params, cfg, x)
    main = cross_entropy(scores(params, h), y)
    later = cross_entropy(scores(params, look_ahead(params, cfg, h[:, :-1], y[:, :-1])), y[:, 1:])
    assert _same(got, main.data + 0.3 * later.data), (
        "At t, the block reads h[t] and the token t + 1, which is y[t], and must predict y[t + 1]. "
        f"main + 0.3 * later = {float(main.data + 0.3 * later.data):.5f}; got {float(getattr(got, 'data', got)):.5f}")
    assert _same(mtp_loss(params, cfg, x, y, 0.0), main.data), "weight 0: the plain loss."
    problem = _learns(lambda: mtp_loss(params, cfg, x, y, 0.3), params["ahead"][0]["from_hidden"])
    assert not problem, problem


def s131():
    import numpy as np
    from ahead import hidden, look_ahead, scores, two_guesses
    cfg, params = _ahead()
    params["ahead"][0]["from_hidden"].data = params["ahead"][0]["from_hidden"].data * 8
    params["ahead"][0]["from_token"].data = params["ahead"][0]["from_token"].data * 8
    params["norm"].data = -params["norm"].data
    for ids in ([1, 2, 3, 4], [7, 3, 9], [2, 2, 5, 8, 1], [10, 0], [6, 4, 4, 9, 3, 1]):
        got = two_guesses(params, cfg, ids)
        h = hidden(params, cfg, np.array([ids]))
        a = int(scores(params, h).data[0, -1].argmax())
        b = int(scores(params, look_ahead(params, cfg, h[:, -1:], np.array([[a]]))).data[0, -1].argmax())
        assert isinstance(got, list) and got == [a, b], (
            f"ids {ids}: [the best next token a, then the look-ahead's best given h at the LAST position and a]: "
            f"{[a, b]}; got {got!r}")
        assert all(isinstance(g, int) for g in got), "Plain ints."


# --- looped.py ------------------------------------------------------------------

def s132():
    import numpy as np
    from looped import passes
    from model import block, embed, self_attention
    cfg, params = _tiny()
    ids = np.array([[1, 2, 3]])
    got = passes(params, cfg, ids, 3)
    assert isinstance(got, list) and len(got) == 3, f"One state per pass: 3; got {len(got) if isinstance(got, list) else got!r}"
    x, w = embed(params["embed"], ids), params["blocks"][0]
    for i in range(3):
        x = block(x, w, lambda y: self_attention(y, w, cfg.heads))
        assert _same(got[i], x.data), f"Pass {i + 1}: block 0 applied {i + 1} times. Only blocks[0], every time."
    problem = _learns(lambda: passes(params, cfg, ids, 3)[2].sum(), w["up"])
    assert not problem, problem


def s133():
    import numpy as np
    from ahead import scores
    from looped import looped_loss, passes
    from train import cross_entropy
    cfg, params = _tiny()
    x, y = np.array([[1, 2, 3, 4]]), np.array([[2, 3, 4, 5]])
    got = looped_loss(params, cfg, x, y, 3)
    each = [float(cross_entropy(scores(params, s), y).data) for s in passes(params, cfg, x, 3)]
    assert _same(got, sum(each) / 3), (
        f"The mean of the 3 passes' losses {np.round(each, 4).tolist()}: {sum(each) / 3:.5f}; got "
        f"{float(getattr(got, 'data', got)):.5f}. Not only the last.")
    problem = _learns(lambda: looped_loss(params, cfg, x, y, 2), params["blocks"][0]["value"])
    assert not problem, problem


def s134():
    import numpy as np
    from looped import confidence
    logits = np.array([[0.0, 0.0, 0.0, 0.0], [1000.0, 0.0, 0.0, 0.0], [2.0, 1.0, 0.0, -1.0]])
    got = confidence(logits)
    e = np.exp([2.0, 1.0, 0.0, -1.0])
    want = [0.25, 1.0, e[0] / e.sum()]
    assert np.shape(got) == (3,) and np.allclose(got, want), (
        f"The softmax probability of the best token: {np.round(want, 4).tolist()}; got {np.round(got, 4).tolist()}. "
        "Subtract the max first, or 1000 overflows.")


def s135():
    import numpy as np
    from looped import exits
    conf = np.array([[[0.2, 0.95]], [[0.7, 0.1]], [[0.6, 0.99]]])
    got = exits(conf, 0.65)
    assert np.shape(got) == (1, 2) and got.tolist() == [[1, 0]], (
        f"Token 0 is sure first at pass 1 (0.7); token 1 at pass 0 (0.95): [[1, 0]]; got {np.asarray(got).tolist()}")
    assert exits(conf, 2.0).tolist() == [[2, 2]], "Never sure: the last pass."
    assert conf[2, 0, 0] == 0.6, "Do not change the array you were given."


def s136():
    import numpy as np
    from looped import early_loss
    rng = np.random.default_rng(48)
    logits = rng.normal(0, 2, (3, 2, 4, 6))
    y = rng.integers(0, 6, (2, 4))
    lp = logits - logits.max(-1, keepdims=True)
    lp = lp - np.log(np.exp(lp).sum(-1, keepdims=True))
    pick = lambda p: float(-np.take_along_axis(lp[p], y[..., None], -1).mean())
    got = early_loss(logits, y, 0.0)
    assert isinstance(got, tuple) and len(got) == 2, f"Return (loss, mean passes used); got {got!r}"
    assert np.isclose(got[0], pick(0)) and np.isclose(got[1], 1.0), (
        f"Threshold 0: every token exits after pass 1, loss {pick(0):.4f}, 1 pass; got {got!r}")
    got = early_loss(logits, y, 2.0)
    assert np.isclose(got[0], pick(2)) and np.isclose(got[1], 3.0), f"Threshold 2: all use the last pass; got {got!r}"
    conf = 1.0 / np.exp(logits - logits.max(-1, keepdims=True)).sum(-1)
    t = float(np.median(conf))
    where = np.where(conf[0] >= t, 0, np.where(conf[1] >= t, 1, 2))
    want = -np.take_along_axis(np.take_along_axis(lp, where[None, ..., None], 0)[0], y[..., None], -1).mean()
    got = early_loss(logits, y, t)
    assert np.isclose(got[0], want) and np.isclose(got[1], where.mean() + 1), (
        f"Each token uses the logits of ITS exit pass: loss {want:.4f}, passes {where.mean() + 1:.3f}; got {got!r}")


# --- positions.py ---------------------------------------------------------------

def _pos():
    import positions
    cfg, _ = _tiny()
    return cfg, positions.weights(cfg, seed=4)


def s137():
    import numpy as np
    from positions import sinusoid
    got = sinusoid(5, 6)
    assert isinstance(got, np.ndarray) and got.shape == (5, 6), f"A (5, 6) array; got {_shape(got)}"
    t, i = 3, 1
    angle = t / 10000 ** (2 * i / 6)
    assert np.isclose(got[t, 2 * i], np.sin(angle)) and np.isclose(got[t, 2 * i + 1], np.cos(angle)), (
        f"Row 3, columns 2 and 3: sin and cos of 3 / 10000^(2/6) = {np.sin(angle):.4f}, {np.cos(angle):.4f}; "
        f"got {got[t, 2]:.4f}, {got[t, 3]:.4f}")
    assert np.allclose(got[0, 0::2], 0) and np.allclose(got[0, 1::2], 1), "Position 0: sin 0 = 0, cos 0 = 1."


def s138():
    import numpy as np
    from positions import slopes
    got = slopes(4)
    assert np.allclose(got, [0.25, 0.0625, 0.015625, 0.00390625]), (
        f"4 heads: 2^-2, 2^-4, 2^-6, 2^-8; got {np.round(got, 6).tolist()}")
    assert np.isclose(slopes(8)[0], 0.5), "8 heads: the first is 2^-1."


def s139():
    import numpy as np
    from positions import alibi
    got = alibi(2, 3)
    want = np.array([[[0, 0, 0], [-1, 0, 0], [-2, -1, 0]], [[0, 0, 0], [-1, 0, 0], [-2, -1, 0]]])
    want = want * np.array([2 ** -4, 2 ** -8])[:, None, None]
    assert isinstance(got, np.ndarray) and got.shape == (2, 3, 3), f"(heads, T, T) = (2, 3, 3); got {_shape(got)}"
    assert np.allclose(got, want), (
        f"-slope * (i - j) for keys before the query, 0 on and after it: {want.tolist()}; got {np.round(got, 4).tolist()}")


def s140():
    import numpy as np
    from engine import rope
    from model import self_attention
    from positions import alibi, attention_with
    cfg, params = _pos()
    w, x = params["blocks"][0], _tensor((1, 4, cfg.width), 49)
    got = attention_with(x, w, cfg.heads, rope, 0.0)
    assert _same(got, self_attention(x, w, cfg.heads).data), "With rope and no bias it is self_attention."
    plain = lambda t: t
    bias = alibi(cfg.heads, 4) * 40
    got = attention_with(x, w, cfg.heads, plain, bias)
    size = cfg.width // cfg.heads
    q, k, v = (x.data @ w[n].data for n in ("query", "key", "value"))
    q, k, v = (a.reshape(1, 4, cfg.heads, size).transpose(0, 2, 1, 3) for a in (q, k, v))
    s = q @ k.transpose(0, 1, 3, 2) / np.sqrt(size) + bias
    s = np.where(np.triu(np.ones((4, 4), bool), 1), -np.inf, s)
    p = np.exp(s - s.max(-1, keepdims=True))
    p /= p.sum(-1, keepdims=True)
    want = (p @ v).transpose(0, 2, 1, 3).reshape(1, 4, cfg.width) @ w["out"].data
    assert _same(got, want), "turn(q) @ turn(k).T / sqrt(size) + bias, then the causal mask, softmax, mix, out."
    problem = _learns(lambda: attention_with(x, w, cfg.heads, plain, bias).sum(), w["query"])
    assert not problem, problem


def s141():
    import numpy as np
    from positions import placed, sinusoid
    cfg, params = _pos()
    x = _tensor((2, 3, cfg.width), 50)
    assert _same(placed(params, x, "learned"), x.data + params["pos"].data[:3]), "learned: x + params['pos'][:T]."
    assert _same(placed(params, x, "sinusoid"), x.data + sinusoid(3, cfg.width)), "sinusoid: x + sinusoid(T, C)."
    for kind in ("none", "rope", "alibi"):
        assert _same(placed(params, x, kind), x.data), f"{kind}: no table, x as it is."
    problem = _learns(lambda: placed(params, x, "learned").sum(), params["pos"])
    assert not problem, problem


def s142():
    import numpy as np
    from engine import rope
    from model import block, embed, rmsnorm
    from positions import alibi, attention_with, forward_as, placed
    cfg, params = _pos()
    ids = np.array([[1, 4, 2, 7, 3]])
    assert _same(forward_as(params, cfg, ids, "rope"), _reference_forward(params, cfg, ids)), "rope: it is forward()."
    for kind in ("none", "learned", "sinusoid", "alibi"):
        x = placed(params, embed(params["embed"], ids), kind)
        turn = rope if kind == "rope" else (lambda t: t)
        bias = alibi(cfg.heads, 5) if kind == "alibi" else 0.0
        for w in params["blocks"]:
            x = block(x, w, lambda y, w=w: attention_with(y, w, cfg.heads, turn, bias))
        want = rmsnorm(x, params["norm"]) @ params["embed"].swap()
        assert _same(forward_as(params, cfg, ids, kind), want.data), (
            f"{kind}: placed, then the blocks with attention_with, no rope unless rope, ALiBi's bias only for alibi.")


def s143():
    import numpy as np
    from positions import forward_as, loss_at
    from train import batch, cross_entropy
    cfg, params = _pos()
    ids = [(i * 7 + i // 5) % 11 for i in range(40)]
    got = loss_at(params, cfg, ids, "alibi", 9)
    x, y = batch(ids, range(0, len(ids) - 9, 9), 9)
    want = float(cross_entropy(forward_as(params, cfg, x, "alibi"), y).data)
    assert isinstance(got, float) and np.isclose(got, want), f"Windows of 9 side by side, as evaluate: {want:.5f}; got {got!r}"
    assert x.shape[0] == 4, "the check itself"


# --- scaling.py -----------------------------------------------------------------

def s144():
    from engine import Config, init_params
    from scaling import size
    for width, layers in ((8, 1), (16, 2)):
        cfg = Config(vocab=50, width=width, heads=2, layers=layers)
        want = layers * (10 * width * width + 2 * width)
        got = size(init_params(cfg))
        assert got == want, (
            f"width {width}, {layers} blocks: 4 C^2 of attention, 6 C^2 of feedforward, 2 C of norms, per block: "
            f"{want}; got {got}. Not the embedding table, not the last norm.")


def s145():
    from scaling import flops
    assert flops(1000, 2000) == 12_000_000, f"6 * N * D = 12,000,000; got {flops(1000, 2000)!r}"


def s146():
    from scaling import tokens_for
    assert tokens_for(6e9, 1e4) == 1e5, f"6e9 / (6 * 1e4) = 1e5 tokens; got {tokens_for(6e9, 1e4)!r}"


def s147():
    from scaling import steps_for
    for tokens, want in ((3840, 10), (4000, 10), (4100, 11), (10, 1), (0, 1)):
        got = steps_for(tokens)
        assert got == want, f"{tokens} tokens in steps of 8 x 48 = 384: {want}; got {got!r}. Round, at least 1."
    assert steps_for(1000, size=10, context=10) == 10, "Use size and context."


def s148():
    import math
    from scaling import bottom
    sizes = [1e3, 1e4, 1e5, 1e6]
    losses = [(math.log(s) - math.log(3e4)) ** 2 * 0.1 + 0.7 for s in sizes]
    got = bottom(sizes, losses)
    assert abs(math.log(got) - math.log(3e4)) < 1e-6, (
        f"The parabola in log(size) has its bottom at 3e4; got {got!r}. Fit in log size, then exp(-b / 2a).")


def s149():
    from scaling import power_law
    xs = [1e8, 1e9, 1e10]
    k, p = power_law(xs, [3 * x ** 0.5 for x in xs])
    assert abs(k - 3) < 1e-6 and abs(p - 0.5) < 1e-9, f"y = 3 x^0.5: (3, 0.5); got ({k!r}, {p!r})"


def s150():
    from scaling import plan
    got = plan(6e10, 2.0, 0.25)
    n = 2.0 * 6e10 ** 0.25
    d = 6e10 / (6 * n)
    assert isinstance(got, tuple) and len(got) == 3, f"(weights, tokens, tokens per weight); got {got!r}"
    assert all(abs(a - b) <= 1e-9 * abs(b) for a, b in zip(got, (n, d, d / n))), (
        f"weights k * C^p = {n:.1f}, tokens C / 6N = {d:.1f}, their ratio {d / n:.1f}; got {got!r}")


# --- decision.py ----------------------------------------------------------------

def s151():
    from decision import returns_to_go
    assert list(returns_to_go([-1, -1, -1])) == [-3, -2, -1], "From each step to the end: [-3, -2, -1]."
    assert list(returns_to_go([1, 0, 2])) == [3, 2, 2], f"[1, 0, 2] -> [3, 2, 2]; got {returns_to_go([1, 0, 2])!r}"
    assert list(returns_to_go([])) == [], "No steps, no returns."


def s152():
    from decision import step_tokens
    assert step_tokens(-5, 2, 1) == [5, 15, 20], f"Return -5 is token 5, state 2 is 13 + 2, action 1 is 19 + 1; got {step_tokens(-5, 2, 1)!r}"
    assert step_tokens(0, 0, 0) == [0, 13, 19], "Return 0, state 0, action 0."
    assert step_tokens(3, 1, 0)[0] == 0 and step_tokens(-20, 1, 0)[0] == 12, "Clip: above 0 is 0, below -12 is -12."


def s153():
    from decision import example
    ids, mask = example([0, 1, 0], [1, 0, 1], [-1, -1, -1])
    assert list(ids) == [3, 13, 20, 2, 14, 19, 1, 13, 20], (
        f"(return to go, state, action) per step: [3, 13, 20, 2, 14, 19, 1, 13, 20]; got {ids!r}")
    assert list(mask) == [0, 0, 1] * 3, f"Only the actions are learned: [0, 0, 1] per step; got {mask!r}"


def s154():
    from random import Random
    import numpy as np
    from decision import train_dt
    from model import forward
    from train import new_state
    from tune import apply, masked_loss, pad, shift
    cfg, params = _tiny()
    examples = [([1, 2, 3, 4, 5, 6], [0, 0, 1, 0, 0, 1]), ([7, 8, 9], [0, 0, 1]), ([2, 4, 6, 8, 10, 1], [0, 0, 1, 0, 0, 1])]
    mine, theirs = _copy(params), _copy(params)
    got = train_dt(mine, cfg, examples, 3, lr=0.05, size=2, seed=7)
    rng, state, want = Random(7), new_state(theirs), []
    for _ in range(3):
        x, y, m = pad([shift(*rng.choice(examples)) for _ in range(2)])
        want.append(apply(theirs, state, masked_loss(forward(theirs, cfg, x), y, m), 0.05))
    assert isinstance(got, list) and np.allclose(got, want), f"The 3 losses: {np.round(want, 4).tolist()}; got {got!r}"
    assert np.allclose(_flat(mine), _flat(theirs)), "Each step: `size` examples by rng.choice, shift each, pad, masked_loss, apply."


def s155():
    import decision
    scores = [0.0] * 21

    def fake(params, cfg, ids):
        return list(scores)
    run = lambda: _patched("decision", "next_logits", fake, lambda: decision.choose(None, None, [1, 13]))
    scores[19], scores[20], scores[3] = 0.2, 0.9, 5.0
    assert run() == 1, "Token 20 (action 1) beats token 19 (action 0): 1. Look only at the two action tokens."
    scores[19], scores[20] = 1.5, 0.9
    assert run() == 0, "Token 19 is higher: action 0."
    assert isinstance(run(), int), "An int, 0 or 1."


def s156():
    import decision
    seen = []

    def always_right(params, cfg, ids):
        seen.append(list(ids))
        return 1
    got = _patched("decision", "choose", always_right, lambda: decision.rollout(None, None, -5))
    assert got == -5, f"Right 5 times reaches the door: return -5; got {got!r}"
    assert seen[0] == [5, 13] and seen[1] == [5, 13, 20, 4, 14], (
        "Before each choice: the return still wanted and the state; after it, the action. "
        f"[5, 13], then [5, 13, 20, 4, 14]; got {seen[:2]!r}")
    seen.clear()
    got = _patched("decision", "choose", lambda p, c, ids: seen.append(1) or 0, lambda: decision.rollout(None, None, -5))
    assert got == -12 and len(seen) == 12, f"Going left forever: 12 steps, return -12; got {got!r} after {len(seen)} steps"


# --- perplexity.py --------------------------------------------------------------

def s157():
    import numpy as np
    from perplexity import perplexity
    from train import batch
    cfg, params = _tiny()
    ids = [(i * 5 + i // 3) % 11 for i in range(40)]
    x, y = batch(ids, range(0, len(ids) - 9, 9), 9)
    loss = float(-np.take_along_axis(_log_softmax(_reference_forward(params, cfg, x)), y[..., None], -1).mean())
    got = perplexity(params, cfg, ids, 9)
    assert isinstance(got, float), f"A float; got {type(got).__name__}"
    assert not np.isclose(got, loss), f"That is the loss itself, {loss:.4f}. Perplexity is e to its power."
    assert not np.isclose(got, 2 ** loss), "2^loss: the loss is a natural log (log_softmax), so use e."
    assert np.isclose(got, np.exp(loss)), (
        f"e^(evaluate on windows of 9, side by side) = e^{loss:.4f} = {np.exp(loss):.4f}; got {got:.4f}. "
        "Use `length`, not cfg.context.")


# --- schedule.py ----------------------------------------------------------------

def s158():
    import math
    from schedule import cosine
    for step, want, why in ((5, 0.05, "half way up the warmup"), (10, 0.1, "the top, at step warm"),
                            (55, 0.1 * (0.1 + 0.9 * 0.5), "half way down: floor + (1 - floor) * 0.5"),
                            (100, 0.01, "the end: floor * lr")):
        got = cosine(step, 0.1, 100, warm=10)
        assert math.isclose(got, want), f"cosine({step}, lr 0.1, 100 steps, warm 10) is {want:.4f} ({why}); got {got!r}"
    got = cosine(40, 0.2, 70, warm=10, floor=0.0)
    assert math.isclose(got, 0.1), f"70 steps, warm 10, floor 0: step 40 is half way down, 0.1; got {got!r}"
    got = cosine(25, 0.2, 70, warm=10, floor=0.0)
    want = 0.1 * (1 + math.cos(math.pi * 0.25))
    assert math.isclose(got, want), (
        f"Step 25 is a quarter of the way down (count from warm): {want:.4f}; got {got!r}. Half a cosine, not a whole one.")


def s159():
    import math
    from schedule import wsd
    for step, want, why in ((5, 0.05, "half way up"), (50, 0.1, "flat"), (80, 0.1, "the decay starts at 80"),
                            (90, 0.05, "half way down the last 20 steps"), (100, 0.0, "0 at the end")):
        got = wsd(step, 0.1, 100, warm=10)
        assert math.isclose(got, want, abs_tol=1e-12), f"wsd({step}, lr 0.1, 100 steps, warm 10, cool 0.2) is {want} ({why}); got {got!r}"
    got = wsd(30, 0.2, 40, warm=4, cool=0.5)
    assert math.isclose(got, 0.1), f"40 steps, cool 0.5: down over the last 20, so step 30 is 0.1; got {got!r}"
    got = wsd(3, 0.2, 40, warm=4, cool=0.5)
    assert math.isclose(got, 0.15), f"warm 4: step 3 is 3/4 of lr, 0.15; got {got!r}"


def s160():
    from random import Random
    import numpy as np
    from train import batch, new_state, train_step
    from schedule import train_scheduled
    cfg, params = _tiny()
    ids = [(i * 7 + i // 4) % 11 for i in range(60)]
    seen = []

    def rate(step, lr, steps):
        seen.append((step, lr, steps))
        return lr * step / steps
    mine, theirs = _copy(params), _copy(params)
    got = train_scheduled(mine, cfg, ids, 3, rate, lr=0.05, size=2, seed=5)
    assert seen == [(1, 0.05, 3), (2, 0.05, 3), (3, 0.05, 3)], (
        f"Call schedule(step, lr, steps) once per step, steps counted from 1: [(1, 0.05, 3), ...]; got {seen!r}")
    rng, state, want = Random(5), new_state(theirs), []
    for step in range(1, 4):
        x, y = batch(ids, [rng.randrange(len(ids) - cfg.context) for _ in range(2)], cfg.context)
        want.append(train_step(theirs, cfg, state, x, y, 0.05 * step / 3))
    assert isinstance(got, list) and np.allclose(got, want), f"The 3 losses: {np.round(want, 4).tolist()}; got {got!r}"
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "The weights differ: as train(), one Adam state, starts drawn with Random(seed), and the rate the schedule gives.")


# --- quantize.py ----------------------------------------------------------------

def s161():
    import numpy as np
    from quantize import quantize8
    w = np.array([[0.5, -2.0, 0.0], [-1.27, 1.0, 0.0], [0.6769, 0.3, 0.0]])
    got = quantize8(w)
    assert isinstance(got, tuple) and len(got) == 2, f"Return (q, scale); got {type(got).__name__}"
    q, scale = got
    assert np.shape(scale) == (1, 3), f"One scale per column, as a (1, 3) array; got shape {np.shape(scale)}"
    assert np.allclose(scale, [[0.01, 2 / 127, 1.0]]), (
        f"max |column| / 127: [0.01, 2/127], and 1 for a column of zeros; got {np.round(scale, 5).tolist()}")
    assert isinstance(q, np.ndarray) and q.dtype == np.int8, f"q is an int8 array; got {getattr(q, 'dtype', type(q))}"
    assert q[:, 0].tolist() == [50, -127, 68], f"Column 0 / 0.01, ROUNDED: [50, -127, 68]; got {q[:, 0].tolist()}"
    assert q[:, 1].tolist() == [-127, 64, 19], f"Column 1 / (2/127): [-127, 64, 19]; got {q[:, 1].tolist()}"
    assert q[:, 2].tolist() == [0, 0, 0], "A column of zeros stays 0."


def s162():
    import numpy as np
    from quantize import dequantize
    q = np.array([[1, 2], [3, 4], [5, 6], [7, 8]], dtype=np.int8)
    got = dequantize(q, np.array([[0.5, 2.0]]))
    assert _same(got, [[0.5, 4], [1.5, 8], [2.5, 12], [3.5, 16]]), "One row of scales: every row of q uses it."
    got = dequantize(q, np.array([[0.5, 2.0], [10.0, 0.1]]))
    want = [[0.5, 4], [1.5, 8], [50, 0.6], [70, 0.8]]
    assert _same(got, want), (
        f"Two rows of scales for 4 rows: rows 0-1 use the first, rows 2-3 the second: {want}; got "
        f"{np.round(got, 4).tolist()}")


def s163():
    import numpy as np
    from quantize import quantize4
    w = np.array([[0.7, 1.0], [-0.35, -0.5], [0.1, 0.0], [0.2, -1.4]])
    got = quantize4(w, group=2)
    assert isinstance(got, tuple) and len(got) == 2, f"Return (q, scale); got {type(got).__name__}"
    q, scale = got
    assert np.shape(scale) == (2, 2), f"4 rows in groups of 2, 2 columns: scale is (2, 2); got {np.shape(scale)}"
    assert np.allclose(scale, [[0.1, 1 / 7], [0.2 / 7, 0.2]]), (
        f"max |w| of each group of 2 rows in each column, / 7; got {np.round(scale, 4).tolist()}")
    assert q.dtype == np.int8 and q.shape == (4, 2), f"q: int8, the shape of w; got {q.dtype} {q.shape}"
    assert q.tolist() == [[7, 7], [-4, -4], [4, 0], [7, -7]], (
        f"round(w / its group's scale), from -7 to 7: [[7, 7], [-4, -4], [4, 0], [7, -7]]; got {q.tolist()}")
    q, scale = quantize4(np.arange(24.0).reshape(8, 3) - 11, group=4)
    assert scale.shape == (2, 3) and np.allclose(scale[:, 0], [11 / 7, 10 / 7]), (
        f"group=4: rows 0-3 and 4-7 are the groups; got scales {np.round(scale[:, 0], 3).tolist()} in column 0")


def s164():
    import numpy as np
    from engine import leaves
    from quantize import quantize_model
    cfg, params = _tiny()
    before = _flat(params)
    tenths = lambda w: (np.round(w * 10).astype(np.int8), np.full((1, w.shape[1]), 0.1))
    got = quantize_model(params, tenths)
    assert np.allclose(_flat(params), before), "Work on a copy: the model you were given must not change."
    names = [n for n, _ in leaves(params)]
    assert [n for n, _ in leaves(got)] == names, "The same structure as params: embed, blocks, norm."
    for (name, t), (_, old) in zip(leaves(got), leaves(params)):
        want = np.round(old.data * 10) / 10 if old.data.ndim == 2 else old.data
        assert _same(t.data, want), (
            f"{name}: {'every matrix becomes dequantize(*quant(matrix))' if old.data.ndim == 2 else 'a vector stays as it is'}")


def s165():
    import numpy as np
    from engine import Tensor
    from quantize import footprint
    zeros = lambda *shape: Tensor(np.zeros(shape))
    params = {"embed": zeros(16, 4), "blocks": [{"a": zeros(8, 2), "g": zeros(3)}], "norm": zeros(4)}
    got = footprint(params, 8)
    assert got == 120, (
        f"8 bits per column: embed 64 + 2 * 4 scales, a 16 + 2 * 2, vectors (3 + 4) * 4 bytes = 120; got {got!r}")
    got = footprint(params, 4, group=4)
    assert got == 108, (
        f"4 bits, groups of 4 rows: embed 32 + 2 * 16 scales, a 8 + 2 * 4, vectors 28 = 108; got {got!r}")


# --- lora.py --------------------------------------------------------------------

def s166():
    import numpy as np
    from engine import leaves
    from lora import adapters
    cfg, params = _tiny()
    before = _flat(params)
    got = adapters(params, ["query", "up"], 3, seed=2)
    assert isinstance(got, dict) and len(got.get("blocks", [])) == 2, "{'blocks': [one dict per block]}"
    for extra in got["blocks"]:
        assert sorted(extra) == ["query.a", "query.b", "up.a", "up.b"], f"Keys '<name>.a' and '<name>.b'; got {sorted(extra)}"
        for key, shape in (("query.a", (8, 3)), ("query.b", (3, 8)), ("up.a", (8, 3)), ("up.b", (3, 16))):
            assert _shape(extra[key]) == shape, f"{key}: {shape} for rank 3; got {_shape(extra[key])}"
        assert not extra["query.b"].data.any() and not extra["up.b"].data.any(), (
            "b starts at zero, so a @ b = 0 and the model starts unchanged.")
    a = np.concatenate([e[k].data.reshape(-1) for e in got["blocks"] for k in ("query.a", "up.a")])
    assert 0.04 < a.std() < 0.16, f"a is drawn from N(0, 0.08); its std is {a.std():.3f}"
    assert not np.allclose(got["blocks"][0]["query.a"].data, got["blocks"][1]["query.a"].data), (
        "Each block gets its own a: draw them all from ONE generator.")
    again, other = adapters(params, ["query", "up"], 3, seed=2), adapters(params, ["query", "up"], 3, seed=3)
    assert np.allclose(_flat(again), _flat(got)) and not np.allclose(_flat(other), _flat(got)), "Use the seed."
    assert len(leaves(got)) == 8 and np.allclose(_flat(params), before), "params must not change."


def _ref_lora(params, lora, scale):
    out = _copy(params)
    for w, extra in zip(out["blocks"], lora["blocks"]):
        for key in extra:
            if key.endswith(".a"):
                w[key[:-2]].data = w[key[:-2]].data + extra[key].data @ extra[key[:-2] + ".b"].data * scale
    return out


def _lora_fixture():
    from lora import adapters
    cfg, params = _tiny()
    lora = adapters(params, ["query", "down"], 2, seed=1)
    for i, extra in enumerate(lora["blocks"]):
        for key in ("query.b", "down.b"):
            extra[key].data = _tensor(extra[key].shape, 60 + i).data
    return cfg, params, lora


def s167():
    import numpy as np
    from lora import lora_forward
    cfg, params, lora = _lora_fixture()
    before = _flat(params)
    ids = np.array([[1, 2, 3, 4], [5, 3, 9, 10]])
    got = lora_forward(params, lora, cfg, ids, 0.5)
    want = _reference_forward(_ref_lora(params, lora, 0.5), cfg, ids)
    assert _shape(got) == (2, 4, 11), f"The scores of forward, (2, 4, 11); got {_shape(got)}"
    assert np.allclose(_flat(params), before), "Do not change the base weights: build new ones for this call."
    assert _same(got, want), "w[name] + (a @ b) * scale for each adapted name, in each block, then forward."
    again = lora_forward(params, lora, cfg, ids, 0.5)
    assert _same(again, want), "A second call gives the same: nothing is added for good."
    block = lora["blocks"][1]
    problem = _learns(lambda: lora_forward(params, lora, cfg, ids, 0.5), block["down.a"], block["down.b"])
    assert not problem, problem


def s168():
    from random import Random
    import numpy as np
    from lora import lora_forward, lora_sft
    from train import new_state
    from tune import apply, batch_of, masked_loss
    cfg, params, lora = _lora_fixture()
    before = _flat(params)
    pairs = [([1, 2], [3, 4]), ([5], [6, 2]), ([7, 8, 9], [1])]
    mine, theirs = _copy(lora), _copy(lora)
    got = lora_sft(params, mine, cfg, pairs, 3, 0.5, lr=0.05, size=2, seed=4)
    rng, state, want = Random(4), new_state(theirs), []
    for _ in range(3):
        x, y, m = batch_of([rng.choice(pairs) for _ in range(2)])
        want.append(apply(theirs, state, masked_loss(lora_forward(params, theirs, cfg, x, 0.5), y, m), 0.05))
    assert np.allclose(_flat(params), before), "The base is frozen: give only the adapters to apply."
    assert isinstance(got, list) and np.allclose(got, want), f"The 3 losses: {np.round(want, 4).tolist()}; got {got!r}"
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "The adapters differ: one Adam state for the adapters, pairs by rng.choice, the loss of lora_forward with scale.")


def s169():
    import numpy as np
    from lora import merged
    cfg, params, lora = _lora_fixture()
    before = _flat(params)
    got = merged(params, lora, 0.5)
    assert np.allclose(_flat(params), before), "Return a copy: params must not change."
    want = _ref_lora(params, lora, 0.5)
    assert np.allclose(_flat(got), _flat(want)), "Each adapted matrix gets (a @ b) * scale added, in every block."
    lora["blocks"][0]["query.b"].data += 1.0
    assert np.allclose(_flat(got), _flat(want)), "The merged model is plain weights: changing the adapters later must not change it."


# --- rlhf.py --------------------------------------------------------------------

def _ref_hidden(params, cfg, ids):
    import numpy as np
    norm = lambda x: x / np.sqrt((x ** 2).mean(-1, keepdims=True) + 1e-6)
    x = params["embed"].data[ids]
    for w in params["blocks"]:
        x = x + _reference_self_attention(norm(x) * w["norm1"].data, w, cfg.heads)
        y = norm(x) * w["norm2"].data
        gate = y @ w["gate"].data
        x = x + (y @ w["up"].data) * gate / (1 + np.exp(-gate)) @ w["down"].data
    return norm(x) * params["norm"].data


def _head(seed=7):
    from rlhf import with_head
    cfg, params = _tiny()
    return cfg, with_head(params, seed)


def s170():
    import numpy as np
    from rlhf import head_scores
    cfg, model = _head()
    ids = np.array([[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]])
    got = head_scores(model, cfg, ids)
    want = (_ref_hidden(model, cfg, ids) @ model["head"].data)[..., 0]
    assert _shape(got) == (2, 5), f"One number per position: (2, 5); got {_shape(got)}"
    assert _same(got, want), "The last hidden state, normalised with model['norm'], @ model['head']."
    problem = _learns(lambda: head_scores(model, cfg, ids), model["head"], model["norm"])
    assert not problem, problem


def s171():
    import numpy as np
    from rlhf import reward_of
    cfg, model = _head()
    pairs = [([1, 2], [3, 4, 5]), ([6], [7]), ([8, 9], [10])]
    got = reward_of(model, cfg, pairs)
    want = [(_ref_hidden(model, cfg, np.array([p + a])) @ model["head"].data)[0, -1, 0] for p, a in pairs]
    assert _shape(got) == (3,), f"One reward per pair: (3,); got {_shape(got)}"
    assert _same(got, want), (
        f"The score at the LAST token of prompt + answer, not at the padding after it: {np.round(want, 4).tolist()}; "
        f"got {np.round(getattr(got, 'data', got), 4).tolist()}")
    problem = _learns(lambda: reward_of(model, cfg, pairs), model["head"])
    assert not problem, problem


def s172():
    from random import Random
    import numpy as np
    from prefer import bradley_terry
    from rlhf import reward_of, train_reward
    from train import new_state
    from tune import apply
    cfg, model = _head()
    triples = [([1, 2], [3, 4], [5]), ([6], [7, 2], [7, 3]), ([8, 9], [1], [10, 10])]
    mine, theirs = _copy(model), _copy(model)
    got = train_reward(mine, cfg, triples, 3, lr=0.05, size=2, seed=6)
    rng, state, want = Random(6), new_state(theirs), []
    for _ in range(3):
        some = [rng.choice(triples) for _ in range(2)]
        good = reward_of(theirs, cfg, [(p, a) for p, a, _ in some])
        bad = reward_of(theirs, cfg, [(p, b) for p, _, b in some])
        want.append(apply(theirs, state, bradley_terry(good, bad), 0.05))
    assert isinstance(got, list) and np.allclose(got, want), (
        f"The 3 losses of bradley_terry(better, worse): {np.round(want, 4).tolist()}; got {got!r}")
    assert np.allclose(_flat(mine), _flat(theirs)), "The weights differ: one Adam state, `size` triples by rng.choice, then apply."


def s173():
    import numpy as np
    from rlhf import token_rewards
    old = np.array([[-1.0, -2.0, -0.5, -1.0, -3.0], [-1.0, -1.0, -2.0, -1.0, -1.0]])
    ref = np.array([[-2.0, -1.0, -1.0, -1.5, -1.0], [-1.0, -1.0, -1.0, -1.0, -1.0]])
    mask = np.array([[0, 1, 1, 1, 0], [0, 0, 1, 0, 0]])
    got = token_rewards(np.array([2.0, -1.0]), old, ref, mask, beta=0.5)
    want = [[0.0, 0.5, -0.25, -0.25 + 2.0, 0.0], [0.0, 0.0, 0.5 - 1.0, 0.0, 0.0]]
    assert isinstance(got, np.ndarray) and got.shape == (2, 5), f"A (2, 5) array; got {_shape(got)}"
    assert np.allclose(got, want), (
        f"-beta * (old - ref) on answer tokens only, and each row's score on ITS last answer token: {want}; "
        f"got {np.round(got, 4).tolist()}")


def s174():
    import numpy as np
    from rlhf import gae
    rewards = np.array([[0.0, 0.5, 0.0, 2.0], [1.0, 0.0, -1.0, 0.0]])
    values = np.array([[0.3, -0.2, 0.4, 1.0], [0.5, 0.1, 0.0, -0.3]])
    want = np.zeros((2, 4))
    running = 0.0
    for t in range(3, -1, -1):
        after = values[:, t + 1] if t < 3 else 0.0
        running = rewards[:, t] + 0.9 * after - values[:, t] + 0.9 * 0.8 * running
        want[:, t] = running
    got = gae(rewards, values, gamma=0.9, lam=0.8)
    assert isinstance(got, np.ndarray) and got.shape == (2, 4), f"A (2, 4) array; got {_shape(got)}"
    assert np.allclose(got, want), (
        f"From the last step back: delta = r + gamma V[t + 1] - V[t], A = delta + gamma lam A[t + 1]: "
        f"{np.round(want, 4).tolist()}; got {np.round(got, 4).tolist()}")
    got = gae(rewards, values, gamma=1.0, lam=1.0)
    want = rewards[:, ::-1].cumsum(1)[:, ::-1] - values
    assert np.allclose(got, want), "gamma = lam = 1: A[t] is the sum of the rewards from t on, minus V[t]."


def s175():
    import numpy as np
    from rlhf import ppo_loss
    logp, values = _tensor((2, 3), 70), _tensor((2, 3), 71)
    old, adv = logp.data + 0.1, np.array([[1.0, -2.0, 0.5], [0.3, 1.0, -1.0]])
    returns = np.array([[0.5, 0.0, 1.0], [1.0, 2.0, 0.0]])
    mask = np.array([[1, 1, 0], [0, 1, 1]])
    ratio = np.exp(logp.data - old)
    policy = (np.minimum(ratio * adv, np.clip(ratio, 0.8, 1.2) * adv) * mask).sum() / 4
    value = ((values.data - returns) ** 2 * mask).sum() / 4
    got = ppo_loss(logp, values, old, adv, returns, mask, c=0.3)
    want = 0.3 * value - policy
    assert _same(got, want), (
        f"c * masked mean of (values - returns)^2 minus the masked mean of clipped: {want:.6f}; got "
        f"{float(getattr(got, 'data', got)):.6f}. Masked means divide by mask.sum(), here 4.")
    problem = _learns(lambda: ppo_loss(logp, values, old, adv, returns, mask, c=0.3), logp, values)
    assert not problem, problem


def s176():
    from random import Random
    import numpy as np
    from model import forward
    from reinforce import group_batch, sample_answer
    from rlhf import gae, head_scores, ppo, ppo_loss, reward_of, token_rewards, with_head
    from train import new_state
    from tune import apply, token_logprobs
    cfg, model = _head()
    ref = _copy(model)
    rm = with_head(_tiny()[1], 9)
    prompts = [[1, 2], [3], [4, 5]]
    mine, theirs = _copy(model), _copy(model)
    got = ppo(mine, ref, rm, cfg, prompts, 2, 2, group=3, inner=2, lr=0.05, beta=0.2, seed=8)
    rng, state, want = Random(8), new_state(theirs), []
    for _ in range(2):
        prompt = rng.choice(prompts)
        answers = [sample_answer(theirs, cfg, prompt, 2, rng) for _ in range(3)]
        score = reward_of(rm, cfg, [(prompt, a) for a in answers]).data
        x, y, m, old, ref_lp = group_batch(theirs, ref, cfg, prompt, answers)
        values = head_scores(theirs, cfg, x).data * m
        adv = gae(token_rewards(score, old, ref_lp, m, 0.2), values)
        for _ in range(2):
            logp = token_logprobs(forward(theirs, cfg, x), y)
            apply(theirs, state, ppo_loss(logp, head_scores(theirs, cfg, x), old, adv, adv + values, m), 0.05)
        want.append(float(score.mean()))
    assert isinstance(got, list) and np.allclose(got, want), f"The mean reward (from rm) of each step: {np.round(want, 4).tolist()}; got {got!r}"
    assert np.allclose(_flat(mine), _flat(theirs)), (
        "The weights differ. Each step: a prompt and `group` answers as in GRPO, scores from rm, group_batch once, "
        "values (times the mask) from the head, GAE of token_rewards, then `inner` updates with returns = adv + values.")
    assert np.allclose(_flat(ref), _flat(model)), "ref must never change."


# --- speculate.py ---------------------------------------------------------------

def s177():
    import speculate
    table = {(1,): 5, (1, 5): 6, (1, 5, 6): 2, (1, 5, 6, 2): 9}
    ids = [1]
    got = _patched("speculate", "next_logits", _answers(table), lambda: speculate.draft(None, None, ids, 3))
    assert list(got) == [5, 6, 2], (
        f"3 tokens, each the best after the text AND the guesses so far: [5, 6, 2]; got {got!r}. Only the new ones.")
    assert ids == [1], "Do not change the list you were given."
    got = _patched("speculate", "next_logits", _answers(table), lambda: speculate.draft(None, None, [1, 5], 1))
    assert list(got) == [6], f"k = 1: one token; got {got!r}"


def s178():
    import numpy as np
    import speculate
    from generate import next_logits
    cfg, params = _tiny()
    ids, proposed = [1, 4, 2, 7], [3, 3, 9]
    want = []
    for j in range(4):
        scores = next_logits(params, cfg, ids + proposed[:j])
        want.append(scores.index(max(scores)))
    calls = []

    def counted(p, c, x):
        import model
        calls.append(1)
        return model.forward(p, c, x)
    got = _patched("speculate", "forward", counted, lambda: speculate.verify(params, cfg, ids, proposed))
    assert list(got) == want, (
        f"The best token after ids, after ids + 1 guess, ..., after all 3: {want}; got {got!r}")
    assert len(calls) == 1, f"ONE forward on ids + proposed gives them all; got {len(calls)} calls"
    assert all(isinstance(t, int) for t in got), "ints, not NumPy numbers"


def s179():
    from speculate import accept
    for proposed, checked, want, why in (([5, 6, 7], [5, 9, 7, 8], [5, 9], "6 differs: keep 5, then the big model's 9"),
                                         ([5, 6, 7], [5, 6, 7, 8], [5, 6, 7, 8], "all agree: all 3, and the token after them"),
                                         ([5, 6], [4, 6, 1], [4], "the first differs: only the big model's token"),
                                         ([5, 3, 5], [5, 4, 5, 1], [5, 4], "stop at the FIRST difference")):
        got = accept(proposed, checked)
        assert list(got) == want, f"accept({proposed}, {checked}) is {want} ({why}); got {got!r}"


def s180():
    import numpy as np
    from bigram import generate
    from engine import init_params
    from generate import next_logits
    from sampling import greedy
    from speculate import speculative
    cfg, big = _tiny(context=24)
    small = init_params(cfg, seed=11)
    ids = [1, 4, 2]
    plain = generate(lambda x: next_logits(big, cfg, x), ids, 9, greedy)
    got = speculative(big, cfg, small, cfg, ids, 9, 3)
    assert isinstance(got, tuple) and len(got) == 2, f"Return (ids, calls); got {type(got).__name__}"
    assert list(got[0]) == plain, f"Exactly the big model's greedy text: {plain}; got {list(got[0])}"
    got = speculative(big, cfg, big, cfg, ids, 9, 3)
    assert list(got[0]) == plain and got[1] == 3, (
        f"A draft that is the big model itself is always right: 4 tokens per call, 3 calls for 9; got {got[1]}")
    got = speculative(big, cfg, big, cfg, ids, 10, 3)
    assert list(got[0]) == generate(lambda x: next_logits(big, cfg, x), ids, 10, greedy) and got[1] == 3, (
        "10 tokens: 3 calls give 12; keep the first 10.")
    try:
        speculative(big, cfg, small, cfg, ids, 20, 3)
    except ValueError:
        pass
    else:
        raise AssertionError("3 + 20 + 3 guesses do not fit in 24: raise ValueError")


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 181)]
