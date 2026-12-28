"""Check the parts of the course that a learner never edits.

The same random clients visit all four servers, in the simulated world and with real sockets.
Everybody must get all of their answers, and in the right order. The examples on the pages must
be true, run.py must name the right next stage, and the stage pages must match lessons.json.

    python3 validate_course.py [worlds]
    python3 validate_course.py redis          the same commands to the real Redis: are the answers the same?

The second one needs redis-server and redis-benchmark. The critic (.claude/skills/stage-critic) does the rest.
"""

import json
import pathlib
import random
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "solutions"), str(ROOT.parent), str(ROOT)]
KINDS = ("blocking", "threads", "events", "waiting")


def commands(rng, own, count, ttl=False):
    """Random commands. All keys begin with `own`, so other clients do not matter. TTL only on request: its answer changes with time."""
    from world import command
    key = lambda: own + rng.choice("abc")
    value = lambda: rng.choice([b"", b"7", b"-3", b"a\r\nb", b"$3\r\n", b"x" * rng.choice([10, 3000, 9000]), b"1" * 17])
    makers = (lambda: command("SET", key(), value()), lambda: command("SET", key(), rng.randrange(-99, 99)), lambda: command("GET", key()), lambda: command("GET", key()), lambda: command("INCR", key()),
              lambda: command("INCRBY", key(), rng.choice(["5", "-7", "x", ""])), lambda: command("DEL", key(), key()), lambda: command("ECHO", value()), lambda: command("PING"),
              lambda: command("ping", "a b"), lambda: command("GET"), lambda: command("FLY", "x"), lambda: b"SET %s 5\r\n" % key().encode(), lambda: b"\r\n",
              lambda: command("EXPIRE", key(), rng.choice(["100000", "0", "-1", "x"])), lambda: command("TTL" if ttl else "GET", key()))
    return b"".join(rng.choice(makers)() for _ in range(count))


def pieces(rng, data):
    """Cut it anywhere."""
    size = rng.choice([1, 7, 100, 5000]) if len(data) < 20_000 else rng.choice([700, 5000])
    while data:
        n = rng.randint(1, size)
        yield data[:n]
        data = data[n:]


def answers(data):
    """What one client should get, from one visit without a network."""
    from store import Store
    from visit import Visit
    visit = Visit(Store(lambda: 0))
    visit.hear(data)
    return visit.out


def serve_until(kind, world, door, store, rng, end):
    """Let one kind of server work in the simulated world."""
    import blocking
    import events
    import threads
    import waiting
    from future import Task
    from loop import Loop
    from world import poll_in
    if kind == "blocking":
        world.at(end, door.close)
        return blocking.serve(door, store)
    if kind == "threads":
        world.at(end, door.close)
        pool = threads.Threads(world)
        pool.start(threads.serve(pool, door, store))
        assert pool.run(rng.choice), "a thread waits for ever"
        return
    loop = Loop(poll_in(world), lambda: world.now)
    if kind == "events":
        server = events.Server(loop, door, store)
        loop.later(end, server.stop)
    else:
        task = Task(loop, waiting.serve(loop, door, store))
        loop.later(end, door.close)
    loop.run()
    assert kind == "events" or task.done and not task.error, f"serve: {task.error!r}"


def simulated(seed):
    """The same clients visit all four servers. Returns how many bytes came back."""
    from store import Store
    from world import ANSWER, GONE, Client, Listener, World
    total = 0
    for kind in KINDS:
        rng = random.Random(seed)
        world = World()
        door, clients, store = Listener(world), [], Store(lambda: world.now)
        for i in range(rng.randint(1, 8)):
            data = commands(rng, f"{i}", rng.choice([1, 5, 40]))
            plan = []
            for piece in pieces(rng, data):
                plan += [piece] + rng.choice([[], [], [rng.random()], [0.02]])
            whole = rng.random() < 0.8
            if not whole:
                plan = plan[:rng.randint(0, len(plan))] + [GONE]
            clients.append((whole, answers(data), Client(world, door, f"visitor {i}", plan, rng.random() * 5, rng.choice([None, None, 3000, 50_000]))))
        serve_until(kind, world, door, store, random.Random(seed), 5000)
        world.wait(lambda: False)
        for whole, want, client in clients:
            about = f"world {seed}, {kind}, {client.name}"
            assert client.socket.closed, f"{about}: the connection was never closed"
            assert want == client.got if whole else want.startswith(client.got), f"{about}: got {len(client.got)} bytes and not the right {len(want)}"
            total += len(client.got)
    return total


