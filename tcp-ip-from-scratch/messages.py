"""
What can be in a packet: a ping, or data for a program behind a port.
"""

import struct

from packets import checksum
from world import Datagram, Ping, UDP, ip_bytes


def write_ping(ping):
    """kind (1 byte), 0 (1), checksum of all (2), id (2), number (2), data."""
    # TODO: stage 10: Are you there?
    raise NotImplementedError("write_ping")


def read_ping(data):
    """The Ping in these bytes, or None if they are too few or the checksum is wrong."""
    # TODO: stage 11: An answer?
    raise NotImplementedError("read_ping")


def port_checksum(sender, to, protocol, data):
    """The checksum of data for a port. The addresses of the packet count too, so a wrong way is noticed."""
    # TODO: stage 12: For which program?
    raise NotImplementedError("port_checksum")


def write_datagram(sender, to, datagram):
    """from_port, to_port, length of all, checksum (2 bytes each), data. A checksum of 0 becomes 0xFFFF."""
    # TODO: stage 13: Send it and hope
    raise NotImplementedError("write_datagram")


def read_datagram(packet):
    """The Datagram in this packet, or None. A checksum of 0 means: the sender did not make one."""
    # TODO: stage 14: Read it
    raise NotImplementedError("read_datagram")
