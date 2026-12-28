"""One check per stage. Reading this file gives the answers away: try the stage first."""

import inspect
from random import Random
from types import SimpleNamespace

from world import ANSWER, END, GONE, ROOM, Client, Forever, Listener, Socket, World, command, poll_in


# --- helpers, written without your code -------------------------------------------

def _short(x):
    if isinstance(x, (bytes, bytearray)) and len(x) > 60:
        return f"{bytes(x[:25])!r}...{bytes(x[-12:])!r} ({len(x)} bytes)"
    if isinstance(x, (list, tuple)) and 0 < len(x) < 6:
        inner = ", ".join(map(_short, x))
        return f"[{inner}]" if isinstance(x, list) else f"({inner}{',' * (len(x) == 1)})"
    text = repr(x)
    return text if len(text) < 200 else text[:197] + "..."


def _ask(name, work, *args):
    """work(*args). If it stops with an error, that is explained with the input."""
    try:
        return work(*args)
    except (NotImplementedError, AssertionError):
        raise
    except Forever as error:
        raise AssertionError(f"{name}: {error}") from None
    except Exception as error:
        raise AssertionError(f"{name} stopped with {type(error).__name__}: {error}") from None


def _same(name, got, want, why=""):
    why = f". {why}" if why else ""
    be = ": this should be" if any(mark in name for mark in (". ", ", ", " if ")) else " should be"
    assert got == want and type(got) is type(want), f"{name}{be} {_short(want)}; got {_short(got)}{why}"


def _call(name, want, work, *args, why=""):
    try:
        got = _ask(name, work, *args)
    except AssertionError as error:
        raise AssertionError(f"{error}. It should be {_short(want)}{'. ' + why if why else ''}") from None
    _same(name, got, want, why)


def _refuses(name, work, *args, why=""):
    try:
        got = work(*args)
    except ValueError:
        return
    except NotImplementedError:
        raise
    except Exception as error:
        raise AssertionError(f"{name} should raise ValueError; got {type(error).__name__}: {error}") from None
    raise AssertionError(f"{name} should raise ValueError; got {_short(got)}{'. ' + why if why else ''}")


def _passes_on(name, error, go):
    """A mistake in the server itself must be seen, and not hidden."""
    def boom(*args):
        raise error
    try:
        go(boom)
    except type(error) as found:
        assert found is error, f"{name} should let {error!r} through; it raised {found!r}"
        return
    raise AssertionError(f"{name} hid {error!r}. This is no mistake of the client, so somebody has to see it")


def _clock(now=0.0):
    clock = lambda: clock.now
    clock.now = now
    return clock


def _store(now=0.0):
    from store import Store
    clock = _clock(now)
    return Store(clock), clock


class _Record:
    """In place of a store: remembers what it was asked."""

    def __init__(self, answers=()):
        self.asked, self.answers = [], dict(answers)

    def run(self, words):
        self.asked.append(list(words))
        return self.answers.get(words[0], b"<" + b" ".join(words) + b">")

    def sweep(self):
        return 0


def _word(data):
    return b"$%d\r\n%s\r\n" % (len(data), data)


def _said(*words):
    """What a _Record answers, as bytes."""
    return _word(b"<" + b" ".join(words) + b">")


def _check(name, client, got, closed=None):
    """What did this client get, and is the connection closed?"""
    want = got
    have = client.got
    if have != want:
        at = next((i for i, (a, b) in enumerate(zip(have, want)) if a != b), min(len(have), len(want)))
        raise AssertionError(f"{name}: {client.name} should get {_short(want)}; got {_short(have)}" + (f". They differ from byte {at}" if at > 20 else ""))
    if closed is not None:
        assert client.socket.closed == closed, f"{name}: the connection to {client.name} should be {'closed' if closed else 'open'} now"


def _town(store=None):
    world = World()
    return world, Listener(world), store or _Record()


def _one(plan, **more):
    """A world with one client, whose socket is ready to use."""
    world, door, store = _town()
    client = Client(world, door, "ann", plan, **more)
    world.wait(lambda: door.knocking)
    door.knocking.clear()
    return world, client, store


def _loop(world):
    from loop import Loop
    return Loop(poll_in(world), lambda: world.now)


def _turns(name, loop, world, until, most=20000):
    """Turn until this time."""
    whole = loop.poll

    def poll(readers, writers, seconds):
        rest = max(0, until - world.now)
        return whole(readers, writers, rest if seconds is None else min(seconds, rest))
    loop.poll = poll
    for _ in range(most):
        if world.now >= until:
            loop.poll = whole
            return
        try:
            loop.turn()
        except Forever as error:
            raise AssertionError(f"{name}: {error}") from None
        except NotImplementedError:
            raise
        except Exception as error:
            raise AssertionError(f"{name}: the loop stopped with {type(error).__name__}: {error}") from None
    raise AssertionError(f"{name}: the loop turned {most} times, and it is only {world.now:.1f} seconds later")


# --- the language ------------------------------------------------------------------

def s01():
    from messages import LINE, take_line
    for data, want in ((b"PING\r\n", (b"PING", b"")), (b"*2\r\n$3\r\nGET\r\n", (b"*2", b"$3\r\nGET\r\n")), (b"\r\nabc", (b"", b"abc")),
                       (b"a\nb\rc\r\n\r\n", (b"a\nb\rc", b"\r\n")), (b" a \r\n b", (b" a ", b" b")), (b"a\r\r\nb", (b"a\r", b"b"))):
        _call(f"take_line({data!r})", want, take_line, data)
    for data in (b"", b"PING", b"PING\r", b"PING\n", b"\n\r"):
        _call(f"take_line({data!r})", None, take_line, data, why="The end of a line is \\r\\n, and it has not come yet")
    long = b"x" * LINE
    _call("take_line with a line of LINE bytes", (long, b"y"), take_line, long + b"\r\ny")
    _call("take_line with LINE bytes and no end", None, take_line, long)
    _call("take_line with a short line and much after it", (b"a", long * 2), take_line, b"a\r\n" + long * 2, why="Only the line must not be too long")
    _refuses("take_line with a line of LINE + 1 bytes", take_line, long + b"x\r\n")
    _refuses("take_line with LINE + 1 bytes and no end", take_line, long + b"x", why="Somebody who never ends a line could fill our memory")


def s02():
    from messages import DIGITS, read_number
    for text, want in ((b"0", 0), (b"7", 7), (b"-1", -1), (b"1234", 1234), (b"-0", 0), (b"007", 7), (b"9" * DIGITS, 10 ** DIGITS - 1), (b"-" + b"9" * DIGITS, 1 - 10 ** DIGITS)):
        _call(f"read_number({text!r})", want, read_number, text)
    for text in (b"", b"-", b"--1", b"+1", b" 1", b"1 ", b"1.5", b"1_000", b"x", b"1x", b"-x", b"1-", b"\xb2", b"0x10", b"1\n"):
        _refuses(f"read_number({text!r})", read_number, text)
    for text in (b"1" * (DIGITS + 1), b"-" + b"1" * (DIGITS + 1), b"9" * 5000):
        _refuses(f"read_number with {len(text)} bytes", read_number, text, why="With more than DIGITS digits, later calculations break")


def s03():
    from messages import WORD, take_word
    for data, want in ((b"$3\r\nGET\r\n", (b"GET", b"")), (b"$3\r\nGET\r\n$1\r\na\r\n", (b"GET", b"$1\r\na\r\n")), (b"$0\r\n\r\nx", (b"", b"x")),
                       (b"$4\r\na\r\nb\r\n", (b"a\r\nb", b"")), (b"$2\r\n\xff\0\r\n", (b"\xff\0", b"")), (b"$12\r\nhello, world\r\n!", (b"hello, world", b"!"))):
        _call(f"take_word({data!r})", want, take_word, data)
    whole = b"$5\r\nhello\r\n"
    for n in range(len(whole)):
        _call(f"take_word({whole[:n]!r})", None, take_word, whole[:n], why="The word is not complete yet")
    for data, why in ((b"$1_0\r\n0123456789\r\n", "read_number knows what a number is"), (b"$ 1\r\nx\r\n", "read_number knows what a number is"), (b"3\r\nGET\r\n", "It does not begin with $"), (b"*", "It does not begin with $, and that is clear at once"), (b"$x\r\n", ""), (b"$-1\r\n", "No word is shorter than 0"),
                      (b"$3\r\nGETS\r\n", "After 3 bytes must come \\r\\n"), (b"$3\r\nGE\r\n$1", "After 3 bytes must come \\r\\n"), (b"$3\r\nGET\rx", ""), (b"$%d\r\n" % (WORD + 1), "Longer than WORD")):
        _refuses(f"take_word({data!r})", take_word, data, why=why)
    big = b"z" * WORD
    _call("take_word with a word of WORD bytes", (big, b""), take_word, b"$%d\r\n%s\r\n" % (WORD, big))
    _call("take_word with the beginning of a word of WORD bytes", None, take_word, b"$%d\r\nab" % WORD)


def s04():
    from messages import WORDS, take_command
    for data, want in ((command("GET", "a"), ([b"GET", b"a"], b"")), (command("PING") + b"*1\r\n", ([b"PING"], b"*1\r\n")), (command("SET", "a b", "\r\n") + b"xyz", ([b"SET", b"a b", b"\r\n"], b"xyz")),
                       (b"SET a 1\r\n*1", ([b"SET", b"a", b"1"], b"*1")), (b"  PING   x \r\n", ([b"PING", b"x"], b"")), (b"\r\nPING\r\n", ([], b"PING\r\n")),
                       (b"*0\r\nPING\r\n", ([], b"PING\r\n")), (b"*-1\r\nPING\r\n", ([], b"PING\r\n")), (command("GET", ""), ([b"GET", b""], b"")), (b"GET *\r\n", ([b"GET", b"*"], b""))):
        _call(f"take_command({data!r})", want, take_command, data)
    whole = command("SET", "name", "x\r\ny")
    for n in range(len(whole)):
        _call(f"take_command({whole[:n]!r})", None, take_command, whole[:n], why="The command is not complete yet")
    _call("take_command(b'PING')", None, take_command, b"PING")
    for data in (b"*x\r\n", b"*+1\r\n$1\r\nx\r\n", b"*2\r\n$3\r\nGET\r\nfoo\r\n", b"*1\r\n*1\r\n", b"*1\r\n$2\r\nabc\r\n", b"*%d\r\n" % (WORDS + 1), b"*\r\n"):
        _refuses(f"take_command({data!r})", take_command, data)
    _call("take_command with WORDS words", ([b"x"] * WORDS, b""), take_command, command(*["x"] * WORDS))


def s05():
    from messages import write_word
    for word, want in ((b"hello", b"$5\r\nhello\r\n"), (b"", b"$0\r\n\r\n"), (None, b"$-1\r\n"), (b"a\r\nb", b"$4\r\na\r\nb\r\n"), (b"\xff\0%d", b"$4\r\n\xff\0%d\r\n"), (b"x" * 1234, b"$1234\r\n" + b"x" * 1234 + b"\r\n")):
        _call(f"write_word({_short(word)})", want, write_word, word, why="None and an empty word are different things" if not word else "")


