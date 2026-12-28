"""
The simplest server: one client after the other. recv, send and accept wait until they can do it.
"""

from visit import Visit


def send_all(sock, data):
    """send() takes only as much as there is room for. Go on until everything is out."""
    # TODO: stage 18: send takes what it can
    raise NotImplementedError("send_all")


def talk(sock, store):
    """Serve this client until it has nothing more to say, or the visit is over. Then close."""
    # TODO: stage 19: Serve one client
    raise NotImplementedError("talk")


def serve(listener, store):
    """Open the door for one client after the other, until accept() raises OSError."""
    # TODO: stage 20: Your first server
    raise NotImplementedError("serve")
