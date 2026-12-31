"""One check per stage. Reading this file gives the answers away: try the stage first.

No check depends on real time: the clock belongs to world.Sim.
"""

import functools
import inspect
from random import Random

from world import Connection, Database, Event, Link, Replica, Sim, Unavailable, place

URL = "https://x.example"


def _near(a, b, gap=1e-6):
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(a - b) <= gap


def _awaited(value):
    assert not (inspect.iscoroutine(value) or isinstance(value, Event)), (
        "You returned work that nobody waited for. Put `await` in front of the call.")
    return value


def _run(sim, work):
    return _awaited(sim.run(work))


def _error(sim, work, kind=Unavailable):
    """The error that `work` ends with, or None."""
    try:
        sim.run(work)
    except kind as error:
        return error
    return None


def _all(sim, works):
    """Runs all at once. Returns a list of (result, when it came), errors as results."""
    async def one(work):
        try:
            value = _awaited(await work)
        except (Unavailable, KeyError) as error:
            value = error
        return value, sim.now

    async def everybody():
        tasks = [sim.start(one(work)) for work in works]
        return [await task for task in tasks]
    return sim.run(everybody())


class _R:
    """A random source that always says the same."""
    def __init__(self, value):
        self.value, self.used = value, 0

    def random(self):
        self.used += 1
        return self.value


# --- links.py --------------------------------------------------------------------

def s01():
    from links import LETTERS, encode
    LETTERS_AT = LETTERS.index
    for number, want in ((0, "0"), (9, "9"), (10, "a"), (61, "Z"), (62, "10"), (3843, "ZZ"), (3844, "100")):
        got = encode(number)
        assert got == want, f"encode({number}) should be {want!r}; got {got!r}"
    got = encode(62 ** 9 - 1)
    assert got == "Z" * 9, f"The largest number with 9 digits is 'ZZZZZZZZZ'; got {got!r}"
    big = "".join(str(LETTERS_AT(c)) + "," for c in encode(10 ** 20)).split(",")[:-1]
    assert sum(int(d) * 62 ** i for i, d in enumerate(reversed(big))) == 10 ** 20, (
        "encode(10**20) is wrong: use whole-number division, since / rounds large numbers")
    got = encode(12345)
    assert got == "3d7", f"encode(12345) should be '3d7', most important digit first; got {got!r}"


def s02():
    from links import Shortener
    s = Shortener(count=9)
    got = [s.next_code(), s.next_code()]
    assert got == ["a", "b"], f"The count goes 10, 11 and the codes 'a', 'b'; got {got!r}"
    s = Shortener(count=9)
    s.links = {"a": Link(URL), "b": Link(URL), "d": Link(URL)}
    got = [s.next_code(), s.next_code()]
    assert got == ["c", "e"], f"'a', 'b' and 'd' are taken, so the free ones are 'c' and 'e'; got {got!r}"
    assert s.count == 14, f"self.count is the last number used, here 14; it is {s.count}"


def s03():
    from links import Shortener
    s = Shortener(count=9)
    code = s.create(URL, now=100)
    assert code == "a", f"Without a code, use the next free one, 'a'; got {code!r}"
    assert s.links.get("a") == Link(URL, None), (
        f"Store Link(url, None) for a link that never expires; self.links is {s.links!r}")
    code = s.create(URL, now=100, code="sale", seconds=60)
    assert code == "sale", f"Return the code that was asked for; got {code!r}"
    assert s.links.get("sale") == Link(URL, 160), (
        f"60 seconds after 100 is 160; stored {s.links.get('sale')!r}")
    got = s.create(URL, now=100, seconds=60)
    assert got == "b", f"The chosen code 'sale' uses up no number, so the next free code is 'b'; got {got!r}"
    assert s.links["b"].expires == 160, (
        f"A link with an automatic code expires too, at 160; got {s.links['b'].expires!r}")
    s.create(URL, now=100, code="now", seconds=0)
    assert s.links["now"].expires == 100, (
        f"0 seconds is not 'for ever': it expires at 100; got {s.links['now'].expires!r}")
    for when, url, why in ((120, "https://other.example", "is in use"), (120, URL, "is in use, even for the same url"),
                           (900, "https://other.example", "has expired, but it is printed somewhere")):
        try:
            s.create(url, now=when, code="sale")
        except ValueError:
            pass
        else:
            raise AssertionError(f"At {when} the code 'sale' {why}: raise ValueError")
    assert s.links["sale"].url == URL, "A refused request must not change the link that is there."


def s04():
    from links import respond
    got = respond(None, 5)
    assert got == (404, None), f"There is no such link: (404, None); got {got!r}"
    got = respond(Link(URL), 10 ** 9)
    assert got == (302, URL), f"A link without an end always works: (302, url); got {got!r}"
    link = Link(URL, expires=60)
    for now, want in ((59.9, (302, URL)), (60, (410, None)), (61, (410, None))):
        got = respond(link, now)
        assert got == want, f"The link expires at 60 and it is {now}: {want}; got {got!r}"
    got = respond(Link(URL, expires=59.5), 59.7)
    assert got == (410, None), f"It expired at 59.5 and it is 59.7: (410, None). Do not round; got {got!r}"
    got = respond(Link(URL, expires=0), 0)
    assert got == (410, None), f"A link that expires at 0 has an end: 0 is a time, not 'never'; got {got!r}"


# --- cache.py --------------------------------------------------------------------

def s05():
    from cache import LRU
    lru = LRU(3)
    lru.entries = {"a": 1, "b": 2, "c": 3}
    got = lru.get("x")
    assert got is None, f"'x' is not there: return None; got {got!r}"
    got = lru.get("a")
    assert got == 1, f"The entry of 'a' is 1; got {got!r}"
    assert lru.entries == {"a": 1, "b": 2, "c": 3}, f"Reading loses nothing; now it holds {lru.entries!r}"
    assert list(lru.entries) == ["b", "c", "a"], (
        f"'a' was just used, so it goes to the end: b, c, a; got {list(lru.entries)}")
    lru.get("c")
    assert list(lru.entries) == ["b", "a", "c"], f"Then 'c' is used: b, a, c; got {list(lru.entries)}"


def s06():
    from cache import LRU
    lru = LRU(2)
    for key in "abc":
        lru.put(key, key.upper())
    assert list(lru.entries) == ["b", "c"], (
        f"Two fit. 'a' is the oldest and leaves: b, c; got {list(lru.entries)}")
    lru.put("b", "new")
    assert lru.entries.get("b") == "new", f"The new entry replaces the old; got {lru.entries.get('b')!r}"
    assert list(lru.entries) == ["c", "b"], (
        f"'b' was stored again: nobody leaves, and 'b' is now the newest: c, b; got {list(lru.entries)}")
    lru.put("b", "again")
    assert list(lru.entries) == ["c", "b"], (
        f"'b' is inside already, so nobody has to leave: c, b; got {list(lru.entries)}")
    lru.put("d", "D")
    assert list(lru.entries) == ["b", "d"], f"Then 'd' pushes 'c' out: b, d; got {list(lru.entries)}"


def s07():
    from cache import cache_seconds
    for link, now, want, why in (
            (None, 100, 5, "no such link: 5 seconds"),
            (Link(URL), 100, 60, "a link that never expires: 60 seconds"),
            (Link(URL, expires=110), 100, 60, "a link that still works: 60 seconds"),
            (Link(URL, expires=100.5), 100.2, 60, "it works until 100.5: 60 seconds"),
            (Link(URL, expires=80), 100, 600, "it expired at 80: 600 seconds"),
            (Link(URL, expires=100), 100, 600, "it expires right now, so it is over: 600 seconds"),
            (Link(URL, expires=0), 0, 600, "0 is a time, not 'never': it is over, 600 seconds")):
        got = cache_seconds(link, now)
        assert _near(got, want), f"At {now}, {why}; got {got!r}"


def s08():
    from cache import spread
    for r, want in ((0, 60), (1, 48), (0.5, 54)):
        got = spread(60, r)
        assert _near(got, want), f"spread(60, {r}) should be {want}; got {got!r}"
    got = spread(10, 0.25)
    assert _near(got, 9.5), f"spread(10, 0.25) should be 9.5; got {got!r}"
    got = spread(5, 1)
    assert _near(got, 4), f"A fifth of 5 is 1, so 4 are left; got {got!r}"


def _loader(sim, links, seconds=2.0):
    asked = []

    async def load(code):
        asked.append(code)
        await sim.sleep(seconds)
        return links.get(code)
    return load, asked


