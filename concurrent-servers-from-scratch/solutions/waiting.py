"""
The same server once more, with async and await. Compare it with blocking.py.
"""

from events import IDLE, attempt
from future import Task, ready, within
from visit import Visit


async def receive(loop, sock):
    """What sock.recv(4096) returns, as soon as something is there. TimeoutError after IDLE seconds.

    It waits first, also if data is there already. So the others get their turn, even if this client never stops.
    """
    data = None
    while data is None:
        await within(loop, IDLE, ready(loop, loop.readers, sock))
        data = attempt(sock.recv, 4096)
    return data


async def send_all(loop, sock, data):
    """Send everything. If there is no room, wait for it. TimeoutError after IDLE seconds without room."""
    while data:
        count = attempt(sock.send, data)
        if count is None:
            await within(loop, IDLE, ready(loop, loop.writers, sock))
        else:
            data = data[count:]


async def talk(loop, sock, store):
    """Serve one client. Somebody who says or reads nothing for IDLE seconds has to go."""
    visit = Visit(store)
    try:
        while not visit.over and (data := await receive(loop, sock)):
            visit.hear(data)
            await send_all(loop, sock, visit.out)
            visit.out = b""
    except OSError:                             # a TimeoutError is one too
        pass
    finally:
        sock.close()


async def serve(loop, listener, store):
    """A task for each client, until accept() raises OSError."""
    listener.setblocking(False)
    while True:
        try:
            found = attempt(listener.accept)
        except OSError:
            return
        if found is None:
            await ready(loop, loop.readers, listener)
        else:
            sock, _ = found
            sock.setblocking(False)
            Task(loop, talk(loop, sock, store))
