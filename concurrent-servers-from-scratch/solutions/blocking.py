"""
The simplest server: one client after the other. recv, send and accept wait until they can do it.
"""

from visit import Visit


def send_all(sock, data):
    """send() takes only as much as there is room for. Go on until everything is out."""
    while data:
        data = data[sock.send(data):]


def talk(sock, store):
    """Serve this client until it has nothing more to say, or the visit is over. Then close."""
    visit = Visit(store)
    try:
        while not visit.over and (data := sock.recv(4096)):
            visit.hear(data)
            send_all(sock, visit.out)
            visit.out = b""
    except OSError:
        pass
    finally:
        sock.close()


def serve(listener, store):
    """Open the door for one client after the other, until accept() raises OSError."""
    while True:
        try:
            sock, _ = listener.accept()
        except OSError:
            return
        talk(sock, store)