def s09():
    from cache import LRU, read_through
    sim, cache = Sim(), LRU(10)
    link = Link(URL)
    load, asked = _loader(sim, {"a": link, "short": Link(URL, expires=30)})
    read = lambda code, r=0.5: read_through(cache, load, code, sim, _R(r))
    got = _run(sim, read("a"))
    assert got == link, f"Return the link that load gives; got {got!r}"
    entry = cache.entries.get("a")
    assert isinstance(entry, tuple) and len(entry) == 2 and entry[0] == link, (
        f"Keep the pair (link, fresh_until) in the cache; it holds {entry!r}")
    assert not _near(entry[1], 54), (
        "Loading took 2 seconds. Count from the moment the link arrives, not from the call.")
    assert _near(entry[1], 56), (
        f"It arrived at 2 and 60 seconds, spread with 0.5, are 54: fresh until 56; got {entry[1]!r}")
    got = _run(sim, read("a"))
    assert got == link and asked == ["a"], f"The second read comes from the cache; load was asked {asked}"
    sim.now = 56.0
    _run(sim, read("a"))
    assert asked == ["a", "a"], "At 56 it is not fresh any more: load again"
    sim.now, asked[:] = 100.0, []
    _run(sim, read("none")), _run(sim, read("none"))
    assert asked == ["none"], (
        "A code that does not exist is an answer too. Its entry is (None, fresh_until): use it "
        f"while it is fresh; load was asked {asked}")
    sim, cache = Sim(), LRU(1)
    load, asked = _loader(sim, {"over": Link(URL, expires=1), "a": link})
    _run(sim, read_through(cache, load, "over", sim, _R(0)))
    assert "over" in cache.entries, "Store every answer, also a link that has expired"
    assert _near(cache.entries["over"][1], 602), (
        f"When it arrives at 2 it has expired, so keep it 600 seconds; got {cache.entries['over'][1]!r}")
    _run(sim, read_through(cache, load, "a", sim, _R(0)))
    assert list(cache.entries) == ["a"], "This cache has room for one. Store with cache.put, which makes room."

    async def down(code):
        raise Unavailable("down")
    sim.now, before = 500.0, dict(cache.entries)
    assert _error(sim, read_through(cache, down, "a", sim, _R(0))), "load failed: let the error through"
    assert cache.entries == before, (
        "load failed. Leave the old entry where it is: a later stage needs it.")


def s10():
    from cache import LRU, change_link
    sim, new = Sim(), Link("https://new.example")
    database, cache = Database(sim, {"a": Link(URL)}), LRU(10)
    cache.entries = {"a": (Link(URL), 999.0), "b": (None, 999.0)}
    seen = []

    async def visitor():        # comes while the write is on its way
        await sim.sleep(0.05)
        seen.append("a" in cache.entries)
        cache.entries.setdefault("a", (database.links["a"], 999.0))

    async def both():
        task = sim.start(visitor())
        _awaited(await change_link(cache, database, "a", new))
        await task
    sim.run(both())
    assert database.writes == 1, f"Use database.write, once: links in the real database are far away; you made {database.writes} writes"
    assert database.links["a"] == new, "The database must have the new link"
    assert "a" not in cache.entries, (
        "A visitor came during the write and put the old link back into the cache. Write first, "
        "then remove." if seen == [False] else "Remove the code from the cache after the write")
    assert "b" in cache.entries, "Remove only this code. The others are still right."
    try:
        sim.run(change_link(cache, database, "a", new))
    except KeyError:
        raise AssertionError("This code was not in the cache. cache.remove can deal with that") from None
    sim.run(both())
    assert "a" not in cache.entries, (
        "The code was not in the cache before, but a visitor put the old link there during the write. "
        "Remove it in every case.")
    database.down = True
    cache.entries["a"] = (new, 999.0)
    assert _error(sim, change_link(cache, database, "a", Link(URL))), (
        "The write failed. The owner must hear of it: let the error through.")


def s11():
    from cache import SingleFlight
    sim, calls = Sim(), []
    flights = SingleFlight(sim)

    def work(name, fails=None, seconds=1):
        async def go():
            calls.append(name)
            await sim.sleep(seconds)
            if fails:
                raise fails("no")
            return f"{name}{len(calls)}"
        return go
    got = _all(sim, [flights.run("a", work("a")) for _ in range(5)])
    assert calls == ["a"], f"Five callers at once, one piece of work; it ran {len(calls)} times"
    assert [value for value, _ in got] == ["a1"] * 5, f"All five get the same result; got {got!r}"
    calls.clear()
    got = _all(sim, [flights.run("a", work("a")), flights.run("b", work("b"))])
    assert sorted(calls) == ["a", "b"], f"Another key is other work: a and b each run once; ran {calls}"
    assert _near(got[0][1], got[1][1]), "Two keys must not wait for each other."
    calls.clear()

    async def late():
        await sim.sleep(2)
        return await flights.run("slow", work("slow"))
    _all(sim, [flights.run("slow", work("slow", seconds=3)), flights.run("a", work("a")), late()])
    assert sorted(calls) == ["a", "slow"], (
        f"'a' is done, but 'slow' is still running: remove only your own key; ran {calls}")
    assert not flights.running, f"Nothing is running, so self.running is empty; it holds {list(flights.running)}"
    for error in (Unavailable, KeyError):
        calls.clear()
        got = _all(sim, [flights.run("a", work("a", fails=error)) for _ in range(3)])
        assert len(calls) == 1 and all(isinstance(v, error) for v, _ in got), (
            f"The work failed: each of the three gets the error, and it ran once; got {got!r}")
        assert not flights.running, (
            f"After {error.__name__} the key is still in self.running, so everybody later gets the old "
            "error. Remove it in every case.")
    calls.clear()

    async def twice():
        await flights.run("a", work("a"))
        await flights.run("a", work("a"))
    _all(sim, [twice() for _ in range(5)])
    assert len(calls) == 2, (
        f"Five callers ask twice in a row: 2 pieces of work; it ran {len(calls)} times. Only the one who "
        "started the work may remove the key, or somebody removes the next task.")
    calls.clear()
    got = _run(sim, flights.run("a", work("a")))
    assert got == "a1", f"The next caller starts fresh work; got {got!r}"


# --- pool.py ---------------------------------------------------------------------

def _pool(size, seconds=0.1):
    from pool import Pool
    sim, made = Sim(), []

    async def connect():
        made.append(len(made))
        await sim.sleep(seconds)
        return f"c{len(made)}"
    return sim, Pool(sim, connect, size), made


def s12():
    sim, pool, made = _pool(2)
    pool.idle, pool.opened = ["ready"], 1
    got = _run(sim, pool.acquire())
    assert got == "ready" and not made, f"An idle connection comes first; got {got!r}"
    assert pool.idle == [], "It is lent out now, so it is not idle"
    assert pool.opened == 1, (
        f"self.opened is how many exist, lent out or not. Lending an old one changes nothing: 1; got {pool.opened}")
    sim, pool, made = _pool(2)
    got = []

    async def borrow(name=None):
        value = _awaited(await pool.acquire())
        got.append((name, value) if name else value)
    for _ in range(3):
        sim.start(borrow())
    sim.run(_sleep(sim, 5))
    assert len(made) == 2, (
        f"The size is 2, so three callers at once open 2 connections; you opened {len(made)}. "
        "Count a new one BEFORE you wait for it.")
    assert len(got) == 2 and pool.opened == 2, f"Two have a connection, one waits; got {got!r}"
    assert len(pool.waiting) == 1, f"The third stands in self.waiting; there are {len(pool.waiting)}"
    pool.waiting[0].set("from a friend")
    sim.run(_sleep(sim, 1))
    assert got[2:] == ["from a friend"], (
        f"The one who waits returns what its event brings; got {got[2:]!r}")
    pool.waiting.clear()
    for name in ("first", "second"):
        sim.start(borrow(name))
    sim.run(_sleep(sim, 1))
    pool.waiting.popleft().set("c1")
    sim.run(_sleep(sim, 1))
    assert got[3:] == [("first", "c1")], f"Join the queue at its right end, behind the others; got {got[3:]!r}"


async def _sleep(sim, seconds):
    await sim.sleep(seconds)


def s13():
    sim, pool, _ = _pool(2)
    pool.opened = 2
    pool.release("c1")
    assert pool.idle == ["c1"], f"Nobody waits: it becomes idle; idle is {pool.idle!r}"
    pool.idle = []
    gates = [sim.event(), sim.event()]
    pool.waiting.extend(gates)
    pool.release("c2")
    assert gates[0].done and gates[0].value == "c2", (
        "Somebody waits: give the connection to the one who came first, with .set(connection)")
    assert not gates[1].done, "One connection, one caller: wake only the first."
    assert pool.idle == [], "The connection is in use again. It must not be idle as well."
    assert list(pool.waiting) == gates[1:], "The one who got it leaves the queue."
    assert pool.opened == 2, (
        f"self.opened is how many exist. A connection that comes back is still open: 2; got {pool.opened}")


