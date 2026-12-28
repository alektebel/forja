"""
The pieces of a TCP connection, and numbers that start again at 0.
"""

import struct

from messages import port_checksum
from world import FIN, SYN, TCP, Segment

HEAD = ">HHIIBBHHH"      # from_port, to_port, seq, ack, 0x50, flags, window, checksum, 0


def write_segment(sender, to, segment):
    """20 bytes of head, with the checksum of all in bytes 16 and 17, and the data."""
    head = struct.pack(HEAD, segment.from_port, segment.to_port, segment.seq, segment.ack, 0x50,
                       segment.flags, segment.window, 0, 0)
    total = port_checksum(sender, to, TCP, head + segment.data)
    return head[:16] + total.to_bytes(2, "big") + head[18:] + segment.data


def read_segment(packet):
    """The Segment in this packet, or None. The head can be longer: byte 12 says where the data begins."""
    data = packet.data
    if len(data) < 20 or port_checksum(packet.sender, packet.to, TCP, data):
        return None
    start = data[12] // 16 * 4
    if not 20 <= start <= len(data):
        return None
    from_port, to_port, seq, ack, _, flags, window, _, _ = struct.unpack(HEAD, data[:20])
    return Segment(from_port, to_port, seq, ack, flags, window, data[start:])


def ahead(a, b):
    """How far the number a is ahead of b. Negative if it is behind. Numbers go to 2 ** 32 - 1, then 0 again."""
    return (a - b + 2 ** 31) % 2 ** 32 - 2 ** 31


def size(segment):
    """How many numbers this segment uses: one for each byte, one for SYN and one for FIN."""
    return len(segment.data) + bool(segment.flags & SYN) + bool(segment.flags & FIN)
