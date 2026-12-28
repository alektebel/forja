"""Provided, not an exercise: the shapes of the data, and wires that lose some of it."""

import heapq
import struct
from collections import namedtuple
from random import Random

# --- the shapes -------------------------------------------------------------------

Frame = namedtuple("Frame", "to sender kind data")
Arp = namedtuple("Arp", "kind mac ip to_mac to_ip")
Packet = namedtuple("Packet", "sender to protocol data ttl", defaults=(64,))
Route = namedtuple("Route", "net via card")                # via: the next router, or None if it is on this wire
Ping = namedtuple("Ping", "kind id number data")
Datagram = namedtuple("Datagram", "from_port to_port data")


class Segment(namedtuple("Segment", "from_port to_port seq ack flags window data", defaults=(b"",))):
    """A piece of a TCP connection. It prints itself in a short form."""
    __slots__ = ()

    def __repr__(self):
        names = [name for flag, name in ((SYN, "SYN"), (FIN, "FIN"), (RST, "RST"), (PSH, "PSH"), (ACK, "ACK")) if self.flags & flag]
        data = f"{len(self.data)} bytes" if len(self.data) > 30 else self.data
        return f"<{self.from_port}->{self.to_port} {'+'.join(names)} seq={self.seq} ack={self.ack} window={self.window} {data}>"


IP, ARP = 0x0800, 0x0806                                   # Frame.kind
QUESTION, ANSWER = 1, 2                                    # Arp.kind
PING, TCP, UDP = 1, 6, 17                                  # Packet.protocol
ECHO, REPLY, TOO_OLD = 8, 0, 11                            # Ping.kind
FIN, SYN, RST, PSH, ACK = 1, 2, 4, 8, 16                   # Segment.flags, added together
EVERYBODY, NOBODY = "ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00"
MSS = 1000                                                 # the most data that we put into one segment


def ip_bytes(text):
    """"10.0.0.1" as 4 bytes."""
    return bytes(int(part) for part in text.split("."))


def ip_text(data):
    return ".".join(str(byte) for byte in data)


def mac_bytes(text):
    """"02:00:00:00:00:0a" as 6 bytes."""
    return bytes.fromhex(text.replace(":", ""))


def mac_text(data):
    return data.hex(":")


# --- time and wires ----------------------------------------------------------------

class World:
    """Its own clock, and a list of what will happen. Nothing waits for real."""

    def __init__(self, seed=1):
        self.now, self.random, self.later, self.count = 0.0, Random(seed), [], 0

    def at(self, seconds, work, *args):
        """Do work(*args) in so many seconds."""
        self.count += 1
        heapq.heappush(self.later, (self.now + seconds, self.count, work, args))

    def run(self, seconds, until=lambda: False):
        """Let time pass. Stops early if until() is true, and returns whether it is."""
        end = self.now + seconds
        while not until() and self.later and self.later[0][0] <= end:
            self.now, _, work, args = heapq.heappop(self.later)
            work(*args)
        if not until():
            self.now = end
        return until()


class Wire:
    """Whatever one sends, all others on the wire get, `delay` seconds later. If it is not lost.

    loss: the part that disappears. shake: up to so many seconds more, so later ones can overtake.
    twice: the part that arrives twice. rate: bytes for each second, with room for `queue` bytes.
    """

    def __init__(self, world, delay=0.01, loss=0.0, shake=0.0, twice=0.0, rate=None, queue=20000):
        self.world, self.delay, self.loss, self.shake, self.twice = world, delay, loss, shake, twice
        self.rate, self.queue, self.free_at = rate, queue, 0.0
        self.cards, self.log, self.lost = [], [], 0

    def join(self, receive):
        self.cards.append(receive)

    def send(self, receive, data):
        """The card whose receive function this is sends data."""
        world, wait = self.world, 0.0
        self.log.append((world.now, data))
        if self.rate:
            wait = max(0.0, self.free_at - world.now)
            if wait * self.rate > self.queue:
                self.lost += 1
                return
            wait += len(data) / self.rate
            self.free_at = world.now + wait
        for other in self.cards:
            if other is not receive:
                if world.random.random() < self.loss:
                    self.lost += 1
                    continue
                for _ in range(1 + (world.random.random() < self.twice)):
                    world.at(wait + self.delay + world.random.random() * self.shake, other, data)

    def save(self, path):
        """All that was sent, in a file that Wireshark can open."""
        with open(path, "wb") as file:
            file.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
            for time, data in self.log:
                file.write(struct.pack("<IIII", int(time), int(time % 1 * 1e6), len(data), len(data)) + data)


class Card:
    """A network card: where it is plugged in, its two addresses, and its network, such as 10.0.1.0/24."""

    def __init__(self, wire, mac, ip, net):
        self.wire, self.mac, self.ip, self.net, self.receive = wire, mac, ip, net, None

    def plug(self, receive):
        self.receive = receive
        self.wire.join(receive)

    def send(self, data):
        self.wire.send(self.receive, data)