def s14():
    sim, pool, made = _pool(1)

    async def good(connection):
        await sim.sleep(1)
        return f"read with {connection}"

    def bad(error):
        async def work(connection):
            await sim.sleep(1)
            raise error("broken")
        return work
    got = _run(sim, pool.use(good))
    assert got == "read with c1", f"Return what work returns, and give it the connection; got {got!r}"
    assert pool.idle == ["c1"], "The connection must come back to the pool afterwards."
    for error in (KeyError, Unavailable):
        assert _error(sim, pool.use(bad(error)), error), "The error of work goes to the caller."
        assert pool.idle == ["c1"], (
            f"work failed with {error.__name__}, and self.idle is {pool.idle!r}. The connection must come "
            "back once, whatever the error.")
    got = _all(sim, [pool.use(good) for _ in range(3)])
    times = [when - got[0][1] for _, when in got]
    assert len(made) == 1 and all(_near(t, i) for i, t in enumerate(times)), (
        f"One connection serves three callers, one after the other: 0, 1, 2 seconds; got {times}")
    sim, pool, _ = _pool(1)

    async def refused():
        raise Unavailable("too many connections")
    pool.connect = refused
    assert _error(sim, pool.use(good)), "No connection: the error goes to the caller"
    assert pool.idle == [], f"Nothing was borrowed, so nothing comes back; self.idle is {pool.idle!r}"


# --- limits.py -------------------------------------------------------------------

def s15():
    from limits import fixed_window
    counts = {}
    ask = lambda client, now: fixed_window(counts, client, now, limit=2, seconds=60)
    got = [ask("ann", 59) for _ in range(4)]
    assert got == [True, True, False, False], f"The limit is 2: yes, yes, no, no; got {got!r}"
    assert ask("bob", 59) is True, "Ann has used her limit. Bob has his own."
    assert ask("ann", 60) is True, "At 60 a new window begins, and Ann starts again from 0."
    assert counts == {("ann", 0): 2, ("bob", 0): 1, ("ann", 1): 1}, (
        f"Count only what passes, under (client, window number); counts is {counts!r}")
    got = [fixed_window(counts := {}, "ann", 5, 1, seconds=10), fixed_window(counts, "ann", 15, 1, seconds=10)]
    assert got == [True, True], f"With windows of 10 seconds, 5 and 15 are in different ones; got {got!r}"
    got = fixed_window({}, "ann", 0, limit=0, seconds=60)
    assert got is False, f"With a limit of 0 nothing passes; got {got!r}"


def s16():
    from limits import sliding_count
    for now, want, why in ((120, 120, "the window has just begun: the previous one counts fully"),
                           (150, 70, "halfway: half of the previous one"),
                           (165, 45, "three quarters: a quarter of the previous one")):
        got = sliding_count(before=100, current=20, now=now, seconds=60)
        assert _near(got, want), f"100 before, 20 now, second {now}: {why}, {want}; got {got!r}"
    got = sliding_count(before=8, current=1, now=15, seconds=10)
    assert _near(got, 5), f"Windows of 10 seconds, second 15 is halfway: 4 + 1; got {got!r}"
    got = sliding_count(before=2, current=6, now=15, seconds=10)
    assert _near(got, 7), f"Half of the 2 before, and the 6 now, are 7; got {got!r}"
    got = sliding_count(before=3, current=1, now=12.5, seconds=10)
    assert _near(got, 3.25), f"Three quarters of 3, and 1, are 3.25. Do not round; got {got!r}"


def s17():
    from limits import refill
    for args, want, why in (((1, 10, 12, 3, 50), 7, "2 seconds bring 6 tokens"),
                            ((1, 10, 12, 3, 5), 5, "only 5 fit"),
                            ((0.25, 0, 0.5, 1, 5), 0.75, "half a second brings half a token"),
                            ((0, 0, 1, 0.001, 5), 0.001, "one second at a very slow rate"),
                            ((2, 7, 7, 3, 5), 2, "no time has passed")):
        got = refill(*args)
        assert _near(got, want), f"refill{args}: {why}, so {want}; got {got!r}"


def s18():
    from limits import Bucket
    b = Bucket(rate=1, size=2, now=10)
    got = [b.take(10) for _ in range(3)]
    assert got == [True, True, False], f"2 tokens: yes, yes, no; got {got!r}"
    got = [b.take(10.5), b.take(11), b.take(11)]
    assert got == [False, True, False], (
        f"Half a token does not pay, but it is kept: at 10.5 no, at 11 yes, then no; got {got!r}. "
        "Store the new tokens and the new self.last at every call, also when you say no, and "
        "call refill before you change self.last.")
    b = Bucket(rate=1, size=5, now=0)
    b.tokens = 1.75
    b.take(0)
    assert _near(b.tokens, 0.75), f"1.75 tokens less 1 are 0.75; got {b.tokens!r}"
    b = Bucket(rate=1, size=1, now=0)
    got = [b.take(t) for t in (0, 0.25, 0.5, 0.75)]
    assert got == [True, False, False, False], (
        f"One token a second: after 0 there is none before 1; got {got!r}. If self.last stays behind "
        "when you say no, the same time is counted again and again.")
    b = Bucket(rate=1, size=2, now=10)
    got = [b.take(1000) for _ in range(3)]
    assert got == [True, True, False], f"After a long rest the bucket holds 2, not 989; got {got!r}"


def s19():
    from limits import Bucket
    b = Bucket(rate=2, size=5, now=0)
    b.tokens = 0.5
    got = b.wait(0)
    assert _near(got, 0.25), f"Half a token is missing and 2 come per second: 0.25 s; got {got!r}"
    got = b.wait(0.125)
    assert _near(got, 0.125), (
        f"An eighth of a second later there are 0.75 tokens: 0.125 s; got {got!r}. The stored number "
        "is old: work out what there is now.")
    got = b.wait(3)
    assert _near(got, 0), f"There are enough by then: 0, not a negative time; got {got!r}"
    late = Bucket(rate=1, size=5, now=100)
    late.tokens = 0.25
    got = late.wait(100.25)
    assert _near(got, 0.5), f"0.25 tokens at 100 are 0.5 at 100.25, and half a token takes 0.5 s; got {got!r}"
    assert (b.tokens, b.last) == (0.5, 0), "wait only answers a question: leave tokens and last alone."


def s20():
    from limits import Limiter
    limiter = Limiter(rate=0.5, size=2)
    got = [limiter.check("ann", 0) for _ in range(3)]
    assert _near(got[0], 0) and _near(got[1], 0), f"Ann's first two pass: 0; got {got!r}"
    assert _near(got[2], 2), f"Then one token takes 2 seconds at 0.5 per second; got {got[2]!r}"
    got = limiter.check("bob", 0)
    assert _near(got, 0), f"Bob has a bucket of his own; got {got!r}"
    got = limiter.check("ann", 1)
    assert _near(got, 1), f"One second later Ann has half a token, so 1 second is left; got {got!r}"
    got = limiter.check("ann", 2)
    assert _near(got, 0), f"2 seconds later Ann has a token again; got {got!r}"
    got = [limiter.check("late", 100) for _ in range(3)]
    assert _near(got[1], 0) and _near(got[2], 2), (
        f"A client that first comes at 100 gets a full bucket of 2 at 100; got {got!r}")


def s21():
    from limits import Limiter
    limiter = Limiter(rate=1, size=2)
    limiter.check("quiet", 0)
    for _ in range(2):
        limiter.check("busy", 9)
    limiter.check("new", 10)
    busy = limiter.buckets["busy"]
    limiter.forget(10)
    assert "quiet" not in limiter.buckets, (
        "'quiet' came at 0 and has been full for a long time. The number in its bucket is old: "
        "work out what it holds now.")
    assert set(limiter.buckets) == {"busy", "new"}, (
        f"'busy' and 'new' are not full yet: keep them, or they get free tokens; kept {sorted(limiter.buckets)}")
    assert limiter.buckets["busy"] is busy and _near(limiter.check("busy", 10), 0), (
        "The buckets that stay must stay as they are.")
    other = Limiter(rate=1, size=2)
    other.check("one", 0)
    other.forget(1)
    assert not other.buckets, "'one' used 1 of 2 tokens at 0, so at 1 its bucket is full: forget it"
    slow = Limiter(rate=0.5, size=4)
    for _ in range(4):
        slow.check("ann", 0)
    for now in (2, 4, 7):
        slow.forget(now)
        assert "ann" in slow.buckets, f"4 tokens at 0.5 per second take 8 seconds: at {now} it is not full"
    got = slow.buckets["ann"].wait(7), [slow.check("ann", 7) for _ in range(4)][-1]
    assert _near(got[0], 0) and _near(got[1], 1), (
        "At 7 Ann has 3.5 tokens, so three requests pass and the fourth waits 1 second. forget must not "
        f"change a bucket that stays; got {got!r}")
    limiter.forget(11 + 1)
    assert not limiter.buckets, f"At 12 all are full again, exactly 2 of 2; kept {sorted(limiter.buckets)}"