def s06():
    from messages import write_reply
    for value, want in (("OK", b"+OK\r\n"), ("PONG", b"+PONG\r\n"), (0, b":0\r\n"), (42, b":42\r\n"), (-7, b":-7\r\n"), (b"hello", b"$5\r\nhello\r\n"), (b"", b"$0\r\n\r\n"), (None, b"$-1\r\n"), (b"7", b"$1\r\n7\r\n"),
                        (ValueError("not a number"), b"-ERR not a number\r\n"), (ValueError("too long"), b"-ERR too long\r\n"), (KeyError(3), b"-ERR 3\r\n")):
        _call(f"write_reply({_short(value)})", want, write_reply, value)


# --- the store ---------------------------------------------------------------------

def _state(name, store, values, ends):
    _same(f"{name}: values", store.values, values)
    _same(f"{name}: ends", store.ends, ends)


def s07():
    store, _ = _store()
    _call("set(b'a', b'1')", "OK", store.set, b"a", b"1")
    _call("set(b'b', b'')", "OK", store.set, b"b", b"")
    _state("after two sets", store, {b"a": b"1", b"b": b""}, {})
    _ask("set again", store.set, b"a", b"2")
    _state("after a new value for a", store, {b"a": b"2", b"b": b""}, {})
    store.ends.update({b"a": 5.0, b"b": 6.0})
    _ask("set of a key that had to die", store.set, b"a", b"3")
    _state("a had to die at 5, and then it was set again", store, {b"a": b"3", b"b": b""}, {b"b": 6.0})


def s08():
    store, clock = _store()
    store.values.update({b"a": b"1", b"b": b"2", b"c": b"", b"d": b"4"})
    store.ends.update({b"b": 10.0, b"c": 20.0, b"d": 0.0})
    _call("fresh(b'a'), which lives for ever", True, store.fresh, b"a")
    _call("fresh(b'x'), which was never there", False, store.fresh, b"x")
    clock.now = 9.9
    _call("fresh(b'b') at 9.9. It dies at 10", True, store.fresh, b"b")
    _call("fresh(b'c') with an empty value", True, store.fresh, b"c")
    _state("nobody asked for a dead key", store, {b"a": b"1", b"b": b"2", b"c": b"", b"d": b"4"}, {b"b": 10.0, b"c": 20.0, b"d": 0.0})
    _call("fresh(b'd') at 9.9. It died at 0", False, store.fresh, b"d")
    clock.now = 10.0
    _call("fresh(b'b') at 10. It dies at 10", False, store.fresh, b"b")
    _state("b and d are dead, and somebody asked for them", store, {b"a": b"1", b"c": b""}, {b"c": 20.0})
    _call("fresh(b'b') again", False, store.fresh, b"b")


def s09():
    store, clock = _store()
    store.values.update({b"a": b"1", b"b": b"2", b"e": b""})
    store.ends[b"b"] = 10.0
    _call("get(b'a')", b"1", store.get, b"a")
    _call("get(b'x'), which is not there", None, store.get, b"x")
    _call("get(b'e') with an empty value", b"", store.get, b"e")
    _call("get(b'b') before it dies", b"2", store.get, b"b")
    clock.now = 11.0
    _call("get(b'b') after its death", None, store.get, b"b")
    _state("after get(b'b')", store, {b"a": b"1", b"e": b""}, {})


def s10():
    store, clock = _store()
    store.values.update({k: b"1" for k in (b"a", b"b", b"c", b"d", b"e")})
    store.ends.update({b"b": 10.0, b"d": 10.0, b"e": 99.0})
    _call("delete(b'x')", 0, store.delete, b"x")
    _call("delete(b'a', b'x', b'b')", 2, store.delete, b"a", b"x", b"b")
    _state("then", store, {k: b"1" for k in (b"c", b"d", b"e")}, {b"d": 10.0, b"e": 99.0})
    clock.now = 10.0
    _call("delete(b'd', b'c', b'c'). d is dead already, and c comes twice", 1, store.delete, b"d", b"c", b"c")
    _state("then", store, {b"e": b"1"}, {b"e": 99.0})


def s11():
    store, clock = _store()
    store.values.update({b"a": b"41", b"b": b"5", b"t": b"1_0", b"e": b""})
    store.ends[b"b"] = 10.0
    _call("add(b'a') with 41", 42, store.add, b"a")
    _call("add(b'new')", 1, store.add, b"new", why="A key that is not there counts as 0")
    _call("add(b'a', b'-50')", -8, store.add, b"a", b"-50")
    _call("add(b'b', b'10')", 15, store.add, b"b", b"10")
    want = {b"a": b"-8", b"b": b"15", b"t": b"1_0", b"e": b"", b"new": b"1"}
    _state("then", store, want, {b"b": 10.0})
    _refuses("add(b't') with the value 1_0", store.add, b"t")
    _refuses("add(b'e') with an empty value", store.add, b"e", why="Empty is not the same as not there")
    _refuses("add(b'a', b'1.5')", store.add, b"a", b"1.5")
    _refuses("add(b'a', b'1_0')", store.add, b"a", b"1_0", why="read_number knows what a number is")
    _refuses("add(b'none', b'x')", store.add, b"none", b"x")
    _state("after four mistakes", store, want, {b"b": 10.0})
    clock.now = 10.0
    _call("add(b'b') after its death", 1, store.add, b"b")
    _state("then", store, {**want, b"b": b"1"}, {})


def s12():
    store, clock = _store(100.0)
    store.values.update({b"a": b"1", b"b": b"2", b"c": b"3"})
    store.ends[b"c"] = 105.0
    _call("expire(b'a', b'5') at 100", 1, store.expire, b"a", b"5")
    _call("expire(b'x', b'5')", 0, store.expire, b"x", b"5")
    _state("then", store, {b"a": b"1", b"b": b"2", b"c": b"3"}, {b"c": 105.0, b"a": 105.0})
    clock.now = 103.0
    _call("expire(b'a', b'10') at 103", 1, store.expire, b"a", b"10")
    _same("ends of a", store.ends.get(b"a"), 113.0)
    _refuses("expire(b'b', b'soon')", store.expire, b"b", b"soon")
    _refuses("expire(b'b', b'1_0')", store.expire, b"b", b"1_0", why="read_number knows what a number is")
    _call("expire(b'a', b'2') at 103", 1, store.expire, b"a", b"2")
    _same("ends of a, after 10 seconds became 2", store.ends.get(b"a"), 105.0)
    store.ends[b"a"] = 113.0
    _refuses("expire(b'x', b'soon'). There is no x", store.expire, b"x", b"soon")
    clock.now = 106.0
    _call("expire(b'c', b'5') after its death", 0, store.expire, b"c", b"5", why="Who is dead does not come back")
    _state("then", store, {b"a": b"1", b"b": b"2"}, {b"a": 113.0})
    _call("expire(b'a', b'-1')", 1, store.expire, b"a", b"-1", why="A number below 0 is a number too")
    _call("get(b'a') after expire(b'a', b'-1')", None, store.get, b"a")


def s13():
    store, clock = _store(100.0)
    store.values.update({b"a": b"1", b"b": b"2", b"c": b"3"})
    store.ends.update({b"b": 110.0, b"c": 100.4})
    for key, want in ((b"a", -1), (b"b", 10), (b"x", -2), (b"c", 0)):
        _call(f"left({key!r})", want, store.left, key)
    clock.now = 102.7
    _call("left(b'b') at 102.7. It dies at 110", 7, store.left, b"b")
    clock.now = 103.2
    _call("left(b'b') at 103.2. It dies at 110", 7, store.left, b"b")
    clock.now = 110.0
    _call("left(b'b') after its death", -2, store.left, b"b")


def s14():
    store, clock = _store()
    store.values.update({b"k%d" % i: b"1" for i in range(9)})
    store.ends.update({b"k%d" % i: float(i) for i in range(1, 9)})
    clock.now = 4.0
    _call("sweep() at 4. k1 to k8 die at 1 to 8", 4, store.sweep)
    _state("then", store, {b"k%d" % i: b"1" for i in (0, 5, 6, 7, 8)}, {b"k%d" % i: float(i) for i in (5, 6, 7, 8)})
    _call("sweep() again", 0, store.sweep)
    for i in range(100):
        store.set(b"n%d" % i, b"1")
        store.ends[b"n%d" % i] = 9.0 if i % 3 == 0 else 1.0
    _call("sweep() with 66 dead keys among 100 new ones", 66, store.sweep)


def s15():
    store, clock = _store()
    for words, want in (([b"PING"], "PONG"), ([b"PING", b"x"], b"x"), ([b"SET", b"a", b"41"], "OK"), ([b"incr", b"a"], 42), ([b"Get", b"a"], b"42"), ([b"GET", b"A"], None), ([b"INCRBY", b"a", b"-2"], 40),
                        ([b"EXPIRE", b"a", b"9"], 1), ([b"TTL", b"a"], 9), ([b"DEL", b"a", b"b", b"c"], 1), ([b"DBSIZE"], 0)):
        _call(f"run({words})", want, store.run, words)
    store.set(b"t", b"text")
    for words, text in (([b"FLY"], "unknown command"), ([b"", b"a"], "unknown command"), ([b"GET"], "wrong number of arguments"), ([b"GET", b"a", b"b"], "wrong number of arguments"), ([b"PING", b"a", b"b"], "wrong number of arguments"),
                        ([b"DEL"], "wrong number of arguments"), ([b"SET", b"a"], "wrong number of arguments"), ([b"INCR", b"t"], "not a number"), ([b"EXPIRE", b"t", b"x"], "not a number")):
        got = _ask(f"run({words})", store.run, words)
        assert isinstance(got, ValueError), f"run({words}) should return a ValueError, and not raise it; got {_short(got)}"
        _same(f"the text of the error for {words}", str(got), text)
    _passes_on("run", KeyError("a mistake in the server"), lambda boom: (setattr(store, "get", boom), store.run([b"GET", b"t"])))
    del store.get
    words = [b"get", b"t"]
    _ask("run", store.run, words)
    _same("the list of words after run", words, [b"get", b"t"])


# --- one visit ---------------------------------------------------------------------

def s16():
    from visit import Visit
    store = _Record({b"BAD": ValueError("no"), b"NUM": 3})
    visit = Visit(store)
    for words in ([b"GET", b"a"], [b"NUM"], [b"BAD"], [b"X", b"QUIT"]):
        _ask(f"reply({words})", visit.reply, words)
        _same(f"over after {words}", visit.over, False)
    want = _said(b"GET", b"a") + b":3\r\n-ERR no\r\n" + _said(b"X", b"QUIT")
    _same("out after four commands", visit.out, want)
    _same("over after an error of the store", visit.over, False)
    _same("what the store was asked", store.asked, [[b"GET", b"a"], [b"NUM"], [b"BAD"], [b"X", b"QUIT"]])
    for word in (b"QUIT", b"quit"):
        visit = Visit(store)
        visit.out = b"before"
        _ask(f"reply([{word!r}])", visit.reply, [word])
        _same(f"out after {word!r}", visit.out, b"before+OK\r\n")
        _same(f"over after {word!r}", visit.over, True)
    assert len(store.asked) == 4, "QUIT is about this visit. The store should not be asked"


