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
        return [thread for thread in self.threads if thread[1] is None or thread[1]()]

    def step(self, choose):
        """Let one of those that are ready go on until its next yield. False if none is ready."""
        ready = self.ready()
        if not ready:
            return False
        thread = choose(ready)
        try:
            thread[1] = next(thread[0])
        except StopIteration:
            self.threads.remove(thread)
        return True

    def run(self, choose=lambda ready: ready[0]):
        """Until all have finished. If nobody is ready, time passes. False if that does not help either."""
        while self.threads:
            if not self.step(choose) and not self.world.step():
                return False
        return True


def talk(sock, store):
    """A thread for one client: what blocking.talk does, but it yields before it may have to wait."""
    visit = Visit(store)
    try:
        while not visit.over:
            yield sock.can_read
            data = sock.recv(4096)
            if not data:
                break
            visit.hear(data)
            while visit.out:
                yield sock.can_write
                visit.out = visit.out[sock.send(visit.out):]
    except OSError:
        pass
    finally:
        sock.close()


def serve(threads, listener, store):
    """The thread at the door: a new thread for each client."""
    while True:
        yield listener.can_accept
        try:
            sock, _ = listener.accept()
        except OSError:
            return
        threads.start(talk(sock, store))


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
        while self.taken:
            yield lambda: not self.taken
        self.taken = True

    def give(self):
        """Let the next one have it. You cannot give what you did not take."""
        if not self.taken:
            raise RuntimeError("nobody has this lock")
        self.taken = False


def add_safely(lock, store, key):
    """add_slowly, but nobody can come between. Give the lock back also if something goes wrong."""
    yield from lock.take()
    try:
        yield from add_slowly(store, key)
    finally:
        lock.give()