def visitor(port, seed, wrong):
    """One real client: sends in pieces, sometimes reads late, and compares."""
    import socket
    import threading
    import time
    rng = random.Random(seed)
    data = commands(rng, f"{seed}:", 60)
    with socket.create_connection(("127.0.0.1", port), timeout=20) as s:
        def send():
            for piece in pieces(rng, data):
                s.sendall(piece)
            s.shutdown(socket.SHUT_WR)
        sender = threading.Thread(target=send)
        sender.start()
        if seed % 3 == 0:
            time.sleep(0.3)
        got = b""
        while piece := s.recv(65536):
            got += piece
        sender.join()
    if got != answers(data):
        wrong.append(seed)


def real_sockets(count=12):
    """Each kind of server serves some clients at once, with the sockets of this computer."""
    import threading
    import real
    for number, kind in enumerate(KINDS):
        listener, serve, _ = real.start(kind, 0)
        threading.Thread(target=serve, daemon=True).start()
        wrong, port = [], listener.getsockname()[1]
        crowd = [threading.Thread(target=visitor, args=(port, 100 * number + i, wrong)) for i in range(count)]
        for thread in crowd:
            thread.start()
        for thread in crowd:
            thread.join(30)
            assert not thread.is_alive(), f"{kind}: a real client waits for ever"
        assert not wrong, f"{kind}: wrong answers for the clients {wrong}"
    return count * len(KINDS)


def examples():
    """The examples on the pages say what the official code really does."""
    import doctest
    import importlib
    import world
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    names = {}
    for file in dict.fromkeys(lesson["file"][:-3] for lesson in lessons):
        names.update(vars(importlib.import_module(file)))
    names.update(vars(world))
    for lesson in lessons:
        own = {**names, **vars(importlib.import_module(lesson["file"][:-3]))}
        test = doctest.DocTestParser().get_doctest(lesson["example"] + "\n", own, f"stage {lesson['id']}", None, 0)
        result = doctest.DocTestRunner(verbose=False).run(test)
        assert result.attempted and not result.failed, f"stage {lesson['id']}: the example is wrong"
    return len(lessons)


def next_stages():
    """run.py with the first n functions written must name stage n + 1."""
    import re
    import shutil
    import subprocess
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    files = list(dict.fromkeys(lesson["file"] for lesson in lessons))

    def one(n):
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder)
            for name in ("world.py", "run.py", "lessons.json"):
                shutil.copy(ROOT / name, folder)
            for name in files:
                text = (ROOT / "solutions" / name).read_text(encoding="utf-8")
                for lesson in lessons[n:]:
                    if lesson["file"] == name:
                        text = _stub(text, lesson["target"])
                (folder / name).write_text(text, encoding="utf-8")
            out = subprocess.run([sys.executable, "run.py"], cwd=folder, capture_output=True, text=True)
            assert re.search(rf"Next: stage {n + 1},", out.stdout), f"after {n} stages run.py says {out.stdout[-300:]} {out.stderr[-600:]}"
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, range(len(lessons))))
    return len(lessons)


def _stub(text, target):
    """The same file, but this function raises NotImplementedError."""
    import ast
    nodes = ast.parse(text).body
    for name in target.split("."):
        node = next(n for n in nodes if getattr(n, "name", None) == name)
        nodes = node.body
    lines = text.splitlines(keepends=True)
    first = node.body[1] if ast.get_docstring(node) else node.body[0]
    lines[first.lineno - 1:node.end_lineno] = [" " * first.col_offset + f'raise NotImplementedError("{target}")\n']
    return "".join(lines)


