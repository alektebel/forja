"""
A server on the loop. Nobody waits here: each function does what can be done now, and returns.

DESIGN DECISION: where is a client when nobody waits for it?
  A thread knows where it is in its code. CHOSEN: here everything is in a Guest: what is still to
  send, and in which tables of the loop it stands. Each function looks at that and changes it.
"""

from visit import Visit

FULL = 10_000               # with more bytes than this to send, we do not listen to a guest
IDLE = 60.0                 # a guest who does nothing for so many seconds has to go
CLEAN = 1.0                 # so often we remove dead keys


def if_written(work, *args):
    """Given: do it if this function is written already. If not, go on without it."""
    try:
        return work(*args)
    except NotImplementedError:
        return None


def attempt(work, *args):
    """work(*args), or None if it would have to wait now."""
    try:
        return work(*args)
    except BlockingIOError:
        return None


class Guest:
    """Given: one client. timer rings when it has been silent for too long."""

    def __init__(self, server, sock):
        self.server, self.loop, self.sock = server, server.loop, sock
        self.visit, self.timer = Visit(server.store), None

    def close(self):
        """Forget everything about this guest. A second time does no harm."""
        self.loop.readers.pop(self.sock, None)
        self.loop.writers.pop(self.sock, None)
        self.loop.cancel(self.timer)
        self.server.guests.discard(self)
        self.sock.close()

    def push(self):
        """Send what fits now, and keep the rest. False if the guest is gone."""
        try:
            count = attempt(self.sock.send, self.visit.out) if self.visit.out else None
        except OSError:
            self.close()
            return False
        if count:
            self.visit.out = self.visit.out[count:]
            if_written(self.touch)
        return True

    def write(self):
        """Push. If something is left, go on when there is room. If all is said: close."""
        if not self.push():
            return
        if self.visit.out:
            self.loop.writers[self.sock] = self.write
        else:
            self.loop.writers.pop(self.sock, None)
            if self.visit.over:
                return self.close()
        if_written(self.balance)

    def read(self):
        """Something has come. Hear it and answer. b"" means that the guest will not say more."""
        try:
            data = attempt(self.sock.recv, 4096)
        except OSError:
            return self.close()
        if data is None:
            return
        if data:
            self.visit.hear(data)
            if_written(self.touch)
        else:
            self.visit.over = True
        if self.visit.over:
            self.loop.readers.pop(self.sock, None)
        self.write()

    def balance(self):
        """A guest who does not read our answers cannot ask more. Listen again when half of them are gone."""
        if len(self.visit.out) > FULL:
            self.loop.readers.pop(self.sock, None)
        elif len(self.visit.out) <= FULL / 2 and not self.visit.over:
            self.loop.readers[self.sock] = self.read

    def touch(self):
        """The guest is alive. Begin again to count the seconds of silence."""
        self.loop.cancel(self.timer)
        self.timer = self.loop.later(IDLE, self.close)


class Server:
    """Given: the door, the guests and the store."""

    def __init__(self, loop, listener, store):
        self.loop, self.listener, self.store = loop, listener, store
        self.guests, self.cleaning = set(), None
        listener.setblocking(False)
        loop.readers[listener] = self.welcome
        if_written(self.clean)

    def welcome(self):
        """Let in everybody who is at the door."""
        while (found := attempt(self.listener.accept)):
            sock, _ = found
            sock.setblocking(False)
            guest = Guest(self, sock)
            self.guests.add(guest)
            self.loop.readers[sock] = guest.read
            if_written(guest.touch)

    def clean(self):
        """Remove dead keys, now and again every CLEAN seconds."""
        self.store.sweep()
        self.cleaning = self.loop.later(CLEAN, self.clean)

    def stop(self):
        """Let nobody in, hear nobody, but send what is still to be sent. Then the loop ends by itself."""
        self.loop.readers.pop(self.listener, None)
        self.listener.close()
        self.loop.cancel(self.cleaning)
        for guest in list(self.guests):
            guest.visit.over = True
            guest.write()