# --- balance.py ------------------------------------------------------------------

def s22():
    from balance import take_turns
    servers, last, got = ["a", "b", "c"], None, []
    for _ in range(5):
        last = take_turns(servers, {"a", "b", "c"}, last)
        got.append(last)
    assert got == ["a", "b", "c", "a", "b"], f"Round and round: a, b, c, a, b; got {got!r}"
    got = take_turns(servers, {"a", "c"}, "a")
    assert got == "c", f"'b' is down, so after 'a' comes 'c'; got {got!r}"
    got = take_turns(servers, {"a", "c"}, "b")
    assert got == "c", f"The last one, 'b', is down now. After it still comes 'c'; got {got!r}"
    got = take_turns(servers, {"b", "c"}, None)
    assert got == "b", f"The first time, 'a' is down: start with 'b'; got {got!r}"
    mixed, last, got = ["s9", "s10", "s8"], None, []
    for _ in range(4):
        last = take_turns(mixed, set(mixed), last)
        got.append(last)
    assert got == ["s9", "s10", "s8", "s9"], (
        f"The order is the order of the list, not of the names: s9, s10, s8, s9; got {got!r}")
    got = take_turns(servers, {"a"}, "a")
    assert got == "a", f"Only 'a' is up: it is its turn again; got {got!r}"
    got = take_turns(servers, set(), "a")
    assert got is None, f"All are down: None; got {got!r}"


def s23():
    from balance import Health, observe

    def after(health, answers):
        for ok in answers:
            observe(health, ok)
        return health.up
    assert after(Health(), [False, False]) is True, "Two bad checks are not enough: 3 take it down"
    assert after(Health(), [False] * 3) is False, "Three bad checks in a row take it down"
    assert after(Health(), [False, False, True, False, False]) is True, (
        "A good check in between starts the count again: 'in a row' means without a break")
    h = Health()
    after(h, [False] * 3)
    assert after(h, [True]) is False, "One good check is not enough to come back: it takes 2"
    assert after(h, [True]) is True, "Two good checks in a row bring it back"
    assert after(h, [False, False]) is True, "After a change the count starts at 0 again"
    h = Health(up=False)
    assert after(h, [True, False, True]) is False, "Good, bad, good is not two in a row"


def s24():
    from balance import least_busy
    got = least_busy({"a": 5, "b": 2, "c": 9}, {"a", "b", "c"})
    assert got == "b", f"'b' has the fewest; got {got!r}"
    got = least_busy({"a": 5, "b": 2, "c": 9}, {"a", "c"})
    assert got == "a", f"'b' is down, so 'a'; got {got!r}"
    busy = {"a": 5, "b": 2}
    got = least_busy(busy, {"a", "b", "new"})
    assert got == "new", f"'new' is not in busy, which means 0 requests; got {got!r}"
    assert busy == {"a": 5, "b": 2}, f"You were only asked: leave busy as it is; now it is {busy!r}"
    got = least_busy({"a": 10, "b": 9}, {"a", "b"})
    assert got == "b", f"9 is fewer than 10: compare numbers, not texts; got {got!r}"
    for start in range(1, 41):          # a set has no fixed order, so once could be luck
        names = {f"s{i:02d}" for i in range(start, start + 8)}
        got = least_busy({name: 3 for name in names}, names)
        assert got == f"s{start:02d}", f"All of {sorted(names)} are equally busy: the first by name, 's{start:02d}'; got {got!r}"
    got = least_busy({"a": 5}, set())
    assert got is None, f"None is up: None; got {got!r}"


def _ring(servers, copies=100):
    return sorted((place(f"{s}-{i}"), s) for s in servers for i in range(copies))


def s25():
    from balance import build_ring
    got = build_ring(["a", "b"], copies=3)
    assert isinstance(got, list) and len(got) == 6, f"2 servers with 3 copies are 6 pairs; got {got!r}"
    assert sorted(got) == _ring(["a", "b"], 3), (
        f"The positions of 'a' are place('a-0'), place('a-1'), place('a-2'); got {got!r}")
    assert got == sorted(got), "Sort the list by position, over all servers together."
    assert len(build_ring(["a"])) == 100, "Without a number, each server has 100 copies"


def s26():
    from balance import owner
    ring = [(100, "a"), (place("x"), "b"), (2 ** 32 - 1, "c")]
    got = owner(ring, "x")
    assert got == "b", f"A server exactly at the key's position owns it: 'b'; got {got!r}"
    got = owner([(100, "a"), (2 ** 32 - 1, "c")], "x")
    assert got == "c", f"Walk forward from the key: the next is 'c'; got {got!r}"
    got = owner([(100, "a"), (200, "b")], "x")
    assert got == "a", f"No position after the key: a circle starts again at the first, 'a'; got {got!r}"
    keys = [f"code{i}" for i in range(2000)]
    three, four = _ring("abc"), _ring("abcd")
    moved = [k for k in keys if owner(three, k) != owner(four, k)]
    assert all(owner(four, k) == "d" for k in moved), "When 'd' joins, a code may only move to 'd'"
    assert 0.1 < len(moved) / len(keys) < 0.4, (
        f"About a quarter of the codes should move to the 4th server; {len(moved)} of 2000 did")


def s27():
    from balance import owners
    ring = [(100, "a"), (200, "a"), (300, "b"), (400, "a"), (500, "c")]
    got = owners(ring, "x", 2)
    assert got == ["a", "b"], f"Walking from the start: a, a, b. Different ones: a, b; got {got!r}"
    got = owners(ring, "x", 3)
    assert got == ["a", "b", "c"], f"Three different servers: a, b, c; got {got!r}"
    got = owners(ring, "x", 9)
    assert got == ["a", "b", "c"], f"There are only three: return those; got {got!r}"
    got = owners([(i, "a") for i in range(9)] + [(100, "b")], "x", 2)
    assert got == ["a", "b"], f"Nine positions of 'a', then 'b': keep walking; got {got!r}"
    got = owners([(100, "a"), (place("x"), "b"), (2 ** 32 - 1, "c")], "x", 2)
    assert got == ["b", "c"], f"'b' is exactly at the key's position, so it is the first, as in owner; got {got!r}"
    got = owners([(100, "a"), (200, "c"), (300, "b")], "x", 2)
    assert got == ["a", "c"], f"The order is the order on the circle, not of the names: a, c; got {got!r}"
    ring = [(100, "a"), (200, "b"), (2 ** 32 - 1, "c")]
    got = owners(ring, "x", 2)
    assert got == ["c", "a"], f"Start at the key ('c' comes next), then go round to 'a'; got {got!r}"


# --- faults.py -------------------------------------------------------------------

def s28():
    from faults import backoff
    for attempt, want in ((0, 0.1), (1, 0.2), (3, 0.8), (5, 3.2), (6, 5), (30, 5)):
        got = backoff(attempt, 1)
        assert _near(got, want), f"The longest wait after attempt {attempt} is {want}; got {got!r}"
    got = backoff(3, 0.25)
    assert _near(got, 0.2), f"A quarter of 0.8 is 0.2; got {got!r}"
    got = backoff(30, 0.5)
    assert _near(got, 2.5), f"Limit first, then the random part: half of 5; got {got!r}"
    assert _near(backoff(3, 0), 0), "With r = 0 there is no wait at all"


def s29():
    from faults import Budget
    b = Budget(saved=2.5)
    got = [b.spend() for _ in range(3)]
    assert got == [True, True, False], f"2.5 pays for two retries: yes, yes, no; got {got!r}"
    assert _near(b.saved, 0.5), f"A refused retry costs nothing: 0.5 are left; got {b.saved!r}"
    b = Budget(saved=1)
    assert b.spend() is True, "Exactly 1 is enough"


class _Purse:
    """A budget that notes how often it was asked."""
    def __init__(self, coins):
        self.coins, self.asked = coins, 0

    def earn(self):
        raise AssertionError("Do not call budget.earn() in retry: a retry must not pay for the next one")

    def spend(self):
        self.asked += 1
        self.coins -= 1
        return self.coins >= 0


