"""Provided, not an exercise: your stack talks to the real Linux.

    sudo python3 linux.py              then, in another window:   curl http://10.9.0.2/
    sudo python3 linux.py 0.1          the same, but a tenth of all frames gets lost

It makes a network card that exists only in this program. Linux thinks that a cable leads from
there to another computer, and that computer is your code. Needs Linux and root. When the
program ends, the card is gone.
"""

import fcntl
import os
import random
import select
import socket
import struct
import sys
import time


class Cable:
    """What Wire is in world.py, but the other end is Linux."""

    def __init__(self, name="forja0", ip="10.9.0.1", loss=0.0):
        self.file = os.open("/dev/net/tun", os.O_RDWR | os.O_NONBLOCK)
        fcntl.ioctl(self.file, 0x400454CA, struct.pack("16sH22x", name.encode(), 0x1002))       # a TAP card
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            for request, address in ((0x8916, ip), (0x891C, "255.255.255.0")):                  # its address and mask
                fcntl.ioctl(s, request, struct.pack("16sHH4s8x", name.encode(), 2, 0, socket.inet_aton(address)))
            fcntl.ioctl(s, 0x8914, struct.pack("16sH14x", name.encode(), 0x1 | 0x40))           # up
        self.loss, self.receive, self.count = loss, None, 0

    def join(self, receive):
        self.receive = receive

    def send(self, receive, data):
        self.count += 1
        if random.random() >= self.loss:
            os.write(self.file, data)

    def wait(self, seconds):
        """Give what comes from Linux to the stack, for so many seconds."""
        end = time.monotonic() + seconds
        while (left := end - time.monotonic()) > 0:
            if select.select([self.file], [], [], left)[0]:
                data = os.read(self.file, 2000)
                self.count += 1
                if random.random() >= self.loss:
                    self.receive(data)


class Now:
    """The clock on the wall, in place of World."""
    random = random.SystemRandom()
    now = property(lambda self: time.monotonic())


def start(loss=0.0):
    from stack import Stack
    from world import Card
    cable = Cable(loss=loss)
    return cable, Stack(Now(), [Card(cable, "02:00:00:00:00:02", "10.9.0.2", "10.9.0.0/24")])


if __name__ == "__main__":
    from web import site
    cable, stack = start(float(sys.argv[1]) if len(sys.argv) > 1 else 0.0)
    stack.servers[80] = site({"/": b"<h1>Hello</h1>\n<p>Each byte of this came through your own TCP.</p>\n",
                              "/long": b"".join(b"%d green bottles\n" % n for n in range(50000, 0, -1))})
    print("Your computer is 10.9.0.2. Try:\n  ping 10.9.0.2\n  curl http://10.9.0.2/\n  curl http://10.9.0.2/long | md5sum\nCtrl-C ends it.")
    known = {}
    try:
        while True:
            cable.wait(0.01)
            stack.tick()
            for key, connection in stack.connections.items():
                if known.get(key) != connection.state:
                    known[key] = connection.state
                    print(f"  {key[1]}:{key[2]:<6} {connection.state}")
    except KeyboardInterrupt:
        print()