def s17():
    from visit import Visit
    one, two, bad = command("GET", "a"), command("SET", "k", "x\r\ny"), b"$1\r\nx\r\n"
    said = {one: _said(b"GET", b"a"), two: _said(b"SET", b"k", b"x\r\ny")}

    def visit_of(*pieces):
        visit = Visit(_Record())
        for piece in pieces:
            _ask(f"hear({_short(piece)})", visit.hear, piece)
        return visit
    for name, pieces, out, came, over in (
            ("one command", [one], said[one], b"", False), ("two commands at once", [one + two], said[one] + said[two], b"", False),
            ("one and a half", [one + two[:9]], said[one], two[:9], False), ("the other half", [one + two[:9], two[9:] + one], said[one] + said[two] + said[one], b"", False),
            ("byte by byte", [bytes([b]) for b in one + two], said[one] + said[two], b"", False), ("empty lines", [b"\r\n\r\n*0\r\n" + one], said[one], b"", False),
            ("a typed line", [b"GET", b" a\r", b"\n"], said[one], b"", False)):
        visit = visit_of(*pieces)
        _same(f"{name}: out", visit.out, out)
        _same(f"{name}: came", visit.came, came)
        _same(f"{name}: over", visit.over, over)
    visit = visit_of(one + command("QUIT") + two)
    _same("out after GET, QUIT, SET", visit.out, said[one] + b"+OK\r\n", "After QUIT nobody answers")
    _same("over", visit.over, True)
    visit.hear(two)
    _same("out if more comes after QUIT", visit.out, said[one] + b"+OK\r\n")
    visit = visit_of(one + b"*x\r\n" + two)
    _same("out after a mistake in the language", visit.out, said[one] + b"-ERR not a number\r\n", "Nobody knows where the next command would begin")
    _same("over after a mistake in the language", visit.over, True)
    visit = Visit(_Record({b"BAD": ValueError("no")}))
    _ask("hear", visit.hear, command("BAD") + one)
    _same("out if the store has an error for the first command", visit.out, b"-ERR no\r\n" + said[one], "The language was right, so the visit goes on")
    _same("over", visit.over, False)
    _passes_on("hear", KeyError("a mistake in the server"), lambda boom: Visit(SimpleNamespace(run=boom)).hear(one))
    left, right = visit_of(one[:7]), visit_of(two[:5])
    left.hear(one[7:]), right.hear(two[5:])
    _same("out of one of two visits at the same time", left.out + right.out, said[one] + said[two])


# --- one client after the other --------------------------------------------------------

class _Narrow:
    """In place of a socket: takes so many bytes each time."""

    def __init__(self, *takes):
        self.takes, self.got, self.calls = list(takes), b"", 0

    def send(self, data):
        self.calls += 1
        assert self.calls < 9000, "send was called 9000 times, and it still does not end"
        assert data, "send(b\"\") is of no use"
        count = min(len(data), self.takes.pop(0) if self.takes else 1000)
        self.got += bytes(data[:count])
        return count

    def sendall(self, data):
        raise AssertionError("sendall does what you should write here. Use send")


def s18():
    from blocking import send_all
    data = bytes(range(256)) * 20
    for takes in ((), (1, 2, 3), (4000, 1), (len(data),), (999, 1, 1), (1,) * 3000):
        sock = _Narrow(*takes)
        _ask("send_all", send_all, sock, data)
        assert sock.got == data, f"send took {takes[:5] or '1000 each time'}. Then {_short(data)} should have gone out; it was {_short(sock.got)}"
    sock = _Narrow()
    _ask("send_all with nothing", send_all, sock, b"")
    _same("what went out for b''", sock.got, b"")


BIG = ROOM * 3 + 123


def _talks(name, make):
    """The same conversations for every kind of server. make(store, plan, more) -> world, client."""
    get, long, end = command("GET", "a"), command("SET", "k", "v" * BIG), command("QUIT")
    a, l = _said(b"GET", b"a"), _said(b"SET", b"k", b"v" * BIG)
    for about, plan, more, got in (
            ("one command", [get], {}, a), ("nothing at all", [], {}, b""), ("commands in pieces", [get[:3], 2, get[3:9], 1, get[9:] + get[:5], 1, get[5:]], {}, a * 2),
            ("three questions, each after the answer", [get, ANSWER, get, ANSWER, get, ANSWER], {}, a * 3), ("many at once", [get * 500], {}, a * 500),
            ("a long answer", [long, get], {}, l + a), ("a long answer for a slow reader", [long + get], {"speed": 20000}, l + a),
            ("QUIT, and then more", [get + end + get, 1, get], {}, a + b"+OK\r\n"), ("a mistake in the language", [get, 1, b"*x\r\n", 1, get], {}, a + b"-ERR not a number\r\n"),
            ("half a command, and then the end", [get + get[:8]], {}, a)):
        world, client = make(_Record(), plan, more)
        _check(f"{name}: {about}", client, got, True)
        assert client.closed is not None, f"{name}: {about}: the client never saw the end of the connection"
    world, client = make(_Record(), [get + end, 50], {})
    assert client.closed is not None and client.closed < 1, f"{name}: after QUIT the connection should be closed at once, even if the client waits; it was {'open for ever' if client.closed is None else f'closed after {client.closed:.0f} seconds'}"
    for about, plan, more in (("the connection breaks at once", [GONE], {}), ("the connection breaks after a command", [get, 1, GONE], {"error": OSError(113, "No route to host")}), ("the connection breaks during a long answer", [long, 0.2, GONE], {"speed": 1000})):
        world, client = make(_Record(), plan, more)
        assert client.socket.closed, f"{name}: {about}: the socket should be closed"


def s19():
    from blocking import talk

    def make(store, plan, more):
        world, door, _ = _town()
        client = Client(world, door, "ann", plan, **more)
        _ask("talk", talk, client.socket, store)
        assert client.socket.closed, f"talk should close the socket at the end, with the plan {_short(plan)}"
        world.wait(lambda: False)
        return world, client
    _talks("talk", make)
    world, client, _ = _one([b"PING\r\n", 99])
    _passes_on("talk", KeyError("a mistake in the server"), lambda boom: talk(client.socket, SimpleNamespace(run=boom)))
    assert client.socket.closed, "talk should close the socket after every error"


def s20():
    from blocking import serve
    world, door, store = _town()
    get = command("GET", "a")
    ann = Client(world, door, "ann", [get, 30, get])
    bob = Client(world, door, "bob", [get, ANSWER], start=1)
    eve = Client(world, door, "eve", [get, 1, GONE], start=2)
    zed = Client(world, door, "zed", [get], start=50)
    world.at(100, door.close)
    _same("what serve returns", _ask("serve", serve, door, store), None)
    world.wait(lambda: False)
    for client, count in ((ann, 2), (bob, 1), (eve, 0), (zed, 1)):
        _check("four clients", client, _said(b"GET", b"a") * count, True)
    assert 30 <= bob.log[0][0] < 31, f"bob should get the answer when ann is finished, after 30 seconds; got it at {bob.log[0][0]:.2f}"
    _same("how many commands the one store saw", len(store.asked), 4)
    world, door, _ = _town()
    Client(world, door, "ann", [get])
    world.at(100, door.close)
    _passes_on("serve", KeyError("a mistake in the server"), lambda boom: serve(door, SimpleNamespace(run=boom)))


# --- threads -------------------------------------------------------------------------

def _threads(world):
    from threads import Threads
    return Threads(world)


def _chooser(rng=None, most=5000):
    """Always the first, or one at random. After too many steps without an end: explain."""
    count = [0]

    def choose(ready):
        count[0] += 1
        assert count[0] < most, f"after {most} steps it still does not end. A thread goes on again and again"
        return rng.choice(ready) if rng else ready[0]
    return choose


def s21():
    threads = _threads(World())
    door = [False, True]
    a, b, c, d = (["a", None], ["b", lambda: door[0]], ["c", lambda: door[1]], ["d", None])
    threads.threads = [a, b, c, d]
    names = lambda: [thread[0] for thread in _ask("ready", lambda: list(threads.ready())) if thread]
    _same("ready, if b waits for something that is not true", names(), ["a", "c", "d"])
    got = list(threads.ready() or ())
    assert all(any(x is y for y in (a, c, d)) for x in got), "ready should return the entries of self.threads themselves, not copies"
    door[:] = [True, False]
    _same("ready, after b came true and c did not", names(), ["a", "b", "d"])
    threads.threads = [b]
    door[0] = False
    _same("ready, if nobody can go on", names(), [])
    assert threads.threads == [b], "ready should change nothing"


def s22():
    log = []

    def work(name, *waits):
        for wait in waits:
            log.append(name)
            yield wait
        log.append(name + " ends")
    threads, never = _threads(World()), lambda: False
    threads.start(work("a", None, never)), threads.start(work("b", None)), threads.start(work("c"))
    last, first = (lambda ready: ready[-1]), (lambda ready: ready[0])
    _call("step", True, threads.step, last)
    _same("what happened, if the last of a, b, c is chosen. c has no yield", log, ["c ends"])
    _same("how many threads are left", len(threads.threads), 2)
    _call("step", True, threads.step, first)
    _call("step", True, threads.step, last)
    _same("what happened after a and b were chosen", log, ["c ends", "a", "b"], "One step is one next()")
    _call("step", True, threads.step, first)
    assert threads.threads[0][1] is never, "after a step, thread[1] should be what the thread yielded"
    seen = []
    _call("step", True, threads.step, lambda ready: seen.extend(ready) or ready[0])
    _same("how many could be chosen while a waits", len(seen), 1)
    _same("what happened", log, ["c ends", "a", "b", "a", "b ends"])
    _call("step, if a waits for something that never comes", False, threads.step, lambda ready: ready[0])
    _same("how many threads are left", len(threads.threads), 1)
    threads.start(work("d", None))
    threads.threads[1][1] = lambda: True
    _call("step", True, threads.step, first)
    _same("what the thread waits for after it yielded None", threads.threads[1][1], None)

    def broken():
        yield
        raise KeyError("a mistake")
    threads = _threads(World())
    threads.start(broken())
    threads.step(first)
    try:
        threads.step(first)
    except KeyError:
        return
    raise AssertionError("a thread stopped with a KeyError, and step hid it")