def s30():
    from faults import retry

    def failing(sim, times, error=Unavailable):
        calls = []

        async def work():
            calls.append(sim.now)
            if len(calls) <= times:
                raise error(f"failure {len(calls)}")
            return "fine"
        return work, calls
    sim, purse = Sim(), _Purse(9)
    work, calls = failing(sim, 2)
    got = _run(sim, retry(sim, work, 3, purse, _R(1)))
    assert got == "fine" and len(calls) == 3, f"Two failures, then it works; got {got!r} after {len(calls)} calls"
    assert _near(calls[1], 0.1) and _near(calls[2], 0.3), (
        f"Wait 0.1 after the first and 0.2 after the second: calls at 0, 0.1, 0.3; got {calls}")
    assert purse.asked == 2, f"Two retries, two payments; you asked the budget {purse.asked} times"
    sim, calls = Sim(), []

    async def nothing():
        calls.append(sim.now)
    got = _run(sim, retry(sim, nothing, 3, _Purse(9), _R(1)))
    assert got is None and len(calls) == 1, f"None is an answer too: do not ask again; made {len(calls)} calls"

    class Two:
        values = [1, 0.5]

        def random(self):
            return self.values.pop(0)
    sim = Sim()
    work, calls = failing(sim, 2)
    _run(sim, retry(sim, work, 3, _Purse(9), Two()))
    assert _near(calls[2], 0.2), "Take a new random number for each wait"
    sim, purse = Sim(), _Purse(9)
    work, calls = failing(sim, 9)
    error = _error(sim, retry(sim, work, 3, purse, _R(1)))
    assert error and len(calls) == 3, f"attempts=3 means 3 calls in all, then the error; it made {len(calls)}"
    assert str(error) == "failure 3", f"The caller gets the last error; got {error}"
    assert _near(sim.now, 0.3), f"After the last failure there is nothing to wait for; it ended at {sim.now:.1f}, not 0.3"
    assert purse.asked == 2, f"Pay only for a retry that will happen: 2 payments; got {purse.asked}"
    sim = Sim()
    work, calls = failing(sim, 9)
    error = _error(sim, retry(sim, work, 5, _Purse(1), _R(1)))
    assert error and len(calls) == 2, f"The budget pays for one retry: 2 calls, then the error; made {len(calls)}"
    assert _near(sim.now, 0.1), "The budget is empty: give up at once, without waiting."
    for error in (ValueError, KeyError):
        sim = Sim()
        work, calls = failing(sim, 9, error)
        assert _error(sim, retry(sim, work, 5, _Purse(9), _R(1)), error) and len(calls) == 1, (
            f"A {error.__name__} will not get better. Only Unavailable is tried again; made {len(calls)} calls")


def s31():
    from faults import Breaker
    b = Breaker(limit=3, window=10)
    for now in (0, 1):
        b.failed(now)
    assert b.opened is None, "2 failures with a limit of 3: stay closed"
    b.failed(2)
    assert b.opened == 2, f"The third failure within 10 seconds opens it, at 2; opened is {b.opened!r}"
    b = Breaker(limit=3, window=10)
    for now in (0, 60, 120, 180):
        b.failed(now)
    assert b.opened is None, "One failure a minute is normal. Only the last 10 seconds count."
    assert b.failures == [180], f"Drop the old ones, or the list grows for ever; it holds {b.failures!r}"
    b = Breaker(limit=3, window=10)
    for now in (0, 8, 11):
        b.failed(now)
    assert b.opened is None, "0, 8 and 11: at 11 the first is 11 seconds old, so only 2 count. Stay closed"
    b.failed(12)
    assert b.opened == 12, (
        f"8, 11 and 12 are within 10 seconds, so it opens at 12; opened is {b.opened!r}. Drop only the "
        "old failures, not the whole list.")
    assert b.testing is False, "It has just opened. No test is out yet."
    b = Breaker(limit=2, window=3)
    b.failed(50), b.failed(54)
    assert b.opened is None, "With a window of 3 seconds, 50 and 54 are too far apart: use self.window"
    b = Breaker(limit=2, window=10)
    b.failed(0), b.failed(10)
    assert b.opened is None, "A failure that is exactly 10 seconds old no longer counts"


def s32():
    from faults import Breaker
    b = Breaker(pause=5)
    assert b.allow(0) is True and b.testing is False, "Closed: everything passes, and nothing is a test"
    b.opened = 0
    got = [b.allow(t) for t in (0, 4.95)]
    assert got == [False, False], (
        f"Open since 0 with a pause of 5: no at 0 and at 4.95; got {got!r}. 0 is a time, not 'closed'.")
    got = [b.allow(5), b.allow(5), b.allow(60)]
    assert got == [True, False, False], (
        f"The pause is over: one test goes out, and the others wait for its result; got {got!r}")
    assert b.testing is True, "Remember in self.testing that the test is out"
    assert b.opened == 0, "The breaker is still open until the test comes back"
    b = Breaker(pause=2.5)
    b.opened = 100
    got = [b.allow(102.4), b.allow(102.5)]
    assert got == [False, True], f"Open since 100 with a pause of 2.5: no at 102.4, yes at 102.5; got {got!r}"


def s33():
    from faults import Breaker

    def testing():
        b = Breaker(limit=3, pause=5)
        b.failures, b.opened, b.testing = [1, 2, 3], 3, True
        return b
    b = testing()
    b.tested(True, 9)
    assert b.testing is False, "The test is back: self.testing is False"
    assert b.opened is None, f"It worked: close, so self.opened is None; got {b.opened!r}"
    assert b.failures == [], "Forget the old failures, or the next single one opens it again"
    b = testing()
    b.tested(False, 9)
    assert b.testing is False, "It failed, but this test is over: self.testing is False"
    assert b.opened == 9, f"It failed: a new pause starts now, at 9; opened is {b.opened!r}"
    b = testing()
    b.tested(False, 60)
    assert b.opened == 60, (
        f"The old failures are long ago, but the test failed: open from 60; opened is {b.opened!r}")


def s34():
    from cache import LRU
    from faults import read_or_stale
    sim, cache = Sim(), LRU(9)
    old, new = Link("https://old.example"), Link(URL)
    cache.entries = {"a": (old, 1.0), "gone": (None, 1.0)}
    sim.now = 500.0

    reads = []

    async def works():
        reads.append(1)
        await sim.sleep(1)
        return new

    async def down():
        await sim.sleep(1)
        raise Unavailable("down")

    async def broken():
        raise KeyError("a bug")
    async def gone():
        return None
    got = _run(sim, read_or_stale(cache, gone, "a"))
    assert got is None, f"The read works and says: no such code. That is the answer, not the old link; got {got!r}"
    got = _run(sim, read_or_stale(cache, works, "a"))
    assert got == new, f"The read works: return its link, not the old one; got {got!r}"
    assert len(reads) == 1, f"Read once; you read {len(reads)} times"
    for visitor in ("first", "second"):
        try:
            got = _run(sim, read_or_stale(cache, down, "a"))
        except Unavailable:
            raise AssertionError(f"The {visitor} visitor should get the old link, and leave it there") from None
        assert got == old, f"Down: return the link of the old entry, without its time; got {got!r}"
    try:
        got = _run(sim, read_or_stale(cache, down, "gone"))
    except Unavailable:
        raise AssertionError("The old entry says that there is no such code. That is an answer: None") from None
    assert got is None, f"The old entry says there is no such code: None; got {got!r}"
    assert _error(sim, read_or_stale(cache, down, "new")), "Nothing in the cache: let the error through"
    assert _error(sim, read_or_stale(cache, broken, "a"), KeyError), (
        "Only Unavailable is covered up. Any other error is a bug, and somebody must see it.")


def s35():
    from faults import should_refuse
    for args, want, why in (((100, 10, 0.05, 0.4), True, "10 groups of 0.05 s are 0.5 s, more than 0.4"),
                            ((100, 10, 0.05, 0.6), False, "0.5 s is less than 0.6"),
                            ((8, 4, 0.5, 1.0), False, "exactly 1 s is still fine"),
                            ((19, 10, 0.05, 0.06), True, "9 more after the first group: about 0.1 s, not 0.05"),
                            ((14, 10, 0.05, 0.06), True, "about 1.4 groups of 0.05 s, more than 0.06"),
                            ((0, 10, 5.0, 1.0), False, "nobody is ahead, so there is no wait"),
                            ((100, 100, 0.5, 0.6), False, "with 100 workers it is one group")):
        got = should_refuse(*args)
        assert got == want, f"should_refuse{args}: {why}; got {got!r}"


# --- clicks.py -------------------------------------------------------------------

