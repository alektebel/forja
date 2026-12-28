"""Provided, not an exercise: your servers, as far as they go.

    python3 run.py
"""

import json
import pathlib
from random import Random

from world import ANSWER, GONE, Client, Forever, Listener, World, command, poll_in

HERE = pathlib.Path(__file__).resolve().parent
WIDTH = 48                      # so many seconds are in the picture


def line(label, text):
    print(f"  {label:<13} {text}", flush=True)


def visitors(world, door):
    """Five clients. Each has its own way to be difficult."""
    return [Client(world, door, "ann", [command("SET", "a", "1"), ANSWER, 30, command("GET", "a")]),
            Client(world, door, "bob", [command("INCR", "n"), ANSWER, command("QUIT")], start=2),
            Client(world, door, "eve", [command("SET", "book", "x" * 2000), ANSWER, command("GET", "book") * 8, 0.5], start=4, speed=1200),
            Client(world, door, "zed", [command("INCR", "n"), 1, GONE], start=6),
            Client(world, door, "tom", [command("INCR", "n"), 1000], start=8)]


def picture(kind, serve, until=150):
    """Let the five visit one server. #: something came. -: connected."""
    from store import Store
    world = World()
    door = Listener(world)
    clients = visitors(world, door)
    if kind == "blocking":
        world.at(1200, door.close)
    serve(world, door, Store(lambda: world.now), until)
    print(f"\n  {kind}. One sign for each second. -: connected, #: something came")
    for client, start in zip(clients, (0, 2, 4, 6, 8)):
        came = {int(when) for when, _ in client.log}
        end = next((when for when in (client.closed, client.gone) if when is not None), WIDTH)
        marks = "".join("#" if s in came else "-" if start <= s <= end else " " for s in range(WIDTH))
        first = f"first answer after {client.log[0][0] - start:.0f} s" if client.log else "no answer"
        line("", f"{client.name} {marks} {first}")
    return {client.name: client.closed for client in clients}


def turn_until(loop, world, until):
    """Let the loop turn until this time."""
    whole = loop.poll
    loop.poll = lambda r, w, s: whole(r, w, max(0, until - world.now) if s is None else min(s, max(0, until - world.now)))
    while world.now < until:
        loop.turn()
    loop.poll = whole