def s23():
    world = World()
    threads, log = _threads(world), []

    def work(name, *seconds):
        for wait in seconds:
            end = world.now + wait
            yield lambda: world.now >= end
            log.append((name, round(world.now)))
    for second in range(1, 40):
        world.at(second, lambda: None)
    threads.start(work("a", 3, 3)), threads.start(work("b", 1, 1, 1, 9))
    _call("run", True, threads.run, _chooser())
    _same("what happened", log, [("b", 1), ("b", 2), ("a", 3), ("b", 3), ("a", 6), ("b", 12)])
    assert world.now < 13, f"run should stop when all threads have finished, at 12; it stopped at {world.now:.0f}"
    threads.start(work("c", 1000))
    _call("run, if a thread waits for something that never comes", False, threads.run, _chooser())
    _same("the clock then", round(world.now), 39, "First let everything happen that can happen")
    _call("run without threads", True, _threads(world).run)
    picked, threads = [], _threads(World())
    for name in "abc":
        threads.start((wait for wait in [None]))
    threads.run(lambda ready: picked.append(len(ready)) or ready[-1])
    _same("how many could be chosen in each step", picked, [3, 3, 2, 2, 1, 1])
    _threads(World()).run()


def s24():
    from threads import talk

    def make(store, plan, more):
        world, client, _ = _one(plan, **more)
        client.socket.setblocking(False)        # so it is a mistake to call recv or send when it is not ready
        threads = _threads(world)
        threads.start(talk(client.socket, store))
        done = _ask("the thread talk", threads.run, _chooser())
        assert done, "the thread talk waits for something that never comes"
        world.wait(lambda: False)
        return world, client
    if not inspect.isgeneratorfunction(talk):
        _ask("talk", talk, _one([])[1].socket, _Record())
        raise AssertionError("talk should yield before it may have to wait. So it is a generator")
    _talks("talk", make)
    world, client, _ = _one([99])
    work = talk(client.socket, _Record())
    next(work)
    work.close()
    assert client.socket.closed, "somebody stopped the thread while it waited. The socket should be closed then too"


def _all_kinds(name, start):
    """Six different clients at the same time. start(door, store, world) serves them until 200."""
    world, door, store = _town()
    get, a = command("GET", "a"), _said(b"GET", b"a")
    slow = Client(world, door, "ann, who is slow to ask,", [get[:5], 40, get[5:]])
    quick = [Client(world, door, f"visitor {i}", [get, ANSWER, get], start=1 + i / 100) for i in range(5)]
    reader = Client(world, door, "eve, who is slow to read,", [command("SET", "k", "v" * BIG)], start=2, speed=1000)
    gone = Client(world, door, "zed, who disappears,", [get, 1, GONE], start=3)
    late = Client(world, door, "tom, who comes late,", [command("QUIT"), 5], start=20)
    world.at(100, door.close)
    start(door, store, world)
    _check(name, slow, a, True)
    for client in quick:
        _check(name, client, a * 2, True)
        assert client.closed and client.closed < 1.5, f"{name}: {client.name} should be finished at once, and not wait for the others"
    _check(name, reader, _said(b"SET", b"k", b"v" * BIG), True)
    _check(name, gone, a, True)
    _check(name, late, b"+OK\r\n", True)
    assert late.closed < 21, f"{name}: after QUIT, tom should be out at once"
    _same(f"{name}: how many commands the one store saw", len(store.asked), 13, "All clients share one store")


def s25():
    from threads import serve
    for rng in (None, Random(1), Random(2)):
        def start(door, store, world):
            threads = _threads(world)
            threads.start(serve(threads, door, store))
            door.setblocking(False)
            assert _ask("serve", threads.run, _chooser(rng)), "serve should end when the door is closed; it waits for ever"
        _all_kinds("serve", start)


def _lock_test(make, count, rng):
    """Let some threads run in a random order. make(threads, i) is a thread."""
    threads = _threads(World())
    for i in range(count):
        threads.start(make(i))
    assert _ask("the threads", threads.run, _chooser(rng)), "all threads wait for the lock, and nobody gives it back"


def s26():
    from threads import Lock
    lock = Lock()
    take = lock.take()
    assert inspect.isgenerator(take), "take should be a generator: it yields while the lock is taken"
    first = next(take, "end")
    _same("what take does if the lock is free", first, "end", "Then nobody has to wait")
    _same("taken", lock.taken, True)
    second = lock.take()
    wait = next(second, "end")
    assert callable(wait), f"take should yield a function while the lock is taken; got {_short(wait)}"
    _same("what this function returns while the lock is taken", bool(wait()), False)
    lock.give()
    _same("what it returns when the lock is free", bool(wait()), True)
    _same("taken, before the second one went on", lock.taken, False)
    _same("what take does then", next(second, "end"), "end")
    _same("taken", lock.taken, True)
    for seed in range(20):
        lock, inside, log = Lock(), [], []

        def work(i):
            yield
            yield from lock.take()
            inside.append(i)
            assert len(inside) == 1, f"threads {inside} have the lock at the same time. All of them were waiting, and it became free. Then one took it, and the others were still ready"
            yield
            inside.remove(i)
            log.append(i)
            lock.give()
        _lock_test(work, 5, Random(seed))
        _same("threads that had the lock", sorted(log), list(range(5)))


def s27():
    from threads import Lock, add_safely
    if not inspect.isgeneratorfunction(add_safely):
        add_safely(SimpleNamespace(take=lambda: (), give=lambda: None), _store()[0], b"n")
        raise AssertionError("add_safely should be a generator: use `yield from`")
    store, _ = _store()
    for seed in range(20):
        store.values.clear()
        store.values[b"n"] = b"5"
        lock = Lock()
        _lock_test(lambda i: add_safely(lock, store, b"n"), 6, Random(seed))
        _same("the number after 6 threads added 1 to 5", store.values[b"n"], b"11", "Between reading and writing, another one came")
        _same("taken at the end", lock.taken, False)
    store.values[b"t"] = b"text"
    work = add_safely(lock, store, b"t")
    try:
        list(work)
    except ValueError:
        pass
    else:
        raise AssertionError("add_slowly raises ValueError for the value text, and add_safely hid it")
    _same("taken, after add_slowly stopped with an error", lock.taken, False, "Now everybody waits for ever")
    work = add_safely(lock, store, b"n")
    next(work)
    _same("taken, while add_slowly works", lock.taken, True)
    work.close()
    _same("taken, if the thread is stopped in the middle of add_slowly", lock.taken, False, "Give it back in every case, and not only after an Exception")
    lock.taken = True
    work = add_safely(lock, store, b"n")
    next(work)
    work.close()
    _same("taken, if somebody else has the lock and we stop while we wait", lock.taken, True, "Give back only what you have")


# --- the loop --------------------------------------------------------------------------

class _Poll:
    """In place of select: says what was asked, and answers what you want."""

    def __init__(self, *answers):
        self.answers, self.asked = list(answers), []

    def __call__(self, readers, writers, seconds):
        assert isinstance(readers, list) and isinstance(writers, list), "give poll two lists of sockets, not the tables"
        self.asked.append((list(readers), list(writers), seconds))
        return self.answers.pop(0) if self.answers else ([], [])


def _bare(now=100.0, *answers):
    from loop import Loop
    poll, clock = _Poll(*answers), _clock(now)
    return Loop(poll, clock), clock, poll


def s28():
    from loop import Timer
    loop, clock, _ = _bare()
    log = []
    times = (5, 1, 9, 1, 0, 3.5, 7, 2)
    timers = []
    for i, seconds in enumerate(times):
        timer = _ask(f"later({seconds}, work)", loop.later, seconds, lambda i=i: log.append(i))
        assert isinstance(timer, Timer), f"later should return the Timer; got {_short(timer)}"
        _same(f"when, for later({seconds}) at 100", timer.when, 100.0 + seconds)
        timers.append(timer)
        assert min(loop.timers) is loop.timers[0], "timers[0] should be the next one. Use heapq.heappush"
    _same("the numbers of the timers", [timer.number for timer in timers], list(range(1, 9)), "First count up, then use the number")
    _same("work that was called already", log, [], "Only remember it")
    _same("how many timers there are", len(loop.timers), len(times))
    assert all(any(t is x for x in loop.timers) for t in timers), "later should return the same Timer that is in loop.timers"
    assert timers[1] < timers[3], "two timers for the same time: the one that was made first should come first. Count them"
    import heapq
    heapq.heappop(loop.timers)
    more = loop.later(1, print)
    assert timers[3] < more, "one timer was taken out, and then a new one came for the same time as an old one. The old one should come first. Count with self.count: it never goes back"
    loop.timers.remove(more)
    timers[2].work()
    _same("what work of the third timer does", log, [2])
    clock.now = 102.0
    _same("when, for later(1) at 102", loop.later(1, print).when, 103.0)


def s29():
    loop, _, _ = _bare()
    b, a = loop.later(1, print), loop.later(1, print)
    _call("cancel", None, loop.cancel, a)
    _same("work of the timer that was cancelled", a.work, None)
    assert b.work is print, "the other timer should keep its work"
    _ask("cancel again", loop.cancel, a)
    _ask("cancel(None)", loop.cancel, None)
    _same("how many timers are in the heap", len(loop.timers), 2, "Leave it there. To take it out of the middle would cost time")


def s30():
    loop, clock, _ = _bare()
    log = []
    timers = {n: loop.later(s, lambda n=n: log.append(n)) for n, s in (("c", 3), ("a", 1), ("b", 2), ("b2", 2), ("e", 5), ("x", 1.5))}
    loop.cancel(timers["x"])
    _ask("ring", loop.ring)
    _same("called at 100", log, [])
    clock.now = 102.0
    _ask("ring", loop.ring)
    _same("called at 102", log, ["a", "b", "b2"], "x was cancelled, c comes at 103")
    _ask("ring", loop.ring)
    _same("called when ring was called again at 102", log, ["a", "b", "b2"], "Each timer rings once")
    clock.now = 110.0
    _ask("ring", loop.ring)
    _same("called at 110", log, ["a", "b", "b2", "c", "e"])
    _same("how many timers are left", len(loop.timers), 0)
    log.clear()
    late = []
    loop.later(1, lambda: loop.cancel(late[0]))
    late.append(loop.later(1, lambda: log.append("cancelled")))
    loop.later(1, lambda: loop.later(0, lambda: log.append("new")))
    for seconds in (50, 90, 60, 55, 80):
        loop.later(seconds, print)
    clock.now = 111.0
    _ask("ring", loop.ring)
    assert "cancelled" not in log, "two timers were due, and the first cancelled the second. But the second was called"
    _same("called, if a timer sets another one for now", log, [], "New timers wait for the next turn. Otherwise ring might never end")
    _ask("ring", loop.ring)
    _same("called in the next turn", log, ["new"])
    loop.timers.clear()
    for seconds in (1, 5, 2):
        loop.later(seconds, int)
    clock.now += 1
    _ask("ring", loop.ring)
    assert min(loop.timers) is loop.timers[0], "after ring, timers[0] should still be the next one. If you make a new list, use heapq.heapify"


def s31():
    loop, _, _ = _bare()
    log = []
    _ask("run_soon with nothing", loop.run_soon)

    def again():
        log.append("again")
        assert len(log) < 50, "run_soon does not end: a function adds itself, and is called again and again in the same turn"
        loop.soon(again)
    loop.soon(lambda: log.append("a")), loop.soon(again), loop.soon(lambda: log.append("b"))
    _ask("run_soon", loop.run_soon)
    _same("called", log, ["a", "again", "b"])
    _same("how many are waiting for the next turn", len(loop.waiting), 1)
    _ask("run_soon", loop.run_soon)
    _same("called after two turns", log, ["a", "again", "b", "again"])