def s36():
    from clicks import Batcher
    b = Batcher(size=3, seconds=10)
    got = [b.add("x", 1), b.add("y", 2)]
    assert got == [[], []], f"The group of 3 is not full: empty lists; got {got!r}"
    assert b.since == 1, f"self.since is when the FIRST item came, 1; got {b.since!r}"
    got = b.add("z", 3)
    assert got == ["x", "y", "z"], f"The third fills it: return all three; got {got!r}"
    assert b.items == [], f"The next group starts empty; it holds {b.items!r}"
    b.add("w", 7)
    assert b.items == ["w"] and b.since == 7, f"The next group begins at 7; got {b.items!r} since {b.since!r}"
    b = Batcher(size=3, seconds=10)
    b.add("x", 0), b.add("y", 0.9)
    assert b.since == 0, f"The first came at 0, and 0 is a time like any other; since is {b.since!r}"
    got = Batcher(size=1, seconds=10).add("x", 0)
    assert got == ["x"], f"With a size of 1 every item leaves at once; got {got!r}"


def s37():
    from clicks import Batcher
    b = Batcher(size=9, seconds=2)
    got = b.tick(100)
    assert got == [], f"Nothing inside, nothing to hand over; got {got!r}"
    b.items, b.since = ["x", "y"], 50
    got = b.tick(51.9)
    assert got == [] and b.items == ["x", "y"], f"It came at 50. At 51.9 it has not waited 2 seconds; got {got!r}"
    got = b.tick(52)
    assert got == ["x", "y"], f"At 52 it has: hand over the group; got {got!r}"
    assert b.items == [], "The group left, so the next one is empty"
    b = Batcher(size=9, seconds=0.5)
    b.items, b.since = ["x"], 0
    got = b.tick(0.6)
    assert got == ["x"], f"The limit is 0.5 seconds and 0.6 have passed: hand it over; got {got!r}"


def s38():
    from clicks import bump
    rows = {}
    for r in (0.0, 0.3, 0.6, 0.99):
        bump(rows, "a", 1, 4, r)
    assert rows == {("a", 0): 1, ("a", 1): 1, ("a", 2): 1, ("a", 3): 1}, (
        f"0, 0.3, 0.6 and 0.99 hit the rows 0, 1, 2 and 3; got {rows!r}")
    for r, want in ((0.24, 0), (0.26, 1), (0.49, 1), (0.51, 2), (0.74, 2), (0.76, 3)):
        bump(one := {}, "a", 1, 4, r)
        assert one == {("a", want): 1}, (
            f"Each of 4 rows gets a quarter of the numbers: {r} hits row {want}; got {one!r}")
    bump(other := {}, "b", 1, 10, 0.95)
    assert other == {("b", 9): 1}, f"With 10 rows, 0.95 hits row 9; got {other!r}"
    bump(rows, "a", 5, 4, 0.6)
    assert rows[("a", 2)] == 6, f"1 and 5 more are 6; got {rows[('a', 2)]!r}"


def s39():
    from clicks import total
    rows = {("a", 0): 3, ("a", 3): 5, ("b", 1): 9, ("a", 4): 100}
    before = dict(rows)
    got = total(rows, "a", 4)
    assert got == 8, f"Rows 0 to 3 of 'a' hold 3 and 5, and two are missing: 8; got {got!r}"
    assert total(rows, "zero", 4) == 0, "A link without clicks has 0"
    assert rows == before, "Reading must not create rows"


def s40():
    from clicks import Once
    sim, calls = Sim(), []
    once = Once(sim)

    def work(fails=False, gives="code"):
        async def go():
            calls.append(sim.now)
            await sim.sleep(1)
            if fails:
                raise Unavailable("no")
            return gives and f"{gives}{len(calls)}"
        return go
    got = [_run(sim, once.run("k", "x", work())) for _ in range(2)]
    assert got == ["code1", "code1"] and len(calls) == 1, (
        f"The second request gets the kept result, without new work; got {got!r} after {len(calls)} runs")
    got = _run(sim, once.run("other", "x", work()))
    assert got == "code2", f"Another key is another request, even if it looks the same; got {got!r}"
    calls.clear()
    got = _all(sim, [once.run("both", "x", work()) for _ in range(2)])
    assert len(calls) == 1 and got[0][0] == got[1][0], (
        f"Two at the same moment: one run, one result; it ran {len(calls)} times and gave {[v for v, _ in got]}")
    for _ in range(2):
        assert _error(sim, once.run("k", "something else", work()), ValueError), (
            "The key 'k' came with 'x' before. With another request it is a mistake, every time: ValueError")
    got = _run(sim, once.run("k", "x", work()))
    assert got == "code1", f"Other keys came since. The result of 'k' is still kept; got {got!r}"
    calls.clear()
    _all(sim, [once.run(key, "same", work()) for key in ("k1", "k2")])
    assert len(calls) == 2, "Two keys are two requests, even at once and with the same content"
    make = lambda: ["create", URL]
    _run(sim, once.run("list", make(), work()))
    try:
        _run(sim, once.run("list", make(), work()))
    except ValueError:
        raise AssertionError("The same request sent again is equal, but not the same object") from None
    calls.clear()

    async def conflict():
        first = sim.start(once.run("race", "x", work()))
        await sim.sleep(0.5)
        try:
            await once.run("race", "y", work())
        except ValueError:
            return "refused", await first
        return "accepted", await first
    got = _run(sim, conflict())
    assert got[0] == "refused", "The first one is still running, and its key is already taken: ValueError"
    calls.clear()
    assert _error(sim, once.run("bad", "x", work(fails=True))), "A failure goes to the caller"
    assert len(calls) == 1, f"One request, one run: whether to try again is up to the caller; it ran {len(calls)} times"
    try:
        got = _run(sim, once.run("bad", "x", work(gives="late")))
    except Unavailable:
        raise AssertionError("A failure is not kept: the next try does the work again") from None
    assert str(got).startswith("late"), f"A failure is not kept: the next try does the work; got {got!r}"
    calls.clear()
    got = [_run(sim, once.run("empty", "x", work(gives=None))) for _ in range(2)]
    assert got == [None, None] and len(calls) == 1, "None can be a result too. Do not repeat the work."


# --- copies.py -------------------------------------------------------------------

def s41():
    from copies import newest
    old, new = ((9, "a"), "old"), ((10, "a"), "new")
    for items in ([old, None, new], [new, old], [None, new]):
        got = newest(items)
        assert got == new, f"The highest version of {items} is 10; got {got!r}"
    pair = [((5, "a"), {"n": 1}), ((5, "b"), {"n": 2})]
    for items in (pair, pair[::-1]):
        got = newest(items)
        assert got == pair[1], f"Same number: the writer decides, and 'b' is higher, in any order; got {got!r}"
    same = ((5, "a"), {"n": 1})
    assert newest([same, same]) == same, "Two copies of one item: compare the versions, not the values"
    try:
        newest([((5, "a"), object()), ((5, "a"), object())])
    except TypeError:
        raise AssertionError("Compare only the versions. Not all values can be compared.") from None
    for items in ([None, None], []):
        assert newest(items) is None, f"newest({items}) should be None"


def _replicas(sim, seconds):
    return [Replica(sim, f"r{i + 1}", s) for i, s in enumerate(seconds)]


def s42():
    from copies import write_copies
    item = ((1, "me"), "x")
    sim = Sim()
    three = _replicas(sim, (1, 2, 9))
    _run(sim, write_copies(sim, three, "a", item, 2))
    assert _near(sim.now, 2), (
        f"They answer after 1, 2 and 9 seconds. All at once, the 2nd is there after 2; it took {sim.now:g}")
    assert three[0].items == three[1].items == {"a": item}, "The first two must have the item"
    sim.run(_sleep(sim, 10))
    assert three[2].items == {"a": item}, "The slow one gets the item as well, only later: write to all"
    sim = Sim()
    three = _replicas(sim, (1, 2, 9))
    three[0].down = True
    _run(sim, write_copies(sim, three, "a", item, 2))
    assert _near(sim.now, 9), "One is down: the other two are enough"
    three[1].down = True
    assert _error(sim, write_copies(sim, three, "a", item, 2)), (
        "Two are down and you need 2: you cannot promise that it is saved, so the caller gets Unavailable")
    for need, seconds in ((1, 1), (3, 9)):
        sim = Sim()
        _run(sim, write_copies(sim, _replicas(sim, (1, 2, 9)), "a", item, need))
        assert _near(sim.now, seconds), f"With need={need} it takes {seconds} seconds; it took {sim.now:g}"


