"""Provided, not an exercise: two bad minutes in the life of a link shortener.

    0 s    200 visits per second. A few links get most of them.
    15 s   one client starts to ask for 300 invented codes per second.
    30 s   the database stops answering, for 70 seconds.
    120 s  the end.
"""

from collections import Counter
from itertools import accumulate
from random import Random

from world import Database, Link, Sim, Unavailable

CODES = [f"code{i}" for i in range(500)]
ABUSE, DOWN, UP, END = 15, 30, 100, 120


def new_day(limit=10):
    sim = Sim()
    return sim, Database(sim, {code: Link(f"https://{code}.example") for code in CODES}, limit)


def simple(database, sim):
    """A service with no protection: every visit asks the database."""
    from links import respond

    async def visit(client, code):
        try:
            return respond(await database.read(code), sim.now)
        except Unavailable:
            return 503, None
    return visit


def bad_minutes(sim, database, visit, seed=1):
    """Runs them. Returns what the honest visitors got: a list of (start, status, seconds)."""
    rng, seen = Random(seed), []
    weights = list(accumulate(1 / (i + 1) for i in range(len(CODES))))

    async def one(client, code, honest):
        start, row = sim.now, [sim.now, "no answer", None]
        if honest:
            seen.append(row)        # noted now: a visit that never ends counts as not served
        status, url = await visit(client, code)
        if status == 302 and url != f"https://{code}.example":
            status = "wrong link"
        row[1:] = status, sim.now - start

    async def honest():
        while sim.now < END:
            sim.start(one(f"client{rng.randrange(1000)}", rng.choices(CODES, cum_weights=weights)[0], True))
            await sim.sleep(rng.expovariate(200))

    async def abuser():
        await sim.sleep(ABUSE)
        while sim.now < END:
            sim.start(one("abuser", f"none{rng.randrange(10**6)}", False))
            await sim.sleep(1 / 300)

    async def outage():
        await sim.sleep(DOWN)
        database.down = True
        await sim.sleep(UP - DOWN)
        database.down = False

    async def everything():
        for work in (honest(), abuser(), outage()):
            sim.start(work)
        await sim.sleep(END + 10)
    sim.run(everything())
    return seen


def served(seen, start=0, end=END):
    """The share of honest visits that got their link, between two moments."""
    part = [status for when, status, _ in seen if start <= when < end]
    return Counter(part)[302] / max(1, len(part))