def run():
    from messages import read_number, take_command, take_line, take_word, write_reply, write_word
    raw = command("SET", "a", "1")
    take_line(raw), read_number(b"1"), take_word(b"$1\r\na\r\n")
    words, _ = take_command(raw)
    line("a command", f"{raw} means {b' '.join(words).decode()}")
    write_word(b"x")
    line("an answer", f"{write_reply('OK')}, or a word: {write_reply(b'hello')}")

    from store import Store
    now = [0]
    store = Store(lambda: now[0])
    store.set(b"a", b"41"), store.fresh(b"a"), store.get(b"a"), store.delete(b"x"), store.add(b"a")
    store.expire(b"a", b"60")
    now[0] = 45
    line("the store", f"a is {store.get(b'a').decode()}, and has {store.left(b'a')} seconds left")
    now[0] = 60
    store.sweep()
    line("", f"15 seconds later, a is {store.run([b'GET', b'a'])}")

    from visit import Visit
    visit = Visit(store)
    visit.reply([b"PING"])
    visit.hear(b"SET a 1\r\nINCR a\r\nGE"), visit.hear(b"T a\r\nQUIT\r\n")
    line("a visit", str(visit.out))

    import blocking
    world = World()
    client = Client(world, Listener(world), "ann", [b"PING\r\n"])
    blocking.send_all(client.socket, b"")
    blocking.talk(client.socket, store)
    picture("blocking", lambda world, door, store, until: blocking.serve(door, store))
    line("", "They all wait for ann. And tom says nothing, so after him nobody would get in")
    line("", "Your server is real: python3 real.py blocking, and then redis-cli -p 7000")

    import threads
    pool = threads.Threads(World())
    pool.ready(), pool.step(lambda ready: ready[0]), pool.run()
    threads.talk(client.socket, store).close()

    def with_threads(world, door, store, until):
        pool = threads.Threads(world)
        pool.start(threads.serve(pool, door, store))
        world.at(until, door.close)
        pool.run()
    picture("threads", with_threads)
    print()
    for label, safe in (("without lock", False), ("with a lock", True)):
        sums = []
        for seed in range(200):
            store, pool, lock, rng = Store(lambda: 0), threads.Threads(World()), threads.Lock(), Random(seed)
            for _ in range(5):
                pool.start(threads.add_safely(lock, store, b"n") if safe else threads.add_slowly(store, b"n"))
            pool.run(rng.choice)
            sums.append(int(store.get(b"n")))
        line(label, f"5 threads add 1. The sum is right in {sums.count(5)} of 200 orders")
        if not safe:
            list(threads.Lock().take())

    from loop import Loop
    world, log = World(), []
    loop = Loop(poll_in(world), lambda: world.now)
    for seconds in (3, 1, 2):
        timer = loop.later(seconds, lambda s=seconds: log.append(f"{s} s"))
    loop.cancel(timer)
    loop.ring(), loop.run_soon(), loop.patience(), loop.turn(), loop.run()
    line("the loop", f"alarms for 3, 1 and 2 seconds, and the last one was cancelled. It rang after {' and '.join(log)}")

    import events
    events.attempt(int)
    world = World()
    server = events.Server(Loop(poll_in(world), lambda: world.now), Listener(world), Store(lambda: world.now))
    guest = events.Guest(server, Client(world, server.listener, "ann", [99]).socket)
    guest.sock.setblocking(False)
    events.Guest(server, Client(world, server.listener, "bob", []).socket).close()
    guest.write(), guest.read(), server.welcome()

    def with_events(world, door, store, until):
        loop = Loop(poll_in(world), lambda: world.now)
        events.Server(loop, door, store)
        turn_until(loop, world, until)
    ends = picture("events", with_events)
    line("", "One thread for everybody. Your server is real: python3 real.py events")
    guest.balance(), guest.touch(), server.clean(), server.stop()
    line("", f"tom said nothing more, and was out after {ends['tom'] - 8:.0f} seconds" if ends["tom"] else "tom says nothing more, and stays for ever")

    import future
    loop = Loop(poll_in(world), lambda: world.now)
    box = future.Future(loop)
    box.settle(1), box.then(lambda: None)
    for _ in box.__await__():
        pass

    async def wait_for(box):
        return await box
    task = future.Task(loop, wait_for(box))
    loop.run()
    future.Task(loop, wait_for(future.Future(loop))).cancel()
    started, log = world.now, []

    async def work(name, seconds):
        await future.sleep(loop, seconds)
        log.append(f"{name} after {world.now - started:.0f} s")
    for name, seconds in (("a", 3), ("b", 1)):
        future.Task(loop, work(name, seconds))
    loop.run()
    print()
    line("async", f"two tasks sleep at the same time: {', '.join(log)}")
    client = Client(world, Listener(world), "ann", [1, b"PING\r\n", 1000])
    client.socket.setblocking(False)

    def finish(coro):
        task = future.Task(loop, coro)
        loop.run()
        if isinstance(task.error, NotImplementedError):
            raise task.error
        return task
    finish(future.ready(loop, loop.readers, client.socket)), finish(future.within(loop, 1, future.sleep(loop, 0)))

    import waiting
    finish(waiting.receive(loop, client.socket)), finish(waiting.send_all(loop, client.socket, b"")), finish(waiting.talk(loop, client.socket, store))

    def with_waiting(world, door, store, until):
        loop = Loop(poll_in(world), lambda: world.now)
        task = future.Task(loop, waiting.serve(loop, door, store))
        turn_until(loop, world, until)
        if task.error:
            raise task.error
    picture("async and await", with_waiting)
    line("", "The same clients as for events, but the code looks like the first server")
    line("the real one", "python3 real.py waiting, and then: redis-benchmark -p 7000 -t set,get -q")


def next_stage():
    """The number and the name of the first function that is not written yet."""
    for lesson in json.loads((HERE / "lessons.json").read_text(encoding="utf-8")):
        if f'NotImplementedError("{lesson["target"]}")' in (HERE / lesson["file"]).read_text(encoding="utf-8"):
            return f"stage {lesson['id']}, {lesson['target'].split('.')[-1]} in {lesson['file']}"
    return "the function that is missing"


if __name__ == "__main__":
    print()
    try:
        run()
    except NotImplementedError:
        print(f"\n  Next: {next_stage()}. Then run this again.")
    except Forever as error:
        print(f"\n  Something never ends: {error}")
    except Exception as error:
        print(f"\n  It stopped with {type(error).__name__}: {error}\n  python3 check.py tells you which stage is wrong.")