def s43():
    from copies import read_copies
    old, new = ((1, "me"), "old"), ((2, "me"), "new")
    sim = Sim()
    three = _replicas(sim, (1, 2, 9))
    three[0].items, three[1].items, three[2].items = {"a": old}, {"a": new}, {"a": new}
    got = _run(sim, read_copies(sim, three, "a", 2))
    assert got == new, f"The first answers are old and new: return the newest; got {got!r}"
    assert _near(sim.now, 2), f"Ask all at once and stop after 2 answers: 2 seconds; it took {sim.now:g}"
    three[0].items = {}
    got = _run(sim, read_copies(sim, three, "a", 2))
    assert got == new, f"One has nothing, one has the new item; got {got!r}"
    got = _run(sim, read_copies(sim, three, "nothing", 2))
    assert got is None, f"Nobody has it: None; got {got!r}"
    for need, seconds in ((1, 1), (3, 9)):
        start = sim.now
        _run(sim, read_copies(sim, three, "a", need))
        assert _near(sim.now - start, seconds), (
            f"With need={need} it takes {seconds} seconds; it took {sim.now - start:g}")
    three[0].items, three[1].items = {"a": ((3, "a"), "low")}, {"a": ((3, "b"), "high")}
    got = _run(sim, read_copies(sim, three, "a", 2))
    assert got == ((3, "b"), "high"), f"Same number: 'b' is higher than 'a', as in newest; got {got!r}"
    three[0].down = True
    try:
        _run(sim, read_copies(sim, three, "a", 2))
    except Unavailable:
        raise AssertionError("One of three is down and you need 2. Ask all, and take the first who answer") from None
    three[0].down = three[1].down = True
    assert _error(sim, read_copies(sim, three, "a", 2)), "Only one is up and you need 2: Unavailable"


def s44():
    from copies import repair
    old, new = ((1, "me"), "old"), ((2, "me"), "new")
    sim = Sim()
    four = _replicas(sim, (0.01,) * 4)
    four[0].items, four[1].items, four[3].items = {"a": old}, {"a": new}, {"a": new, "b": old}
    writes = []
    for replica in four:
        real = replica.write
        replica.write = lambda key, item, real=real, name=replica.name: (writes.append(name), real(key, item))[1]
    got = _run(sim, repair(four, "a"))
    assert all(r.items.get("a") == new for r in four), (
        f"All four should have the new item now; they hold {[r.items.get('a') for r in four]}")
    assert got == ["r1", "r3"], f"r1 was old and r3 had nothing; got {got!r}"
    assert sorted(writes) == ["r1", "r3"], f"Write only to those who are behind; you wrote to {writes}"
    writes.clear()
    got = _run(sim, repair(four, "a"))
    assert got == [] and not writes, f"All agree: nothing to do; got {got!r} and writes to {writes}"
    a, b = ((3, "a"), "a wrote"), ((3, "b"), "b wrote")
    three = _replicas(sim, (0.01,) * 3)
    for replica, item in zip(three, (a, a, b)):
        replica.items = {"a": item}
    got = _run(sim, repair(three, "a"))
    assert got == ["r1", "r2"] and three[0].items["a"] == b, (
        f"Two have the older one and r3 the newest (3, 'b'). The newest wins, not the most common; got {got!r}")
    got = _run(sim, repair(four, "nobody"))
    assert got == [] and not writes, f"Nobody has this key: nothing to do; got {got!r}"


def s45():
    from copies import merge_counts
    a, b = {"x": 3, "y": 1}, {"x": 2, "y": 4, "z": 5}
    got = merge_counts(a, b)
    assert got == {"x": 3, "y": 4, "z": 5}, f"The larger number of each machine: x 3, y 4, z 5; got {got!r}"
    assert merge_counts(b, a) == got, "It must not matter who comes first"
    assert merge_counts(got, b) == got, "The same message again must change nothing: do not add"
    assert (a, b) == ({"x": 3, "y": 1}, {"x": 2, "y": 4, "z": 5}), "Return a new dict; leave the two alone"


def s46():
    from copies import compare
    for a, b, want in (({"x": 1}, {"x": 1}, "same"), ({}, {}, "same"), ({"x": 1, "y": 0}, {"x": 1}, "same"),
                       ({"x": 1}, {"x": 2}, "before"), ({"x": 1}, {"x": 1, "y": 1}, "before"),
                       ({"x": 2, "y": 1}, {"x": 1, "y": 1}, "after"), ({"x": 1, "z": 1}, {"x": 1}, "after"),
                       ({"x": 2, "y": 1}, {"x": 1, "y": 2}, "conflict"), ({"x": 1}, {"y": 1}, "conflict"),
                       ({"x": 9}, {"x": 1, "y": 1}, "conflict")):
        got = compare(a, b)
        assert got == want, f"compare({a}, {b}) should be {want!r}; got {got!r}"


# --- service.py ------------------------------------------------------------------

def s47():
    from service import servers_needed
    for args, want, why in (((1000, 0.2, 50), 7, "200 at once / 35 per server = 5.7, so 6, and 1 spare"),
                            ((1000, 0.4, 50), 13, "twice as slow: 11.4, so 12, and 1 spare"),
                            ((70, 1, 10), 11, "70 at once / 7 per server = exactly 10, and 1 spare"),
                            ((10, 1, 4), 5, "2.8 per server, so 3.6 servers: 4, and 1 spare. Do not round 2.8"),
                            ((17, 1, 4), 8, "2.8 per server, so 6.1 servers: 7, and 1 spare. Do not round 2.8"),
                            ((11, 0.5, 8), 2, "5.5 at once and 5.6 per server: 1, and 1 spare. Round only once"),
                            ((1, 0.01, 50), 2, "a tiny load still needs 1, and 1 spare")):
        got = servers_needed(*args)
        assert got == want, f"servers_needed{args}: {why}: {want}; got {got!r}"


def s48():
    from service import hits_needed
    for args, want in (((1000, 250), 0.75), ((1000, 50), 0.95), ((1000, 123), 0.877), ((300, 100), 2 / 3), ((200, 200), 0), ((100, 250), 0)):
        got = hits_needed(*args)
        assert _near(got, want), f"hits_needed{args} should be {want}; got {got!r}"


def _service(limit=10, **links):
    from service import Service
    sim = Sim()
    database = Database(sim, {"a": Link(URL), **links}, limit)
    return sim, database, Service(sim, database, Random(0))


def s49():
    sim, database, service = _service()
    got = _run(sim, service.ask_database("a"))
    assert got == Link(URL), f"Return the link from the database; got {got!r}"
    assert len(service.pool.idle) == 1 and database.open == 1, (
        "Use a connection from self.pool, and it comes back afterwards")
    got = _run(sim, service.ask_database("none"))
    assert got is None and service.breaker.failures == [], (
        f"A code that does not exist is an answer, not a failure: None; got {got!r}")
    database.down = True
    start = sim.now
    assert _error(sim, service.ask_database("a")), "The database is down: Unavailable"
    assert _near(sim.now - start, 0.5), (
        f"Give up after 0.5 seconds, not when the database does; it took {sim.now - start:.2f}")
    assert len(service.breaker.failures) == 1, "Tell the breaker about the failure: record(False, time)"
    assert _near(service.breaker.failures[0], sim.now), "The failure happened now, not when the read began"
    for _ in range(4):
        _error(sim, service.ask_database("a"))
    reads, start, known = database.reads, sim.now, list(service.breaker.failures)
    assert service.breaker.opened is not None, "Five failures in a row open the breaker"
    assert _error(sim, service.ask_database("a")) and database.reads == reads and _near(sim.now, start), (
        "The breaker is open: raise Unavailable at once, without a read")
    assert service.breaker.failures == known, "A request that never went out is not a failure of the database"
    for _ in range(4):          # a long outage: the tests fail as well
        sim.run(_sleep(sim, 6))
        _all(sim, [service.ask_database("a") for _ in range(5)])
    assert service.breaker.testing is False, "A test failed, and the breaker never heard of it: use record"
    assert service.breaker.opened is not None and sim.now - service.breaker.opened < 1, (
        "The last test failed just now, so a new pause starts now. Tell the breaker when you know the result, "
        "with record(False, time)")
    database.down = False
    sim.run(_sleep(sim, 6))
    try:
        got = _run(sim, service.ask_database("a"))
    except Unavailable as error:
        raise AssertionError(f"The database is back and the pause is over, but you still say: {error}") from None
    assert got == Link(URL) and service.breaker.opened is None, (
        "The pause is over and the test worked. Tell the breaker: record(True, time)")
    assert len(service.pool.idle) == service.pool.opened, (
        f"{service.pool.opened} connections were opened and only {len(service.pool.idle)} came back. A read "
        "that took too long must give its connection back too: let pool.use do it.")
    service.breaker.opened, links, database.links = -100.0, database.links, None
    assert _error(sim, service.ask_database("a"), AttributeError), "An unexpected error goes to the caller"
    assert service.breaker.opened is not None, "The test did not work, so the breaker must not close"
    assert service.breaker.testing is False, (
        "The test ended with another error than Unavailable, and the breaker still waits for its result. "
        "Tell it in every case.")
    database.links = links

    sim, database, service = _service()
    service.pool.waiting.extend(sim.event() for _ in range(49))
    start = sim.now
    assert _error(sim, service.ask_database("a")) and _near(sim.now, start), (
        "49 are waiting for 8 connections, more than 0.3 seconds: raise Unavailable at once")
    assert service.breaker.failures == [], "You refused by yourself: that is no failure of the database"
    service.breaker.opened = -100.0         # the pause is long over
    assert _error(sim, service.ask_database("a")), "49 are waiting: raise Unavailable"
    assert service.breaker.testing is False, (
        "You asked the breaker first and then refused. It gave you its one test, and it never comes "
        "back. Ask should_refuse before the breaker.")

    sim, database, service = _service()
    service.pool.opened = service.pool.size         # all are lent out
    start = sim.now
    assert _error(sim, sim.within(9, service.ask_database("a"))) and _near(sim.now - start, 0.5), (
        "All connections are lent out: give up after 0.5 seconds. The limit must hold for the wait and "
        "the read together, so put it around the use of the pool, not inside.")
    sim, database, service = _service()

    async def lend(seconds):
        await service.pool.use(lambda c: sim.sleep(seconds))
    waits = [lend(0.55) for _ in range(7)] + [lend(0.25)]      # 0.1 more to connect

    async def queue():
        await sim.sleep(0.2)
        database.down = True
        start = sim.now
        try:
            await service.ask_database("a")
        except Unavailable:
            return sim.now - start
    took = _all(sim, waits + [queue()])[-1][0]
    assert took is not None and _near(took, 0.5), (
        f"It waited for a connection, and then the read did not answer. Both together may take 0.5 s; took {took}")

    sim, database, service = _service()

    async def ask():
        await sim.sleep(0.2)
        return await service.ask_database("a")
    _all(sim, [lend(0.9) for _ in range(8)] + [ask() for _ in range(8)])
    sim.run(_sleep(sim, 10))
    assert len(service.pool.idle) == service.pool.opened, (
        f"8 callers gave up in the queue, and now {service.pool.opened - len(service.pool.idle)} connections are "
        "lost: they were handed to somebody who had left. Put the limit around the whole of pool.use.")
    many = {f"k{i}": Link(URL) for i in range(300)}
    sim, database, service = _service(**many)

    async def later(i):
        await sim.sleep(i * 0.004)
        return await service.ask_database(f"k{i}")
    _all(sim, [later(i) for i in range(300)])
    assert service.breaker.opened is None, (
        "300 visitors came in a second. The database is healthy, but the breaker opened: do not let in "
        "those who would queue for more than 0.3 seconds")