def s32():
    loop, clock, _ = _bare()
    _call("patience with nothing to do", None, loop.patience, why="Then only a socket can wake us")
    a, b, c = loop.later(7, print), loop.later(2.5, print), loop.later(9, print)
    _call("patience, with timers for 107, 102.5 and 109", 2.5, loop.patience)
    clock.now = 102.0
    _call("patience at 102", 0.5, loop.patience)
    far = _bare()[0]
    far.later(5000, print)
    _call("patience, with a timer in 5000 seconds", 5000.0, far.patience)
    loop.cancel(b)
    _call("patience at 102, after the timer for 102.5 was cancelled", 5.0, loop.patience, why="Nobody has to wake up for it")
    clock.now = 108.0
    got = _ask("patience", loop.patience)
    assert got == 0 and got is not None, f"patience at 108, with a timer for 107, should be 0, not less; got {got}"
    assert a.work, "patience should not call or remove a timer that still has work"
    assert any(t is a for t in loop.timers), "patience removed a timer that still has work"
    loop.cancel(a)
    loop.soon(print)
    got = _ask("patience", loop.patience)
    assert got == 0 and got is not None, f"patience should be 0 while something waits for the next turn; got {got}"
    loop.waiting.clear()
    d = loop.later(3, print)
    loop.cancel(d)
    loop.cancel(c)
    _call("patience, if all timers were cancelled", None, loop.patience)
    loop.timers.clear()
    first, *_ = [loop.later(seconds, print) for seconds in (1, 5, 2)]
    loop.cancel(first)
    _call("patience, with timers for 1, 5 and 2 seconds, if the first was cancelled", 2.0, loop.patience, why="If you make a new list, use heapq.heapify")


def s33():
    log = []
    say = lambda text: lambda: log.append(text)
    loop, clock, poll = _bare(100.0, (["a", "b"], ["b"]), (["a", "c"], ["c"]), ([], []))
    loop.readers.update(a=say("read a"), b=say("read b"), c=say("read c"))
    loop.writers.update(b=say("write b"))
    loop.later(4, say("ring")), loop.soon(say("soon"))
    _ask("turn", loop.turn)
    assert poll.asked, "turn should call self.poll"
    _same("what poll was asked", poll.asked[-1], (["a", "b", "c"], ["b"], 0))
    _same("called in the first turn. a and b can be read, b can be written", log, ["read a", "read b", "write b", "soon"])
    log.clear()

    def close():
        log.append("read a, and close c")
        loop.readers.pop("c"), loop.writers.pop("c")
    loop.readers["a"], loop.writers["c"] = close, say("write c")
    clock.now = 104.0
    _ask("turn", loop.turn)
    _same("called in the second turn. The function of a closes c, which was ready too", log, ["read a, and close c", "ring"])
    _same("how many times poll was called in two turns", len(poll.asked), 2)
    loop.later(6, say("late"))
    log.clear()
    _ask("turn", loop.turn)
    _same("what poll was asked", poll.asked[-1], (["a", "b"], ["b"], 6.0))
    _same("called when nothing was ready", log, [])
    loop, clock, poll = _bare(100.0, (["gone", "a"], ["gone", "x"]))
    loop.readers["a"], loop.writers["x"] = say("read a"), say("write x")
    _ask("turn", loop.turn)
    _same("called, if x is only a writer, and another socket is in no table any more", log, ["read a", "write x"])
    log.clear()
    loop, clock, poll = _bare(100.0)

    def wait(readers, writers, seconds):
        clock.now += seconds
        return [], []
    loop.poll = wait
    loop.later(5, say("five"))
    _ask("turn", loop.turn)
    _same("called after poll waited for 5 seconds", log, ["five"], "First poll, then look at the timers")
    log.clear()
    loop.later(0, lambda: loop.soon(say("added by the timer")))
    loop.soon(say("soon"))
    _ask("turn", loop.turn)
    _same("called in a turn where a timer calls soon", log, ["soon", "added by the timer"], "First ring, then run_soon")


def s34():
    world = World()
    loop, log = _loop(world), []

    def tick():
        log.append(round(world.now))
        if len(log) < 4:
            loop.later(10, tick)
    loop.later(10, tick)
    loop.cancel(loop.later(500, tick))
    _ask("run", loop.run)
    _same("the timer rang at", log, [10, 20, 30, 40])
    _ask("run with nothing to do", loop.run)
    log.clear()
    loop.soon(lambda: loop.soon(lambda: log.append("soon")))
    _ask("run", loop.run)
    _same("called", log, ["soon"], "Something was still waiting")
    loop.later(0, lambda: log.append("0 seconds"))
    _ask("run", loop.run)
    _same("called", log, ["soon", "0 seconds"], "0 seconds is not the same as never")
    for table in ("readers", "writers"):
        loop, _, poll = _bare(0.0, ([], []), (["s"], ["s"]))
        getattr(loop, table)["s"] = lambda: (log.append(table), getattr(loop, table).clear())
        _ask("run", loop.run)
        assert log[-1] == table and len(poll.asked) == 2, f"run should turn as long as there is something in {table}"


# --- a server on the loop -----------------------------------------------------------------

def _guest(plan=(), **more):
    """A client who is connected, and the Guest for it. touch and balance only take notes."""
    from events import Guest
    world, client, store = _one(list(plan) or [1000], **more)
    client.socket.setblocking(False)
    loop = _loop(world)
    server = SimpleNamespace(loop=loop, store=store, guests=set())
    guest = Guest(server, client.socket)
    server.guests.add(guest)
    guest.notes = []
    guest.touch, guest.balance = lambda: guest.notes.append("touch"), lambda: guest.notes.append("balance")
    return guest, client, world, loop


def s35():
    from events import attempt

    def busy(*args):
        raise BlockingIOError("not now")

    def gone():
        raise ConnectionResetError("gone")
    _call("attempt(work, 2, 3)", 5, attempt, lambda a, b: a + b, 2, 3)
    _call("attempt(work) for b''", b"", attempt, bytes)
    _call("attempt(work) for work that would have to wait", None, attempt, busy, 1)
    try:
        attempt(gone)
    except ConnectionResetError:
        return
    raise AssertionError("attempt hid a ConnectionResetError. Only BlockingIOError means: not now")


def s36():
    guest, client, world, loop = _guest()
    other = "another client"
    for table in (loop.readers, loop.writers):
        table[client.socket] = table[other] = print
    guest.server.guests.add(other)
    guest.timer = timer = loop.later(60, print)
    _ask("close", guest.close)
    for name, table in (("readers", loop.readers), ("writers", loop.writers)):
        _same(f"who is in loop.{name}", list(table), [other])
    assert guest.server.guests == {other}, "the guest should not be in server.guests any more, and the others should"
    assert client.socket.closed, "the socket should be closed"
    _same("work of the timer", timer.work, None, "Otherwise it rings later, for somebody who is not here any more")
    _ask("close a second time", guest.close)
    guest, client, world, loop = _guest()
    _ask("close, if the guest is in no table and has no timer", guest.close)
    assert client.socket.closed, "the socket should be closed"


def _drain(name, guest, client, loop, world, seconds=100):
    _turns(name, loop, world, world.now + seconds)


def _hook_test(guest, name, work):
    """While this later function is not written, work must go on without it."""
    def todo():
        raise NotImplementedError(name)
    setattr(guest, name, todo)
    try:
        work()
    except NotImplementedError:
        raise AssertionError(f"{name} comes in a later stage. Call it with if_written(self.{name}), or nothing works until then") from None


def s37():
    guest, client, world, loop = _guest(speed=20000)
    guest.visit.out = b"hello"
    _call("push", True, guest.push)
    _same("visit.out after 5 bytes went out", guest.visit.out, b"")
    _same("which of touch and balance were called", guest.notes, ["touch"])
    _call("push with nothing to send", True, guest.push, why="Nothing is wrong")
    data = bytes(range(256)) * 50
    guest.visit.out = data
    _call("push with much more than fits", True, guest.push)
    _same("visit.out, if there was room for 3995 bytes", guest.visit.out, data[ROOM - 5:])
    _same("which of touch and balance were called", guest.notes, ["touch", "touch"], "touch only if something went out")
    _call("push, if there is no room at all", True, guest.push, why="That is no mistake, only: not now")
    _same("visit.out, if there is no room", guest.visit.out, data[ROOM - 5:])
    _same("which of touch and balance were called", guest.notes, ["touch", "touch"], "touch only if something went out")
    assert not client.socket.closed, "the guest is still there, so the socket should stay open"
    guest, client, world, loop = _guest()
    sends, sock = [], client.socket
    sock.send = lambda data: sends.append(len(data)) or min(len(data), 10)
    guest.visit.out = b"x" * 100
    _ask("push", guest.push)
    _same("how many times push called send", len(sends), 1, "One send, and then the others get their turn")
    _hook_test(guest, "touch", guest.push)
    guest, client, world, loop = _guest([GONE], error=OSError(113, "No route to host"))
    world.wait(client.socket.can_read)
    guest.visit.out = b"hello"
    _call("push to somebody who is gone", False, guest.push)
    assert client.socket.closed, "the guest is gone, so push should close"


def s38():
    guest, client, world, loop = _guest()
    guest.visit.out = b"hello"
    _ask("write", guest.write)
    _same("visit.out after 5 bytes went out", guest.visit.out, b"")
    assert client.socket not in loop.writers, "nothing is left to send, so the socket should not be in loop.writers"
    assert not client.socket.closed, "the visit is not over, so the socket should stay open"
    _same("which of touch and balance were called", guest.notes, ["touch", "balance"])
    guest.notes.clear()
    _ask("write with nothing to send", guest.write)
    _same("which of touch and balance were called if nothing could be sent", guest.notes, ["balance"])
    _drain("write", guest, client, loop, world)
    _check("write", client, b"hello", False)

    data = bytes(range(256)) * 50
    for over in (False, True):
        guest, client, world, loop = _guest(speed=20000)
        guest.visit.out, guest.visit.over = data, over
        _ask(f"write with {len(data)} bytes", guest.write)
        _same("visit.out, after the socket took 4000 bytes", guest.visit.out, data[ROOM:])
        assert client.socket in loop.writers, "something is left, so the loop should call us when there is room: loop.writers[self.sock]"
        guest.notes.clear()
        _ask("write again, if there is no room", guest.write)
        _same("visit.out, if there was no room", guest.visit.out, data[ROOM:])
        _same("which of touch and balance were called if there was no room", guest.notes, ["balance"])
        assert not client.socket.closed, "not everything is sent, so the socket should not be closed"
        _drain("write", guest, client, loop, world)
        _check(f"write with over = {over}", client, data, over)
        assert client.socket not in loop.writers, "all is sent, so the socket should not be in loop.writers any more"
    guest, client, world, loop = _guest()
    guest.visit.over = True
    _ask("write", guest.write)
    assert client.socket.closed, "the visit is over and nothing is to be sent, so write should close"
    assert "balance" not in guest.notes, "after close, write should not call balance"
    guest, client, world, loop = _guest([GONE])
    world.wait(client.socket.can_read)
    guest.visit.out = b"hello"
    _ask("write to somebody who is gone", guest.write)
    assert client.socket.closed, "the client is gone, so write should close"
    assert "balance" not in guest.notes, "the guest is gone, so write should not call balance"
    assert client.socket not in loop.writers, "the guest is gone, so the socket should not be in loop.writers"
    guest, client, world, loop = _guest()
    _hook_test(guest, "balance", guest.write)


