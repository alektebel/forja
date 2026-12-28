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
    # TODO: stage 35: Try, but do not wait
    raise NotImplementedError("attempt")


class Guest:
    """Given: one client. timer rings when it has been silent for too long."""

    def __init__(self, server, sock):
        self.server, self.loop, self.sock = server, server.loop, sock
        self.visit, self.timer = Visit(server.store), None

    def close(self):
        """Forget everything about this guest. A second time does no harm."""
        # TODO: stage 36: Goodbye
        raise NotImplementedError("Guest.close")

    def push(self):
        """Send what fits now, and keep the rest. False if the guest is gone."""
        # TODO: stage 37: Send what fits
        raise NotImplementedError("Guest.push")

    def write(self):
        """Push. If something is left, go on when there is room. If all is said: close."""
        # TODO: stage 38: And the rest?
        raise NotImplementedError("Guest.write")

    def read(self):
        """Something has come. Hear it and answer. b"" means that the guest will not say more."""
        # TODO: stage 39: Hear, and answer
        raise NotImplementedError("Guest.read")

    def balance(self):
        """A guest who does not read our answers cannot ask more. Listen again when half of them are gone."""
        # TODO: stage 41: First read, then ask
        raise NotImplementedError("Guest.balance")

    def touch(self):
        """The guest is alive. Begin again to count the seconds of silence."""
        # TODO: stage 42: Are you still there?
        raise NotImplementedError("Guest.touch")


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
        # TODO: stage 40: Open the door
        raise NotImplementedError("Server.welcome")

    def clean(self):
        """Remove dead keys, now and again every CLEAN seconds."""
        # TODO: stage 43: Every second
        raise NotImplementedError("Server.clean")

    def stop(self):
        """Let nobody in, hear nobody, but send what is still to be sent. Then the loop ends by itself."""
        # TODO: stage 44: The last guests
        raise NotImplementedError("Server.stop")
