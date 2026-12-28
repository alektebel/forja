"""
The pieces of a TCP connection, and numbers that start again at 0.
"""

import struct

from messages import port_checksum
from world import FIN, SYN, TCP, Segment

HEAD = ">HHIIBBHHH"      # from_port, to_port, seq, ack, 0x50, flags, window, checksum, 0


def write_segment(sender, to, segment):
    """20 bytes of head, with the checksum of all in bytes 16 and 17, and the data."""
    # TODO: stage 23: A piece of a stream
    raise NotImplementedError("write_segment")


def read_segment(packet):
    """The Segment in this packet, or None. The head can be longer: byte 12 says where the data begins."""
    # TODO: stage 24: Read a segment
    raise NotImplementedError("read_segment")


def ahead(a, b):
    """How far the number a is ahead of b. Negative if it is behind. Numbers go to 2 ** 32 - 1, then 0 again."""
    # TODO: stage 25: After the last number comes 0
    raise NotImplementedError("ahead")


def size(segment):
    """How many numbers this segment uses: one for each byte, one for SYN and one for FIN."""
    # TODO: stage 26: How many numbers?
    raise NotImplementedError("size")
