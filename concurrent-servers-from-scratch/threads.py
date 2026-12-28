"""
Many clients at once: a thread for each. While one waits, the others go on.

DESIGN DECISION: what is a thread here?
  Real threads change places at any moment, and mistakes appear once in a million times. CHOSEN: a
  generator. It runs until its next `yield`, and there another one may go on. `choose` decides
  which, so each order can be repeated.

What a thread yields says when it can go on: None: at once. A function: when that returns True.
"""

from visit import Visit


class Threads:
    """Given: `threads` is a list of [generator, what it waits for]."""

    def __init__(self, world):
        self.world, self.threads = world, []

    def start(self, work):
        """Given: a new thread. It can begin at once, but it does not begin here."""
        self.threads.append([work, None])

    def ready(self):
        """Those that can go on now."""
        # TODO: stage 21: Who can go on?
        raise NotImplementedError("Threads.ready")

    def step(self, choose):
        """Let one of those that are ready go on until its next yield. False if none is ready."""
        # TODO: stage 22: One step of one thread
        raise NotImplementedError("Threads.step")

    def run(self, choose=lambda ready: ready[0]):
        """Until all have finished. If nobody is ready, time passes. False if that does not help either."""
        # TODO: stage 23: When nobody can go on
        raise NotImplementedError("Threads.run")


def talk(sock, store):
    """A thread for one client: what blocking.talk does, but it yields before it may have to wait."""
    # TODO: stage 24: A thread for one client
    raise NotImplementedError("talk")


def serve(threads, listener, store):
    """The thread at the door: a new thread for each client."""
    # TODO: stage 25: A thread at the door
    raise NotImplementedError("serve")


def add_slowly(store, key):
    """Given: add 1, as threads do it. Between reading and writing, another one may go on."""
    number = int(store.get(key) or b"0")
    yield
    store.set(key, b"%d" % (number + 1))


class Lock:
    """Given: only one thread can have it."""

    def __init__(self):
        self.taken = False

    def take(self):
        """Wait until it is free, then take it. Use it with `yield from`."""
        # TODO: stage 26: One at a time
        raise NotImplementedError("Lock.take")

    def give(self):
        """Let the next one have it. You cannot give what you did not take."""
        if not self.taken:
            raise RuntimeError("nobody has this lock")
        self.taken = False


def add_safely(lock, store, key):
    """add_slowly, but nobody can come between. Give the lock back also if something goes wrong."""
    # TODO: stage 27: Give it back
    raise NotImplementedError("add_safely")