def pages():
    from codecraft.guide import guide_path, render_stage, render_start
    from codecraft.manifests import load
    from stage_checks import CHECKS
    course = load("concurrent-servers-from-scratch")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    assert len(lessons) == len(CHECKS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(lessons)
    return len(lessons)


def fair(kind):
    """One real client asks without a pause. How long does another one wait for an answer, at most?"""
    import socket
    import threading
    import time
    import real
    listener, serve, _ = real.start(kind, 0)
    threading.Thread(target=serve, daemon=True).start()
    where, stop = listener.getsockname(), []
    with socket.create_connection(where) as busy, socket.create_connection(where, timeout=10) as quiet:
        def ask():
            while not stop:
                busy.sendall(b"PING\r\n" * 2000)
            busy.shutdown(socket.SHUT_WR)

        def read():
            while busy.recv(65536):
                pass
        crowd = [threading.Thread(target=work) for work in (ask, read)]
        for thread in crowd:
            thread.start()
        time.sleep(0.2)
        worst = 0.0
        try:
            for _ in range(50):
                start = time.monotonic()
                quiet.sendall(b"PING\r\n")
                assert quiet.recv(99) == b"+PONG\r\n"
                worst = max(worst, time.monotonic() - start)
        except TimeoutError:
            raise AssertionError(f"{kind}: one client who never stops asking stops all others") from None
        finally:
            stop.append(1)
            for thread in crowd:
                thread.join(10)
    return worst


def real_redis(rounds=300):
    """The real Redis gets the same commands. Only the texts of errors may differ."""
    import socket
    import subprocess
    import tempfile
    import threading
    import time
    import real

    def talk(port, data):
        with socket.create_connection(("127.0.0.1", port), timeout=20) as s:
            s.sendall(data)
            s.shutdown(socket.SHUT_WR)
            got = b""
            while piece := s.recv(65536):
                got += piece
        return got

    def parts(data):
        """The answers one by one. Of an error, only that it is one."""
        found = []
        while data:
            line, _, data = data.partition(b"\r\n")
            if line[:1] == b"$" and line != b"$-1":
                size = int(line[1:])
                line, data = data[:size], data[size + 2:]
            found.append(b"error" if line[:1] == b"-" else line)
        return found
    with tempfile.TemporaryDirectory() as folder, socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
        free.close()
        redis = subprocess.Popen(["redis-server", "--port", str(port), "--bind", "127.0.0.1", "--save", "", "--dir", folder], stdout=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try:
                    assert talk(port, b"PING\r\n") == b"+PONG\r\n"
                    break
                except ConnectionRefusedError:
                    time.sleep(0.05)
            listener, serve, _ = real.start("events", 0)
            threading.Thread(target=serve, daemon=True).start()
            ours, count = listener.getsockname()[1], 0
            for seed in range(rounds):
                data = commands(random.Random(seed), f"{seed}:", 30, ttl=True) + b"*x\r\nPING\r\n" * (seed % 2)
                a, b = parts(talk(ours, data)), parts(talk(port, data))
                assert a == b, f"round {seed}: Redis and we do not agree: {next((x[:50], y[:50]) for x, y in zip(a + [b'nothing'], b + [b'nothing']) if x != y)} (we, Redis)"
                count += len(a)
        finally:
            redis.terminate()
            redis.wait()
    print(f"  {count} answers are the same as those of the real Redis")
    for kind in KINDS:
        listener, serve, _ = real.start(kind, 0)
        threading.Thread(target=serve, daemon=True).start()
        many = "1" if kind == "blocking" else "50"
        for more in ([], ["-P", "16", "-d", "3000"]):
            out = subprocess.run(["redis-benchmark", "-p", str(listener.getsockname()[1]), "-t", "set,get,incr", "-n", "5000", "-c", many, "-q", *more], capture_output=True, text=True, timeout=60)
            lines = [part.split(",")[0].strip() for part in out.stdout.replace("\r", "\n").splitlines() if "requests per second" in part]
            assert len(lines) == 3, f"{kind}: redis-benchmark says {out.stdout[-300:]} {out.stderr[-300:]}"
            print(f"  {kind:<9} {many:>2} clients{', 16 commands at once' if more else ''}: {'; '.join(lines)}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["redis"]:
        real_redis()
    else:
        sums = [simulated(seed) for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 60)]
        print(f"{len(sums)} worlds: all four servers gave everybody the right answers, {sum(sums)} bytes")
        print(f"{real_sockets()} clients with real sockets got the right answers")
        print(f"beside a client who never stops asking, others wait at most {max(map(fair, KINDS[1:])):.2f} seconds")
        print(f"{examples()} examples are true")
        print(f"run.py names the next stage after each of {next_stages()}")
        print(f"{pages()} stage pages match lessons.json")
