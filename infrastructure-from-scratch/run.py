"""Provided, not an exercise: your service, as far as you have built it.

    python3 run.py

Every group of stages adds lines. It stops at the first function you have not written.
"""

import sys
from random import Random

import traffic
from world import Link, Sim, Unavailable


def show(label, value):
    print(f"  {label:<14} {value}", flush=True)


def result(seen):
    down = traffic.served(seen, traffic.DOWN, traffic.UP)
    return f"{traffic.served(seen):.1%} got their link ({down:.1%} while the database was down)"


def reads_for(sim, database, read, visits=1000):
    """Database reads for 1000 visits in ten seconds."""
    rng = Random(1)

    async def all_visits():
        for _ in range(visits):
            sim.start(read(rng.choice(traffic.CODES[:20])))
            await sim.sleep(0.01)
        await sim.sleep(5)
    sim.run(all_visits())
    return database.reads


def run():
    from links import Shortener, encode, respond
    show("codes", " ".join(encode(n) for n in (9, 61, 62, 123456)))
    s = Shortener()
    show("next code", s.next_code())
    code = s.create("https://example.com/a/very/long/address", now=0, seconds=60)
    show("your link", f"/{code} -> {respond(s.links[code], 30)}, a minute later {respond(s.links[code], 90)}")
    sim, database = traffic.new_day()
    seen = traffic.bad_minutes(sim, database, traffic.simple(database, sim))
    show("bad minutes", f"without protection, {result(seen)}")

    from cache import LRU, SingleFlight, read_through
    sim, database = traffic.new_day(limit=1000)
    cache, rng, flights = LRU(100), Random(0), SingleFlight(sim)
    reads = reads_for(sim, database, lambda code: read_through(
        cache, lambda c: flights.run(c, lambda: database.read(c)), code, sim, rng))
    show("cache", f"1000 visits cost {reads} database reads")

    from pool import Pool
    sim, database = traffic.new_day()
    pool = Pool(sim, database.connect, 8)
    reads_for(sim, database, lambda code: pool.use(lambda c: c.read(code)), 500)
    show("pool", f"500 reads through {database.opened} connections")

    from limits import Limiter
    limiter = Limiter(rate=5, size=10)
    passed = sum(limiter.check("abuser", t / 300) == 0 for t in range(3000))
    show("limits", f"a client asks 3000 times in 10 s, and {passed} pass")

    from balance import build_ring, owner, owners
    three, four = build_ring("abc"), build_ring("abcd")
    codes = [f"code{i}" for i in range(5000)]
    moved = sum(owner(three, c) != owner(four, c) for c in codes) / len(codes)
    rest = sum(i % 3 != i % 4 for i in range(12)) / 12
    show("ring", f"a 4th server moves {moved:.0%} of the codes (with a plain remainder: {rest:.0%})")
    show("", f"code1 lives on {owners(four, 'code1', 2)}")

    from faults import Budget, retry
    sim, calls = Sim(), []

    async def hiccup():
        calls.append(round(sim.now, 2))
        if len(calls) < 3:
            raise Unavailable("hiccup")
        return "answer"
    show("retry", f"{sim.run(retry(sim, hiccup, 4, Budget(), Random(3)))} after tries at {calls} s")

    from clicks import Batcher, Once, bump, total
    batcher, rows, writes, rng = Batcher(50, 1.0), {}, 0, Random(0)
    for i in range(1000):
        group = batcher.add("code1", i / 200)
        if group:
            bump(rows, "code1", len(group), 8, rng.random())
            writes += 1
    show("clicks", f"{total(rows, 'code1', 8)} clicks in {writes} writes, over {len(rows)} rows")
    sim, made = Sim(), Shortener()
    once = Once(sim)

    async def create():
        return made.create("https://example.com", sim.now)
    twice = [sim.run(once.run("key1", "https://example.com", create)) for _ in range(2)]
    show("asked twice", f"{twice}: {len(made.links)} link")

    from copies import compare, merge_counts, read_copies, repair, write_copies
    from world import Replica
    sim = Sim()
    replicas = [Replica(sim, name) for name in ("r1", "r2", "r3")]
    replicas[2].down = True
    sim.run(write_copies(sim, replicas, "a", ((1, "me"), "x"), 2))
    replicas[2].down = False
    replicas[0].down = True
    got = sim.run(read_copies(sim, replicas, "a", 2))
    replicas[0].down = False
    show("copies", f"written without r3, read without r1: {got[1]!r}. Repaired: {sim.run(repair(replicas, 'a'))}")
    show("histories", f"x changed twice, y once, apart: {compare({'x': 2}, {'x': 1, 'y': 1})}")
    show("two centres", f"x: 2 and x: 1, y: 1 -> {sum(merge_counts({'x': 2}, {'x': 1, 'y': 1}).values())} clicks")

    from service import Service, hits_needed, servers_needed
    show("plan", f"1000 visits/s need {servers_needed(1000, 0.2, 50)} servers, and {hits_needed(1000, 200):.0%} answered by the cache")
    sim, database = traffic.new_day()
    service = Service(sim, database, Random(0))
    seen = traffic.bad_minutes(sim, database, service.visit)
    show("bad minutes", f"your service, {result(seen)}")


if __name__ == "__main__":
    print()
    try:
        run()
    except NotImplementedError as todo:
        print(f"\n  Next: write {todo}, then run this again.")
        sys.exit(0)