def s39():
    get, a = command("GET", "a"), _said(b"GET", b"a")

    def start(plan, seconds, **more):
        guest, client, world, loop = _guest(plan, **more)
        loop.readers[client.socket] = guest.read
        _turns("read", loop, world, world.now + seconds)
        return guest, client, world, loop
    guest, client, world, loop = start([get[:6], 5, get[6:] + get, 1000], 3)
    _check("read, half a command", client, b"", False)
    _same("which of touch and balance were called", guest.notes, ["touch", "balance"])
    before = len(guest.notes)
    _ask("read, if there is nothing to read", guest.read)
    _same("who was called if there is nothing to read", guest.notes[before:], [], "That is no sign of life")
    assert not client.socket.closed, "there is nothing to read now, but more can come. The socket should stay open"
    _turns("read", loop, world, 20)
    _check("read, the other half and one more", client, a * 2, False)
    assert client.socket in loop.readers, "the visit goes on, so the socket should stay in loop.readers"

    guest, client, world, loop = start([get], 5)
    _check("read, one command and then the end", client, a, True)
    long, l = command("SET", "k", "v" * BIG), _said(b"SET", b"k", b"v" * BIG)
    guest, client, world, loop = start([long], 2, speed=2000)
    assert client.got and not client.socket.closed, "the client says no more, but it has not got the whole answer. The socket should stay open"
    assert client.socket not in loop.readers, "after b\"\" the socket should not be in loop.readers. It can always be read, so the loop would never rest"
    _turns("read", loop, world, 60)
    _check("read, a long answer for somebody who says no more", client, l, True)
    guest, client, world, loop = start([get + command("QUIT") + get, 1, get, 1000], 5)
    _check("read, QUIT and then more", client, a + b"+OK\r\n", True)
    guest, client, world, loop = start([long + command("QUIT"), 1, get * 9, 1000], 60, speed=2000)
    _check("read, QUIT after a long answer, and then more", client, l + b"+OK\r\n", True)
    assert client.socket not in loop.readers, "after close the socket should not be in loop.readers"
    guest, client, world, loop = start([long + command("QUIT"), 1, get * 9, 1000], 2, speed=2000)
    assert client.socket not in loop.readers, "after QUIT nobody listens any more, also while the answer still goes out. Or the client could fill our memory"
    guest, client, world, loop = _guest([get * 1000])
    world.wait(client.socket.can_read)
    before = len(client.socket.inside)
    _ask("read", guest.read)
    assert len(client.socket.inside) > before - 5000, "one call of read should do one recv, and then the others get their turn"
    guest, client, world, loop = _guest([get, 99])
    world.wait(client.socket.can_read)
    _hook_test(guest, "touch", guest.read)
    guest, client, world, loop = start([get, 1, GONE], 5, error=OSError(113, "No route to host"))
    _check("read, and then the connection breaks", client, a, True)


def _events(world, door, store):
    from events import Server
    loop = _loop(world)
    return loop, Server(loop, door, store)


def s40():
    world, door, store = _town()
    loop, server = _events(world, door, store)
    clients = [Client(world, door, f"visitor {i}", [500, command("GET", str(i)), 500]) for i in range(3)]
    world.wait(lambda: len(door.knocking) == 3)
    _ask("welcome", server.welcome)
    _same("how many guests there are after three knocked", len(server.guests), 3, "Let in everybody who is there")
    for guest in server.guests:
        assert guest.server is server and guest.sock in [c.socket for c in clients], "a Guest needs the server and its own socket"
        assert not guest.sock.blocking, "call setblocking(False), or one recv could stop everybody"
        assert guest.sock in loop.readers, "the socket should be in loop.readers"
    assert len({id(guest.sock) for guest in server.guests}) == 3, "each guest should have another socket"
    _ask("welcome, if nobody is there", server.welcome)
    _same("how many guests there are", len(server.guests), 3)
    for client in clients:
        client.socket.inside.extend(command("GET", client.name))
    _turns("welcome", loop, world, world.now + 5)
    for client in clients:
        _check("three clients who came at the same time", client, _said(b"GET", client.name.encode()))
    from events import Guest, Server
    called, touch = [], Guest.touch
    Guest.touch = lambda guest: called.append(guest)
    try:
        Client(world, door, "one more", [500])
        world.wait(lambda: door.knocking)
        server.welcome()
    finally:
        Guest.touch = touch
    _same("how many times touch was called for one new guest", len(called), 1, "Even a guest who never says a word needs a timer")
    _all_kinds("welcome", lambda door, store, world: _turns("welcome", Server(_loop(world), door, store).loop, world, 99))


def s41():
    from events import FULL
    half = FULL // 2
    for size, over, before, after in ((FULL + 1, False, True, False), (FULL + 1, False, False, False), (FULL, False, True, True), (FULL, False, False, False), (half + 1, False, True, True), (half + 1, False, False, False),
                                      (half, False, False, True), (half, False, True, True), (0, False, False, True), (0, True, False, False), (FULL * 9, True, False, False)):
        guest, client, world, loop = _guest()
        del guest.balance
        guest.visit.out, guest.visit.over = b"x" * size, over
        loop.readers["another client"] = print
        if before:
            loop.readers[client.socket] = guest.read
        _ask("balance", guest.balance)
        now = client.socket in loop.readers
        assert now == after, f"with {size} bytes to send, over = {over}, and the socket {'in' if before else 'not in'} loop.readers: after balance it should {'' if after else 'not '}be in there"
        _same("visit.out", len(guest.visit.out), size)
        assert "another client" in loop.readers, "balance is about one guest. It took somebody else out of loop.readers"
    guest, client, world, loop = _guest([command("GET", "a" * 1000) * 400], speed=100_000)
    del guest.balance
    loop.readers[client.socket] = guest.read
    most = 0
    for _ in range(20000):
        if client.socket.closed:
            break
        _ask("turn", loop.turn)
        most = max(most, len(guest.visit.out))
    world.wait(lambda: False)
    _check("balance, 400 questions from somebody who reads slowly", client, _said(b"GET", b"a" * 1000) * 400, True)
    assert most < FULL + 5000, f"at most about FULL bytes should wait to be sent; there were {most}"


def s42():
    from events import IDLE
    guest, client, world, loop = _guest()
    del guest.touch
    _ask("touch", guest.touch)
    assert guest.timer in loop.timers, "self.timer should be the Timer that is set now"
    for seconds in (IDLE + 5, IDLE + 9):
        loop.later(seconds, print)
    world.at(20, lambda: None)
    world.step()
    while world.now < 20:
        world.step()
    _ask("touch again", guest.touch)
    assert min(loop.timers) is loop.timers[0], "after touch, timers[0] is not the next one any more. If you change the time of a timer in the heap, the order is wrong: cancel it, and set a new one"
    _same("when the timer rings, after touch at 20", round(guest.timer.when), 20 + int(IDLE))
    get = command("GET", "a")
    world, door, store = _town()
    loop, server = _events(world, door, store)
    silent = Client(world, door, "ann", [1000])
    talker = Client(world, door, "bob", [get, IDLE * 0.8] * 4 + [1000])
    reader = Client(world, door, "eve", [command("SET", "k", "v" * BIG), 1000], speed=60)
    dead = Client(world, door, "zed", [command("SET", "k", "v" * BIG), 1000], speed=0)
    quick = Client(world, door, "tom", [get])
    second = Client(world, door, "sue", [1000], start=1)
    _turns("touch", loop, world, IDLE * 0.9)
    for client in (silent, talker, reader, dead, second):
        assert not client.socket.closed, f"after {IDLE * 0.9:.0f} seconds nobody has been silent for {IDLE:.0f}. But {client.name} is out"
    alive = sum(1 for timer in loop.timers if timer.work and timer is not server.cleaning)
    assert alive <= 5, f"there are five guests, but {alive} timers are set. Cancel the old one before you set a new one"
    assert alive == 5, f"there are five guests, but only {alive} timers are set. Each needs one, from welcome on"
    _turns("touch", loop, world, 900)
    times = {c.name: c.closed for c in (silent, talker)}
    assert times["ann"] and abs(times["ann"] - IDLE) < 1, f"ann says nothing, and should be out after {IDLE:.0f} seconds; it was {times['ann']}"
    assert second.closed and abs(second.closed - IDLE - 1) < 1, f"sue came after 1 second, says nothing, and should be out after {IDLE + 1:.0f}; it was {second.closed}. If you change the time of a timer that is in the heap, the order is wrong"
    want = IDLE * 3.4
    assert times["bob"] and abs(times["bob"] - want) < 1, f"bob spoke for the last time after {IDLE * 2.4:.0f} seconds, and should be out at {want:.0f}; it was {times['bob']}"
    _check("touch", talker, _said(b"GET", b"a") * 4, True)
    _check("touch, somebody who reads for minutes and says nothing", reader, _said(b"SET", b"k", b"v" * BIG), True)
    assert dead.socket.closed, "zed never reads our answer, and should be out"
    _same("how many guests are left", len(server.guests), 0)


def s43():
    from events import CLEAN, Server
    world, door, store = _town()
    _ask("clean", Server(_loop(world), door, store).clean)
    world, door, _ = _town()
    from store import Store
    store = Store(lambda: world.now)
    for i in range(1, 6):
        store.set(b"k%d" % i, b"1")
        store.ends[b"k%d" % i] = i + 0.5
    store.set(b"z", b"1")
    loop, server = _events(world, door, store)
    for seconds, left in ((1.4, 6), (2.6, 5), (4.8, 3), (20.2, 1)):
        _turns("clean", loop, world, seconds)
        _same(f"how many keys are in store.values after {seconds} seconds. They die at 1.5, 2.5, 3.5, 4.5, 5.5, and one lives for ever", len(store.values), left)
    alive = [timer for timer in loop.timers if timer.work]
    _same("how many timers are set", len(alive), 1)
    assert server.cleaning is alive[0], "server.cleaning should be the Timer that is set now. The next stage needs it"
    swept = []
    store.sweep = lambda: swept.append(world.now)
    _ask("clean", server.clean)
    _same("how many times clean called sweep", len(swept), 1)


