"""Provided, not an exercise: your server with real sockets.

    python3 real.py events             then, in another window:   redis-cli -p 7000
    python3 real.py blocking 7001      or threads, or waiting. The number is the port

Without redis-cli, use telnet: telnet 127.0.0.1 7000, and then type  SET a 1  and  GET a
If you have it, try also:  redis-benchmark -p 7000 -t set,get,incr -q
It is 50 clients at once, and that is too much for `blocking`: there, add  -c 1  or it waits for ever.
It warns that it cannot read the CONFIG. That is right: your server does not know this command.
Ctrl-C ends it. The events server first sends what is still to be sent. Only programs on this computer can reach it.
"""

import select
import socket
import sys
import threading
import time


def poll(readers, writers, seconds):
    return select.select(readers, writers, [], seconds)[:2]


def door(port):
    listener = socket.socket()
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)      # send small answers at once
    listener.bind(("127.0.0.1", port))
    listener.listen(128)
    return listener


def start(kind, port):
    """Returns the door, a function that serves for ever, and one that stops it politely, or None."""
    from store import Store
    store, listener = Store(time.monotonic), door(port)
    if kind == "blocking":
        import blocking
        return listener, lambda: blocking.serve(listener, store), None
    if kind == "threads":
        import blocking

        class Safe(Store):
            """Real threads change places at any moment. So only one of them may use the store."""
            lock = threading.Lock()

            def run(self, words):
                with self.lock:
                    return super().run(words)
        store = Safe(time.monotonic)

        def serve():
            while True:
                sock, _ = listener.accept()
                threading.Thread(target=blocking.talk, args=(sock, store), daemon=True).start()
        return listener, serve, None
    from loop import Loop
    loop = Loop(poll, time.monotonic)
    if kind == "events":
        import events
        server = events.Server(loop, listener, store)
        return listener, loop.run, lambda: (server.stop(), loop.run())
    elif kind == "waiting":
        import future
        import waiting
        task = future.Task(loop, waiting.serve(loop, listener, store))

        def serve():
            loop.run()
            if task.error:
                raise task.error
        return listener, serve, None
    raise SystemExit("Say which one: blocking, threads, events or waiting")


if __name__ == "__main__":
    kind, port = sys.argv[1] if len(sys.argv) > 1 else "events", int(sys.argv[2]) if len(sys.argv) > 2 else 7000
    _, serve, stop = start(kind, port)
    print(f"The {kind} server is at port {port}. Try:  redis-cli -p {port}")
    try:
        serve()
    except KeyboardInterrupt:
        print()
        if stop:
            stop()
