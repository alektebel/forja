"""Provided, not an exercise: a network that exists only here, with a clock that jumps.

The sockets have the same functions as real ones, with the same names: recv, send, accept, setblocking,
close. So what you write runs with real sockets too (see real.py). But here a minute of
waiting costs nothing, and the same start always gives the same story.
"""

import heapq

ROOM = 4000                 # so many bytes fit between a server and a client that does not read
DELAY = 0.01                # so many seconds each message needs

END, GONE, ANSWER = "end", "gone", "answer"


class Forever(RuntimeError):
    """Somebody waits for something that will never happen."""


class World:
    """The clock, and everything that will happen."""

    def __init__(self):
        self.now, self.events, self.count = 0.0, [], 0

    def at(self, seconds, work):
        """Call work() so many seconds from now."""
        self.count += 1
        heapq.heappush(self.events, (self.now + seconds, self.count, work))

    def step(self):
        """Jump to the next event. False if there is none."""
        if not self.events:
            return False
        when, _, work = heapq.heappop(self.events)
        self.now = max(self.now, when)
        work()
        return True

    def wait(self, until):
        """Let time pass until until() is true. False if that never happens."""
        while not until():
            if not self.step():
                return False
        return True


class Listener:
    """The door of a server. accept() gives a Socket and an address for each client that knocks."""

    def __init__(self, world):
        self.world, self.knocking, self.blocking, self.closed = world, [], True, False

    def setblocking(self, flag):
        self.blocking = flag

    def can_accept(self):
        return bool(self.knocking) or self.closed

    can_read = can_accept

    def accept(self):
        if self.blocking and not self.world.wait(self.can_accept):
            raise OSError("nobody will come any more")
        if self.closed:
            raise OSError("the door is closed")
        if not self.knocking:
            raise BlockingIOError("nobody is at the door now")
        client = self.knocking.pop(0)
        return client.socket, (client.name, 50000)

    def close(self):
        self.closed = True


class Socket:
    """The server's end of a connection."""

    def __init__(self, world, client):
        self.world, self.client = world, client
        self.inside, self.ended, self.broken = bytearray(), False, False        # what has come from the client
        self.outside = bytearray()                                              # sent, and the client has not read it
        self.blocking, self.closed, self.empty = True, False, 0

    def __repr__(self):
        return f"<socket to {self.client.name}>"

    def setblocking(self, flag):
        self.blocking = flag

    def can_read(self):
        return bool(self.inside) or self.ended or self.broken

    def can_write(self):
        return len(self.outside) < ROOM or self.broken

    def _check(self, ready):
        if self.closed:
            raise OSError("this socket is closed")
        if self.blocking and not self.world.wait(ready):
            raise Forever(f"the server waits for {self.client.name} for ever")
        if self.broken:
            raise self.client.error
        if not ready():
            raise BlockingIOError("not now")

    def recv(self, most):
        """Up to so many bytes. b"" means that the client will not say anything more."""
        self._check(self.can_read)
        data = bytes(self.inside[:most])
        del self.inside[:most]
        self.useless(data)
        return data

    def useless(self, data):
        """Nothing was read or sent. A server that does this again and again never comes to an end."""
        self.empty = 0 if data else self.empty + 1
        if self.empty > 200:
            raise Forever(f"the server reads or sends b\"\" again and again, with {self.client.name}")

    def send(self, data):
        """Send as many of these bytes as there is room for, and return how many that were."""
        self._check(self.can_write)
        data = bytes(data[:ROOM - len(self.outside)])
        self.useless(data)
        self.outside += data
        self.world.at(DELAY, self.client.look)
        return len(data)

    def close(self):
        if not self.closed:
            self.closed = True
            self.world.at(DELAY, self.client.look)


class Client:
    """Somebody who visits the server, and follows a plan. The plan is a list of

    b"..."      send this
    2.5         wait so many seconds
    ANSWER      wait until something new has come from the server
    END         say no more, but still listen
    GONE        the connection breaks: recv and send raise an OSError

    After the plan comes END. `speed` is how many bytes per second it reads. None: at once. 0: it never reads.
    """

    def __init__(self, world, door, name, plan, start=0.0, speed=None, error=None):
        self.world, self.door, self.name, self.plan, self.speed = world, door, name, [*plan, END], speed
        self.socket = Socket(world, self)
        self.error = error or ConnectionResetError(f"{name} is gone")
        self.got, self.news, self.reading, self.resting, self.closed, self.gone = b"", 0, False, False, None, None
        self.log = []                                   # (when, bytes)
        world.at(start, self.begin)

    def begin(self):
        self.door.knocking.append(self)
        self.go_on()

    def go_on(self):
        while self.plan and not self.resting:
            step = self.plan[0]
            if step is ANSWER:
                if not self.news and self.closed is None:
                    return
                self.news = 0
            del self.plan[0]
            if isinstance(step, (int, float)):
                self.resting = True
                self.world.at(step, self.rested)
            elif isinstance(step, bytes):
                self.news = 0
                self.world.at(DELAY, lambda data=step: self.socket.inside.extend(data))
            elif step is END:
                self.world.at(DELAY, lambda: setattr(self.socket, "ended", True))
            elif step is GONE:
                self.gone = self.world.now
                self.world.at(DELAY, lambda: setattr(self.socket, "broken", True))
                self.plan.clear()

    def rested(self):
        self.resting = False
        self.go_on()

    def look(self):
        """Something has come. Read it now, or slowly."""
        if self.reading or self.socket.broken or self.speed == 0:
            return
        here = self.socket.outside
        if here:
            count = len(here) if self.speed is None else max(1, int(self.speed / 10))
            data = bytes(here[:count])
            del here[:count]
            self.got += data
            self.log.append((self.world.now, data))
            self.news += 1
            if self.speed is not None:
                self.reading = True
                self.world.at(0.1, self._again)
            self.go_on()
        elif self.socket.closed and self.closed is None:
            self.closed = self.world.now
            self.go_on()

    def _again(self):
        self.reading = False
        self.look()


def poll_in(world):
    """What select is for real sockets: wait until one of them is ready, or the time is over."""
    last = [None, 0]

    def poll(readers, writers, seconds):
        last[:] = [world.now, last[1] + 1 if last[0] == world.now else 0]
        if last[1] > 2000:
            raise Forever(f"the loop turns again and again, and no time passes. Always ready: {readers + writers}")

        def ready():
            return [s for s in readers if s.can_read()], [s for s in writers if s.can_write()]
        bell = []
        if seconds is not None:
            world.at(max(0.0, seconds), lambda: bell.append(1))
        if not world.wait(lambda: any(ready()) or bell):
            raise Forever("the server waits for ever: nobody will come, and no timer is set")
        return ready()
    return poll


def command(*words):
    """b"*2\\r\\n$3\\r\\nGET\\r\\n$1\\r\\na\\r\\n" for ("GET", "a"): what a client of Redis sends."""
    words = [w if isinstance(w, bytes) else str(w).encode() for w in words]
    return b"*%d\r\n" % len(words) + b"".join(b"$%d\r\n%s\r\n" % (len(w), w) for w in words)