def s44():
    world, door, store = _town()
    loop, server = _events(world, door, store)
    get, a = command("GET", "a"), _said(b"GET", b"a")
    silent = Client(world, door, "ann", [get, 1000])
    reader = Client(world, door, "eve", [command("SET", "k", "v" * BIG), 1, get, 1000], speed=1000)
    late = Client(world, door, "tom", [get], start=6)
    never = Client(world, door, "zed", [command("SET", "k", "v" * BIG), 1000], speed=0)
    _turns("stop", loop, world, 5)
    _ask("stop", server.stop)
    assert door.closed, "the door should be closed"
    assert door not in loop.readers, "the door should not be in loop.readers"
    asked = len(store.asked)
    world.at(0.5, lambda: reader.socket.inside.extend(get))
    _turns("stop", loop, world, 100)
    assert never.socket.closed, "zed never reads the answer. The timer of each guest should go on after stop, or the loop never ends"
    assert not (server.cleaning and server.cleaning.work), "the server has stopped, but server.cleaning is still set. So the loop would go on for ever"
    _ask("the loop after stop", loop.run)
    ended = world.now
    world.wait(lambda: False)
    _check("stop", silent, a, True)
    assert silent.closed and silent.closed < 5.5, "ann gets nothing more, so her connection should be closed at once"
    _check("stop, somebody who had not got the whole answer", reader, _said(b"SET", b"k", b"v" * BIG) + a, True)
    _same("commands that were answered after stop", len(store.asked) - asked, 0)
    _check("stop", late, b"")
    assert ended < 105, f"everything was sent long ago, but the loop went on until {ended:.0f}. Is a timer still set?"


# --- async and await -------------------------------------------------------------------------

def _future(loop):
    from future import Future
    return Future(loop)


def _hand(coro):
    """One step by hand: what it yields, or ("end", value)."""
    assert inspect.iscoroutine(coro), f"this should be an `async def`. Calling it gave {_short(coro)}"
    try:
        return coro.send(None)
    except StopIteration as end:
        return "end", end.value


def s45():
    loop, _, _ = _bare()
    log = []
    for value, error in ((7, None), (None, None), (None, KeyError("x"))):
        future = _future(loop)
        future.friends = [lambda: log.append("a"), lambda: log.append("b")]
        log.clear()
        _ask("settle", future.settle, value, error)
        _same("done", future.done, True)
        assert future.value is value and future.error is error, f"value and error should be {value} and {error!r}; got {future.value} and {future.error!r}"
        _same("friends called during settle", log, [], "They should be called soon, not now. Who calls settle has not finished yet")
        loop.run_soon()
        _same("friends called in the next turn", log, ["a", "b"])
        _ask("settle again", future.settle, 8)
        assert future.value is value and future.error is error, "only the first settle should count"
        loop.run_soon()
        _same("friends called after the second settle", log, ["a", "b"], "Each friend is called once")
    future = _future(loop)
    _ask("settle()", future.settle)
    _same("done after settle()", future.done, True)


def s46():
    loop, _, _ = _bare()
    log, future = [], _future(loop)
    _ask("then", future.then, lambda: log.append("a"))
    _ask("then", future.then, lambda: log.append("b"))
    loop.run_soon()
    _same("called before settle", log, [])
    future.settle(1)
    loop.run_soon()
    _same("called after settle", log, ["a", "b"])
    _ask("then, after settle", future.then, lambda: log.append("c"))
    _same("called during then", log, ["a", "b"], "Not now, but soon")
    loop.run_soon()
    _same("called in the turn after that", log, ["a", "b", "c"], "The value was here already, so nobody will settle it again")
    loop.run_soon()
    _same("called later", log, ["a", "b", "c"])
    future = _future(loop)
    future.settle(None)
    _ask("then", future.then, lambda: log.append("d"))
    loop.run_soon()
    _same("called, if the Future was settled with None", log, ["a", "b", "c", "d"], "None is a value too. Only `done` tells you")


def s47():
    loop, _, _ = _bare()

    async def ask(*futures):
        return [await future for future in futures]
    one, two = _future(loop), _future(loop)
    coro = ask(one, two)
    got = _ask("await", _hand, coro)
    assert got is one, f"await should yield the Future itself; got {_short(got)}"
    one.settle(5)
    got = _ask("await", _hand, coro)
    assert got is two, f"after the first is settled, the code should go on to the second; got {_short(got)}"
    two.settle(None)
    _same("what the code returns", _ask("await", _hand, coro), ("end", [5, None]))
    _same("await for a Future that is settled already", _ask("await", _hand, ask(one)), ("end", [5]), "Then there is nothing to wait for")
    for early in (True, False):
        bad = _future(loop)
        coro = ask(bad)
        if not early:
            _hand(coro)
        error = KeyError("x")
        bad.settle(error=error)
        try:
            got = _hand(coro)
        except Exception as found:
            assert found is error, f"await should raise the same error, {error!r}; got {found!r}"
        else:
            raise AssertionError(f"the Future was settled with an error, so await should raise it; got {_short(got)}")


def s48():
    from future import Task
    loop, _, _ = _bare()
    log, one, two = [], _future(loop), _future(loop)

    async def work():
        log.append("begins")
        log.append(await one)
        log.append(await two)
        return "result"
    task = Task(loop, work())
    _ask("step", loop.run_soon)
    _same("what the code did", log, ["begins"])
    assert task.wants is one, "wants should be the Future that the code waits for"
    for _ in range(3):
        _ask("step", loop.run_soon)
    _same("what the code did, while nothing is settled", log, ["begins"])
    one.settle(1)
    _ask("step", loop.run_soon)
    _same("what the code did after the first Future was settled", log, ["begins", 1])
    two.settle(2)
    _ask("step", loop.run_soon)
    _same("what the code did after the second", log, ["begins", 1, 2])
    assert task.done and task.value == "result" and task.error is None, f"the code returned 'result', so the task should be settled with it; done is {task.done}, value is {task.value!r}, error is {task.error!r}"

    async def outer(inner):
        try:
            return await inner
        except KeyError as error:
            return f"caught {error}"

    async def wrong():
        await one
        raise KeyError("x")
    bad = Task(loop, wrong())
    good = Task(loop, outer(bad))
    for _ in range(5):
        _ask("step, for code that raises a KeyError", loop.run_soon)
    assert bad.done and isinstance(bad.error, KeyError), f"the code raised a KeyError, so the task should be settled with this error; got {bad.error!r}"
    _same("value of a task that waits for it and catches the error", good.value, "caught 'x'")

    for error in (ZeroDivisionError("x"), OSError("x")):
        async def breaks():
            raise error
        task = Task(loop, breaks())
        _ask(f"step, for code that raises {error!r}", loop.run_soon)
        assert task.done and task.error is error, f"the code raised {error!r}, so the task should be settled with it; got {task.error!r}"

    async def stopped():
        raise KeyboardInterrupt
    Task(loop, stopped())
    try:
        loop.run_soon()
    except KeyboardInterrupt:
        pass
    else:
        raise AssertionError("somebody pressed Ctrl-C, and step hid it. Catch Exception, not BaseException")
    never = _future(loop)

    async def patient():
        try:
            await never
        except ValueError:
            return "thrown"
    task = Task(loop, patient())
    loop.run_soon()
    _ask("step(error)", task.step, ValueError("now"))
    assert task.done and task.value == "thrown", f"step(error) should raise the error where the code waits. This code catches it and returns 'thrown'; got {task.value!r}"

    old, new = _future(loop), _future(loop)

    async def moves():
        try:
            await old
        except ValueError:
            pass
        log.append(await new)
    log.clear()
    task = Task(loop, moves())
    loop.run_soon()
    _ask("step(error)", task.step, ValueError("go on"))
    assert task.wants is new, "after step(error), wants should be the next Future"
    old.settle("old")
    _ask("step", loop.run_soon)
    _same("what the code did when a Future was settled that it does not want any more", log, [], "Go on only if self.wants is still that Future")
    assert not task.done, "the code still waits, so the task should not be done"
    new.settle("new")
    _ask("step", loop.run_soon)
    _same("what the code did when the right one was settled", log, ["new"])


def _spin(loop, turns=8):
    for _ in range(turns):
        _ask("the loop", loop.run_soon)


def s49():
    from future import Cancelled, Task
    loop, _, _ = _bare()
    log = []

    async def work(future, stay=False):
        try:
            await future
            log.append("went on")
        except Cancelled:
            log.append("cancelled")
            if not stay:
                raise
        finally:
            log.append("cleaned")
        return "stays"
    one = _future(loop)
    task = Task(loop, work(one))
    loop.run_soon()
    _ask("cancel", task.cancel)
    _same("what the code did during cancel", log, [], "Not now, but soon. Perhaps it is this code that calls cancel")
    _spin(loop)
    _same("what the code did", log, ["cancelled", "cleaned"])
    assert task.done and isinstance(task.error, Cancelled), f"the code did not catch Cancelled, so it is the error of the task; got {task.error!r}"
    one.settle(1)
    _spin(loop)
    _same("what the code did after the Future was settled", log, ["cancelled", "cleaned"])
    _ask("cancel, if the task is done", task.cancel)
    _spin(loop)
    log.clear()
    task = Task(loop, work(_future(loop), stay=True))
    loop.run_soon()
    task.cancel()
    _spin(loop)
    _same("value of a task that catches Cancelled and goes on", task.value, "stays")
    for order in ("settle first", "cancel first"):
        log.clear()
        one = _future(loop)
        task = Task(loop, work(one))
        loop.run_soon()
        for step in ((one.settle, task.cancel) if order == "settle first" else (task.cancel, one.settle)):
            _ask("cancel", step)
        _spin(loop)
        _same(f"what the code did, if both happen in one turn, {order}", log, ["cancelled", "cleaned"], "After cancel, what it was waiting for does not matter")

    async def quick():
        return 5
    task = Task(loop, quick())
    task.cancel()
    _spin(loop)
    _same("value of a task that ended before Cancelled could reach it", task.value, 5)
    _same("error", task.error, None)
    task = Task(loop, quick())
    _spin(loop)
    task.cancel()
    _spin(loop)
    _same("value of a task that was cancelled after its end", task.value, 5)
    _same("error of a task that was cancelled after its end", task.error, None)
    box = _future(loop)
    first, second = Task(loop, work(box)), Task(loop, work(box))
    loop.run_soon()
    first.cancel()
    _spin(loop)
    assert not box.done and not second.done, "two tasks wait for the same Future, and one was cancelled. The other one should go on waiting"


def _live(loop):
    return sum(1 for timer in loop.timers if timer.work)


def s50():
    from future import Cancelled, Task, sleep
    _hand(sleep(_bare()[0], 1))
    world = World()
    loop, log = _loop(world), []

    async def work(name, *seconds):
        for wait in seconds:
            await sleep(loop, wait)
            log.append((name, round(world.now, 2)))
    a, b = Task(loop, work("a", 3, 3)), Task(loop, work("b", 1, 1, 0.5))
    _ask("sleep", loop.run)
    _same("who woke up, and when", log, [("b", 1.0), ("b", 2.0), ("b", 2.5), ("a", 3.0), ("a", 6.0)], "Both sleep at the same time")
    task = Task(loop, work("c", 1000))
    _turns("sleep", loop, world, 10)
    task.cancel()
    _ask("the loop after cancel", loop.run)
    assert isinstance(task.error, Cancelled), f"sleep should let Cancelled through; the error of the task is {task.error!r}"
    assert world.now < 20, f"the task was cancelled at 10, but the loop went on until {world.now:.0f}, because the timer was still set"


