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
    if len(data) % 2:
        data += b"\0"
    total = sum(struct.unpack(f">{len(data) // 2}H", data))
    while total > 0xFFFF:
        total = (total & 0xFFFF) + (total >> 16)
    return 0xFFFF - total


HEAD = ">BBHHHBBH4s4s"      # 0x45, 0, length, 0, 0x4000, ttl, protocol, checksum, sender, to


def write_packet(packet):
    """20 bytes of head, with their checksum in bytes 10 and 11, and the data."""
    head = struct.pack(HEAD, 0x45, 0, 20 + len(packet.data), 0, 0x4000, packet.ttl, packet.protocol, 0,
                       ip_bytes(packet.sender), ip_bytes(packet.to))
    return head[:10] + checksum(head).to_bytes(2, "big") + head[12:] + packet.data


def read_packet(data):
    """The Packet in these bytes, without what comes after its end. None if something is wrong."""
    if len(data) < 20 or data[0] >> 4 != 4:
        return None
    size, length = data[0] % 16 * 4, int.from_bytes(data[2:4], "big")
    if size < 20 or not size <= length <= len(data) or checksum(data[:size]):
        return None
    return Packet(ip_text(data[12:16]), ip_text(data[16:20]), data[9], data[size:length], data[8])


def inside(ip, net):
    """Whether this address belongs to a network such as 10.0.1.0/24: the first 24 bits are the same."""
    start, bits = net.split("/")
    other = 32 - int(bits)
    return int.from_bytes(ip_bytes(ip), "big") >> other == int.from_bytes(ip_bytes(start), "big") >> other


def best_route(routes, ip):
    """The Route whose net this address is inside, the smallest net first. None if there is none."""
    fits = [route for route in routes if inside(ip, route.net)]
    return max(fits, key=lambda route: int(route.net.split("/")[1]), default=None)
