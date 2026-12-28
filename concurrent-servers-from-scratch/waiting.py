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
    # TODO: stage 53: recv with patience
    raise NotImplementedError("receive")


async def send_all(loop, sock, data):
    """Send everything. If there is no room, wait for it. TimeoutError after IDLE seconds without room."""
    # TODO: stage 54: send with patience
    raise NotImplementedError("send_all")


async def talk(loop, sock, store):
    """Serve one client. Somebody who says or reads nothing for IDLE seconds has to go."""
    # TODO: stage 55: It looks like the first one
    raise NotImplementedError("talk")


async def serve(loop, listener, store):
    """A task for each client, until accept() raises OSError."""
    # TODO: stage 56: The last server
    raise NotImplementedError("serve")