def s51():
    from future import Cancelled, Task, ready
    world, client, _ = _one([5, b"hello", 1000])
    client.socket.setblocking(False)
    for table, when in (("readers", 5), ("writers", 9)):
        loop = _loop(world)
        tables, log = getattr(loop, table), []

        other = Client(world, Listener(world), "bob", [1000]).socket
        if table == "readers":
            tables[other] = print

        async def work():
            await ready(loop, tables, client.socket)
            log.append(round(world.now))
            assert client.socket not in tables, f"afterwards the socket should not be in loop.{table} any more. Nobody waits for it now"
        _hand(ready(_loop(world), {}, client.socket))
        task = Task(loop, work())
        _turns("ready", loop, world, world.now + 9)
        if table == "readers":
            assert other in tables, "ready took another socket out of the table"
        if task.error:
            raise task.error
        _same(f"when the task went on, with loop.{table}", log, [when])
    loop = _loop(world)
    client.socket.recv(99)
    start = world.now
    task = Task(loop, ready(loop, loop.readers, client.socket))
    _turns("ready", loop, world, start + 1)
    assert client.socket in loop.readers, "while we wait, the socket should be in the table"
    task.cancel()
    _turns("ready", loop, world, start + 2)
    assert isinstance(task.error, Cancelled), f"ready should let Cancelled through; the error of the task is {task.error!r}"
    assert client.socket not in loop.readers, "the task was cancelled, but the socket is still in the table"


def s52():
    from future import Cancelled, Task, sleep, within
    loop = _bare()[0]
    inner = sleep(loop, 1)
    outer = within(loop, 1, inner)
    _hand(outer)
    outer.close(), inner.close()
    world, log = World(), []
    loop = _loop(world)

    async def work(seconds, result=None, error=None):
        try:
            await sleep(loop, seconds)
            if error:
                raise error
            return result
        except Cancelled:
            log.append(round(world.now))
            raise

    def go(coro):
        task = Task(loop, coro)
        start = world.now
        _ask("within", loop.run)
        assert task.done, "the task never ended"
        return task, round(world.now - start)
    task, took = go(within(loop, 10, work(3, "done")))
    assert task.value == "done" and not task.error, f"within should return what the code returns; got {task.value!r}, error {task.error!r}"
    _same("how long the loop ran for work of 3 seconds", took, 3, "Then the timer is not needed any more")
    task, took = go(within(loop, 10, work(30, "done")))
    assert isinstance(task.error, TimeoutError), f"within(10) should raise TimeoutError if the work takes 30 seconds; got {task.value!r}, error {task.error!r}"
    _same("how long it took", took, 10)
    _same("when the code was cancelled", log, [13])
    task, _ = go(within(loop, 10, work(1, error=KeyError("x"))))
    assert isinstance(task.error, KeyError), f"the code raised a KeyError, so within should raise it; got {task.error!r}"
    assert not isinstance(go(within(loop, 5, within(loop, 2, work(3))))[0].error, Cancelled), "the inner time was over first, so TimeoutError should come out"
    task, took = go(within(loop, 10, work(1, error=Cancelled())))
    assert isinstance(task.error, Cancelled), f"the code ended with Cancelled after 1 second, and the time was not over. So Cancelled should go through; got {task.error!r}"
    for order in range(2):
        task = Task(loop, within(loop, 5, sleep(loop, 50)))
        if order:
            loop.run_soon()
        loop.later(5, task.cancel)
        _ask("within", loop.run)
        assert isinstance(task.error, Cancelled), f"the time was over, and in the same turn somebody cancelled us. Then Cancelled should go through, or we could not be stopped; got {task.error!r}"
    log.clear()
    start = world.now
    task = Task(loop, within(loop, 100, work(50)))
    _turns("within", loop, world, start + 7)
    task.cancel()
    _ask("the loop", loop.run)
    assert isinstance(task.error, Cancelled), f"somebody cancelled us, and the time was not over. So Cancelled should go through; got {task.error!r}"
    _same("when the inner code was cancelled, after we were cancelled at 7", [round(t - start) for t in log], [7], "It must not go on without us")
    assert world.now - start < 8, "the loop went on after everything was cancelled. Is a timer still set?"


# --- the server once more -----------------------------------------------------------------------

def _finish(name, loop, world, coro, until):
    """Run this as a task. Returns the task."""
    from future import Task
    assert inspect.iscoroutine(coro), f"{name} should be an `async def`. Calling it gave {_short(coro)}"
    task = Task(loop, coro)
    _turns(name, loop, world, until)
    if task.error and not isinstance(task.error, OSError):
        _ask(name, _raise, task.error)
    return task


async def _shut(coro):
    """Await it, and return its error."""
    try:
        await coro
    except Exception as error:
        return error


def _raise(error):
    raise error


def s53():
    from events import IDLE
    from waiting import receive

    def start(plan, until, **more):
        world, client, _ = _one(plan, **more)
        client.socket.setblocking(False)
        loop = _loop(world)
        return _finish("receive", loop, world, receive(loop, client.socket), until), client, loop
    world, client, _ = _one([b"hello", 1000])
    client.socket.setblocking(False)
    world.wait(client.socket.can_read)
    loop = _loop(world)
    coro = receive(loop, client.socket)
    got = _ask("receive", _hand, coro)
    loop.run_soon()
    coro.close()
    assert not isinstance(got, tuple), "data was there already, and receive returned it at once. Then a client who sends without a pause never lets the loop turn, and all others wait. Always wait with ready first"

    class Early:
        """Ready, but the first recv finds nothing. This can happen with real sockets."""
        count = 0
        can_read = can_write = lambda self: True

        def recv(self, most):
            self.count += 1
            if self.count < 4:
                raise BlockingIOError("not now")
            return b"late"
    loop = _loop(world)
    task = _finish("receive", loop, world, receive(loop, Early()), world.now + 1)
    assert task.done and task.value == b"late", f"the socket was ready, but recv found nothing. Then receive should wait again, until something comes; got {task.value!r}, error {task.error!r}"
    for name, plan, until, want in (("data after 5 seconds", [5, b"hello", 1000], 10, b"hello"), ("the end after 5 seconds", [5], 10, b"")):
        task, client, loop = start(plan, until)
        assert task.done and not task.error, f"receive, {name}: it should have returned; done is {task.done}, error is {task.error!r}"
        _same(f"receive, {name}", task.value, want)
        _same("how many timers are still set", _live(loop), 0)
    task, client, loop = start([1000], IDLE * 0.9)
    assert not task.done, f"receive should wait for {IDLE:.0f} seconds; it ended before, with {task.error!r}"
    task, client, loop = start([1000], IDLE * 1.1)
    assert isinstance(task.error, TimeoutError), f"receive should raise TimeoutError after {IDLE:.0f} seconds of silence; got {task.value!r}, error {task.error!r}"
    task, client, loop = start([5, GONE], 10)
    assert isinstance(task.error, ConnectionError), f"if the connection is broken, the error should go through; got {task.value!r}, error {task.error!r}"


def s54():
    from events import IDLE
    from waiting import send_all
    data = bytes(range(256)) * 60

    def start(plan, until, data=data, **more):
        world, client, _ = _one(plan, **more)
        client.socket.setblocking(False)
        loop = _loop(world)
        return _finish("send_all", loop, world, send_all(loop, client.socket, data), until), client, loop
    for name, plan, until, more in (("at once", [1000], 5, {}), ("slowly", [1000], 200, {"speed": 100})):
        task, client, loop = start(plan, until, **more)
        assert task.done and not task.error, f"send_all to somebody who reads {name}: it should have ended; done is {task.done}, error is {task.error!r}"
        _check(f"send_all to somebody who reads {name}", client, data[:len(client.got)] if more else data)
        assert len(client.got) + len(client.socket.outside) == len(data), "not everything was sent"
        _same("how many timers are still set", _live(loop), 0)
    task, client, loop = start([1000], 1, data=b"")
    assert task.done and not task.error, "send_all with nothing should end at once"
    task, client, loop = start([1000], IDLE * 0.9, speed=0)
    assert not task.done, f"send_all should wait {IDLE:.0f} seconds for room; it ended before"
    task, client, loop = start([1000], IDLE * 1.1, speed=0)
    assert isinstance(task.error, TimeoutError), f"send_all should raise TimeoutError if there is no room for {IDLE:.0f} seconds; got error {task.error!r}"
    task, client, loop = start([5, GONE], 10, speed=0)
    assert isinstance(task.error, ConnectionError), f"if the connection is broken, the error should go through; got error {task.error!r}"


def s55():
    from events import IDLE
    from waiting import talk

    def make(store, plan, more, until=300):
        world, client, _ = _one(plan, **more)
        client.socket.setblocking(False)
        loop = _loop(world)
        task = _finish("talk", loop, world, talk(loop, client.socket, store), until)
        assert not task.error, f"talk should end quietly; it raised {task.error!r}"
        assert task.done, f"talk should be finished, with the plan {_short(plan)}"
        world.wait(lambda: False)
        return world, client
    _talks("talk", make)
    get = command("GET", "a")
    world, client = make(_Record(), [get, IDLE * 0.8, get, 1000], {})
    _check("talk with somebody who falls asleep", client, _said(b"GET", b"a") * 2, True)
    want = IDLE * 1.8
    assert abs(client.closed - want) < 1, f"the client spoke for the last time after {IDLE * 0.8:.0f} seconds, and should be out at {want:.0f}; it was {client.closed:.0f}"
    make(_Record(), [command("SET", "k", "v" * BIG), 1000], {"speed": 0})

    def go(boom):
        assert inspect.iscoroutinefunction(talk), "talk should be an `async def`"
        world, client, _ = _one([get, 9])
        client.socket.setblocking(False)
        loop = _loop(world)
        raise _finish("talk", loop, world, _shut(talk(loop, client.socket, SimpleNamespace(run=boom))), 99).value or AssertionError("talk hid an error")
    _passes_on("talk", KeyError("a mistake in the server"), go)
    from future import Task
    world, client, _ = _one([99])
    client.socket.setblocking(False)
    loop = _loop(world)
    task = Task(loop, talk(loop, client.socket, _Record()))
    _turns("talk", loop, world, 5)
    task.cancel()
    _turns("talk", loop, world, 6)
    assert client.socket.closed, "somebody cancelled the task. The socket should be closed then too"


def s56():
    from future import Task
    from waiting import serve
    world, door, store = _town()
    _hand(serve(_loop(world), door, store))

    def start(door, store, world):
        loop = _loop(world)
        task = Task(loop, serve(loop, door, store))
        _turns("serve", loop, world, 1)
        assert not task.done, f"serve should go on until the door is closed; it ended with {task.error!r}"
        assert not door.blocking, "serve should call listener.setblocking(False), or accept stops everybody"
        _turns("serve", loop, world, 200)
        assert not task.error, f"serve stopped with {task.error!r}"
        assert task.done, "serve should end when the door is closed"
    _all_kinds("serve", start)


CHECKS = [globals()[f"s{i:02d}"] for i in range(1, 57)]
