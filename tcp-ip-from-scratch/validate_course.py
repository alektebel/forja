"""Check the parts of the course that a learner never edits.

Pages must arrive complete over wires made at random, which lose, double and mix up frames. So
must uploads to a program that reads slowly. The examples on the pages must be true, run.py
must name the right next stage, and the stage pages must match lessons.json.

    python3 validate_course.py [networks]
    sudo unshare -n python3 validate_course.py linux      the official stack against the real Linux

The critic (.claude/skills/stage-critic) does the rest.
"""

import json
import pathlib
import random
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "solutions"), str(ROOT.parent), str(ROOT)]


def network(seed):
    """One page and one upload, through a router. Returns (frames, lost)."""
    from stack import Stack
    from web import site
    from world import Card, Route, Wire, World
    rng = random.Random(seed)
    world = World(seed)
    wires = [Wire(world, rng.choice([0.001, 0.02, 0.1]), rng.choice([0, 0.02, 0.1, 0.2]), rng.choice([0, 0.01, 0.05]), rng.choice([0, 0.05, 0.3]),
                  rng.choice([None, 20_000, 200_000]), rng.choice([2_000, 20_000])) for _ in range(2)]
    cards = [Card(wires[i // 2], f"02:00:00:00:00:0{i}", f"10.0.{i // 2}.{i}", f"10.0.{i // 2}.0/24") for i in range(4)]
    ann, router, web = Stack(world, cards[:1]), Stack(world, cards[1:3], router=True), Stack(world, cards[3:])
    ann.routes.append(Route("0.0.0.0/0", "10.0.0.1", cards[0]))
    web.routes.append(Route("0.0.0.0/0", "10.0.1.2", cards[3]))
    page, gift, got, held = rng.randbytes(rng.choice([0, 1, 1000, 30_000])), rng.randbytes(rng.choice([1, 999, 30_000])), bytearray(), bytearray()
    web.servers = {80: site({"/": page}), 81: None}
    slow = rng.choice([None, 150])

    def reader(connection):
        got.extend(connection.read())
        if connection.ended:
            connection.close()

    def tick():
        ann.tick(), web.tick()
        for (port, *_), connection in web.connections.items():
            if port == 81:
                held.extend(connection.read(slow or 8000))
                if connection.ended and not connection.received:
                    connection.close()
        world.at(0.01, tick)
    tick()
    for port, text in ((80, b"GET / HTTP/1.1\r\n\r\n"), (81, gift)):
        call = ann.connect("10.0.1.3", port, reader)
        call.todo, call.closing = text, port == 81
    world.run(3000, until=lambda: not ann.connections)
    first, got[:] = bytes(got), b""
    call = ann.connect("10.0.1.3", 80, reader)          # from the same port, and web may still know the old one
    call.todo = b"GET / HTTP/1.1\r\n\r\n"
    done = world.run(6000, until=lambda: not ann.connections and not web.connections)
    assert done, f"network {seed}: some connections never end: {[c.state for s in (ann, web) for c in s.connections.values()]}"
    for name, text in (("page", first), ("second page", bytes(got))):
        assert text.partition(b"\r\n\r\n")[2] == page, f"network {seed}: the {name} is not complete"
    assert held == gift, f"network {seed}: the upload is not complete"
    return sum(len(w.log) for w in wires), sum(w.lost for w in wires)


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
    course = load("tcp-ip-from-scratch")
    lessons = json.loads((ROOT / "lessons.json").read_text(encoding="utf-8"))
    assert len(lessons) == len(CHECKS) == len(course["stages"])
    assert (ROOT / "START.md").read_text(encoding="utf-8") == render_start(course)
    for n in course["stages"]:
        path = guide_path(course, n)
        assert path and pathlib.Path(path).read_text(encoding="utf-8") == render_stage(course, n), (
            f"stage {n}: page is missing or stale")
    assert len(list((ROOT / "stages").glob("*.md"))) == len(lessons)
    return len(lessons)


def real_linux(loss):
    """Linux asks our server, and we ask a server of Linux. Run it in its own network: unshare -n."""
    import hashlib
    import socket
    import threading
    import time
    import linux
    from messages import write_datagram, write_ping
    from web import site
    from world import SYN, UDP, Ping
    print_nothing = lambda connection: None
    random.seed(1)
    book, found, held = random.randbytes(200_000), {}, bytearray()
    cable, stack = linux.start(loss)
    stack.servers = {80: site({"/": b"hi\n", "/book": book}), 81: None}
    stack.ports[7] = lambda who, d: stack.send(who, UDP, write_datagram("10.9.0.2", who, d._replace(from_port=7, to_port=d.from_port, data=d.data.upper())))

    def ask(kind, protocol, send, read):
        with socket.socket(socket.AF_INET, kind, protocol) as s:
            s.settimeout(1)
            for _ in range(30):
                send(s)
                try:
                    return read(s)
                except TimeoutError:
                    pass

    def visitor():
        for path, want in (("/", b"hi\n"), ("/book", book), ("/no", b"There is no such page.\n")):
            with socket.create_connection(("10.9.0.2", 80), timeout=80) as s:
                s.sendall(f"GET {path} HTTP/1.1\r\n\r\n".encode())
                data = b""
                while piece := s.recv(65536):
                    data += piece
            found[f"Linux gets {path}"] = data.partition(b"\r\n\r\n")[2] == want
        try:
            socket.create_connection(("10.9.0.2", 99), timeout=80)
        except ConnectionRefusedError:
            found["a port without a server refuses"] = True
        found["a datagram comes back"] = ask(socket.SOCK_DGRAM, 0, lambda s: s.sendto(b"hello", ("10.9.0.2", 7)), lambda s: s.recv(99)) == b"HELLO"
        found["a ping comes back"] = ask(socket.SOCK_RAW, 1, lambda s: s.sendto(write_ping(Ping(8, 7, 1, b"abc")), ("10.9.0.2", 0)), lambda s: s.recv(99)[28:]) == b"abc"
        found["ready"] = True

    def uploader():
        with socket.create_connection(("10.9.0.2", 81), timeout=80) as s:
            s.sendall(book[:60_000])

    def sleeper():
        with socket.create_connection(("10.9.0.2", 80), timeout=80) as s:
            for option, value in ((socket.SO_KEEPALIVE, 1),):
                s.setsockopt(socket.SOL_SOCKET, option, value)
            for option, value in ((socket.TCP_KEEPIDLE, 1), (socket.TCP_KEEPINTVL, 1), (socket.TCP_KEEPCNT, 6)):
                s.setsockopt(socket.IPPROTO_TCP, option, value)
            time.sleep(10)
            s.sendall(b"GET / HTTP/1.1\r\n\r\n")
            found["a silent connection stays open"] = s.recv(999).endswith(b"hi\n")

    def guest():
        with socket.create_connection(("10.9.0.2", 80), timeout=80) as s:
            s.shutdown(socket.SHUT_WR)
            found["who asks nothing gets a goodbye"] = s.recv(99) == b""

    def greet(c):
        time.sleep(0.3)
        try:
            c.sendall(b"hello again")
            c.close()
        except OSError:
            pass                                    # the one that we forgot

    def server():
        with socket.create_server(("10.9.0.1", 8080)) as s:
            c, _ = s.accept()
            digest = hashlib.md5()
            while piece := c.recv(65536):
                digest.update(piece)
            c.sendall(digest.hexdigest().encode())
            c.close()
            while True:                             # we forget the first one, and call again from the same port
                threading.Thread(target=greet, args=s.accept()[:1], daemon=True).start()
    for work in (server, visitor, uploader, sleeper, guest):
        threading.Thread(target=work, daemon=True).start()
    call, again, turns, end = None, None, 0, time.monotonic() + 100
    while time.monotonic() < end and not (again and again.ended and len(found) == 10 and len(held) == 60_000):
        cable.wait(0.01)
        stack.tick()
        turns += 1
        for (port, *_), connection in stack.connections.items():
            if port == 81:
                held.extend(connection.read(8000 if turns % 20 == 0 else 0))
                if connection.ended and not connection.received:
                    connection.close()
        if call and call.ended and again is None:
            again = stack.connect("10.9.0.1", 8080)
        if again and again.state == "ESTABLISHED" and again.app is None:
            key = next(key for key, c in stack.connections.items() if c is again)
            del stack.connections[key]              # as if our computer had been switched off
            again = stack.make(*key, print_nothing)
            again.emit(SYN)
        if found.get("ready") and call is None:
            call = stack.connect("10.9.0.1", 8080)
            call.todo, call.closing = book, True
    found["we send 200000 bytes to Linux"] = bool(call) and call.received.decode() == hashlib.md5(book).hexdigest()
    found["Linux sends 60000 bytes to a slow reader"] = held == book[:60_000]
    found["we call again after we forgot a connection"] = bool(again) and again.received == b"hello again"
    assert len(found) == 12 and all(found.values()), f"with loss {loss}: {found}, {len(held)} bytes held"
    return found


if __name__ == "__main__":
    if sys.argv[1:2] == ["linux"]:
        for name in real_linux(float(sys.argv[2]) if len(sys.argv) > 2 else 0.0):
            print(f"  {name}")
    else:
        sums = [network(seed) for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40)]
        print(f"{len(sums)} networks carry everything, although {sum(b for _, b in sums)} of {sum(a for a, _ in sums)} frames were lost")
        print(f"{examples()} examples are true")
        print(f"run.py names the next stage after each of {next_stages()}")
        print(f"{pages()} stage pages match lessons.json")
