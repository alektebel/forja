"""
Packets that cross many wires, and the choice of the way.

DESIGN DECISION: who knows the whole way?
  Nobody. CHOSEN: each computer only knows the next step, and each step takes 1 from ttl.
  So a mistake in the tables makes a packet run in circles, but not for ever.
"""

import struct

from world import Packet, ip_bytes, ip_text


def checksum(data):
    """The sum of all pairs of bytes, folded into 16 bits, and turned around."""
    # TODO: stage 5: Did it break on the way?
    raise NotImplementedError("checksum")


HEAD = ">BBHHHBBH4s4s"      # 0x45, 0, length, 0, 0x4000, ttl, protocol, checksum, sender, to


def write_packet(packet):
    """20 bytes of head, with their checksum in bytes 10 and 11, and the data."""
    # TODO: stage 6: Through many wires
    raise NotImplementedError("write_packet")


def read_packet(data):
    """The Packet in these bytes, without what comes after its end. None if something is wrong."""
    # TODO: stage 7: Is this a packet?
    raise NotImplementedError("read_packet")


def inside(ip, net):
    """Whether this address belongs to a network such as 10.0.1.0/24: the first 24 bits are the same."""
    # TODO: stage 8: The same network?
    raise NotImplementedError("inside")


def best_route(routes, ip):
    """The Route whose net this address is inside, the smallest net first. None if there is none."""
    # TODO: stage 9: Which way?
    raise NotImplementedError("best_route")