def s50():
    from traffic import bad_minutes, new_day, served
    from service import Service
    sim, database, service = _service(old=Link(URL, expires=1.0))
    got = [_run(sim, service.visit("ann", code)) for code in ("a", "none")]
    assert got == [(302, URL), (404, None)], f"A link and a code that does not exist; got {got!r}"
    got = _run(sim, service.visit("ann", "old"))
    assert got == (302, URL), f"'old' still works at {sim.now:.2f}; got {got!r}"
    sim.run(_sleep(sim, 2))
    got = _run(sim, service.visit("ann", "old"))
    assert got == (410, None), f"'old' expired at 1.0: (410, None); got {got!r}"
    late = Link(URL, expires=sim.now + 0.12)
    database.links["late"] = late
    service.pool.idle.clear()
    service.pool.opened = 0
    got = _run(sim, service.visit("ann", "late"))
    assert got == (410, None), (
        "This link expired while you waited for the database. Use the time after the wait")
    got = _all(sim, [service.visit("bob", "a") for _ in range(12)])
    assert [status for (status, _), _ in got] == [302] * 10 + [429] * 2, (
        f"A client may send 10 at once; the other two get (429, None); got {got!r}")
    reads = database.reads
    got = _all(sim, [service.visit("eve", "none2") for _ in range(10)] + [service.visit("eve", "none3")])
    assert got[-1][0][0] == 429 and database.reads == reads + 1, (
        "Ten visits for one new code need one read, and the refused one needs none. Ask the limiter first, "
        f"and give self.load to read_through; you made {database.reads - reads} reads")
    got = [status for _ in range(2)
           for (status, _), _ in _all(sim, [service.visit("tom", "none4") for _ in range(5)])]
    assert got == [404] * 10, f"One visit costs one token: 5 and 5 visits all pass; got {got}"
    used, load = [], service.load
    service.load = lambda code: (used.append(code), load(code))[1]
    _run(sim, service.visit("sue", "none5"))
    assert used == ["none5"], "Give self.load to read_through: it tries twice, and asks once for all"
    service.load = load
    links, database.links = database.links, None
    assert _error(sim, service.visit("ann", "broken"), AttributeError), (
        "Only Unavailable becomes 503. Any other error is a bug, and somebody must see it.")
    database.links = links
    database.down = True
    sim.run(_sleep(sim, 100))
    got = _run(sim, service.visit("ann", "a"))
    assert got == (302, URL), f"Down, but the old entry is still in the cache: use it; got {got!r}"
    new, before = Link("https://new.example"), service.cache.entries["a"]
    assert before[1] < sim.now, (
        "You stored the old answer as if it were fresh. Put read_or_stale around read_through, not inside.")
    got = _run(sim, service.visit("ann", "never seen"))
    assert got == (503, None), f"Down, and nothing in the cache: (503, None); got {got!r}"

    database.down, database.links["a"] = False, new
    sim.run(_sleep(sim, 10))
    got = _run(sim, service.visit("ann", "a"))
    assert got == (302, new.url), f"The database is back and has a new address for 'a'; got {got!r}"
    sim, database = new_day()
    service = Service(sim, database, Random(0))
    seen = bad_minutes(sim, database, service.visit)
    share, worst = served(seen), served(seen, 30, 100)
    database.links.update({f"fresh{i}": Link(URL) for i in range(20)})
    got = _all(sim, [service.visit(f"new{i}", f"fresh{i}") for i in range(20)])
    assert all(status == 302 for (status, _), _ in got), (
        "The database is back, but links that are not in the cache still do not work")
    until = {round(service.cache.entries[f"fresh{i}"][1], 3) for i in range(8)}
    assert len(until) > 4, "These links came together and expire together. Give self.rng to read_through"
    # Measured: 99.3% and 98.8%. Without any protection: 6%.
    assert not [1 for _, status, _ in seen if status == "wrong link"], "Somebody was sent to the wrong address"
    assert share > 0.97 and worst > 0.95, (
        f"In two bad minutes {share:.1%} of the honest visitors got their link, and {worst:.1%} while the "
        "database was down. With all the parts in place it is over 97% and 95%.")


# --- threads.py (optional) -------------------------------------------------------

def s51():
    import threading
    import time
    from threads import SafeLimiter

    class Slow:
        """Loses count if two threads are inside at once."""
        def __init__(self):
            self.tokens, self.inside, self.most, self.first = 5, 0, 0, True

        def check(self, client, now):
            if client == "bad":
                raise KeyError(client)
            self.inside += 1
            self.most = max(self.most, self.inside)
            tokens = self.tokens
            end = time.monotonic() + 0.1        # time for a second thread to come in, if it can
            while self.first and self.most == 1 and time.monotonic() < end:
                time.sleep(0.001)
            self.first = False
            self.tokens = tokens - 1
            self.inside -= 1
            return 0 if tokens > 0 else 1.5
    SafeLimiter(Slow()).check("ann", 0)
    slow = Slow()
    safe, got = SafeLimiter(slow), []
    threads = [threading.Thread(target=lambda i=i: got.append(safe.check(f"client{i}", 0)), daemon=True)
               for i in range(12)]
    try:
        for thread in threads:
            thread.start()
    except RuntimeError:
        raise AssertionError("This place has no threads. Do this optional stage on your own computer: "
                             "python3 check.py 51") from None
    for thread in threads:
        thread.join(5)
    assert len(got) == 12, f"Only {len(got)} of 12 threads came back: is the lock opened again?"
    assert slow.most == 1, f"{slow.most} threads were inside at the same time. Hold self.lock during the call."
    assert got.count(0) == 5, f"5 tokens let 5 requests pass; you let {got.count(0)} pass"
    try:
        safe.check("bad", 0)
    except KeyError:
        pass
    after = threading.Thread(target=lambda: got.append(safe.check("ann", 0)), daemon=True)
    after.start()
    after.join(2)
    assert len(got) == 13, "The limiter raised an error and the lock stayed closed. Use `with`."


def _explained(check):
    """A forgotten `await` breaks far from where it happened. Say what it is."""
    @functools.wraps(check)
    def run():
        try:
            check()
        except (AttributeError, TypeError) as error:
            if "coroutine" in str(error) or "'Event'" in str(error):
                raise AssertionError(f"Is an `await` missing? {error}") from None
            raise
    return run


CHECKS = [_explained(globals()[f"s{i:02d}"]) for i in range(1, 52)]
